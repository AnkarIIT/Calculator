import customtkinter as ctk
from math import sin, cos, tan, log, log10, sqrt, factorial, pi, e, radians, degrees
import ast
import operator
import re

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class SafeEvaluator:
    _OPERATORS = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
        ast.USub: operator.neg,
        ast.UAdd: operator.pos,
        ast.Mod: operator.mod,
    }

    _FUNCTIONS = {
        "sin": sin,
        "cos": cos,
        "tan": tan,
        "log": log,
        "ln": log,
        "log10": log10,
        "sqrt": sqrt,
        "factorial": factorial,
        "exp": lambda x: e ** x,
    }

    _CONSTANTS = {"pi": pi, "e": e}

    MAX_FACTORIAL = 100
    MAX_POWER = 1000

    def __init__(self, angle_mode: str = "rad"):
        self.angle_mode = angle_mode

    def evaluate(self, expression: str):
        if not expression or not expression.strip():
            raise ValueError("Empty expression")

        expression = self._preprocess(expression)
        tree = ast.parse(expression, mode="eval")
        return self._eval_node(tree.body)

    def _preprocess(self, expr: str) -> str:
        expr = expr.replace("π", "pi").replace("×", "*").replace("÷", "/").replace("^", "**")
        if self.angle_mode == "deg":
            for func in ("sin", "cos", "tan"):
                expr = re.sub(rf"\b{func}\s*\(", f"{func}_deg(", expr)
        elif self.angle_mode == "grad":
            for func in ("sin", "cos", "tan"):
                expr = re.sub(rf"\b{func}\s*\(", f"{func}_grad(", expr)
        return expr

    def _eval_node(self, node):
        if isinstance(node, ast.Constant):
            if isinstance(node.value, (int, float)):
                return node.value
            raise ValueError(f"Invalid constant: {node.value}")

        if isinstance(node, ast.Name):
            if node.id in self._CONSTANTS:
                return self._CONSTANTS[node.id]
            if node.id in ("sin_deg", "cos_deg", "tan_deg", "sin_grad", "cos_grad", "tan_grad"):
                base = node.id.replace("_deg", "").replace("_grad", "")
                return self._FUNCTIONS[base]
            raise ValueError(f"Unknown name: {node.id}")

        if isinstance(node, ast.BinOp):
            if type(node.op) not in self._OPERATORS:
                raise ValueError(f"Unsupported operator: {type(node.op).__name__}")
            left = self._eval_node(node.left)
            right = self._eval_node(node.right)
            if isinstance(node.op, ast.Pow):
                if abs(right) > self.MAX_POWER:
                    raise OverflowError(f"Exponent too large (max {self.MAX_POWER})")
            return self._OPERATORS[type(node.op)](left, right)

        if isinstance(node, ast.UnaryOp):
            if type(node.op) not in self._OPERATORS:
                raise ValueError(f"Unsupported unary operator: {type(node.op).__name__}")
            operand = self._eval_node(node.operand)
            return self._OPERATORS[type(node.op)](operand)

        if isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name):
                raise ValueError("Only direct function calls allowed")
            func_name = node.func.id
            allowed_funcs = set(self._FUNCTIONS.keys()) | {"sin_deg", "cos_deg", "tan_deg", "sin_grad", "cos_grad", "tan_grad"}
            if func_name not in allowed_funcs:
                raise ValueError(f"Unknown function: {func_name}")
            if len(node.args) != 1:
                raise ValueError(f"{func_name}() takes exactly 1 argument")
            arg = self._eval_node(node.args[0])
            base_func = func_name.replace("_deg", "").replace("_grad", "")
            func = self._FUNCTIONS[base_func]
            self._validate_domain(base_func, arg, func_name)
            if func_name.endswith("_deg"):
                arg = radians(arg)
            elif func_name.endswith("_grad"):
                arg = radians(arg * 0.9)
            return func(arg)

        if isinstance(node, ast.Expression):
            return self._eval_node(node.body)

        raise ValueError(f"Unsupported expression: {type(node).__name__}")

    def _validate_domain(self, name, arg, func_name):
        if name == "log":
            if arg <= 0:
                raise ValueError("ln() argument must be positive")
        elif name == "log10":
            if arg <= 0:
                raise ValueError("log() argument must be positive")
        elif name == "sqrt":
            if arg < 0:
                raise ValueError("sqrt() argument must be non-negative")
        elif name == "factorial":
            if not isinstance(arg, (int, float)) or int(arg) != arg or arg < 0:
                raise ValueError("factorial() requires non-negative integer")
            if arg > self.MAX_FACTORIAL:
                raise OverflowError(f"factorial() argument too large (max {self.MAX_FACTORIAL})")
        elif name == "tan":
            if func_name == "tan":
                if abs(arg - pi/2) < 1e-10 or abs(arg + pi/2) < 1e-10:
                    raise ValueError("tan() undefined at pi/2 + k*pi")
            elif func_name == "tan_deg":
                if abs(arg - 90) < 1e-10 or abs(arg - 270) < 1e-10 or abs(arg + 90) < 1e-10:
                    raise ValueError("tan() undefined at 90 deg + k*180 deg")
            elif func_name == "tan_grad":
                if abs(arg - 100) < 1e-10 or abs(arg - 300) < 1e-10 or abs(arg + 100) < 1e-10:
                    raise ValueError("tan() undefined at 100 grad + k*200 grad")


