import customtkinter as ctk
from math import sin, cos, tan, log, sqrt, factorial, pi, e

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class AppleCalculator:
    def __init__(self):
        self.app = ctk.CTk()
        self.app.title("Apple Style Calculator")
        self.app.geometry("380x620")
        self.app.resizable(False, False)

        self.expression = ""

        self.create_display()
        self.create_buttons()

        self.app.mainloop()

    # --------------------------------------------
    # DISPLAY
    # --------------------------------------------
    def create_display(self):
        self.display = ctk.CTkEntry(
            self.app,
            height=90,
            font=("SF Pro Display", 32),
            justify="right",
            corner_radius=20
        )
        self.display.pack(fill="x", padx=15, pady=(15, 10))

    # --------------------------------------------
    # BUTTON GRID (Apple-inspired layout)
    # --------------------------------------------
    def create_buttons(self):
        frame = ctk.CTkFrame(self.app, fg_color="transparent")
        frame.pack(padx=10, pady=10)

        buttons = [
            ["C", "Del", "(", ")"],
            ["sin", "cos", "tan", "log"],
            ["7", "8", "9", "/"],
            ["4", "5", "6", "*"],
            ["1", "2", "3", "-"],
            ["0", ".", "=", "+"],
            ["√", "x!", "π", "e"],
        ]

        for row in buttons:
            row_frame = ctk.CTkFrame(frame, fg_color="transparent")
            row_frame.pack(fill="x", pady=6)

            for txt in row:
                btn = ctk.CTkButton(
                    row_frame,
                    text=txt,
                    width=75,
                    height=65,
                    corner_radius=35,
                    font=("SF Pro Display", 20),
                    fg_color="#333333" if txt not in ["=", "+", "-", "*", "/"] else "#ff9f0a",
                    hover_color="#555555" if txt not in ["=", "+", "-", "*", "/"] else "#d98707",
                    command=lambda v=txt: self.button_pressed(v)
                )
                btn.pack(side="left", expand=True, padx=5)

    # --------------------------------------------
    # LOGIC
    # --------------------------------------------
    def button_pressed(self, value):
        if value == "=":
            self.calculate()
        elif value == "C":
            self.expression = ""
            self.update_display()
        elif value == "Del":
            self.expression = self.expression[:-1]
            self.update_display()
        elif value == "√":
            self.expression += "sqrt("
            self.update_display()
        elif value == "x!":
            self.expression += "factorial("
            self.update_display()
        elif value == "π":
            self.expression += str(pi)
            self.update_display()
        elif value == "e":
            self.expression += str(e)
            self.update_display()
        elif value in ["sin", "cos", "tan", "log"]:
            self.expression += value + "("
            self.update_display()
        else:
            self.expression += value
            self.update_display()

    def calculate(self):
        try:
            result = eval(self.expression)
            self.expression = str(result)
        except:
            self.expression = "Error"
        self.update_display()

    def update_display(self):
        self.display.delete(0, "end")
        self.display.insert("end", self.expression)


if __name__ == "__main__":
    AppleCalculator()
