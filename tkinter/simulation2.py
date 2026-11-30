#!/bin/env python3

from tkinter import Tk, Canvas
from math import sqrt
from time import time_ns

# window settings
W = 1200
H = 800
c0 = "#ffff00"
c1 = "#00ffff"
c2 = "#ff00ff"
root = Tk()
canvas = Canvas(root, width=W, height=H, bg=c0)
canvas.pack()

# physics settings
scale = 100
gravity = 9.8
elasticity = 0.95
forces = True
predict = True
walls = True
collisions = True
separation = True

# simulation settings
delta_t = 0
fps = 0
sim = False
running = True

objects = []

class Ball:
    def __init__(self, r:float, x:float, y:float, vx:float=0, vy:float=0):
        self.r, self.x, self.y, self.vx, self.vy, self.m = r,x,y,vx,vy,r**2
        objects.append(self)

def Forces():
    for o in objects:
        if type(o) == Ball:
            o.x += o.vx*delta
            o.y += o.vy*delta
            o.vy -= gravity*scale*delta

def physics():
    if forces: Forces()
    if predict: predict()
    return

def render():
    try:
        fps = int(1/delta_t)
    canvas.delete("all")
    for o in objects:
        if type(o) == Ball:
            x,y,r = o.x,H-o.y,o.r
            canvas.create_oval(x-r,y-r,x+r,y+r,fill=c1)
    canvas.create_rectangle(2,H,50,H-10,fill=c1)
    canvas.create_text(2,5,anchor="w",text=fps_text)
    canvas.update()
    return

def loop():
    global delta
    time = time_ns()
    while running:
        delta = (time_ns()-time)/1e9
        time = time_ns()
        if sim:
            physics()
        render()

def pause(event=None):
    global sim
    sim = not sim

def quit(event=None):
    global running
    running = False

def bind():
    root.bind("<Escape>",(lambda event: (quit(),canvas.destroy(),root.destroy())))
    root.bind("<space>",pause)

bind()

Ball(50,W/2,H/2)

loop()
