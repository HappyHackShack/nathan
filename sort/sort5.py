#!/bin/env python3

from tkinter import Tk, Canvas
from random import randint
from time import sleep

W = 1000
H = 1000
c0 = "#ffff00"
c1 = "#00ffff"
c2 = "#00ff00"
c3 = "#ff0000"

l = 1000
a = []

xs = W/l
ys = H/l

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
    global a
    for i in range(int(l/10)):
        pick = a[randint(1,l)-1]
        a = [j for j in a if j <= pick]+[j for j in a if j > pick]
        draw()
    for i in range(int(l/10)):
        pick = a[10*i]
        a = [j for j in a if j <= pick]+[j for j in a if j > pick]
        draw()
    for i in range(10,l,10):
        pick = i
        a = [j for j in a if j <= pick]+[j for j in a if j > pick]
        draw()
    for i in range(l):
        pick = i
        val = a[i]
        for ii in range(i,l):
            val_ = a[ii]
            if val_ < val:
                pick=ii
                val=val_
        if pick!=i:
            swap(i,pick)
            draw()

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

def round_x(x, v):
    return v*int(x/v +.5)

def draw():
    canvas.delete("all")
    for i in range(l):
        y = H - ys*a[i]
        c = c1#colour(a[i])
        canvas.create_rectangle(i*xs,H,(i+1)*xs,y,fill=c,outline='')
        canvas.create_oval((i-2)*xs,y-2*ys,(i+2)*xs,y+2*ys,fill=c3,outline="")
    window.update()

def confirm():
    for i in range(l):
        sleep(2/l)
        window.update()
        y = H - ys*a[i]
        canvas.create_rectangle(i*xs,H,(i+1)*xs,y,fill=c2,outline='')
    window.update()

def initialize():
    window = Tk()
    window.title('mixed sort')
    canvas = Canvas(window, width=W, height=H, bg=c0)
    canvas.pack()
    return canvas, window

canvas, window = initialize()
draw()

sleep(2)
while not sorted():
    sort()

confirm()

window.mainloop()
