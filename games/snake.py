#!/bin/env python3

from tkinter import Tk, Canvas, Label
from time import sleep
import random

B = 10
size = 40
W = size*B
H = size+size*B
c0 = "#20aa20"
c1 = "#50cc50"
c2 = "#008800"
c3 = "#aa0000"
c4 = "#0000ff"
c5 = "#2266ff"
c6 = "#ffffff"
ply = [0,0]
snake = [[4,4],[3,4],[2,4]]
length = 3
score = 0
apple = []
tick = 0
die = False
start = False
f1 = "200"

class ctrl:
    def up(event):
        global ply, start
        if ply != [0,1]:
            ply = [0,-1]
        start = True
    
    def down(event):
        global ply, start
        if ply != [0,-1]:
            ply = [0,1]
        start = True
    
    def right(event):
        global ply, start
        if ply != [-1,0]:
            ply = [1,0]
        start = True
    
    def left(event):
        global ply, start
        if ply != [1,0]:
            ply = [-1,0]
        start = True

    def updatePos():
        xy = snake[0]
        buffer = [xy[0]+ply[0],xy[1]+ply[1]]
        snake.insert(0,buffer)
        while len(snake) > length:
            snake.pop(len(snake)-1)

def drawBoard():
    global score
    canvas.create_rectangle(0,0,W,size,fill=c0)
    canvas.create_text((size/3)*B,size/2,text=f"score: {score}")
    canvas.create_text((size*2/3)*B,size/2,text=f"length: {length}")
    for i in range(B*B):
        r = size*(i%B)
        d = size*(int(i/B))
        canvas.create_rectangle(r, d+size, r+size, d+2*size, fill=[c1,c2][int(i+d/size)%2])
    for a in apple:
        x = a[0]*size
        y = a[1]*size+size
        canvas.create_rectangle(x,y,x+size,y+size,fill=c3)
    for i in range(len(snake)):
        p = snake[i]
        x = size*p[0]
        y = size*p[1]+size
        canvas.create_rectangle(x,y,x+size,y+size,fill=[c4,c5][i%2])
        if i == 0:
            if ply == [1,0]:
                canvas.create_rectangle(x+size/2,y+size/8,x+size*7/8,y+size*7/8,fill=c6)


def update():
    global tick, length, score, die
    if not die:
        window.after(500,update)
    if start:
        if snake[0][0] + ply[0] not in [i for i in range(B)]:
            die = True
        if snake[0][1] + ply[1] not in [i for i in range(B)]:
            die = True
        if ply[0] or ply[1]:
            for s in snake:
                if snake.count(s) != 1:
                    die = True
        if die:
            canvas.create_text(W/2,H/2,text="you ded",font=f1)
            return
        ctrl.updatePos()
    for pl in snake:
        if pl in apple:
            length += 1
            apple.remove(pl)
    while len(apple) <5 and B*B-len(snake)>=5:
        buffer = [random.randint(0,B-1),random.randint(0,B-1)]
        if buffer in apple or buffer in snake:
            continue
        else:
            apple.append(buffer)
    drawBoard()

def bind():
    window.bind( "w", ctrl.up )
    window.bind( "s", ctrl.down )
    window.bind( "a", ctrl.left )
    window.bind( "d", ctrl.right )

def initialize():
    window = Tk()
    window.title('nathan snake game')
    canvas = Canvas(window, width=W, height=H, bg="black")
    canvas.pack()
    return canvas, window

canvas, window = initialize()
bind()
drawBoard()

window.after(50, update)
window.mainloop()