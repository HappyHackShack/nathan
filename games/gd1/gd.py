#!/bin/env python3

from tkinter import Tk, Canvas
from random import randint
from math import sin, cos, radians, atan2
import os

from objects import *

c0 = "#4466ff"
c1 = "#2244dd"
c2 = "#0073ff"
c3 = "#ff0000"

file_name = "level2"
font = ("Courier", "100", "")
running = False
hitboxes = False
time_warp = False
objects = []
level_end = None
win = False

# Global access references
window = None
canvas = None

def physics(delta):
    Player.x += 2.25*delta
    
    # Track the surface height under the player
    current_floor = 0.0
    
    # Check block standing surfaces before updating vertical motion
    p_left = Player.x + 0.01
    p_right = Player.x + 0.99
    
    for obj in objects:
        if isinstance(obj, Block):
            b_left, b_bottom = obj.x, obj.y
            b_right, b_top = obj.x + obj.width, obj.y + obj.height
            # If player is vertically above the block footprint
            if p_right > b_left and p_left < b_right:
                if Player.y >= b_top - 0.05 and b_top > current_floor:
                    current_floor = b_top

    # Handle Jump Command
    if Player.jumping:
        if Player.gamemode == 0:
            if Player.on_ground:
                Player.vy = 4
                Player.on_ground = False
        elif Player.gamemode == 1:
            Player.vy += 8 * delta

    
    Player.y += Player.vy*delta
    
    # Gravity Mechanics
    if Player.y > current_floor:
        Player.on_ground = False
        if Player.gamemode == 0:
            Player.vy -= 4*delta
            Player.rotation += 90*delta
        else:
            Player.vy -= 4*delta
            Player.rotation = -10 * Player.vy
    Player.rotation = Player.rotation%90
    
    if Player.vy < -3:
        if Player.gamemode == 1:
            Player.vy = -3
    if Player.vy > 3:
        if Player.gamemode == 1:
            Player.vy = 3
    
    # Land on surface floor
    if Player.y <= current_floor:
        Player.y = current_floor
        Player.vy = 0
        Player.on_ground = True
        Player.rotation = 90*int(Player.rotation/90+.5)

def check_hitboxes():
    p_left = Player.x
    p_right = Player.x + 1.0
    p_bottom = Player.y
    p_top = Player.y + 1.0

    for obj in objects:
        if isinstance(obj, Spike):
            hitbox_points = obj.hitbox()
            s_left = hitbox_points[0][0]
            s_bottom = hitbox_points[0][1]
            s_right = hitbox_points[1][0]
            s_top = hitbox_points[1][1]
            if (p_right > s_left and p_left < s_right and p_top > s_bottom and p_bottom < s_top):
                restart()
                return
        
        elif isinstance(obj, Block):
            b_left, b_bottom = obj.x, obj.y
            b_right, b_top = obj.x + obj.width, obj.y + obj.height
            # Crash into front walls of blocks (if not riding safely on top)
            if (p_right > b_left + 0.05 and p_left < b_right - 0.05):
                if p_bottom < b_top - 0.05 and p_top > b_bottom + 0.05:
                    restart()
                    return

def check_conditions():
    global running, win
    if Player.x > level_end:
        running = False
        win = True

def render():
    canvas.delete("all")
    canvas.create_rectangle(0,0,W,H,fill=c0)
    canvas.create_rectangle(convert(-2+Player.x,0),convert(14+Player.x,-4),fill=c2)
    for obj in objects:
        obj.render(canvas, hitboxes)
    Player.render(canvas, hitboxes)
    if win:
        canvas.create_text(W/2,H/2,fill="green",text="you win",anchor="center",font=font)
    canvas.update()

def handle_input(event):
    global running, hitboxes, time_warp, win
    char = event.char
    key = str(event.type)
    if char == "q":
        hitboxes = not hitboxes
    elif char == "e":
        running = not running
    elif char == "r":
        restart()
    elif char == "t":
        time_warp = not time_warp
    elif event.keysym == "End":
        running = False
        win = True
    elif key in ("4", "ButtonPress", "Button-1"):
        Player.jumping = True
    elif key in ("5", "ButtonRelease", "ButtonRelease-1"):
        Player.jumping = False

def restart():
    global win
    Player.x = 0
    Player.y = 0
    Player.vy = 0
    Player.rotation = 0
    Player.on_ground = True
    win = False

def load_level(file_name):
    global objects, level_end
    if not os.path.exists(file_name):
        with open("test_file_gd", "w") as f:
            # Type 1 = Block, Type 2 = Spike
            f.write("2 5 0\n2 9 0\n2 10 0\n2 14 0\n2 15 0\n2 16 0")

    file = open(file_name,"r")
    text = file.read()
    lines = text.strip().split("\n")
    for line in lines:
        if not line.strip():
            continue
        obj = [int(i) for i in line.split()]
        objects.append(Objects.factory(obj[0], obj[1], obj[2]))
    
    level_end = 0
    for obj in objects:
        if obj.x + obj.width > level_end:
            level_end = obj.x + obj.width
    level_end += 3

def loop():
    window.after(30,loop)
    if running:
        if time_warp:
            physics(0.02)
        else:
            physics(0.05)
        check_hitboxes()
        check_conditions()
    render()

def initialize():
    global window, canvas
    window = Tk()
    window.title('geometry dash')
    canvas = Canvas(window, width=W, height=H, bg="black")
    canvas.pack()

def bind():
    window.bind("q",handle_input)
    window.bind("e",handle_input)
    window.bind("r",handle_input)
    window.bind("t",handle_input)
    window.bind("<End>",handle_input)
    canvas.bind("<Button-1>",handle_input)
    canvas.bind("<ButtonRelease-1>",handle_input)

initialize()
bind()
load_level(file_name)
loop()

window.mainloop()