class InputValidator:
    def __init__(self):
        self.max_length = 200

    def validate(self, expression: str) -> tuple[bool, str]:
        if len(expression) > self.max_length:
            return False, "Expression too long"

        if not self._balanced_parentheses(expression):
            return False, "Unbalanced parentheses"

        if self._invalid_operators(expression):
            return False, "Invalid operator sequence"

        if self._multiple_decimals(expression):
            return False, "Multiple decimals in number"

        if self._trailing_operator(expression):
            return False, "Expression ends with operator"

        if self._empty_function_args(expression):
            return False, "Empty function argument"

        return True, ""

    def _balanced_parentheses(self, expr: str) -> bool:
        count = 0
        for ch in expr:
            if ch == "(":
                count += 1
            elif ch == ")":
                count -= 1
                if count < 0:
                    return False
        return count == 0

    def _invalid_operators(self, expr: str) -> bool:
        expr_no_pow = expr.replace("**", "")
        return bool(re.search(r"[\+\*/]{2,}|--(?![\d\(])|\+\+(?![\d\(])", expr_no_pow))

    def _multiple_decimals(self, expr: str) -> bool:
        return bool(re.search(r"\d*\.\d*\.", expr))

    def _trailing_operator(self, expr: str) -> bool:
        return bool(re.search(r"[\+\-\*/]$", expr.rstrip()))

    def _empty_function_args(self, expr: str) -> bool:
        return bool(re.search(r"(sin|cos|tan|log|log10|sqrt|factorial|exp|sin_deg|cos_deg|tan_deg|sin_grad|cos_grad|tan_grad)\s*\(\s*\)", expr))


