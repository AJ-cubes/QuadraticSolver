import io
import math
import os
import re
import sys

import customtkinter as ctk
import matplotlib.pyplot as plt
import numpy as np
import pyperclip
from CTkMessagebox import CTkMessagebox
from CTkSeparator import CTkSeparator
from CTkToolTip import CTkToolTip
from PIL import Image, ImageTk


def plot_quadratic(a, b, c):
    def quadratic(x):
        return a * x ** 2 + b * x + c

    x_values = np.linspace(-10, 10, 400)
    y_values = quadratic(x_values)

    plt.figure(figsize=(8, 6))
    plt.plot(x_values, y_values, label=f"$y = {a}x^2 + {b}x + {c}$", color="blue")
    plt.axhline(0, color='black', linewidth=1)
    plt.axvline(0, color='black', linewidth=1)
    plt.grid(True, linestyle="--", linewidth=0.5)
    plt.legend()
    plt.title("Quadratic Function Graph")
    plt.xlabel("x")
    plt.ylabel("y")
    plt.show()


def get_file_path(filename):
    if getattr(sys, 'frozen', False):
        base_path = sys._MEIPASS
    else:
        base_path = os.path.dirname(__file__)

    return os.path.join(base_path, filename)


def get_image(equation, font_size=32):
    fig, ax = plt.subplots(figsize=(6, 2))
    color = steps.cget("text_color") if isinstance(steps.cget("text_color"), str) else steps.cget("text_color")[1]
    ax.text(0.5, 0.5, equation,
            fontsize=font_size, color=color, ha='center', va='center')
    ax.axis("off")
    plt.tight_layout()

    buffer = io.BytesIO()
    plt.savefig(buffer, format='png', bbox_inches='tight', transparent=True)
    buffer.seek(0)
    pil_image = Image.open(buffer)

    equation_image = ImageTk.PhotoImage(pil_image)

    plt.close()
    buffer.close()

    return equation_image


def copy():
    pyperclip.copy(answer.cget("text"))
    CTkMessagebox(title="Copied to Clipboard",
                  message="The answer has been copied to your clipboard.",
                  icon="info",
                  option_1="OK")


def show_steps(a, b, c, discriminant, local_answer):
    steps.configure(state="normal")
    steps.delete("0.0", "end")
    steps.image = None
    steps.insert("0.0", "We will use the quadratic formula to solve the equation:\n")
    steps.textbox.image_create("end", image=get_image(f"$x = \\frac{{-b \\pm \\sqrt{{b^2 - 4ac}}}}{{2a}}$"))
    steps.insert("end", f"\nwhere a = {a}, b = {b}, and c = {c}. We can substitute it in like this:\n")
    steps.textbox.image_create("end", image=get_image(f"$x = \\frac{{-{b} \\pm \\sqrt{{{b}^2 - "
                                                      f"4({a})({c})}}}}{{2({a})}}$"))
    steps.insert("end", "\nNow we will calculate the discriminant:\n")
    steps.textbox.image_create("end", image=get_image(f"$b^2 - 4ac = {b}^2 - 4({a})({c}) = {b ** 2} "
                                                      f"{'-' if (4 * a * c) >= 0 else '+'} {abs(4 * a * c)} = "
                                                      f"{b ** 2 - 4 * a * c}$", font_size=16))
    steps.insert("end", f"\nThe discriminant is {discriminant}\nNow we will calculate the two possible values for x:\n")
    steps.textbox.image_create("end", image=get_image(f"$x = \\frac{{-{b} + {discriminant}}}{{{2 * a}}} = "
                                                      f"\\frac{{{(-1 * b) + discriminant}}}{{{2 * a}}} = "
                                                      f"{((-1 * b) + discriminant) / (2 * a)}$"))
    steps.image = get_image(f"$x = \\frac{{-{b} + {discriminant}}}{{{2 * a}}}$")
    steps.insert("end", f"\nor:\n")
    steps.textbox.image_create("end", image=get_image(f"$x = \\frac{{-{b} - {discriminant}}}{{{2 * a}}} = "
                                                      f"\\frac{{{(-1 * b) - discriminant}}}{{{2 * a}}} = "
                                                      f"{((-1 * b) - discriminant) / (2 * a)}$"))
    steps.insert("end", f"\nSo the answer is... {local_answer}!\n")
    steps.configure(state="disabled")


def round_to_significant_figures(x, sig):
    if x == 0:
        return 0
    return round(x, sig - int(math.floor(math.log10(abs(x)))) - 1)


def parse_quadratic_equation(local_equation):
    local_equation = (local_equation
                      .replace("𝑥", "x")
                      .replace("𝐱", "x")
                      .replace("𝗑", "x")
                      .replace("𝘅", "x")
                      .replace("²", "^2")
                      .replace("−", "-")
                      .replace("–", "-")
                      .replace("—", "-")
                      .replace("＋", "+")
                      .replace("＝", "=")
                      .replace("≠", "=")
                      .replace("≈", "=")
                      .replace("≝", "=")
                      .replace(" ", ""))
    pattern = re.match(r"([-+]?\d*\.?\d*)x\^2([-+]?(?:\d*\.?\d*)?)?x([-+]?\d*\.?\d*)?", local_equation)

    if pattern:
        local_a = float(pattern.group(1)) if pattern.group(1) and pattern.group(1) not in ['+', '-'] else (
            1.0 if pattern.group(1) in ['', '+'] else -1.0)
        local_b = float(pattern.group(2)) if pattern.group(2) and pattern.group(2) not in ['+', '-'] else (
            1.0 if pattern.group(2) in ['', '+'] else -1.0)
        local_c = float(pattern.group(3)) if pattern.group(3) else 0.0
        return local_a, local_b, local_c
    else:
        raise ValueError("Invalid quadratic equation format")


