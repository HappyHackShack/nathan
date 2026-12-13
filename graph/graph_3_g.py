#!/bin/env python3

from tkinter import Tk, Canvas
from math import *

W = 800
H = 800
c0 = "#444444"
c1 = "#cccccc"
c2 = "#2222ff"
x_size = 10
y_size = 10
font = ("Courier",30,"")
tag_1 = "graph_tag"
tag_2 = "text_tag"

def graph():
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

def function(x,y):
    output = sqrt(x**2+y**2)-4
    return output

def convert(x,y):
    x2 = (x*2*x_size)/W-x_size
    y2 = (-y*2*y_size)/H+y_size
    return (x2, y2)

def initialize():
    window = Tk()
    window.title('grapher')
    canvas = Canvas(window, width=W, height=H, bg=c0)
    canvas.pack()
    return canvas, window

canvas, window = initialize()
graph()

window.mainloop()
