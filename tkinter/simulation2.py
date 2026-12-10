#!/bin/env python3

from tkinter import Tk, Canvas, Button, Label, BooleanVar, Checkbutton, Toplevel, Scale, HORIZONTAL
from time import time_ns, sleep
from random import randint
from math import sqrt

# window settings
W = 1200
H = 800
c0 = "#ffff00"
c1 = "#00ffff"
c2 = "#ff00ff"
root = None
canvas = None

settings = None
info = None

balls = []

class Ball:
    def __init__(self, r:float, x:float, y:float, vx:float=0, vy:float=0):
        self.r, self.x, self.y, self.vx, self.vy, self.X, self.Y, self.m = r,x,y,vx,vy,x,y,r**2
        balls.append(self)

class Vec:
    def __init__(self,x:float,y:float):
        self.x,self.y = x,y
    
    def dot(self,other):
        return (self.x*other.x+self.y*other.y)

    def normalise(self):
        length = sqrt(self.dot(self))
        return (self := Vec(self.x/length,self.y/length))

    def __mul__(self, other:float):
        return Vec(self.x*other,self.y*other)

# physics values
scale = 100
gravity = Vec(0,-9.8)*scale
elasticity = 0.95
# physics settings
forces = True
kinetics = True
predict = True
walls = True
collisions = True
separation = True
wall = [1,1,1,1] #up, down, left, right

# simulation settings
interval = 1/120
interval_ms = int(interval*1e3)
physics_ms = 0
render_ms = 0
fps = 0
sim = False
running = True

def physics(delta_t):
    for b in balls:
        if forces:
            b.vx += gravity.x*delta_t
            b.vy += gravity.y*delta_t
        if kinetics:
            b.x += b.vx*delta_t
            b.y += b.vy*delta_t
        if predict:
            b.X = b.x+b.vx*delta_t
            b.Y = b.y+b.vy*delta_t
        if walls:
            if predict:
                x, y = b.X, b.Y
            else:
                x, y = b.x, b.y
            if y >= H-b.r and wall[0]: b.vy = -b.vy * elasticity
            if y <= b.r   and wall[1]: b.vy = -b.vy * elasticity
            if x <= b.r   and wall[2]: b.vx = -b.vx * elasticity
            if x >= W-b.r and wall[3]: b.vx = -b.vx * elasticity

            if b.y > H-b.r and wall[0]: b.y = H-b.r
            if b.y < b.r   and wall[1]: b.y = b.r
            if b.x < b.r   and wall[2]: b.x = b.r
            if b.x > W-b.r and wall[3]: b.x = W-b.r
    
    if not (collisions or separation):
        return

    for i1 in range(len(balls)):
        for i2 in range(i1+1,len(balls)):
            b1 = balls[i1]
            b2 = balls[i2]
            if predict:
                x_dif = b2.X-b1.X
                y_dif = b2.Y-b1.Y
            else:
                x_dif = b2.x-b1.x
                y_dif = b2.y-b1.y
            
            R = b1.r+b2.r
            if max(abs(x_dif),abs(y_dif)) > R:
                continue
            dist_2 = (x_dif**2+y_dif**2)
            if dist_2 > R**2:
                continue

            try:
                norm = Vec(x_dif,y_dif).normalise()
            except ZeroDivisionError:
                norm = Vec(0,1)
            tang = Vec(norm.y,-norm.x)

            b1_v = Vec(b1.vx,b1.vy)
            b2_v = Vec(b2.vx,b2.vy)

            v1 = norm.dot(b1_v)
            t1 = tang.dot(b1_v)
            v2 = norm.dot(b2_v)
            t2 = tang.dot(b2_v)

            div = 1/(b1.m+b2.m)
            m1,m2=b1.m*div,b2.m*div

            if collisions:
                v1_ = v1*(m1-m2)+v2*2*m2
                v2_ = v2*(m2-m1)+v1*2*m1
                v1_ *= elasticity
                v2_ *= elasticity
                balls[i1].vx = (norm.x*v1_+tang.x*t1)
                balls[i1].vy = (norm.y*v1_+tang.y*t1)
                balls[i2].vx = (norm.x*v2_+tang.x*t2)
                balls[i2].vy = (norm.y*v2_+tang.y*t2)
            
            if separation:
                balls[i1].x -= norm.x*m2
                balls[i1].y -= norm.y*m2
                balls[i2].x += norm.x*m1
                balls[i2].y += norm.y*m1
    return

