#!/bin/env python3

from tkinter import Tk, Canvas, PhotoImage
from time import sleep

W = 1000
H = 800
c = "#ffff00"

window = Tk()
canvas = Canvas(window, width=W, height=H, bg=c)
canvas.pack()

car_png = PhotoImage(file='../../../Downloads/car2.png')
car = canvas.create_image(W+200, H/2, image=car_png)

canvas.update()
sleep(5)

for i in range(400):
    sleep(0.01)
    canvas.move(car,-5,0)
    canvas.update()

canvas.mainloop()
