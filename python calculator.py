import tkinter as tk
from tkinter import messagebox
import math

class Calculator:
    def __init__(self, root):
        self.root = root
        self.root.title("Professional Calculator")
        self.root.geometry("450x650")
        self.root.resizable(False, False)
        self.root.configure(bg="#1a1a1a")
        
        # Variables
        self.current_expression = ""
        self.display_text = tk.StringVar()
        self.display_text.set("0")
        self.history_text = tk.StringVar()
        self.history_text.set("")
        
        # Create UI
        self.create_widgets()
        
        # Keyboard bindings
        self.bind_keyboard()
    
    def create_widgets(self):
        # Main display frame
        display_frame = tk.Frame(self.root, bg="#1a1a1a")
        display_frame.pack(expand=False, fill="both", padx=10, pady=10)
        
        # History display (smaller text showing the expression)
        history_display = tk.Label(
            display_frame,
            textvariable=self.history_text,
            font=('Arial', 14),
            bg="#1a1a1a",
            fg="#888888",
            anchor="e",
            height=1
        )
        history_display.pack(fill="both", padx=10)
        
        # Main display
        main_display = tk.Entry(
            display_frame,
            textvariable=self.display_text,
            font=('Arial', 32, 'bold'),
            bg="#2d2d2d",
            fg="#ffffff",
            bd=0,
            justify="right",
            state="readonly",
            readonlybackground="#2d2d2d"
        )
        main_display.pack(ipady=20, padx=10, pady=(5, 15), fill="both")
        
        # Buttons frame
        buttons_frame = tk.Frame(self.root, bg="#1a1a1a")
        buttons_frame.pack(expand=True, fill="both", padx=10, pady=(0, 10))
        
        # Button layout with more functions
        buttons = [
            ['C', '⌫', '%', '/'],
            ['7', '8', '9', '*'],
            ['4', '5', '6', '-'],
            ['1', '2', '3', '+'],
            ['±', '0', '.', '=']
        ]
        
        # Create buttons
        for i, row in enumerate(buttons):
            for j, button_text in enumerate(row):
                self.create_button(buttons_frame, button_text, i, j)
        
        # Configure grid weights for responsive layout
        for i in range(5):
            buttons_frame.grid_rowconfigure(i, weight=1)
        for j in range(4):
            buttons_frame.grid_columnconfigure(j, weight=1)
    
    def create_button(self, frame, text, row, col):
        # Determine button styling based on function
        if text == '=':
            bg_color = "#4CAF50"
            hover_color = "#45a049"
            fg_color = "#ffffff"
        elif text == 'C':
            bg_color = "#f44336"
            hover_color = "#da190b"
            fg_color = "#ffffff"
        elif text == '⌫':
            bg_color = "#ff9800"
            hover_color = "#e68900"
            fg_color = "#ffffff"
        elif text in ['/', '*', '-', '+', '%']:
            bg_color = "#505050"
            hover_color = "#606060"
            fg_color = "#ffffff"
        else:
            bg_color = "#2d2d2d"
            hover_color = "#3d3d3d"
            fg_color = "#ffffff"
        
        btn = tk.Button(
            frame,
            text=text,
            font=('Arial', 20, 'bold'),
            bg=bg_color,
            fg=fg_color,
            bd=0,
            activebackground=hover_color,
            activeforeground="#ffffff",
            command=lambda: self.on_button_click(text),
            cursor="hand2"
        )
        
        btn.grid(row=row, column=col, sticky="nsew", padx=3, pady=3, ipadx=10, ipady=10)
        
        # Hover effects
        btn.bind("<Enter>", lambda e: btn.config(bg=hover_color))
        btn.bind("<Leave>", lambda e: btn.config(bg=bg_color))
    
    def bind_keyboard(self):
        """Bind keyboard keys to calculator functions"""
        self.root.bind('<Return>', lambda e: self.calculate())
        self.root.bind('<KP_Enter>', lambda e: self.calculate())
        self.root.bind('<BackSpace>', lambda e: self.backspace())
        self.root.bind('<Escape>', lambda e: self.clear())
        
        # Number and operator keys
        for key in '0123456789':
            self.root.bind(key, lambda e, k=key: self.append_to_expression(k))
        
        for key in '+-*/.%':
            self.root.bind(key, lambda e, k=key: self.append_to_expression(k))
    
    def on_button_click(self, char):
        """Handle button clicks"""
        if char == 'C':
            self.clear()
        elif char == '=':
            self.calculate()
        elif char == '⌫':
            self.backspace()
        elif char == '±':
            self.toggle_sign()
        else:
            self.append_to_expression(char)
    
    def append_to_expression(self, char):
        """Add character to expression"""
        # If display shows 0 or an error, clear it first
        if self.current_expression == "" and self.display_text.get() in ["0", "Error"]:
            self.current_expression = ""
        
        # Prevent multiple decimal points in a number
        if char == '.':
            # Get the last number in expression
            last_num = self.current_expression.split()[-1] if self.current_expression else ""
            if '.' in last_num:
                return
        
        # Add proper spacing for operators
        if char in ['+', '-', '*', '/', '%']:
            if self.current_expression and self.current_expression[-1] not in ['+', '-', '*', '/', '%']:
                self.current_expression += f" {char} "
            elif not self.current_expression:
                return
        else:
            self.current_expression += char
        
        self.display_text.set(self.current_expression.split()[-1] if self.current_expression else "0")
        self.history_text.set(self.current_expression)
    
    def clear(self):
        """Clear all input"""
        self.current_expression = ""
        self.display_text.set("0")
        self.history_text.set("")
    
    def backspace(self):
        """Delete last character"""
        if self.current_expression:
            self.current_expression = self.current_expression[:-1].rstrip()
            if self.current_expression:
                self.display_text.set(self.current_expression.split()[-1])
                self.history_text.set(self.current_expression)
            else:
                self.display_text.set("0")
                self.history_text.set("")
    
    def toggle_sign(self):
        """Toggle positive/negative sign"""
        try:
            current = float(self.display_text.get())
            new_value = -current
            
            # Update expression
            parts = self.current_expression.split()
            if parts:
                parts[-1] = str(new_value)
                self.current_expression = " ".join(parts)
                self.display_text.set(str(new_value))
                self.history_text.set(self.current_expression)
        except ValueError:
            pass
    
    def calculate(self):
        """Evaluate the expression"""
        if not self.current_expression:
            return
        
        try:
            # Replace % with /100 for percentage calculations
            expression = self.current_expression.replace('%', '/100')
            
            # Evaluate the expression
            result = eval(expression)
            
            # Format result
            if isinstance(result, float):
                # Remove unnecessary decimal places
                if result.is_integer():
                    result = int(result)
                else:
                    result = round(result, 10)
            
            # Update display
            self.history_text.set(f"{self.current_expression} =")
            self.display_text.set(str(result))
            self.current_expression = str(result)
            
        except ZeroDivisionError:
            self.display_text.set("Cannot divide by zero")
            self.current_expression = ""
        except Exception as e:
            self.display_text.set("Error")
            self.current_expression = ""

def main():
    root = tk.Tk()
    calculator = Calculator(root)
    root.mainloop()

if __name__ == "__main__":
    main()