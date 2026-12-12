#!/bin/env python3

from tkinter import Tk, Canvas, Button, Label, BooleanVar, StringVar, Checkbutton, Toplevel, Scale, HORIZONTAL, VERTICAL
from time import time_ns, sleep
from random import randint
from math import sqrt

class Ball:
    def __init__(self, r:float, x:float, y:float, vx:float=0, vy:float=0) -> None:
        self.r, self.x, self.y, self.vx, self.vy, self.X, self.Y, self.m = r,x,y,vx,vy,x,y,r**2*4
        balls.append(self)

# class Line:
#     def __init__(self, x1:float, y1:float, x2:float, y2:float) -> None:
#         self.x1, self.y1, self.x2, self.y2 = x1, y1, x2, y2
#         self.norm = Vec(x2-x1,y2-y1).normalise()
#         self.tang = Vec(self.norm.y,-self.norm.x)
#         lines.append(self)

class Vec:
    def __init__(self,x:float,y:float) -> None:
        self.x,self.y = x,y
    
    def dot(self,other:Vec) -> float:
        return (self.x*other.x + self.y*other.y)

    def normalise(self) -> Vec:
        length = sqrt(self.dot(self))
        return (self := Vec(self.x/length, self.y/length))

    def __add__(self, other:Vec) -> Vec:
        return Vec(self.x+other.x, self.y+other.y)

    def __mul__(self, other:float) -> Vec:
        return Vec(self.x*other, self.y*other)

    def __repr__(self) -> str:
        return f"Vec(x:{self.x}, y:{self.y})"

    def __str__(self) -> str:
        return f"({self.x}, {self.y})"

# Window settings
W:float = 1200
H:float = 800
c0:str = "#ffff00"
c1:str = "#00ffff"
c2:str = "#ff00ff"
root = None
canvas = None

settings = None
info = None

# Physics
balls:list[Ball] = []
#lines:list[Line] = []
info_vars:dict = {}

# Physics values
scale:float = 100
gravity:Vec = Vec(0,-9.8)*scale
elasticity:float = 0.9
# Physics settings
forces:bool      = True
kinetics:bool    = True
predict:bool     = True
wall:bool        = True
collisions:bool  = True
separation:bool  = True
walls:list[bool] = [1, 1, 1, 1] # up, down, left, right

# Simulation settings
target_fps       = 120
interval:float   = 1/target_fps
interval_ms:int  = int(interval * 1e3)
physics_ms:float = 0.0
render_ms:float  = 0.0
loop_dt:float    = 0.0
fps:int          = 0
sim:bool         = False
running:bool     = True

def physics(delta_t:float) -> None:
    for b in balls:
        if forces:
            b.vx += gravity.x*delta_t
            b.vy += gravity.y*delta_t
        if kinetics:
            b.x += b.vx*delta_t
            b.y += b.vy*delta_t
        if predict:
            b.X = b.x+b.vx*delta_t
            b.Y = b.y+b.vy*delta_t
        if wall:
            if predict:
                x, y = b.X, b.Y
            else:
                x, y = b.x, b.y
            if y >= H-b.r and walls[0]: b.vy = -b.vy * elasticity
            if y <= b.r   and walls[1]: b.vy = -b.vy * elasticity
            if x <= b.r   and walls[2]: b.vx = -b.vx * elasticity
            if x >= W-b.r and walls[3]: b.vx = -b.vx * elasticity

            if b.y > H-b.r and walls[0]: b.y = H-b.r
            if b.y < b.r   and walls[1]: b.y = b.r
            if b.x < b.r   and walls[2]: b.x = b.r
            if b.x > W-b.r and walls[3]: b.x = W-b.r
    
    if not (collisions or separation):
        return

    for i1 in range(len(balls)):
        for i2 in range(i1+1,len(balls)):
            b1 = balls[i1]
            b2 = balls[i2]
            if predict:
                x_dif = b2.X-b1.X
                y_dif = b2.Y-b1.Y
            else:
                x_dif = b2.x-b1.x
                y_dif = b2.y-b1.y
            
            R = b1.r+b2.r
            if max(abs(x_dif),abs(y_dif)) > R:
                continue
            dist_2 = (x_dif**2+y_dif**2)
            if dist_2 > R**2:
                continue

            try:
                norm = Vec(x_dif,y_dif).normalise()
            except ZeroDivisionError:
                norm = Vec(0,1)
            tang = Vec(norm.y,-norm.x)

            b1_v = Vec(b1.vx,b1.vy)
            b2_v = Vec(b2.vx,b2.vy)

            v1 = norm.dot(b1_v)
            t1 = tang.dot(b1_v)
            v2 = norm.dot(b2_v)
            t2 = tang.dot(b2_v)

            try:
                div = 1/(b1.m+b2.m)
            except ZeroDivisionError:
                div = 0
            
            m1, m2 = b1.m*div, b2.m*div

            if collisions and dist_2-R > -1:
                v1_ = v1*(m1-m2)+v2*2*m2
                v2_ = v2*(m2-m1)+v1*2*m1
                v1_ *= elasticity
                v2_ *= elasticity
                balls[i1].vx = (norm.x*v1_+tang.x*t1)
                balls[i1].vy = (norm.y*v1_+tang.y*t1)
                balls[i2].vx = (norm.x*v2_+tang.x*t2)
                balls[i2].vy = (norm.y*v2_+tang.y*t2)
            
            if separation:
                balls[i1].x -= norm.x*m2
                balls[i1].y -= norm.y*m2
                balls[i2].x += norm.x*m1
                balls[i2].y += norm.y*m1
    return