class AppleCalculator:
    BUTTON_LAYOUT = [
        ["M+", "M-", "MR", "MC"],
        ["C", "Del", "(", ")"],
        ["sin", "cos", "tan", "^"],
        ["log", "ln", "√", "%"],
        ["7", "8", "9", "/"],
        ["4", "5", "6", "*"],
        ["1", "2", "3", "-"],
        ["0", ".", "=", "+"],
        ["1/x", "x²", "π", "e"],
    ]

    COLORS = {
        "default_fg": "#333333",
        "default_hover": "#555555",
        "operator_fg": "#ff9f0a",
        "operator_hover": "#d98707",
        "special_fg": "#1f538d",
        "special_hover": "#14375e",
        "memory_fg": "#388e3c",
        "memory_hover": "#2e7d32",
        "error_fg": "#d32f2f",
        "error_hover": "#b71c1c",
        "display_bg": "#1a1a1a",
        "text_primary": "#ffffff",
        "text_secondary": "#b0b0b0",
        "text_error": "#ff6b6b",
    }

    def __init__(self):
        self.app = ctk.CTk()
        self.app.title("Scientific Calculator")
        self.app.geometry("380x700")
        self.app.minsize(320, 600)
        self.app.resizable(True, True)

        self.expression = ""
        self.cursor_pos = 0
        self.angle_mode = "rad"
        self.memory = 0.0
        self.history = []
        self.evaluator = SafeEvaluator(self.angle_mode)
        self.validator = InputValidator()
        self.error_state = False
        self.last_result = None

        self._setup_grid()
        self.create_display()
        self.create_angle_toggle()
        self.create_buttons()
        self.bind_keys()

        self.app.mainloop()

    def _setup_grid(self):
        self.app.grid_columnconfigure(0, weight=1)
        self.app.grid_rowconfigure(1, weight=1)

    def create_display(self):
        display_frame = ctk.CTkFrame(self.app, fg_color="transparent")
        display_frame.grid(row=0, column=0, sticky="ew", padx=15, pady=(15, 5))
        display_frame.grid_columnconfigure(0, weight=1)

        self.display = ctk.CTkEntry(
            display_frame,
            height=90,
            font=("SF Pro Display", 32),
            justify="right",
            corner_radius=20,
            fg_color=self.COLORS["display_bg"],
            text_color=self.COLORS["text_primary"],
            border_width=0,
        )
        self.display.grid(row=0, column=0, sticky="ew")
        self.display.bind("<Key>", self._on_display_key)

        self.mode_label = ctk.CTkLabel(
            display_frame,
            text="RAD",
            font=("SF Pro Display", 12),
            text_color=self.COLORS["text_secondary"],
        )
        self.mode_label.grid(row=1, column=0, sticky="e", pady=(2, 0))

    def create_angle_toggle(self):
        toggle_frame = ctk.CTkFrame(self.app, fg_color="transparent")
        toggle_frame.grid(row=0, column=0, sticky="e", padx=15, pady=(5, 0))

        self.deg_btn = ctk.CTkButton(
            toggle_frame,
            text="DEG",
            width=50,
            height=25,
            corner_radius=12,
            font=("SF Pro Display", 11),
            fg_color=self.COLORS["special_fg"],
            hover_color=self.COLORS["special_hover"],
            command=lambda: self._toggle_angle_mode("deg"),
        )
        self.deg_btn.pack(side="left", padx=2)

        self.rad_btn = ctk.CTkButton(
            toggle_frame,
            text="RAD",
            width=50,
            height=25,
            corner_radius=12,
            font=("SF Pro Display", 11),
            fg_color=self.COLORS["default_fg"],
            hover_color=self.COLORS["default_hover"],
            command=lambda: self._toggle_angle_mode("rad"),
        )
        self.rad_btn.pack(side="left", padx=2)

        self.grad_btn = ctk.CTkButton(
            toggle_frame,
            text="GRAD",
            width=50,
            height=25,
            corner_radius=12,
            font=("SF Pro Display", 11),
            fg_color=self.COLORS["default_fg"],
            hover_color=self.COLORS["default_hover"],
            command=lambda: self._toggle_angle_mode("grad"),
        )
        self.grad_btn.pack(side="left", padx=2)

    def _toggle_angle_mode(self, mode: str):
        self.angle_mode = mode
        self.evaluator = SafeEvaluator(mode)
        for btn, label in [(self.deg_btn, "deg"), (self.rad_btn, "rad"), (self.grad_btn, "grad")]:
            if label == mode:
                btn.configure(fg_color=self.COLORS["special_fg"])
            else:
                btn.configure(fg_color=self.COLORS["default_fg"])
        self.mode_label.configure(text=mode.upper())

    def create_buttons(self):
        frame = ctk.CTkFrame(self.app, fg_color="transparent")
        frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)

        for i in range(len(self.BUTTON_LAYOUT)):
            frame.grid_rowconfigure(i, weight=1)
        for i in range(4):
            frame.grid_columnconfigure(i, weight=1)

        for row_idx, row in enumerate(self.BUTTON_LAYOUT):
            for col_idx, txt in enumerate(row):
                is_operator = txt in ["=", "+", "-", "*", "/", "^", "%"]
                is_special = txt in ["C", "Del"]
                is_memory = txt in ["M+", "M-", "MR", "MC"]
                is_function = txt in ["sin", "cos", "tan", "log", "ln", "√", "1/x", "x²", "π", "e"]

                if is_operator:
                    fg, hover = self.COLORS["operator_fg"], self.COLORS["operator_hover"]
                elif is_special:
                    fg, hover = self.COLORS["error_fg"], self.COLORS["error_hover"]
                elif is_memory:
                    fg, hover = self.COLORS["memory_fg"], self.COLORS["memory_hover"]
                else:
                    fg, hover = self.COLORS["default_fg"], self.COLORS["default_hover"]

                btn = ctk.CTkButton(
                    frame,
                    text=txt,
                    corner_radius=35,
                    font=("SF Pro Display", 18),
                    fg_color=fg,
                    hover_color=hover,
                    command=lambda v=txt: self.button_pressed(v),
                )
                btn.grid(row=row_idx, column=col_idx, padx=4, pady=4, sticky="nsew")

    def bind_keys(self):
        key_map = {
            "<Return>": "=",
            "<KP_Enter>": "=",
            "<Escape>": "C",
            "<BackSpace>": "Del",
            "<Delete>": "C",
        }
        for key, val in key_map.items():
            self.app.bind(key, lambda e, v=val: self.button_pressed(v))

        for ch in "0123456789.+-*/()^%":
            self.app.bind(ch, lambda e, v=ch: self.button_pressed(v))

        self.app.bind("<Control-c>", self._copy)
        self.app.bind("<Control-v>", self._paste)
        self.app.bind("<Control-a>", lambda e: self.display.select_range(0, "end"))

    def _on_display_key(self, event):
        self.cursor_pos = self.display.index("insert")

    def _copy(self, event=None):
        try:
            self.app.clipboard_clear()
            self.app.clipboard_append(self.display.get())
        except:
            pass

    def _paste(self, event=None):
        try:
            text = self.app.clipboard_get()
            allowed = set("0123456789.+-*/()^%pie ")
            if all(c in allowed for c in text):
                self.expression = self.expression[:self.cursor_pos] + text + self.expression[self.cursor_pos:]
                self.cursor_pos += len(text)
                self.update_display()
        except:
            pass

    def button_pressed(self, value: str):
        if self.error_state and value not in ("C", "Del", "MC"):
            return

        handlers = {
            "=": self.calculate,
            "C": self._clear,
            "Del": self._delete_last,
            "√": lambda: self._insert_at_cursor("sqrt("),
            "x²": lambda: self._insert_at_cursor("**2"),
            "1/x": lambda: self._insert_at_cursor("1/(") or self._append(")"),
            "π": lambda: self._insert_at_cursor("pi"),
            "e": lambda: self._insert_at_cursor("e"),
            "ln": lambda: self._insert_at_cursor("log("),
            "log": lambda: self._insert_at_cursor("log10("),
            "^": lambda: self._insert_at_cursor("**"),
            "%": lambda: self._insert_at_cursor("%"),
            "M+": self._memory_add,
            "M-": self._memory_subtract,
            "MR": self._memory_recall,
            "MC": self._memory_clear,
        }

        if value in handlers:
            handlers[value]()
        elif value in ("sin", "cos", "tan"):
            self._insert_at_cursor(f"{value}(")
        else:
            self._insert_at_cursor(value)

    def _insert_at_cursor(self, value: str):
        self.expression = self.expression[:self.cursor_pos] + value + self.expression[self.cursor_pos:]
        self.cursor_pos += len(value)
        self.update_display()

    def _append(self, value: str):
        self.expression += value
        self.cursor_pos = len(self.expression)
        self.update_display()

    def _clear(self):
        self.expression = ""
        self.cursor_pos = 0
        self.error_state = False
        self._reset_display_style()
        self.update_display()

    def _delete_last(self):
        if self.cursor_pos > 0:
            self.expression = self.expression[:self.cursor_pos-1] + self.expression[self.cursor_pos:]
            self.cursor_pos -= 1
            self.update_display()

    def calculate(self):
        if not self.expression.strip():
            return

        valid, msg = self.validator.validate(self.expression)
        if not valid:
            self._show_error(msg)
            return

        try:
            result = self.evaluator.evaluate(self.expression)
            if isinstance(result, float):
                if abs(result) >= 1e10 or (abs(result) > 0 and abs(result) < 1e-4):
                    result_str = f"{result:.6e}"
                elif result == int(result):
                    result = int(result)
                    result_str = str(result)
                else:
                    result = round(result, 10)
                    result_str = str(result)
            else:
                result_str = str(result)
            self._add_to_history(f"{self.expression} = {result_str}")
            self.expression = result_str
            self.cursor_pos = len(self.expression)
            self.last_result = result
            self.error_state = False
            self._reset_display_style()
        except ZeroDivisionError:
            self._show_error("Division by zero")
        except ValueError as e:
            self._show_error(str(e))
        except OverflowError:
            self._show_error("Overflow")
        except Exception:
            self._show_error("Invalid expression")

        self.update_display()

    def _show_error(self, message: str):
        self.error_state = True
        self.display.configure(text_color=self.COLORS["text_error"])
        self.display.delete(0, "end")
        self.display.insert("end", message)

    def _reset_display_style(self):
        self.display.configure(text_color=self.COLORS["text_primary"])

    def update_display(self):
        self.display.delete(0, "end")
        self.display.insert("end", self.expression)
        self.display.icursor(self.cursor_pos)

    def _add_to_history(self, entry: str):
        self.history.append(entry)
        if len(self.history) > 100:
            self.history.pop(0)

    def _memory_add(self):
        try:
            if self.expression:
                valid, _ = self.validator.validate(self.expression)
                if valid:
                    val = self.evaluator.evaluate(self.expression)
                    self.memory += val
            else:
                self.memory += self.last_result or 0
        except:
            pass

    def _memory_subtract(self):
        try:
            if self.expression:
                valid, _ = self.validator.validate(self.expression)
                if valid:
                    val = self.evaluator.evaluate(self.expression)
                    self.memory -= val
            else:
                self.memory -= self.last_result or 0
        except:
            pass

    def _memory_recall(self):
        self._insert_at_cursor(str(self.memory))

    def _memory_clear(self):
        self.memory = 0.0
        self.error_state = False
        self._reset_display_style()


if __name__ == "__main__":
    AppleCalculator()