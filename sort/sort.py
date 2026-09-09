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

def sort():
    while True:
        buffer = 0
        swapped = False
        for i in range(len(a)-1):
            if a[i] > a[i+1]:
                buffer = a[i]
                a[i] = a[i+1]
                a[i+1] = buffer
                swapped = True
                draw()
        for i in range(len(a)-1,1,-1):
            if a[i] < a[i-1]:
                buffer = a[i]
                a[i] = a[i-1]
                a[i-1] = buffer
                swapped = True
                draw()
        if swapped == False:
            break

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
    window.title('coctail sort')
    canvas = Canvas(window, width=W, height=H, bg="black")
    canvas.pack()
    return canvas, window

canvas, window = initialize()
draw()
sort()
confirm()

sleep(2)