def render(delta_t:float) -> None:
    global fps
    try:
        fps = int(1/delta_t)
    except ZeroDivisionError:
        fps = "yes"
    canvas.delete("all")
    for b in balls:
        x,y,r = b.x,H-b.y,b.r
        canvas.create_oval(x-r,y-r,x+r,y+r,fill=c1)
    update_info()
    canvas.update()
    return

def loop():
    global physics_ms, render_ms, running, loop_dt
    time1 = time_ns()
    while running:
        loop_dt = (time_ns()-time1)/1e9
        time1 = time_ns()
        if sim:
            physics(interval)
        physics_ms = (time_ns()-time1)/1e6

        time2 = time_ns()
        try:
            render(loop_dt)
        except:
            print("Press Esc to close window next time :]")
            running = False
            return 1
        render_ms = (time_ns()-time2)/1e6

        d_time = (time_ns()-time1)/1e9
        if d_time < interval: sleep(interval-d_time)

def update_info() -> None:
    if not info or not info.winfo_exists():
        return

    count = len(balls)
    total_mass = sum(b.m for b in balls) / (scale)
    speeds = [b.vx**2 + b.vy**2 for b in balls]
    max_speed = sqrt(max(speeds)/(scale**2)) if count else 0.0

    # Kinetic energy: 0.5 * m * v^2 | Potential energy: -m * (g_x*x + g_y*y)
    ke = sum(0.5 * b.m * (b.vx**2 + b.vy**2) for b in balls) / (scale**3)
    pe = sum(-b.m * (gravity.x * b.x + gravity.y * b.y) for b in balls) / (scale**3)
    px = sum(b.vx for b in balls) / (scale)
    py = sum(b.vy for b in balls) / (scale)
    gx = gravity.x/scale
    gy = gravity.y/scale

    wall_labels = "".join(name if active else "-" for name, active in zip(["U", "D", "L", "R"], walls))

    info_vars["status"].set(     f"Status:            {'RUNNING' if sim else 'PAUSED'}")
    info_vars["fps"].set(        f"FPS:               {fps}")
    info_vars["target_fps"].set( f"Target Rate:       {target_fps} Hz ({interval_ms} ms)")
    info_vars["frame_ms"].set(   f"Frame Time:        {loop_dt*1000:.4f} ms")
    info_vars["physics_ms"].set( f"Physics Time:      {physics_ms:.4f} ms")
    info_vars["render_ms"].set(  f"Render Time:       {render_ms:.4f} ms")
    info_vars["canvas_size"].set(f"Canvas Size:       {int(W)} x {int(H)}")

    info_vars["ball_count"].set( f"Ball Count:        {count}")
    info_vars["total_mass"].set( f"Total Mass:        {total_mass:.2f} kg")
    info_vars["max_speed"].set(  f"Max Speed:         {max_speed:.2f} m/s")
    info_vars["ke"].set(         f"Kinetic Energy:    {ke:,.0f} J")
    info_vars["pe"].set(         f"Potential Energy:  {pe:,.0f} J")
    info_vars["total_e"].set(    f"Total Energy:      {ke + pe:,.0f} J")
    info_vars["x_momentum"].set( f"Net X Momentum:    {px:,.2f} m/s")
    info_vars["y_momentum"].set( f"Net Y Momentum:    {py:,.2f} m/s")

    info_vars["grav"].set(       f"Gravity:           ({gx:.1f}, {gy:.1f}) m/s²")
    info_vars["scale"].set(      f"Scale:             {scale:.0f} px/m")
    info_vars["elasticity"].set( f"Elasticity:        {elasticity:.2f}")
    info_vars["walls"].set(      f"Active Walls:      {wall_labels if wall else 'NONE'}")
    return

def quit(event=None):
    global running
    running = False
    canvas.destroy()
    root.destroy()
    return

def spawn(event=None):
    Ball(20,randint(20,W-20),H-20)
    return

def bind():
    root.bind_all("<Escape>",quit)
    return

def initialise_r() -> None:
    global root, canvas
    root = Tk()
    root.title("Nathan's physics simulation :]")
    canvas = Canvas(root, width=W, height=H, bg=c0)
    canvas.pack()
    return

