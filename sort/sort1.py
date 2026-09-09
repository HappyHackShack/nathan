#!/bin/env python3

from tkinter import Tk, Canvas
from random import randint
from time import sleep

W = 1000
H = 800
c0 = "#ffff00"
c1 = "#00ffff"
c2 = "#00ff00"

l = 200
a = []

xs = int(W/l)
ys = int(H/l)

while len(a) < l:
    buffer = randint(1,l)
    if buffer in a:
        continue
    a.append(buffer)

def swap(n1,n2):
    buffer = a[n1]
    a[n1] = a[n2]
    a[n2] = buffer

def sort():
    while True:
        #i = randint(0,l-2)
        for i in range(len(a)-1):
            if a[i] > a[i+1]:
                for ii in range(i,l):
                    if a[i] < a[ii] or ii-i>10:
                        swap(i,ii-1)
                        draw()
                        break
            if a[i+1] < a[i]:
                for ii in range(i,0,-1):
                    if a[i+1] < a[ii] or i-ii>10:
                        swap(i,ii+1)
                        draw()
                        break
        if sorted():
            break

def sorted():
    for i in range(l-1):
        if a[i]>a[i+1]:
            return False
    else:
        return True

def draw():
    canvas.delete("all")
    canvas.create_rectangle(0,0,W,H,fill=c0)
    for i in range(0,W,xs):
        x = i
        y = H - ys*a[int(i/xs)]
        canvas.create_rectangle(x,H,x+xs,y,fill=c1,outline="")
    window.update()

def confirm():
    for i in range(0,W,xs):
        sleep(2/l)
        window.update()
        x = i
        y = H - ys*a[int(i/xs)]
        canvas.create_rectangle(x,H,x+xs,y,fill=c2)
    window.update()

def initialize():
    window = Tk()
    window.title('idk sort')
    canvas = Canvas(window, width=W, height=H, bg="black")
    canvas.pack()
    return canvas, window

canvas, window = initialize()
draw()
sort()
confirm()

window.mainloop()
