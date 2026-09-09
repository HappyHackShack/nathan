#!/bin/env python3

from tkinter import Tk, Canvas
from math import sin, cos, radians, sqrt
from time import time_ns

W = 1000
H = 750
c = "#ffff00"
c1 = "#00ffff"
window = None
canvas = None
running = True
dt = 0.016
E = 0.9985
keys={
    "w":False,
    "s":False,
    "a":False,
    "d":False
}

class car:
    x = W/2
    y = H/2
    vx = 0
    vy = 0
    speed = 1
    angle = 0
    points = [[(18,8),(14,8),(14,-8),(18,-8)],[(-8,12),(-4,12),(-4,-12),(-8,-12)],
              [(10,10),(10,-10),(-10,-10),(-10,10)],[(10,5),(20,5),(20,-5),(10,-5)]]
    col = ["#000000","#000000","#00ffff","#004488"]
    render_p = points

    def convert():
        car.render_p = [[rotate(p,car.angle) for p in P] for P in car.points]
    
    def render():
        canvas.delete("all")
        car.convert()
        for i in range(len(car.render_p)):
            canvas.create_polygon(car.render_p[i],fill=car.col[i])
        canvas.update()

def rotate(p,degrees):
    a = radians(degrees)
    x2 = cos(a)*p[0]-sin(a)*p[1]+car.x
    y2 = cos(a)*p[1]+sin(a)*p[0]+car.y
    return (x2,H-y2)

def physics(delta):
    if keys["w"]:
        car.vx+=cos(radians(car.angle))*car.speed
        car.vy+=sin(radians(car.angle))*car.speed
    if keys["s"]:
        car.vx-=cos(radians(car.angle))*car.speed
        car.vy-=sin(radians(car.angle))*car.speed
    
    if keys["a"] ^ keys["d"]:
        speed = sqrt(car.vx*car.vx+car.vy*car.vy)
        if keys["a"]:
            car.angle+=.9*delta*speed
        if keys["d"]:
            car.angle-=.9*delta*speed
    car.x += car.vx*delta
    car.y += car.vy*delta
    car.vx *= E
    car.vy *= E

def loop():
    global dt
    while running:
        t0 = time_ns()
        physics(dt)
        car.render()
        t1 = time_ns()-t0
        dt = t1/1000000000.0

def handle_down(event):
    key = event.keysym
    if key == "q":
        global running
        running = False
    if key in keys:
        keys[key] = True

def handle_up(event):
    key = event.keysym
    if key in keys:
        keys[key] = False

def bind():
    window.bind("<KeyPress>",handle_down)
    window.bind("<KeyRelease>",handle_up)

def initialize():
    window = Tk()
    window.title('car')
    canvas = Canvas(window, width=W, height=H, bg=c)
    canvas.pack()
    return canvas, window

canvas, window = initialize()
bind()
loop()
