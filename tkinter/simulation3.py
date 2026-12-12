#!/bin/env python3

from tkinter import Tk, Canvas, Button, Label, BooleanVar, StringVar, Checkbutton, Toplevel, Scale, HORIZONTAL, VERTICAL
from math import sqrt, inf
import numpy as np
from random import randint
from time import time_ns, sleep

class Balls:
    def __init__(self):
        self.count = 0
        self.r  = np.array([])
        self.m  = np.array([])
        self.x  = np.array([])
        self.y  = np.array([])
        self.vx = np.array([])
        self.vy = np.array([])
        self.px = np.array([])
        self.py = np.array([])
        self.ids = []

    def append(self, r:float, x:float, y:float, vx:float=0, vy:float=0):
        self.count += 1
        self.r  = np.append(self.r, r)
        self.m  = np.append(self.m, r**2 * 4)
        self.x  = np.append(self.x, x)
        self.y  = np.append(self.y, y)
        self.vx = np.append(self.vx, vx)
        self.vy = np.append(self.vy, vy)
        self.px = np.append(self.px, x)
        self.py = np.append(self.py, y)

        # Create the oval once when the ball is spawned
        if canvas is not None:
            cy = H - y
            item_id = canvas.create_oval(x - r, cy - r, x + r, cy + r, fill=c1)
            self.ids.append(item_id)

    def __len__(self) -> int:
        return self.r.size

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

radius = 20

# Physics
balls = Balls()
#lines:list[Line] = []
info_vars:dict = {}

# Physics values
scale:float = 100
gravity:Vec = Vec(0,-9.8)*scale
elasticity:float = 0.75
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

frame_counter:int = 0

def physics(delta_t: float) -> None:
    if balls.count == 0:
        return

    if not (forces or kinetics or wall or collisions or separation):
        return

    # 1. Apply forces (gravity)
    if forces:
        balls.vx += gravity.x * delta_t
        balls.vy += gravity.y * delta_t

    if not (kinetics or wall or collisions or separation):
        return

    # 2. Integrate positions
    if kinetics:
        balls.x += balls.vx * delta_t
        balls.y += balls.vy * delta_t

    # 3. Predict next positions (if enabled)
    if predict:
        balls.px = balls.x + balls.vx * delta_t
        balls.py = balls.y + balls.vy * delta_t
    else:
        balls.px = balls.x.copy()
        balls.py = balls.y.copy()

    if not (wall or collisions or separation):
        return

    # 3. Wall collisions & positional clamping (always check actual positions x, y)
    if wall:
        if walls[0]:
            hit = balls.y >= H - balls.r
            balls.vy[hit] = -np.abs(balls.vy[hit]) * elasticity
            balls.y[hit] = H - balls.r[hit]
        if walls[1]:
            hit = balls.y <= balls.r
            balls.vy[hit] = np.abs(balls.vy[hit]) * elasticity
            balls.y[hit] = balls.r[hit]
        if walls[2]:
            hit = balls.x <= balls.r
            balls.vx[hit] = np.abs(balls.vx[hit]) * elasticity
            balls.x[hit] = balls.r[hit]
        if walls[3]:
            hit = balls.x >= W - balls.r
            balls.vx[hit] = -np.abs(balls.vx[hit]) * elasticity
            balls.x[hit] = W - balls.r[hit]

    # 4. Ball-to-ball collisions & separation
    if not (collisions or separation) or balls.count < 2:
        return

    # Pairwise distances using actual positions (prevents phantom predict bounces)
    dx = balls.x[None, :] - balls.x[:, None]
    dy = balls.y[None, :] - balls.y[:, None]
    R  = balls.r[None, :] + balls.r[:, None]
    dist_2 = dx**2 + dy**2

    i1, i2 = np.triu_indices(balls.count, k=1)
    mask = dist_2[i1, i2] < R[i1, i2]**2

    i1, i2 = i1[mask], i2[mask]
    if i1.size == 0:
        return

    dx_c = dx[i1, i2]
    dy_c = dy[i1, i2]
    dist = np.sqrt(dist_2[i1, i2])

    zero_dist = dist == 0
    safe_dist = np.where(zero_dist, 1.0, dist)
    nx = np.where(zero_dist, 0.0, dx_c / safe_dist)
    ny = np.where(zero_dist, 1.0, dy_c / safe_dist)
    tx, ty = ny, -nx

    div = 1.0 / (balls.m[i1] + balls.m[i2])
    m1 = balls.m[i1] * div
    m2 = balls.m[i2] * div

    # Velocity impulse (with resting-contact threshold so stacked balls don't jitter)
    if collisions:
        v1 = nx * balls.vx[i1] + ny * balls.vy[i1]
        t1 = tx * balls.vx[i1] + ty * balls.vy[i1]
        v2 = nx * balls.vx[i2] + ny * balls.vy[i2]
        t2 = tx * balls.vx[i2] + ty * balls.vy[i2]

        rel_vel = v2 - v1
        approaching = rel_vel < 0
        if np.any(approaching):
            idx1, idx2 = i1[approaching], i2[approaching]
            v1_a, t1_a = v1[approaching], t1[approaching]
            v2_a, t2_a = v2[approaching], t2[approaching]
            m1_a, m2_a = m1[approaching], m2[approaching]
            nx_a, ny_a = nx[approaching], ny[approaching]
            tx_a, ty_a = tx[approaching], ty[approaching]

            # Kill bounce when relative impact speed is tiny (resting contact)
            rest_threshold = 2.0 * abs(gravity.y) * delta_t if forces else 1.0
            e = np.where(np.abs(rel_vel[approaching]) < rest_threshold, 0.0, elasticity)

            v1_new = (v1_a * (m1_a - m2_a) + v2_a * 2 * m2_a) * e
            v2_new = (v2_a * (m2_a - m1_a) + v1_a * 2 * m1_a) * e

            dvx1 = (nx_a * v1_new + tx_a * t1_a) - balls.vx[idx1]
            dvy1 = (ny_a * v1_new + ty_a * t1_a) - balls.vy[idx1]
            dvx2 = (nx_a * v2_new + tx_a * t2_a) - balls.vx[idx2]
            dvy2 = (ny_a * v2_new + ty_a * t2_a) - balls.vy[idx2]

            np.add.at(balls.vx, idx1, dvx1)
            np.add.at(balls.vy, idx1, dvy1)
            np.add.at(balls.vx, idx2, dvx2)
            np.add.at(balls.vy, idx2, dvy2)

    # Positional separation (damped by 0.5 to prevent multi-ball explosion)
    if separation:
        overlap = (R[i1, i2] - dist) * 0.5
        np.add.at(balls.x, i1, -nx * overlap * m2)
        np.add.at(balls.y, i1, -ny * overlap * m2)
        np.add.at(balls.x, i2,  nx * overlap * m1)
        np.add.at(balls.y, i2,  ny * overlap * m1)
    return

