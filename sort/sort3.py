#!/bin/env python3

from tkinter import Tk, Canvas
from random import randint
from time import sleep

W = 1000
H = 1000
c0 = "#ffff00"
c1 = "#00ffff"
c2 = "#00ff00"

l = 1000
a = []

xs = int(W/l)
ys = int(H/l)

while len(a) < l:
    buffer = randint(1,l)
    if buffer in a:
        continue
    a.append(buffer)

def sorted():
    for i in range(l-1):
        if a[i]>a[i+1]:
            return False
    else:
        return True

def swap(n1,n2):
    buffer = a[n1]
    a[n1] = a[n2]
    a[n2] = buffer

def sort():
    for i in range(0,l-1):
        idx = i
        idxval = a[idx]
        for j in range(i,l):
            if a[j] < idxval:
                idx = j
                idxval = a[idx]
        if idx != i:
            swap(i,idx)
            draw()
            if sorted():
                break

def colour(i):
    i = i/(l/6)
    if 0 <= i < 1:
        r,g,b = (255,255*i,0)
    if 1 <= i < 2:
        r,g,b = (255*(2-i),255,0)
    if 2 <= i < 3:
        r,g,b = (0,255,255*(i-2))
    if 3 <= i < 4:
        r,g,b = (0,255*(4-i),255)
    if 4 <= i < 5:
        r,g,b = (255*(i-4),0,255)
    if 5 <= i <= 6:
        r,g,b = (255,0,255*(6-i))
    c = (clamp(r,0,255),clamp(g,0,255),clamp(b,0,255))
    col = "#%02x%02x%02x" % c
    return col

def clamp(n, min, max):
    if n < min:
        return min
    elif n > max:
        return max
    else:
        return int(n)

def draw():
    canvas.delete("all")
    #canvas.create_rectangle(0,0,W,H,fill=c0)
    for i in range(0,W,xs):
        y = H - ys*a[int(i/xs)]
        c = colour(a[int(i/xs)])
        canvas.create_rectangle(i,H,i+xs,y,fill=c,outline='')
    window.update()

def confirm():
    for i in range(0,W,xs):
        sleep(2/l)
        window.update()
        x = i
        y = H - ys*a[int(i/xs)]
        canvas.create_rectangle(x,H,x+xs,y,fill=c2,outline='')
    window.update()

def initialize():
    window = Tk()
    window.title('insertion sort')
    canvas = Canvas(window, width=W, height=H, bg=c0)
    canvas.pack()
    return canvas, window

canvas, window = initialize()
draw()
sort()
confirm()

window.mainloop()
