#!/bin/env python3

from tkinter import Tk, Canvas, EventType

c0 = "#ffff00"
c1 = "#00ffff"
c2 = "#ffffff"
W = 1200
H = 1000
W_2 = W/2
H_2 = H/2
window = None
canvas = None
running = True
click_idx = -1
syms = []
size = 40
font = ("Courier", str(size))
hitboxes = False

class Sym:
    def __init__(self,sym):
        self.text = sym
        self.L = len(sym)
        self.w = 1.0
        self.h = 1.3
        self.offset = 0.25
        self.left_idx = None
        self.right_idx = None

    def calc(self):
        self.L = len(self.text)

    def render(self):
        x = self.x
        y = self.y
        w = self.w*self.L*size
        h = self.h*size
        canvas.create_text(x,y+self.offset*size,text=self.text,font=font,fill=c2,anchor="center")
        if hitboxes:
            points = [(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2),(x-w/2,y-h/2)]
            canvas.create_polygon(points,fill=None,outline=c1)

    def move(self,x,y):
        self.x = x
        self.y = y
        self.render()

    def inside(self,x,y):
        w = self.w*self.L*size
        h = self.h*size
        if abs(x-self.x) < w/2:
            if abs(y-self.y) < h/2:
                self.move(x,y)
                return True
        return False

    def snap(self):
        for i in range(len(syms)):
            t = syms[i]
            if type(t) == type(self):
                continue
            w = t.w*t.L*size
            W = self.w*self.L*size
            p = [t.x+w/2+W/2,t.y]
            if self.inside(p[0],p[1]) and t.right_idx == None:
                self.move(p[0],p[1])
                self.left_idx = i
                syms[i].right_idx = syms.index(self)
                return
            elif self.inside(2*t.x-p[0],p[1]) and t.left_idx == None:
                self.move(2*t.x-p[0],p[1])
                self.right_idx = i
                syms[i].left_idx = syms.index(self)
                return

class Num(Sym):
    def __init__(self,num,x=W_2,y=H_2):
        self.x = x
        self.y = y
        self.text = str(num)
        self.value = num
        self.L = len(self.text)
        self.w = 0.8
        self.h = 1.3
        self.offset = 0.25
        self.left_idx = None
        self.right_idx = None

class Op(Sym):
    def __init__(self,op,x=W_2,y=H_2):
        self.x = x
        self.y = y
        self.text = op
        self.L = 1
        self.w = 1.0
        self.h = 1.3
        self.offset = 0.25
        self.left_idx = None
        self.right_idx = None

class equat:
    def __init__(self,sym):
        self.sym = sym
        self.text=""
        for s in sym:
            self.text += s.text

def check():
    pass

def Render():
    for t in syms:
        t.render()

def loop():
    global running
    canvas.delete("all")
    if running:
        window.after(20,loop)
        Render()
        check()
        canvas.update()
        
def test(event=None):
    if event:
        print(event.x,event.y)

def handle_input(event):
    global running, click_idx, hitboxes
    type = str(event.type)
    key = event.keysym
    char = event.char
    if char == "1":
        hitboxes = not hitboxes
    elif key == "Escape":
        window.quit()
    elif type == EventType.ButtonPress:
        click_idx = -1
        for i in range(len(syms)):
            if syms[i].inside(event.x,event.y):
                click_idx = i
                break
    elif type == EventType.ButtonRelease:
        if click_idx != -1:
            syms[click_idx].snap()
    elif type == EventType.Motion:
        if click_idx != -1:
            syms[click_idx].move(event.x,event.y)

window = Tk()
window.title('math universe')
canvas = Canvas(window, width=W, height=H, bg="black")
canvas.pack()

for i in range(10):
    window.bind(str(i),handle_input)
window.bind("<Escape>",handle_input)
canvas.bind("<Button-1>",handle_input)
canvas.bind("<ButtonRelease-1>",handle_input)
canvas.bind("<B1-Motion>",handle_input)

syms.append(Num(56,300,300))
syms.append(Op("+",400,200))
syms.append(Num(183,500,400))
syms.append(Num(1234567890,800,500))
window.after(50,loop)
window.mainloop()