def render(delta_t:float) -> None:
    global fps, frame_counter
    frame_counter += 1

    x0 = balls.x - balls.r
    y0 = (H - balls.y) - balls.r
    x1 = balls.x + balls.r
    y1 = (H - balls.y) + balls.r

    coords = canvas.coords
    for item_id, bx0, by0, bx1, by1 in zip(balls.ids, x0.tolist(), y0.tolist(), x1.tolist(), y1.tolist()):
        coords(item_id, bx0, by0, bx1, by1)

    if (frame_counter := frame_counter % 10) == 0:
        try:
            fps = int(1 / delta_t)
        except ZeroDivisionError:
            fps = inf
        update_info()

    root.update()

def loop() -> int:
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
    return 0

def update_info() -> None:
    if not info or not info.winfo_exists():
        return

    count = len(balls)
    total_mass = np.sum(balls.m) / (scale)
    speeds = [balls.vx[i]**2 + balls.vy[i]**2 for i in range(len(balls))]
    max_speed = sqrt(max(speeds)/(scale**2)) if count else 0.0

    # Kinetic energy: 0.5 * m * v^2 | Potential energy: -m * (g_x*x + g_y*y)
    ke = np.sum(0.5 * balls.m * (balls.vx**2 + balls.vy**2)) / (scale**3)
    pe = np.sum(-balls.m * (gravity.x * balls.x + gravity.y * balls.y)) / (scale**3)
    px = np.sum(balls.vx) / (scale)
    py = np.sum(balls.vy) / (scale)
    gx = gravity.x/scale
    gy = gravity.y/scale
    loop_ms = loop_dt*1e3

    wall_labels = "".join(name if active else "-" for name, active in zip(["U", "D", "L", "R"], walls))

    info_vars["status"].set(     f"Status:            {'RUNNING' if sim else 'PAUSED'}")
    info_vars["fps"].set(        f"FPS:               {fps}")
    info_vars["target_fps"].set( f"Target Rate:       {target_fps} Hz ({interval_ms} ms)")
    info_vars["frame_ms"].set(   f"Frame Time:        {loop_ms:.4f} ms")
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

def pause(event=None) -> None:
    global sim
    sim = not sim
    return

def quit(event=None) -> None:
    global running
    running = False
    canvas.destroy()
    root.destroy()
    return

def spawn(event=None) -> None:
    if event:
        balls.append(radius,event.x,H-event.y)
    else:
        balls.append(radius,randint(radius,W-radius),H-radius)
    return

def bind() -> None:
    root.bind_all("<Escape>", quit)
    root.bind_all("<space>", pause)
    canvas.bind("<B1-Motion>", spawn)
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

    # gravity sliders
    def update_gravity_y(val):
        gravity.y = float(val) * scale
    def update_gravity_x(val):
        gravity.x = float(val) * scale

    g_y_slider = Scale(
        settings,
        from_=-20.0, to=20.0,
        resolution=0.2,
        orient=HORIZONTAL,
        command=update_gravity_y,
        label="Gravity (m/s²)",
        font=("Arial", 15, "bold")
    )
    g_y_slider.set(gravity.y / scale)
    g_y_slider.pack(fill="x", padx=15, pady=2)

    g_x_slider = Scale(
        settings,
        from_=-20.0, to=20.0,
        resolution=0.2,
        orient=HORIZONTAL,
        command=update_gravity_x,
        font=("Arial", 15, "bold")
    )
    g_x_slider.set(gravity.x / scale)
    g_x_slider.pack(fill="x", padx=15, pady=2)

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
    Label(info, text="  [Space]   pause simulation", font=("Consolas", 10)).pack(anchor="w", padx=12)
    return

def initialise_b() -> None:
    balls.append(radius,W/2,H/2)
    balls.append(radius,W/2+50,H/2+150)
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