def calculate_quadratic():
    try:
        equation = quadratic_input.get()

        a, b, c = parse_quadratic_equation(equation)

        significant_figures = int(sig_figures_input.get()) if sig_figures_input.get().isdigit() else 3

        discriminant = b ** 2 - 4 * a * c
        if discriminant < 0:
            raise ValueError("The discriminant is negative, which means there are no real solutions.")
        elif discriminant == 0:
            discriminant = math.sqrt(discriminant)
            top = -b
            local_answer = f"x = {round_to_significant_figures(top / (2 * a), significant_figures)} to " \
                           f"{significant_figures} significant figures"
            show_steps(a, b, c, discriminant, local_answer)
            answer.configure(text=local_answer)
            return
        discriminant = math.sqrt(discriminant)
        top_plus = -b + discriminant
        top_minus = -b - discriminant
        local_answer = (f"\nx is either {round_to_significant_figures(top_plus / (2 * a), significant_figures)} or "
                        f"{round_to_significant_figures(top_minus / (2 * a), significant_figures)} to "
                        f"{significant_figures} significant figures")
        show_steps(a, b, c, discriminant, local_answer)
        answer.configure(text=local_answer)
        draw_button.configure(command=lambda: plot_quadratic(a, b, c))
    except ValueError as e:
        CTkMessagebox(title="Error", message=str(e), icon="info", option_1="OK")


ctk.set_appearance_mode("System")
ctk.FontManager.load_font(get_file_path("data/ctk_font.ttf"))
ctk.set_default_color_theme(get_file_path("data/ctk_theme.json"))

app = ctk.CTk()
app.title("Quadratic Equation Solver")

title_frame = ctk.CTkFrame(master=app,
                           border_color=app.cget("fg_color"))
solver_frame = ctk.CTkFrame(master=app,
                            border_color=app.cget("fg_color"))

title = ctk.CTkLabel(master=title_frame,
                     text="Quadratic Equation Solver",
                     font=("ctk_font", 24))
title.grid(column=1, row=0, pady=12)

title_line = CTkSeparator(master=solver_frame,
                          orientation="horizontal",
                          length=780,
                          dashes=78,
                          corner_radius=0,
                          gap=1)
title_line.grid(column=1, row=1, pady=12, columnspan=4, padx=10)

quadratic_input = ctk.CTkEntry(master=solver_frame,
                               placeholder_text="Example: 2x^2 + 3x - 5 = 0",
                               width=200)
quadratic_input.grid(column=1, row=3, pady=12)

sig_figures_input = ctk.CTkEntry(master=solver_frame,
                                 placeholder_text="Significant Figures: 3",
                                 width=200)
sig_figures_input.grid(column=1, row=4, pady=12)

calculate_button = ctk.CTkButton(master=solver_frame,
                                 text="Calculate",
                                 command=lambda: calculate_quadratic())
calculate_button.grid(column=1, row=6, pady=12, padx=(10, 0))

calculate_button_tooltip = CTkToolTip(widget=calculate_button,
                                      message="Calculate the answer to the quadratic equation",
                                      border_width=2)

answer = ctk.CTkLabel(master=solver_frame,
                      text="Answer will be displayed here",
                      font=("ctk_font", 16))
answer.grid(column=1, row=5, padx=(10, 0), pady=12)

copy_image = ctk.CTkImage(light_image=Image.open(get_file_path("data/copy-light.png")),
                          dark_image=Image.open(get_file_path("data/copy-dark.png")),
                          size=(20, 20))
copy_button = ctk.CTkButton(master=solver_frame,
                            image=copy_image,
                            text="",
                            command=lambda: copy(),
                            bg_color="transparent",
                            fg_color="transparent",
                            border_width=0,
                            width=20,
                            height=20)
copy_button.grid(column=2, row=5, padx=(0, 10), pady=12)

copy_button_tooltip = CTkToolTip(widget=copy_button,
                                 message="Copy the answer to clipboard",
                                 border_width=2)

draw_image = ctk.CTkImage(light_image=Image.open(get_file_path("data/draw-light.png")),
                          dark_image=Image.open(get_file_path("data/draw-dark.png")),
                          size=(20, 20))
draw_button = ctk.CTkButton(master=solver_frame,
                            image=draw_image,
                            text="",
                            bg_color="transparent",
                            fg_color="transparent",
                            border_width=0,
                            width=20,
                            height=20)
draw_button.grid(column=2, row=6, padx=(0, 10), pady=12)

draw_button_tooltip = CTkToolTip(widget=draw_button,
                                 message="Draw the graph to this quadratic equation",
                                 border_width=2)

side_separator = CTkSeparator(master=solver_frame,
                              orientation="vertical",
                              length=500,
                              dashes=50,
                              corner_radius=0,
                              gap=1)
side_separator.grid(column=3, row=2, rowspan=6, padx=(0, 10), pady=12)

steps = ctk.CTkTextbox(master=solver_frame,
                       width=500,
                       height=500,
                       state="normal",
                       font=("ctk_font", 14),
                       corner_radius=10,
                       activate_scrollbars=True)
steps.insert("0.0", "Steps will be displayed here.\n")
steps.configure(state="disabled")
steps.grid(column=4, row=2, rowspan=6, padx=10, pady=12)

title_frame.pack(pady=12, padx=10)
solver_frame.pack(pady=12, padx=10)

app.bind("<Control-c>", lambda event: copy())
app.bind("<Control-Return>", lambda event: calculate_quadratic())

app.mainloop()
