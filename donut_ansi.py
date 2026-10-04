#!/bin/env python

from math import pi, sin, cos
from time import sleep

CLEAR="\x1b[2J"
HOME="\x1b[H"
GREY='\033[90m'
RED="\033[31m"
GREEN="\033[32m"
BLUE="\033[34m"
END='\033[0m'

W=80
H=40
W_2 = W/2
H_2 = H/2
cam = (0,-7,0)

buffer=[" "]*W*H
dist = [10]*W*H
vertices = []
norms = []
shades = ".,-~:;=!*#$@"
light = (0,-cos(pi/4),sin(pi/4))
theta = 0
phi = 0

def clear():
    global buffer,dist,vertices,norms
    buffer=[" "]*W*H
    dist = [10]*W*H
    vertices = []
    norms = []
    #print(f"{HOME}")

def set(x,y,v,d):
    if x < 0 or x >= W:
        return
    if y < 0 or y >= H:
        return
    if d > dist[y*W+x]:
        return
    buffer[y*W+x] = v
    dist[y*W+x] = d

def convert(p):
    p = (p[0]-cam[0],p[1]-cam[1],p[2]-cam[2])
    return (int((p[0]/p[1]+1)*W_2),
            int((-p[2]/p[1]+1)*H_2))

def symbol(v):
    if v <= 0:
        return f"{GREY}.{END}"
    v=int(12*v)
    if v >= 12:
        v = 11
    return shades[v]

def dot(p1,p2):
    total = 0
    for i in range(3):
        total+=p1[i]*p2[i]
    return total

def display():
    for i in range(len(vertices)):
        point = vertices[i]
        p_scrn = convert(point)
        dot_prod = dot(norms[i],light)
        sym = symbol(dot_prod)
        set(p_scrn[0],p_scrn[1],sym,point[1])
    print(f"{CLEAR}")
    for y in range(H):
        string = "".join(buffer[y*W:y*W+W])
        print(string)

def rotate(p,th,ph):
    ph_cos, ph_sin = cos(ph),sin(ph)
    th_cos, th_sin = cos(ph),sin(ph)
    p = (ph_cos*p[0]-ph_sin*p[2],p[1],ph_cos*p[2]+ph_sin*p[0])
    p = (th_cos*p[0]-th_sin*p[1],th_cos*p[1]+th_sin*p[0],p[2])
    return p

def shape():
    for v_ in range(120):
        for u_ in range(120):
            v = (v_+.5)/60*pi
            u = (u_+.5)/60*pi
            vertices.append(rotate((cos(u)*(3+cos(v)),sin(u)*(3+cos(v)),sin(v)),theta,phi))
            norms.append(rotate((cos(u)*cos(v),sin(u)*cos(v),sin(v)),theta,phi))

clear()
try:
    while True:
        shape()
        display()
        clear()
        theta += pi/20
        phi += pi/35
        sleep(0.05)
except KeyboardInterrupt:
    print("\ndonut :]")
