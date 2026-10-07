#!/bin/env python

from math import pi, sin, cos
from time import time_ns

CLEAR="\x1b[2J"
HOME="\x1b[H"
GREY='\033[90m'
END='\033[0m'

W,H=80,40
W_2,H_2 = W/2,H/2
cam = (0,-7,0)

buffer=[" "]*W*H
dist = [10]*W*H

vertices = []
norms = []

shades = ".,-~:;=!*#$@"
light = (0,cos(pi/4),sin(pi/4))

theta = pi/2
theta_v = 0.5
phi = pi/2
phi_v = 0
rho = 0
rho_v = 5

dt = 0.02

def clear():
    global buffer,dist,vertices,norms
    buffer=[" "]*W*H
    dist = [10]*W*H
    vertices = []
    norms = []

def convert(p):
    p = (p[0]-cam[0],p[1]-cam[1],p[2]-cam[2])
    return (int((p[0]/p[1]+1)*W_2),
            int((-p[2]/p[1]+1)*H_2))

def display():
    for i in range(len(vertices)):
        point = vertices[i]
        p_scrn = convert(point)
        dot_prod = dot(norms[i],light)
        character = symbol(dot_prod)
        set(p_scrn[0],p_scrn[1],character,point[1])
    print(HOME)
    out = "\n".join(["".join(buffer[y*W:y*W+W]) for y in range(H)])
    print(out)

def dot(p1,p2):
    return p1[0]*p2[0]+p1[1]*p2[1]+p1[2]*p2[2]

def rotate(p):
    ph_cos, ph_sin = cos(phi),sin(phi)
    th_cos, th_sin = cos(theta),sin(theta)
    p = (ph_cos*p[0]-ph_sin*p[2],p[1],ph_cos*p[2]+ph_sin*p[0])
    p = (th_cos*p[0]-th_sin*p[1],th_cos*p[1]+th_sin*p[0],p[2])
    return p

def set(x,y,v,d):
    if x < 0 or x >= W or y < 0 or y >= H or d > dist[y*W+x]:
        return
    buffer[y*W+x] = v
    dist[y*W+x] = d

def shape():
    for v_ in range(120):
        for u_ in range(120):
            v = (v_+.5)/60*pi
            u = (u_+.5)/60*pi
            vertices.append(rotate((cos(u)*(3+cos(v)),sin(u)*(3+cos(v)),sin(v))))
            norms.append(rotate((cos(u)*cos(v),sin(u)*cos(v),sin(v))))

def symbol(v):
    v *= -11.3
    if v <= 0:
        return f"{GREY}.{END}" if v <= 6 else "."
    v=int(v)
    v = 11 if v >= 12 else v
    return shades[v]

try:
    print(CLEAR, end="")
    while True:
        t0 = time_ns()

        clear()
        shape()
        display()

        theta += pi*theta_v*dt
        phi += pi*phi_v*dt
        rho += pi*rho_v*dt

        light = (sin(rho)*sin(pi/4),cos(pi/4),cos(rho)*sin(pi/4))

        t1 = time_ns()-t0
        dt = t1/1000000000.0

except KeyboardInterrupt:
    print("\ndonut :]")
