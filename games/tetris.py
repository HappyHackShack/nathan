#!/bin/env python3

from tkinter import Tk, Canvas

c0 = "#ffff00"
c1 = "#00ffff"
c2 = "#ffffff"
W = 1000
H = 750
W_2 = W/2
H_2 = H/2
window = None
canvas = None
running = True
click_idx = -1
terms = []
font = ("Courier", "20")
size = 20

def render():
    pass

def loop():
    global running
    canvas.delete("all")
    if running:
        window.after(20,loop)
        render()
        canvas.update()

def test(event=None):
    if event:
        print(event.x,event.y)

def handle_down(event):
    global running, click_idx
    type = str(event.type)
    char = event.char
    key = event.keysym
    x = event.x
    y = event.y
    if key == "Escape":
        window.quit()
    if type == "ButtonPress-1":
        for i in range(len(terms)):
            if terms[i].inside(x,y):
                click_idx = i
                break
        else:
            click_idx = -1
    elif type == "ButtonRelease-1":
        pass
    elif type == "B1-Motion":
        if click_idx != -1:
            terms[click_idx].move(x,y)

def handle_up(event):
    pass

window = Tk()
window.title('tetris')
canvas = Canvas(window, width=W, height=H, bg="black")
canvas.pack()

window.bind("<Escape>",handle_down)
window.bind("<KeyPress>",handle_down)
window.bind("<KeyRelease>",handle_up)
window.after(50,loop)
window.mainloop()
