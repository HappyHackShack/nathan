#!/bin/env python3

import os
from abc import abstractmethod
from math import sin, cos, radians, atan2
from random import randint
from tkinter import Tk, Canvas
from time import sleep

c0 = "#4466ff"
c1 = "#2244dd"
c2 = "#0073ff"
c3 = "#ff0000"

#font
font = ("Courier", "100", "")
#loop variables
running = False
time_warp = False
#level variables
level = 1
file_name = "level1"
level_end = None
#level conditions
win = False

#rendering variables
hitboxes = False
W = 1000
H = 700
size = 80
ground = 1*size

#global variables
objects = []
window = None
canvas = None

class Objects:
    @abstractmethod
    def hitbox(self):
        pass
    @abstractmethod
    def render(self, canvas, hitboxes):
        pass
    @abstractmethod
    def on_touch(self):
        pass
    @abstractmethod
    def on_click(self):
        pass
    collisions = False
    clickable = False
    action = False

    @classmethod
    def factory(cls, obj_id:int, x:float, y:float, w=1,h=1):
        if obj_id == 1:
            return Block(x,y,w,h)
        elif obj_id == 2:
            return Spike(x,y,w,h)
        
class Block(Objects):
    colour = "#444444"
    outline = "#ffffff"
    box = "#0000ff"
    def __init__(self,x:float,y:float,width=1,height=1):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.collisions = True
        self.clickable = False
        self.action = False
        self.h_center = (0.5,0.5)
        self.h_width = 0.5*width
        self.h_height = 0.5*height
        
    def hitbox(self):
        return [(self.x, self.y), (self.x + self.width, self.y + self.height)]
        
    def render(self, canvas, hitboxes):
        P = [convert(p[0],p[1]) for p in self.hitbox()]
        canvas.create_rectangle(P, fill=self.colour, outline=self.outline, width=2)
        if hitboxes:
            canvas.create_rectangle(P, fill="", outline=self.box, width=2)
    
    def on_touch(self):
        restart()

class Spike(Objects):
    colour = "#111111"
    outline = "#FFFFFF"
    box = "#FF0000"
    def __init__(self,x:float,y:float,width=1,height=1):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.collisions = True
        self.clickable = False
        self.action = True
        self.h_center = (0.5,0.35)
        self.h_width = 0.1*width
        self.h_height = 0.25*height
    
    def hitbox(self):
        x1 = self.x + self.width*0.4
        y1 = self.y + self.height*0.1
        x2 = self.x + self.width*0.6
        y2 = self.y + self.height*0.6
        return [(x1,y1),(x2,y2)]
    
    def render(self, canvas, hitboxes):
        P = self.hitbox()
        p1 = convert(self.x,self.y)
        p2 = convert(self.x+self.width*0.5,self.y+self.width)
        p3 = convert(self.x+self.width,self.y)
        canvas.create_polygon(p1,p2,p3,fill=self.colour,outline=self.outline,width=2)
        if hitboxes:
            p1_box = convert(P[0][0],P[0][1])
            p2_box = convert(P[1][0],P[1][1])
            canvas.create_rectangle(p1_box,p2_box,fill="",outline=self.box)
    
    def on_touch(self):
        restart()

class Player:
    camera_x = 0
    camera_y = -1
    colour = "#00ffff"
    outline = "#000000"
    box = "#ffff00"
    box_2 = "#0000FF"
    x = 0
    y = 0
    vy = 0
    gamemode = 0
    rotation = 0
    jumping = False
    on_ground = True

    def hitbox_red():
        p1 = [(.5,.5),(.5,-.5),(-.5,-.5),(-.5,.5)]
        p2 = [rotate(p[0],p[1],Player.rotation) for p in p1]
        p3 = [(p[0]+0.5,p[1]+0.5) for p in p2]
        return p3    
    def hitbox_blue():
        p1 = [(.1,.1),(.1,-.1),(-.1,-.1),(-.1,.1)]
        p2 = [rotate(p[0],p[1],Player.rotation) for p in p1]
        p3 = [(p[0]+0.5,p[1]+0.5) for p in p2]
        return p3

    def render(canvas, hitboxes):
        Player.camera_update()
        P = [convert(p[0]+Player.x,p[1]+Player.y) for p in Player.hitbox_red()]
        canvas.create_polygon(P,fill=Player.colour,outline=Player.outline,width=2)
        if hitboxes:
            canvas.create_polygon(P,fill="",outline=Player.box,width=2)
            P = [convert(p[0]+Player.x,p[1]+Player.y) for p in Player.hitbox_blue()]
            canvas.create_polygon(P,fill="",outline=Player.box_2,width=2)
    
    def camera_update():
        Player.camera_x = Player.x - 1.5
        if abs(Player.y-Player.camera_y) > 4:
            if Player.y > Player.camera_y:
                Player.camera_y = Player.y-4
            elif Player.y < Player.camera_y:
                Player.camera_y = Player.y+4
        if Player.camera_y < 2:
            Player.camera_y = 2

def physics(delta):
    Player.x += 2.25*delta
    
    # Track the surface height under the player
    current_floor = 0.0
    
    # Check block standing surfaces before updating vertical motion
    p_left = Player.x + 0.01
    p_right = Player.x + 0.99
    
    for obj in objects:
        if obj.collisions and not obj.action:
            b_left, b_bottom = obj.x, obj.y
            b_right, b_top = obj.x + obj.width, obj.y + obj.height
            # If player is vertically above the block footprint
            if p_right > b_left and p_left < b_right:
                if Player.y >= b_top - 0.1 and b_top > current_floor:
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
        Player.rotation = -90*int(Player.rotation/90)+45+(Player.rotation%90-90)/2

def check_hitboxes():
    P_out = Player.hitbox_red()
    P_in = Player.hitbox_blue()

    for obj in objects:
        for p in P_out:
            if obj.x < p[0]-obj.h_center[0] < obj.x+obj.h_width:
                if obj.y < p[1]-obj.h_center[1] < obj.y+obj.h_height:
                    if obj.collisions and obj.action:
                        obj.on_touch()
        
        for p in P_in:
            if obj.x < p[0]-obj.h_center[0] < obj.x+obj.h_width:
                if obj.y < p[1]-obj.h_center[1] < obj.y+obj.h_height:
                    if obj.collisions and not obj.action:
                        obj.on_touch()
                        print("aaa")

def convert(x,y):
    X = size * (x - Player.camera_x)
    Y = (H-ground)-size*(y - Player.camera_y + 3)
    return (X,Y)

def rotate(x1,y1,degrees):
    a = -radians(degrees)
    x2 = cos(a)*x1-sin(a)*y1
    y2 = cos(a)*y1+sin(a)*x1
    return [x2,y2]

def check_conditions():
    global running, win, level, file_name
    if Player.x > level_end:
        running = False
        win = True
    if win:
        level += 1
        file_name = "level"+str(level)
        load_level(file_name)
        restart()
        sleep(0.1)
        running = True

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
    elif key in ("ButtonPress", "Button-1"):
        Player.jumping = True
    elif key in ("ButtonRelease", "ButtonRelease-1"):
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
    unload_level()
    global objects, level_end
    if not os.path.exists(file_name):
        with open("test_file_gd", "w") as f:
            # Type 1 = Block, Type 2 = Spike
            f.write("2 5 0\n2 9 0\n2 10 0\n2 14 0\n2 15 0\n2 16 0")
        file_name = "test_file_gd"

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

def unload_level():
    global objects, level_end
    objects = []
    level_end = None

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
