from abc import abstractmethod
from tkinter import Tk, Canvas
from math import sin, cos, radians, atan2

W = 1000
H = 700
size = 80
ground = 1*size


def convert(x,y):
    X = size * (x - Player.camera_x)
    Y = (H-ground)-size*(y - Player.camera_y + 3)
    return (X,Y)

def rotate(x1,y1,degrees):
    a = -radians(degrees)
    x2 = cos(a)*x1-sin(a)*y1
    y2 = cos(a)*y1+sin(a)*x1
    return [x2,y2]


class Objects:
    @abstractmethod
    def hitbox(self):
        pass
    @abstractmethod
    def render(self, canvas, hitboxes):
        pass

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