def initialise_w() -> None:
    global settings
    settings = Toplevel(root)
    settings.geometry("360x620+0+200")
    settings.title("Settings")

    # Helper for standard boolean settings
    def add_toggle(label_text, var_name, current_val, px=10, py=0, f=None):
        var = BooleanVar(settings, value=current_val)
        def on_toggle():
            globals()[var_name] = var.get()
        Checkbutton(settings, text=label_text, variable=var, command=on_toggle, font=f).pack(anchor="w", padx=px, pady=py)

    def add_wall_toggle(label_text, bit_index):
        var = BooleanVar(settings, value=bool(walls[bit_index]))
        def on_toggle():
            walls[bit_index] = var.get()
        Checkbutton(settings, text=label_text, variable=var, command=on_toggle).pack(anchor="w", padx=30)

    add_toggle("Physics", "sim", sim, px=0, py=(10,0), f=("Arial", 15, "bold"))
    add_toggle("Forces (Gravity)", "forces", forces)
    add_toggle("Kinetics (Movement)", "kinetics", kinetics)
    add_toggle("Predict Positions", "predict", predict)
    add_toggle("Wall Collisions", "wall", wall)
    add_wall_toggle("Top Wall", 0)
    add_wall_toggle("Bottom Wall", 1)
    add_wall_toggle("Left Wall", 2)
    add_wall_toggle("Right Wall", 3)
    add_toggle("Ball Collisions", "collisions", collisions)
    add_toggle("Ball Separation", "separation", separation)

    # elasticity slider
    def update_elasticity(val):
        global elasticity
        elasticity = float(val)

    e_slider = Scale(
        settings,
        from_=0.0, to=1.5,
        resolution=0.05,
        orient=HORIZONTAL,
        command=update_elasticity,
        label="Elasticity",
        font=("Arial", 15, "bold")
    )
    e_slider.set(elasticity)
    e_slider.pack(fill="x", padx=15, pady=2)

    # gravity slider
    def update_gravity(val):
        gravity.y = float(val) * scale

    g_slider = Scale(
        settings,
        from_=-20.0, to=20.0,
        resolution=0.2,
        orient=HORIZONTAL,
        command=update_gravity,
        label="Gravity (m/s²)",
        font=("Arial", 15, "bold")
    )
    g_slider.set(gravity.y / scale)
    g_slider.pack(fill="x", padx=15, pady=2)

    # ball button
    b_button = Button(
        settings,
        text="Spawn Ball",
        command=spawn,
        font=("Arial", 15, "bold")
    )
    b_button.pack(anchor="w", fill="x", padx=15, pady=10)

    settings.transient(root)
    return

def initialise_p() -> None:
    global info, info_vars
    info = Toplevel(root)
    info.title("Information")
    info.geometry(f"360x640+1560+200")
    info.transient(root)

    sections = {
        "Simulation & Performance": [
            ("Status", "status"),
            ("FPS", "fps"),
            ("Target Interval", "target_fps"),
            ("Total Frame Time", "frame_ms"),
            ("Physics Step Time", "physics_ms"),
            ("Render Step Time", "render_ms"),
            ("Canvas Size", "canvas_size"),
        ],
        "Objects & Energy": [
            ("Ball Count", "ball_count"),
            ("Total Mass", "total_mass"),
            ("Max Speed (px/s)", "max_speed"),
            ("Kinetic Energy (KE)", "ke"),
            ("Potential Energy (PE)", "pe"),
            ("Total Energy (KE+PE)", "total_e"),
            ("X Momentum X", "x_momentum"),
            ("Y Momentum Y", "y_momentum"),
        ],
        "Current Physics Parameters": [
            ("Gravity (m/s²)", "grav"),
            ("Scale (px/m)", "scale"),
            ("Elasticity", "elasticity"),
            ("Active Walls (U/D/L/R)", "walls"),
        ],
    }

    for section_title, fields in sections.items():
        Label(info, text=section_title, font=("Arial", 12, "bold")).pack(anchor="w", padx=10, pady=(10, 2))
        for label_text, key in fields:
            var = StringVar(info, value="--")
            info_vars[key] = var
            Label(info, textvariable=var, font=("Consolas", 10)).pack(anchor="w", padx=20)

    Label(info, text="Controls", font=("Arial", 12, "bold")).pack(anchor="w", padx=10, pady=(10, 2))
    Label(info, text="  [Esc]   Quit simulation", font=("Consolas", 10)).pack(anchor="w", padx=12)
    return

def initialise_b() -> None:
    Ball(20,W/2,H/2)
    Ball(20,W/2+50,H/2+150)
    return

def main() -> int:
    initialise_r()
    initialise_w()
    initialise_p()
    initialise_b()

    bind()

    loop()

    return running

if __name__ == "__main__":
    main()
