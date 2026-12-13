#!/bin/env python3

from tkinter import Tk, Canvas
from math import pow

W = 1024
H = 768
c0 = "#444444"
c1 = "#2222ff"
c2 = "#cccccc"
inputs = "0123456789xy+-"
equation = "x=0"
tokens = []

class ctrl:
    def k(event):
        global equation
        char = event.char
        equation = equation[:len(equation)-2] + char + "=0"
        print(equation)
    
    def b(event):
        global equation
        if len(equation) < 3:
            return
        equation = equation[:len(equation)-3] + "=0"
        print(equation)
    
    def g(event):
        graph()

def graph():
    canvas.delete("all")
    canvas.create_rectangle(0,0,W,H,fill=c0)
    canvas.create_line(0,H/2,W,H/2,fill=c2,width=5)
    canvas.create_line(W/2,0,W/2,H,fill=c2,width=5)
    tokenise()
    print(tokens)
    for py in range(H):
        for px in range(W):
            x,y = convert(px,py)
            if -0.1 < fx(x,y) < 0.1:
                canvas.create_rectangle(px,H-py,px+1,H-py+1,fill=c1,outline=c1)
        if py%8 == 0:
            canvas.update()

def convert(x,y):
    x2 = x*20/W-10
    y2 = y*20/H-10
    return (x2, y2)

def tokenise():
    global equation, tokens
    if len(equation) < 3:
        return
    tokens = []
    buffer = ""
    for char in equation[:-2]:
        if char == "-":
            tokens.append(buffer)
            buffer = "-"
        elif char == "+":
            tokens.append(buffer)
            buffer = ""
        else:
            buffer += char
    tokens.append(buffer)

def fx(x,y):
    total = 0
    for term in tokens:
        buffer = 1
        b2 = ""
        for char in term:
            if char == "-":
                buffer = buffer*-1
            if char in [str(i) for i in range(10)]:
                b2 += char
            else:
                if len(b2) > 0:
                    buffer = buffer*int(b2)
                    b2 = ""
        buffer = buffer*pow(x,count(term,"x"))
        buffer = buffer*pow(y,count(term,"y"))
        total += buffer
    return total

def count(string,term):
    cnt = 0
    for i in string:
        if i == term:
            cnt += 1
    return cnt

def bind():
    for char in inputs:
        window.bind( char, ctrl.k )
    window.bind( "<BackSpace>", ctrl.b )
    window.bind( "<Return>", ctrl.g )

def initialize():
    window = Tk()
    window.title('grapher')
    canvas = Canvas(window, width=W, height=H, bg="black")
    canvas.pack()
    return canvas, window

canvas, window = initialize()
bind()
print(equation)
graph()

window.mainloop()
