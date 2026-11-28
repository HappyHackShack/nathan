#!/bin/env python3

from tkinter import Tk, Canvas
from math import sin, cos, radians, pi
from time import sleep

W = 1024
H = 768

class mu:
    size = 60
    x1 = W
    y1 = size
    x2 = W - size + 5
    y2 = 5
    x3 = x1 - 5
    y3 = y1 - 5
    c1 = "#cccccc"
    c2 = "#aaaaaa"
    c3 = "#ff0000"
    w = 8

class quit:
    size = 60
    x1 = W-20-size
    y1 = 20
    x2 = x1+size
    y2 = y1+size
    xm = W-20-size/2
    ym = 20+size/2
    col = "#bb0000"
    bgcol = "#000000"
    text = "quit"
    name = "error"

    def open():
        window.quit()
        initialize()
    
    def run():
        pass


class paint:
    size = 60
    x1 = 20
    y1 = 20
    x2 = x1 + size
    y2 = y1 + size
    xm = x1 + size/2
    ym = y1 + size/2
    col = "#00ff00"
    bgcol = "#ffeedd"
    mucol = "#ff0000"
    text = "paint"
    name = "amythest paint"
    brush = 0

    def click(x,y):
        if W/4+5 <= x <= W/4+2*mu.size-5 and 5 <= y <= mu.size-5:
            canvas.delete("all")
            paint.open()

    def drag(x,y):
        global canvas
        b = paint.brush
        if y > mu.size + b:
            canvas.create_oval(x-b,y-b,x+1+b,y+1+b,fill="#000000")
    
    def scroll(d):
        paint.brush += d/120
        if paint.brush < 0:
            paint.brush = 0

    def open():
        global app
        app = 2
        initialize()
        canvas.create_rectangle(W/4+5,5,W/4+2*mu.size-5,mu.size-5,fill=paint.mucol)
    
    def run():
        paint.brush = 5
        for i in range(360):
            a = radians(i)
            paint.drag(W/2+200*cos(a), H/2+200*sin(a))
        for i in range(180):
            a = radians(i)
            paint.drag(W/2+150*cos(a), H/2+150*sin(a))
        for i in range(100):
            paint.drag(W/2-80,H/2-100+i)
            paint.drag(W/2+80,H/2-100+i)
        paint.brush = 0



class frac:
    size = 60
    x1 = 100
    y1 = 20
    x2 = x1+size
    y2 = y1+size
    xm = x1+size/2
    ym = y1+size/2
    col = "#ff00ff"
    bgcol = "#5500aa"
    text = "fractal"
    name = "amythest fractal generator"

    def mandel():
        window.config(cursor="watch")
        for py in range(mu.size,H):
            if app != 3:
                window.config(cursor="")
                return
            for px in range(W):
                c = frac.convert(px,py)
                col = frac.mandelmath(c)
                canvas.create_rectangle(px,py,px+1,py+1,fill=col,outline=col)
            if py%16 == 0:
                window.update()
        window.config(cursor="")

    def convert(px, py):
        x2 = px/W * 3 - 2.1
        y2 = (py-mu.size)/(H-mu.size) * 2.5 - 1.25
        return complex(x2, y2)

    def mandelmath(c):
        z = 0
        for i in range(50):
            z = z*z+c
            if abs(z) > 2:
                g = format(int(i*5.1), "#04x")[2:]
                return f"#{g}{g}{g}"
        return "#000000"

    def open():
        global app
        app = 3
        initialize()

    def run():
        frac.mandel()

class math1:
    size = 60
    x1 = 180
    y1 = 20
    x2 = x1+size
    y2 = y1+size
    xm = x1+size/2
    ym = y1+size/2
    col = "#00C0C0"
    bgcol = "#ECF69F"
    text = "math1"
    name = "amythest double pendulum simulation"

    def open():
        global app
        app = 4
        initialize()
    
    def run():
        i = 0
        while app == 4 and i < 360 :
            sleep(0.1)
            a = radians(i)
            x = W/2+100*cos(a)+100*cos(a*pi)
            y = H/2+100*sin(a)+100*sin(a*pi)
            canvas.create_oval(x-2,y-2,x+2,y+2,fill="#ffffff")
            if i%10==0:
                window.update()
            i += 1

def update():
    if app == 0:
        return
    if app == 1:
        canvas.delete("all")
        canvas.create_rectangle(0,0,W,H,fill="#80ffff")
        for icon in icons:
            canvas.create_rectangle(icon.x1,icon.y1,icon.x2,icon.y2,fill=icon.col)
            canvas.create_text(icon.xm,icon.ym,text=icon.text)

def initialize():
    ap = icons[app-2]
    x = [mu.x2+5,mu.x3-5]
    y = [mu.y2+5,mu.y3-5]
    canvas.create_rectangle(0,0,W,H,fill=ap.bgcol)
    canvas.create_rectangle(0,0,mu.x1,mu.y1,fill=mu.c1)
    canvas.create_rectangle(mu.x2,mu.y2,mu.x3,mu.y3,fill=mu.c2)
    canvas.create_line(x[0],y[0],x[1],y[1],fill=mu.c3,width=mu.w)
    canvas.create_line(x[0],y[1],x[1],y[0],fill=mu.c3,width=mu.w)
    canvas.create_text(W/2,mu.size/2,text=ap.name)

def drag(event):
    x = event.x
    y = event.y
    if app == 2:
        paint.drag(x,y)

def click(event):
    global app
    x = event.x
    y = event.y
    if app == 1:
        if quit.x1 <= x <= quit.x2 and quit.y1 <= y <= quit.y2:
            quit.open()
            quit.run()
        if paint.x1 <= x <= paint.x2 and paint.y1 <= y <= paint.y2:
            paint.open()
            paint.run()
        if frac.x1 <= x <= frac.x2 and frac.y1 <= y <= frac.y2:
            frac.open()
            frac.run()
        if math1.x1 <= x <= math1.x2 and math1.y1 <= y <= math1.y2:
            math1.open()
            #math1.run()
    if app > 1:
        if mu.x2 <= x <= mu.x3 and mu.y2 <= y <= mu.y3:
            app = 1
            update()
        elif app == 2:
            paint.click(x,y)

def scroll(event):
    d = event.delta
    if app == 2:
        paint.scroll(d)


def bind():
    #window.bind( "w", up )
    canvas.bind( "<Button-1>", click)
    canvas.bind( "<B1-Motion>", drag)
    canvas.bind( "<MouseWheel>", scroll)

def start():
    app = 0
    icons = [paint,frac,math1,quit]
    window = Tk()
    window.title('nathan graphics computer')
    canvas = Canvas(window, width=W, height=H, bg="black")
    canvas.pack()
    canvas.create_text(W/2,H/4,text="amethyst os booting",fill="#ffffff")
    return canvas, window, app, icons

def draw_tick():
    global app
    canvas.create_line(W/2-100,H/2-100,W/2,H/2,fill="#00ff00",width=5)
    canvas.create_line(W/2+200,H/2-200,W/2,H/2,fill="#00ff00",width=5)
    app = 1

def confirm():
    canvas.create_text(W/2,H/2+H/4,text="boot succsess",fill="#ffffff")

canvas, window, app, icons = start()
window.after(100,bind)
window.after(200,confirm)
window.after(700,draw_tick)
window.after(1000,update)
window.mainloop()
