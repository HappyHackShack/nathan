#!/bin/env python3

from tkinter import Tk, Canvas, PhotoImage
from re import sub
import numpy as np
from scipy.special import gamma

W = 800
H = 800
c0 = "#444444"
c1 = "#cccccc"

equations = ["xx+yy-25", "xy-16", "-y+cos(x)", "-y+1-x^2/2!+x^4/4!-x^6/6!+x^8/8!-x^10/10!+x^12/12!-x^14/14!+x^16/16!-x^18/18!+x^20/20!"]
active_idx = 0

# Distinct RGB colors for each curve
colors = [[204, 51, 51], [68, 170, 68], [34, 68, 221], [102, 34, 221]]
x_size = 16
y_size = 16
font = ("Courier", 20, "")
tag_1 = "graph_tag"
tag_2 = "text_tag"

x = np.linspace(-x_size, x_size, W, endpoint=False)
y = np.linspace(y_size, -y_size, H, endpoint=False)
X, Y = np.meshgrid(x, y)

# Keep a global reference so Python's garbage collector doesn't clear the image
graph_img = None
window = None
canvas = None

def key(event):
    if event.char and event.char.isprintable():
        equations[active_idx] += event.char
        graph()

def backspace(event):
    global active_idx
    if len(equations[active_idx]) > 0:
        equations[active_idx] = equations[active_idx][:-1]
    elif len(equations) > 1:
        # Remove empty equation slot if there is more than one
        equations.pop(active_idx)
        active_idx = max(0, active_idx - 1)
    graph()

def add_equation(event):
    global active_idx
    equations.append("")
    active_idx = len(equations) - 1
    graph()

def switch_equation(delta):
    global active_idx
    active_idx = (active_idx + delta) % len(equations)
    Print()

def rgb_to_hex(rgb):
    return f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"

def Print():
    canvas.delete(tag_2)
    row_h = 30
    row_s = 4
    for i, eq in enumerate(reversed(equations)):
        real_idx = len(equations) - 1 - i
        y_bottom = H - (i * (row_h + row_s)) - 5
        prefix = ">" if real_idx == active_idx else " "
        label = f"{prefix}{eq}=0"
        hex_col = rgb_to_hex(colors[real_idx % len(colors)])

        canvas.create_rectangle(4, y_bottom, (len(label) + 1) * 16, y_bottom - row_h, fill=c1, tags=tag_2)
        canvas.create_text(8, y_bottom+3, text=label, font=font, fill=hex_col, anchor="sw", tags=tag_2)

def render_masks(masks):
    global graph_img
    rgb = np.full((H, W, 3), [68, 68, 68], dtype=np.uint8)

    # Axes
    rgb[H // 2 - 2 : H // 2 + 3, :] = [204, 204, 204]
    rgb[:, W // 2 - 2 : W // 2 + 3] = [204, 204, 204]

    # Paint each equation's mask using its corresponding color
    for i, mask in enumerate(masks):
        rgb[mask] = colors[i % len(colors)]

    header = f"P6 {W} {H} 255\n".encode()
    graph_img = PhotoImage(width=W, height=H, data=header + rgb.tobytes(), format="PPM")

    canvas.delete(tag_1)
    canvas.create_image(0, 0, image=graph_img, anchor="nw", tags=tag_1)

def graph():
    masks = []
    for eq in equations:
        Z = evaluate_equation(eq, X, Y)
        valid = np.isfinite(Z) & (np.abs(Z) < 1e4)
        sign_x = (np.diff(np.sign(Z), axis=1, append=Z[:, -1:]) != 0) & valid
        sign_y = (np.diff(np.sign(Z), axis=0, append=Z[-1:, :]) != 0) & valid
        masks.append(sign_x | sign_y)

    render_masks(masks)
    Print()

def replace_factorials(expr):
    while "!" in expr:
        idx = expr.index("!")
        # Case 1: Preceded by a closing bracket, e.g., (x+1)!
        if idx > 0 and expr[idx - 1] == ")":
            depth = 0
            start = idx - 1
            while start >= 0:
                if expr[start] == ")":
                    depth += 1
                elif expr[start] == "(":
                    depth -= 1
                    if depth == 0:
                        break
                start -= 1
            # Include function name if preceded by one (e.g., sin(x)!)
            while start > 0 and expr[start - 1].isalpha():
                start -= 1
            operand = expr[start:idx]
            if not operand:
                break
            expr = expr[:start] + f"fact({operand})" + expr[idx + 1:]
        # Case 2: Preceded by a variable or number, e.g., x! or 5!
        else:
            start = idx - 1
            while start >= 0 and (expr[start].isalnum() or expr[start] == "."):
                start -= 1
            start += 1
            operand = expr[start:idx]
            if not operand:
                break
            expr = expr[:start] + f"fact({operand})" + expr[idx + 1:]
    return expr

def fact(z):
    return gamma(z + 1)

def evaluate_equation(eq, x, y):
    if not eq.strip():
        return np.zeros_like(x, dtype=float)

    expr = eq.replace(" ", "").replace("^", "**")
    expr = sub(r'(\d)([a-zA-Z(])', r'\1*\2', expr)
    expr = sub(r'([xy)]|pi|e)([xy(\d]|sin|cos|tan|sqrt|abs|pi|e)', r'\1*\2', expr)
    expr = replace_factorials(expr)
    # Handle implicit multiplication after '!', e.g., x!y -> fact(x)*y
    expr = sub(r'(\))([xy(\d]|sin|cos|tan|sqrt|abs|pi|e|fact)', r'\1*\2', expr)

    safe_env = {
        "__builtins__": None,
        "x": x,
        "y": y,
        "fact": fact,
        "sin": np.sin,
        "cos": np.cos,
        "tan": np.tan,
        "sqrt": np.sqrt,
        "abs": np.abs,
        "pi": np.pi,
        "e": np.e,
    }

    try:
        with np.errstate(divide='ignore', invalid='ignore', over='ignore'):
            Z = eval(expr, safe_env)
            if np.isscalar(Z):
                return np.full_like(x, float(Z), dtype=float)
            return Z.astype(float)
    except Exception:
        return np.zeros_like(x, dtype=float)

def quit(event=None):
    canvas.destroy()
    window.destroy()

def bind():
    window.bind("<Key>", key)
    window.bind("<BackSpace>", backspace)
    window.bind("<Return>", add_equation)
    window.bind("<Up>", lambda e: switch_equation(-1))
    window.bind("<Down>", lambda e: switch_equation(1))
    window.bind("<Escape>", quit)

def initialize():
    window = Tk()
    window.title('grapher')
    canvas = Canvas(window, width=W, height=H, bg=c0)
    canvas.pack()
    return canvas, window

def main():
    global window, canvas
    canvas, window = initialize()
    bind()
    graph()

    window.mainloop()

if __name__ == "__main__":
    main()
