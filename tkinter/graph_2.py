#!/bin/env python3

from tkinter import Tk, Canvas
from math import pow

W = 800
H = 800
c0 = "#444444"
c1 = "#cccccc"
c2 = "#2222ff"
inputs = "0123456789xy+-"
equation = "xx+yy+4-4x-4y+xy"
x_size = 10
y_size = 10
indecies = []
font = ("Courier",30,"")
tag_1 = "graph_tag"
tag_2 = "text_tag"

def key(event):
    global equation
    char = event.char
    equation = equation + char
    Print()

def backspace(event):
    global equation
    if len(equation) < 1:
        return
    equation = equation[:-1]
    Print()

def graph_key(event):
    graph()

def Print():
    canvas.delete(tag_2)
    canvas.create_rectangle(4,H-4,(len(equation)+2.5)*24,H-56,fill=c1,tags=tag_2)
    canvas.create_text(8,H-4,text=equation+"=0",font=font,anchor="sw",tags=tag_2)

def graph():
    tokenise()
    canvas.delete(tag_1)
    canvas.create_line(0,H/2,W,H/2,fill=c1,width=5)
    canvas.create_line(W/2,0,W/2,H,fill=c1,width=5)
    for py in range(H):
        for px in range(W):
            x,y = convert(px,py)
            if -0.1 < function(x,y) < 0.1:
                canvas.create_rectangle(px,py,px+1,py+1,fill=c2,outline="",tags=tag_1)
        if py%8 == 0:
            canvas.update()
    Print()

def function(x,y):
    output = 0
    for index in indecies:
        buffer = index[0]
        for i in range(index[1]):
            buffer*=x
        for i in range(index[2]):
            buffer*=y
        output += buffer
    return output

def tokenise():
    global indecies
    indecies=[]
    terms = []
    buffer = ""
    for char in equation:
        if char == "+":
            if len(buffer)>0 and buffer != "-":
                terms.append(buffer)
            buffer=""
        elif char == "-":
            if len(buffer)>0 and buffer != "-":
                terms.append(buffer)
            buffer = "-"
        else:
            buffer += char
    if len(buffer) > 0 and buffer not in ["-","+"]:
        terms.append(buffer)
    #print(terms)
    for token in terms:
        term_i = [-1 if token[0]=="-" else 1,count(token,"x"),count(token,"y")]
        buffer = 0
        num = 0
        for char in token:
            if char not in "xy+-":
                buffer = buffer*10 + int(char)
                num+=1
        if num != 0:
            term_i[0] = term_i[0]*buffer
        if term_i[0]!=0:
            indecies.append(term_i)

def convert(x,y):
    x2 = (x*2*x_size)/W-x_size
    y2 = (-y*2*y_size)/H+y_size
    return (x2, y2)

def count(string,term):
    count = 0
    for char in string:
        if char == term:
            count += 1
    return count

def bind():
    for char in inputs:
        window.bind( char, key )
    window.bind( "<BackSpace>", backspace)
    window.bind( "<Return>", graph_key)

def initialize():
    window = Tk()
    window.title('grapher')
    canvas = Canvas(window, width=W, height=H, bg=c0)
    canvas.pack()
    return canvas, window

canvas, window = initialize()
bind()
Print()
graph()

window.mainloop()
