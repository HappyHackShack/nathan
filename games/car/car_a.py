#!/bin/env python3

import tkinter as tk
import math
import random

class UltimateCarSim:
    def __init__(self, root):
        self.root = root
        self.root.title("Drift Simulator")
        
        # Window & Resolution Settings
        self.VIEW_W, self.VIEW_H = 1000, 700
        self.canvas = tk.Canvas(root, width=self.VIEW_W, height=self.VIEW_H, bg="#1a1a1a", highlightthickness=0)
        self.canvas.pack()
        
        # World Dimensions (Open-world scale arena)
        self.WORLD_W, self.WORLD_H = 3000, 2000
        
        # --- Physics Setup ---
        self.x, self.y = 400.0, 300.0
        self.vx, self.vy = 0.0, 0.0
        self.angle = 0.0
        
        # Balanced Car Handling Archetype Constants
        self.ACCEL = 0.5
        self.BRAKE = 0.5
        self.MAX_SPEED = math.inf
        self.MIN_SPEED = -5
        self.DRAG = 0.02
        self.STEER_SPEED = 0.05
        self.TRACTION = 0.05          # Slip factor lower = longer drifts
        self.DRIFT_MIN_SPEED = 2.5    # Minimum sideways velocity required to drift
        
        # --- Visual Specifications ---
        self.CAR_L, self.CAR_W = 46, 22
        self.camera_x, self.camera_y = self.x, self.y
        
        # --- Game Loop Entities Storage ---
        self.keys = {"w": False, "s": False, "a": False, "d": False, "space": False}
        self.skid_marks = []          # Storage for static track skid lines
        self.particles = []           # Dynamic tire smoke objects
        self.prev_left_t = None
        self.prev_right_t = None
        
        # --- Scoring & Combo Mechanics ---
        self.score = 0
        self.combo_points = 0
        self.combo_multiplier = 1.0
        self.combo_maximum = 6
        self.drift_timer = 0          # Tracks active drift continuous duration
        
        # --- Map Entities: Obstacles & Walls ---
        # Represented as circular structures: (world_x, world_y, bounding_radius, color)
        self.obstacles = [
            (500, 400, 60, "#444444"),
            (500, 400, 50, "#cc6600"),
            (900, 200, 40, "#772222"),
            (200, 800, 80, "#334455"),
            (1200, 900, 50, "#772222"),
            (1500, 400, 70, "#225522"),
            (800, 1200, 90, "#444444")
        ]
        
        # Generate procedural pylons across the layout map
        random.seed(42)
        for _ in range(15):
            ox = random.randint(100, self.WORLD_W - 100)
            oy = random.randint(100, self.WORLD_H - 100)
            if math.hypot(ox - self.x, oy - self.y) > 200:
                self.obstacles.append((ox, oy, 25, "#d9a711"))

        # --- Graphics Layer Initialization ---
        self.world_group = []         # Stores persistent environment elements
        self.init_world_render()
        
        self.car_id = self.canvas.create_polygon(0,0,0,0,0,0,0,0, fill="#ff2222", outline="#ffffff", width=2)
        self.cabin_id = self.canvas.create_polygon(0,0,0,0,0,0,0,0, fill="#111111", outline="#ffffff", width=1)
        
        # --- UI Overlay Elements ---
        self.ui_score = self.canvas.create_text(20, 20, anchor="nw", fill="#ffffff", font=("Courier", 18, "bold"))
        self.ui_combo = self.canvas.create_text(20, 45, anchor="nw", fill="#00ffcc", font=("Courier", 14, "bold"))
        self.ui_telemetry = self.canvas.create_text(20, self.VIEW_H - 20, anchor="sw", fill="#88ff88", font=("Courier", 11))
        
        # --- Event Loop Hooks ---
        self.root.bind("<KeyPress>", self.press)
        self.root.bind("<KeyRelease>", self.release)
        
        self.update_simulation()

    def press(self, e):
        k = e.keysym.lower()
        if k in self.keys: self.keys[k] = True
        if e.keysym == "space": self.keys["space"] = True

    def release(self, e):
        k = e.keysym.lower()
        if k in self.keys: self.keys[k] = False
        if e.keysym == "space": self.keys["space"] = False

    def init_world_render(self):
        # Draw background tiles grid lines
        grid_size = 200
        for i in range(0, self.WORLD_W, grid_size):
            lid = self.canvas.create_line(i, 0, i, self.WORLD_H, fill="#252525")
            self.world_group.append(("line", lid, i, 0, i, self.WORLD_H))
        for j in range(0, self.WORLD_H, grid_size):
            lid = self.canvas.create_line(0, j, self.WORLD_W, j, fill="#252525")
            self.world_group.append(("line", lid, 0, j, self.WORLD_W, j))
            
        # Initialize obstacle geometries on canvas
        for ox, oy, rad, color in self.obstacles:
            oid = self.canvas.create_oval(ox-rad, oy-rad, ox+rad, oy+rad, fill=color, outline="#ffffff", width=2)
            self.world_group.append(("oval", oid, ox, oy, rad))

    def update_simulation(self):
        # 1. Kinematics Vector Setup
        fx, fy = math.cos(self.angle), math.sin(self.angle)
        rx, ry = -math.sin(self.angle), math.cos(self.angle)
        current_speed = math.sqrt(self.vx**2 + self.vy**2)

        # 2. Variable Steering Rate via Speed Adaption
        if current_speed > 0.5:
            direction = -1 if (self.vx * fx + self.vy * fy) < 0 else 1
            steer_mod = 1.6 if self.keys["space"] else 1.0
            if self.keys["a"]: self.angle -= self.STEER_SPEED * direction * steer_mod
            if self.keys["d"]: self.angle += self.STEER_SPEED * direction * steer_mod

        # 3. Throttle, Normal Braking & E-Brake Dynamics
        if self.keys["space"]: 
            active_accel = 0.0
            active_traction = self.TRACTION * 0.25 
            self.vx *= 0.985 
            self.vy *= 0.985
        else:
            active_accel = self.ACCEL
            active_traction = self.TRACTION

        if self.keys["w"]:
            self.vx += fx * active_accel
            self.vy += fy * active_accel
        elif self.keys["s"]:
            self.vx -= fx * self.BRAKE
            self.vy -= fy * self.BRAKE

        # Global resistance drag processing
        self.vx *= (1 - self.DRAG)
        self.vy *= (1 - self.DRAG)

        # 4. Vector Separation & Drift Lateral Grip Handling
        f_speed = self.vx * fx + self.vy * fy
        s_speed = self.vx * rx + self.vy * ry

        # Bound Maximum Velocity Specs
        f_speed = max(self.MIN_SPEED, min(self.MAX_SPEED, f_speed))
        s_speed *= (1 - active_traction)

        # Merge back to universal coordinate vectors
        self.vx = fx * f_speed + rx * s_speed
        self.vy = fy * f_speed + ry * s_speed

        # 5. Collision Detection
        next_x = self.x + self.vx
        next_y = self.y + self.vy
        
        for ox, oy, rad, _ in self.obstacles:
            dist = math.hypot(next_x - ox, next_y - oy)
            min_dist = rad + (self.CAR_W / 1.4)
            if dist < min_dist:
                overlap = min_dist - dist
                normal_x = (next_x - ox) / dist if dist > 0 else 1
                normal_y = (next_y - oy) / dist if dist > 0 else 0
                
                next_x += normal_x * overlap
                next_y += normal_y * overlap
                
                self.vx = normal_x * abs(f_speed) * 0.4
                self.vy = normal_y * abs(f_speed) * 0.4
                
                if abs(s_speed) > self.DRIFT_MIN_SPEED:
                    self.combo_points = 0
                    self.combo_multiplier = 1.0
                    self.drift_timer = 0

        self.x, self.y = next_x, next_y

        # Bound map borders
        self.x = max(50, min(self.WORLD_W - 50, self.x))
        self.y = max(50, min(self.WORLD_H - 50, self.y))

        # 6. Drift Score Engine
        is_drifting = abs(s_speed) > self.DRIFT_MIN_SPEED and current_speed > 2.0
        if is_drifting:
            self.drift_timer += 1
            self.combo_points += int(abs(s_speed) * 2)
            if self.drift_timer % 40 == 0:
                self.combo_multiplier = min(self.combo_maximum, self.combo_multiplier + 0.5)
        else:
            if self.combo_points > 0:
                self.score += int(self.combo_points * self.combo_multiplier)
                self.combo_points = 0
                self.combo_multiplier = 1.0
                self.drift_timer = 0

        # 7. Smooth Camera Interpolation
        self.camera_x += (self.x - self.camera_x) * 0.1
        self.camera_y += (self.y - self.camera_y) * 0.1

        # 8. Render Pipelines sequence
        self.render_skids_and_particles(fx, fy, rx, ry, is_drifting)
        self.update_viewport_transforms()
        self.draw_car_assets(fx, fy, rx, ry)
        self.draw_ui(f_speed, s_speed)

        # Loop frame 
        self.root.after(16, self.update_simulation)

    def render_skids_and_particles(self, fx, fy, rx, ry, is_drifting):
        bx = self.x - (self.CAR_L / 2.5) * fx
        by = self.y - (self.CAR_L / 2.5) * fy
        
        lt_x, lt_y = bx - (self.CAR_W / 2) * rx, by - (self.CAR_W / 2) * ry
        rt_x, rt_y = bx + (self.CAR_W / 2) * rx, by + (self.CAR_W / 2) * ry

        if is_drifting or self.keys["space"]:
            if self.prev_left_t and self.prev_right_t:
                l_id = self.canvas.create_line(self.prev_left_t[0], self.prev_left_t[1], lt_x, lt_y, fill="#333333", width=3)
                r_id = self.canvas.create_line(self.prev_right_t[0], self.prev_right_t[1], rt_x, rt_y, fill="#333333", width=3)
                
                self.skid_marks.append(("skid", l_id, self.prev_left_t[0], self.prev_left_t[1], lt_x, lt_y))
                self.skid_marks.append(("skid", r_id, self.prev_right_t[0], self.prev_right_t[1], rt_x, rt_y))
                
                if len(self.skid_marks) > 400:
                    self.canvas.delete(self.skid_marks.pop(0)[1])

            self.prev_left_t = (lt_x, lt_y)
            self.prev_right_t = (rt_x, rt_y)
            
            if random.random() < 0.4:
                px, py = bx + random.randint(-5,5), by + random.randint(-5,5)
                part_id = self.canvas.create_oval(px-3, py-3, px+3, py+3, fill="#555555", outline="")
                self.particles.append({"id": part_id, "wx": px, "wy": py, "age": 0, "max_age": random.randint(15, 30), "size": 3})
            else:
                self.prev_left_t = None
                self.prev_right_t = None
            
            rem_particles = []

            for p in self.particles:
                p["age"] += 1
                p["size"] += 0.4
                p["wx"] -= fx * 0.5
                p["wy"] -= fy * 0.5
                if p["age"] >= p["max_age"]:
                    self.canvas.delete(p["id"])
                else:
                    rem_particles.append(p)
                self.particles = rem_particles
    
    def update_viewport_transforms(self):
        offset_x = self.VIEW_W / 2 - self.camera_x
        offset_y = self.VIEW_H / 2 - self.camera_y
        for entry in self.world_group:
            etype, canvas_id = entry[0], entry[1]
            if etype == "line":
                _, _, x1, y1, x2, y2 = entry
                self.canvas.coords(canvas_id, x1 + offset_x, y1 + offset_y, x2 + offset_x, y2 + offset_y)
            elif etype == "oval":
                _, _, ox, oy, rad = entry
                self.canvas.coords(canvas_id, ox - rad + offset_x, oy - rad + offset_y, ox + rad + offset_x, oy + rad + offset_y)
        for entry in self.skid_marks:
            _, canvas_id, x1, y1, x2, y2 = entry
            self.canvas.coords(canvas_id, x1 + offset_x, y1 + offset_y, x2 + offset_x, y2 + offset_y)
        for p in self.particles:
            rad = p["size"]
            self.canvas.coords(p["id"], p["wx"] - rad + offset_x, p["wy"] - rad + offset_y, p["wx"] + rad + offset_x, p["wy"] + rad + offset_y)
            gray_val = int(26 + (p["age"] / p["max_age"]) * 26)
            self.canvas.itemconfig(p["id"], fill=f"#{gray_val:02x}{gray_val:02x}{gray_val:02x}")
    
    def draw_car_assets(self, fx, fy, rx, ry):
        offset_x = self.VIEW_W / 2 - self.camera_x
        offset_y = self.VIEW_H / 2 - self.camera_y
        cx, cy = self.x + offset_x, self.y + offset_y
        l, w = self.CAR_L / 2, self.CAR_W / 2
        f_rt_x, f_rt_y = cx + (l * fx) + (w * rx), cy + (l * fy) + (w * ry)
        f_lt_x, f_lt_y = cx + (l * fx) - (w * rx), cy + (l * fy) - (w * ry)
        b_lt_x, b_lt_y = cx - (l * fx) - (w * rx), cy - (l * fy) - (w * ry)
        b_rt_x, b_rt_y = cx - (l * fx) + (w * rx), cy - (l * fy) + (w * ry)
        self.canvas.coords(self.car_id, f_rt_x, f_rt_y, f_lt_x, f_lt_y, b_lt_x, b_lt_y, b_rt_x, b_rt_y)
        cl, cw = l * 0.3, w * 0.7
        ccx, ccy = cx - (l * 0.1) * fx, cy - (l * 0.1) * fy
        cf_rt_x, cf_rt_y = ccx + (cl * fx) + (cw * rx), ccy + (cl * fy) + (cw * ry)
        cf_lt_x, cf_lt_y = ccx + (cl * fx) - (cw * rx), ccy + (cl * fy) - (cw * ry)
        cb_lt_x, cb_lt_y = ccx - (cl * fx) - (cw * rx), ccy - (cl * fy) - (cw * ry)
        cb_rt_x, cb_rt_y = ccx - (cl * fx) + (cw * rx), ccy - (cl * fy) + (cw * ry)
        self.canvas.coords(self.cabin_id, cf_rt_x, cf_rt_y, cf_lt_x, cf_lt_y, cb_lt_x, cb_lt_y, cb_rt_x, cb_rt_y)
        self.canvas.tag_raise(self.car_id)
        self.canvas.tag_raise(self.cabin_id)
    
    def draw_ui(self, f_speed, s_speed):
        self.canvas.itemconfig(self.ui_score, text=f"SCORE: {self.score + int(self.combo_points * self.combo_multiplier)}")
        if self.combo_points > 0:
            self.canvas.itemconfig(self.ui_combo, text=f"DRIFT: {self.combo_points} x{self.combo_multiplier:.1f}")
        else:
            self.canvas.itemconfig(self.ui_combo, text="")
        kmh = abs(f_speed) * 15
        slip_deg = math.degrees(math.atan2(s_speed, f_speed)) if abs(f_speed) > 0.1 else 0.0
        telemetry_txt = [
        f"SPEED: {kmh:3.1f} KM/H | LATERAL SLIP: {abs(s_speed):3.2f} | "
        f"ANGLE: {abs(slip_deg):3.0f}°\n"
        f"WORLD X: {self.x:4.1f} | WORLD Y: {self.y:4.1f} | "
        f"CONTROLS: WASD = Drive, SPACE = Handbrake"]
        self.canvas.itemconfig(self.ui_telemetry, text=telemetry_txt)
        self.canvas.tag_raise(self.ui_score)
        self.canvas.tag_raise(self.ui_combo)
        self.canvas.tag_raise(self.ui_telemetry)

if __name__ == "__main__":
    main_root = tk.Tk()
    sim = UltimateCarSim(main_root)
    main_root.mainloop()

