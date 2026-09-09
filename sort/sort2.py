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
    p = 0
    for i in range(l):
        if a[i] < a[p]:
            p=i
    swap(0,p)
    while not sorted():
        for i in range(1,l):
            if a[i] < a[i-1]:
                for ii in range(i,1,-1):
                    if a[ii] > a[ii-1]:
                        break
                    swap(ii,ii-1)
                    draw()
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
    for i in range(l):
        y = H - ys*a[i]
        canvas.create_rectangle(i*xs,H,(i+1)*xs,y,fill=c1,outline="")
    window.update()

def confirm():
    for i in range(l):
        sleep(2/l)
        window.update()
        y = H - ys*a[i]
        canvas.create_rectangle(i*xs,H,(i+1)*xs,y,fill=c2)
    window.update()

def initialize():
    window = Tk()
    window.title('integration sort')
    canvas = Canvas(window, width=W, height=H, bg="black")
    canvas.pack()
    return canvas, window

canvas, window = initialize()
draw()
sort()
confirm()

window.mainloop()