def render(delta_t):
    global fps
    try:
        fps = int(1/delta_t)
    except ZeroDivisionError:
        fps = "yes"
    canvas.delete("all")
    for b in balls:
        x,y,r = b.x,H-b.y,b.r
        canvas.create_oval(x-r,y-r,x+r,y+r,fill=c1)
    canvas.create_rectangle(2,H,60,H-20,fill=c1)
    canvas.create_rectangle(60,H,250,H-20,fill=c1)
    canvas.create_rectangle(250,H,450,H-20,fill=c1)
    canvas.create_text(4,H-10,anchor="w",text="fps: "+str(fps))
    canvas.create_text(64,H-10,anchor="w",text="physics time: "+str(physics_ms)+"ms")
    canvas.create_text(254,H-10,anchor="w",text="render time: "+str(render_ms)+"ms")
    canvas.create_rectangle(2,H-20,100,H-40,fill=c1)
    canvas.create_text(4,H-30,anchor="w",text="balls: "+str(len(balls)))
    canvas.update()
    return

def loop():
    global physics_ms, render_ms, running
    while running:
        time1 = time_ns()
        if sim:
            physics(interval)
        physics_ms = (time_ns()-time1)/1e6

        time2 = time_ns()
        try:
            render(interval)
        except:
            print("Press Esc to close window next time :]")
            running = False
            return
        render_ms = (time_ns()-time2)/1e6

        d_time = (time_ns()-time1)/1e9
        if d_time < interval: sleep(interval-d_time)

def pause(event=None):
    global sim
    sim = not sim
    return

def quit(event=None):
    global running
    running = False
    canvas.destroy()
    root.destroy()
    return

def spawn(event=None):
    Ball(20,randint(20,W-20),H-20)

def bind():
    root.bind("b",spawn)
    root.bind("<Escape>",quit)
    root.bind("<space>",pause)
    return

def initialise_b():
    Ball(20,W/2,H/2)
    Ball(20,W/2+50,H/2+150)

def initialise_r():
    global root, canvas
    root = Tk()
    root.title("Nathan's physics simulation :]")
    canvas = Canvas(root, width=W, height=H, bg=c0)
    canvas.pack()
    return

def initialise_w():
    global settings
    settings = Toplevel(root)
    settings.title("Settings")

    # Helper for standard boolean settings
    def add_toggle(label_text, var_name, current_val):
        var = BooleanVar(settings, value=current_val)
        def on_toggle():
            globals()[var_name] = var.get()
        Checkbutton(settings, text=label_text, variable=var, command=on_toggle).pack(anchor="w", padx=10)

    Label(settings, text="Physics Toggles", font=("Arial", 15, "bold")).pack(anchor="w", padx=5, pady=5)

    add_toggle("Forces (Gravity)", "forces", forces)
    add_toggle("Kinetics (Movement)", "kinetics", kinetics)
    add_toggle("Predict Positions", "predict", predict)
    add_toggle("Wall Collisions", "walls", walls)
    add_toggle("Ball Collisions", "collisions", collisions)
    add_toggle("Ball Separation", "separation", separation)

    # --- Individual Walls (Bitmask) ---
    Label(settings, text="Active Walls", font=("Arial", 15, "bold")).pack(anchor="w", padx=5, pady=5)

    def add_wall_toggle(label_text, bit_index):
        var = BooleanVar(settings, value=bool(wall[bit_index]))
        def on_toggle():
            wall[bit_index] = var.get()
        Checkbutton(settings, text=label_text, variable=var, command=on_toggle).pack(anchor="w", padx=10)

    add_wall_toggle("Top Wall", 0)
    add_wall_toggle("Bottom Wall", 1)
    add_wall_toggle("Left Wall", 2)
    add_wall_toggle("Right Wall", 3)

    # --- Elasticity Slider ---
    Label(settings, text="Elasticity", font=("Arial", 10, "bold")).pack(anchor="w", padx=10, pady=(12, 0))

    def update_elasticity(val):
        global elasticity
        elasticity = float(val)

    e_slider = Scale(
        settings,
        from_=0.0,
        to=1.5,
        resolution=0.05,
        orient=HORIZONTAL,
        command=update_elasticity
    )
    e_slider.set(elasticity)
    e_slider.pack(fill="x", padx=15, pady=2)

    # --- Gravity Slider ---
    Label(settings, text="Gravity (m/s²)", font=("Arial", 10, "bold")).pack(anchor="w", padx=10, pady=(10, 0))

    def update_gravity(val):
        gravity.y = float(val) * scale

    g_slider = Scale(
        settings,
        from_=-20.0,
        to=20.0,
        resolution=0.2,
        orient=HORIZONTAL,
        command=update_gravity
    )
    g_slider.set(gravity.y / scale)
    g_slider.pack(fill="x", padx=15, pady=2)
    settings.transient(root)
    return

def initialise_p():
    global info
    info = Toplevel(root)
    info.title("Info")
    
    info.transient(root)
    return

initialise_r()
initialise_w()
initialise_p()
#initialise_b()

bind()

loop()
