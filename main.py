import tkinter as tk
import customtkinter as ctk
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

# AUTHENTIC 3Blue1Brown / Manim Palette
MANIM_BLUE = "#58C4DD"
MANIM_GREEN = "#83C167"
MANIM_RED = "#FC6255"
MANIM_YELLOW = "#FFFF00"
BLACK = "#000000"
GREY_D = "#222222"

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class MathSimulationApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("MathSimulation v1.0 - Precision Dynamic Engine")
        self.geometry("1650x1000")

        # State
        self.view_mode = "3D"
        self.steps = [{"type": "matrix", "val": np.eye(3), "power": 1}]
        self.custom_vectors = [] 
        self.show_ghost = tk.BooleanVar(value=True)
        self.show_eigen = tk.BooleanVar(value=True)
        self.animation_t = 1.0
        self.viewport_range = tk.DoubleVar(value=5.0)
        
        # Layout
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.create_sidebar()
        self.create_visualization_area()
        self.update_plot()

    def create_sidebar(self):
        self.sidebar = ctk.CTkScrollableFrame(self, width=450, corner_radius=0, fg_color="#0a0a0a")
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        
        ctk.CTkLabel(self.sidebar, text="MATH SIMULATION", font=ctk.CTkFont(size=26, weight="bold", family="Computer Modern Sans Serif")).pack(pady=(25, 5))
        ctk.CTkLabel(self.sidebar, text="PRECISION DYNAMIC ENGINE", font=ctk.CTkFont(size=11, slant="italic"), text_color="#444").pack(pady=(0, 20))

        # View Mode
        self.view_toggle = ctk.CTkSegmentedButton(self.sidebar, values=["2D", "3D"], command=self.change_view_mode, selected_color=MANIM_BLUE)
        self.view_toggle.set("3D")
        self.view_toggle.pack(fill="x", pady=10, padx=30)

        # Transformation Chain
        self.section_label(self.sidebar, "TRANSFORMATION CHAIN")
        self.chain_container = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        self.chain_container.pack(fill="x", padx=10)
        self.refresh_chain_ui()

        btn_row = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        btn_row.pack(fill="x", pady=10, padx=30)
        ctk.CTkButton(btn_row, text="+ MATRIX", fg_color=MANIM_BLUE, text_color="black", font=ctk.CTkFont(weight="bold"), command=lambda: self.add_step("matrix")).pack(side="left", padx=5, expand=True)
        ctk.CTkButton(btn_row, text="+ MOVE", fg_color=MANIM_GREEN, text_color="black", font=ctk.CTkFont(weight="bold"), command=lambda: self.add_step("translation")).pack(side="left", padx=5, expand=True)

        # Vector Management
        self.section_label(self.sidebar, "VECTORS")
        v_in = ctk.CTkFrame(self.sidebar, fg_color="#151515", corner_radius=10)
        v_in.pack(fill="x", pady=5, padx=30)
        
        self.v_inputs_row = ctk.CTkFrame(v_in, fg_color="transparent")
        self.v_inputs_row.pack(pady=15)
        self.vx = ctk.CTkEntry(self.v_inputs_row, width=70, placeholder_text="X"); self.vx.pack(side="left", padx=3)
        self.vy = ctk.CTkEntry(self.v_inputs_row, width=70, placeholder_text="Y"); self.vy.pack(side="left", padx=3)
        self.vz = ctk.CTkEntry(self.v_inputs_row, width=70, placeholder_text="Z")
        if self.view_mode == "3D": self.vz.pack(side="left", padx=3)
        
        ctk.CTkButton(v_in, text="ADD VECTOR", command=self.add_custom_vector, fg_color=MANIM_YELLOW, text_color="black").pack(pady=(0, 15))
        self.vector_list_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        self.vector_list_frame.pack(fill="x", pady=5, padx=30)
        self.refresh_vector_list_ui()

        # Settings
        self.section_label(self.sidebar, "VIEWPORT")
        settings_f = ctk.CTkFrame(self.sidebar, fg_color="#151515", corner_radius=10)
        settings_f.pack(fill="x", pady=5, padx=30)
        
        range_row = ctk.CTkFrame(settings_f, fg_color="transparent")
        range_row.pack(pady=15, padx=20, fill="x")
        ctk.CTkLabel(range_row, text="VIEW RANGE:", font=ctk.CTkFont(size=11)).pack(side="left")
        self.range_entry = ctk.CTkEntry(range_row, width=80, height=28)
        self.range_entry.insert(0, str(self.viewport_range.get()))
        self.range_entry.pack(side="right")

        ctk.CTkButton(settings_f, text="APPLY RANGE", height=24, fg_color="#333", command=self.update_settings).pack(pady=10)

        ctk.CTkCheckBox(self.sidebar, text="Ghost Grid", variable=self.show_ghost, command=self.update_plot, fg_color=MANIM_BLUE).pack(anchor="w", padx=40, pady=5)
        ctk.CTkCheckBox(self.sidebar, text="Eigenvectors", variable=self.show_eigen, command=self.update_plot, fg_color=MANIM_BLUE).pack(anchor="w", padx=40, pady=5)

        ctk.CTkButton(self.sidebar, text="RESET ALL", fg_color="transparent", border_width=1, border_color="#333", text_color="#666", command=self.reset_all).pack(fill="x", pady=40, padx=60)

    def section_label(self, parent, text):
        ctk.CTkLabel(parent, text=text, font=ctk.CTkFont(size=13, weight="bold"), text_color="#444").pack(pady=(25, 5))

    def refresh_chain_ui(self):
        for w in self.chain_container.winfo_children(): w.destroy()
        dim = 3 if self.view_mode == "3D" else 2
        for idx, step in enumerate(self.steps):
            f = ctk.CTkFrame(self.chain_container, fg_color="#121212", border_width=1, border_color="#222")
            f.pack(fill="x", pady=8, padx=10)
            h = ctk.CTkFrame(f, fg_color="transparent"); h.pack(fill="x")
            title = "MATRIX" if step['type']=='matrix' else "MOVE"
            ctk.CTkLabel(h, text=f"{idx+1}. {title}", font=ctk.CTkFont(size=11, weight="bold", family="Consolas"), text_color=MANIM_BLUE if step['type']=='matrix' else MANIM_GREEN).pack(side="left", padx=15, pady=8)
            ctk.CTkLabel(h, text="n:", font=ctk.CTkFont(size=11)).pack(side="left")
            p_entry = ctk.CTkEntry(h, width=45, height=24, justify="center", fg_color="#000")
            p_entry.insert(0, str(step.get("power", 1))); p_entry.pack(side="left", padx=5)
            step["p_entry"] = p_entry
            ctk.CTkButton(h, text="×", width=24, height=24, fg_color="transparent", text_color="#444", command=lambda i=idx: self.remove_step(i)).pack(side="right", padx=10)
            content = ctk.CTkFrame(f, fg_color="transparent"); content.pack(pady=(0, 15))
            step["entries"] = []
            if step["type"] == "matrix":
                for i in range(dim):
                    row_e = []
                    for j in range(dim):
                        e = ctk.CTkEntry(content, width=65, height=30, justify="center", fg_color="#000")
                        val = step["val"][i,j] if i < step["val"].shape[0] and j < step["val"].shape[1] else (1.0 if i==j else 0.0)
                        e.insert(0, f"{val:.2f}"); e.grid(row=i, column=j, padx=3, pady=3); row_e.append(e)
                    step["entries"].append(row_e)
            else:
                for i in range(dim):
                    e = ctk.CTkEntry(content, width=65, height=30, justify="center", fg_color="#000")
                    val = step["val"][i] if i < len(step["val"]) else 0.0
                    e.insert(0, f"{val:.2f}"); e.grid(row=0, column=i, padx=3, pady=3); step["entries"].append(e)

    def refresh_vector_list_ui(self):
        for w in self.vector_list_frame.winfo_children(): w.destroy()
        for idx, v in enumerate(self.custom_vectors):
            row = ctk.CTkFrame(self.vector_list_frame, fg_color="#121212")
            row.pack(fill="x", pady=3)
            v_str = f"V{idx+1} = [{v[0]:g}, {v[1]:g}" + (f", {v[2]:g}]" if self.view_mode=="3D" else "]")
            ctk.CTkLabel(row, text=v_str, font=ctk.CTkFont(size=12, family="Consolas"), text_color=MANIM_YELLOW).pack(side="left", padx=15, pady=5)
            ctk.CTkButton(row, text="DEL", width=40, height=22, fg_color="transparent", border_width=1, border_color="#333", text_color="#555", command=lambda i=idx: self.remove_vector(i)).pack(side="right", padx=10)

    def add_step(self, stype):
        dim = 3 if self.view_mode == "3D" else 2
        self.steps.append({"type": stype, "val": np.eye(dim) if stype=="matrix" else np.zeros(dim), "power": 1})
        self.refresh_chain_ui(); self.update_plot()

    def remove_step(self, idx):
        self.steps.pop(idx); self.refresh_chain_ui(); self.update_plot()

    def add_custom_vector(self):
        try:
            z = float(self.vz.get() or 0) if self.view_mode=="3D" else 0.0
            self.custom_vectors.append(np.array([float(self.vx.get() or 0), float(self.vy.get() or 0), z]))
            self.refresh_vector_list_ui(); self.update_plot()
        except: pass

    def remove_vector(self, idx):
        self.custom_vectors.pop(idx); self.refresh_vector_list_ui(); self.update_plot()

    def reset_all(self):
        self.steps = [{"type": "matrix", "val": np.eye(3), "power": 1}]
        self.custom_vectors = []; self.refresh_chain_ui(); self.refresh_vector_list_ui(); self.update_plot()

    def change_view_mode(self, mode):
        self.view_mode = mode
        if mode == "2D": self.vz.pack_forget()
        else: self.vz.pack(side="left", padx=3)
        self.refresh_chain_ui(); self.refresh_vector_list_ui(); self.create_visualization_area(); self.update_plot()

    def create_visualization_area(self):
        if hasattr(self, 'viz_frame'): self.viz_frame.destroy()
        self.viz_frame = ctk.CTkFrame(self, fg_color=BLACK); self.viz_frame.grid(row=0, column=1, sticky="nsew")
        self.viz_frame.grid_rowconfigure(0, weight=1); self.viz_frame.grid_rowconfigure(1, weight=0); self.viz_frame.grid_columnconfigure(0, weight=1)
        self.fig = Figure(figsize=(10, 10), dpi=100, facecolor=BLACK)
        if self.view_mode == "3D":
            self.ax = self.fig.add_subplot(111, projection='3d'); self.ax.set_facecolor(BLACK)
            self.ax.xaxis.set_pane_color((0,0,0,0)); self.ax.yaxis.set_pane_color((0,0,0,0)); self.ax.zaxis.set_pane_color((0,0,0,0)); self.ax.grid(False)
        else:
            self.ax = self.fig.add_subplot(111); self.ax.set_facecolor(BLACK); self.ax.grid(False)
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.viz_frame); self.canvas.get_tk_widget().grid(row=0, column=0, sticky="nsew")
        self.s_frame = ctk.CTkFrame(self.viz_frame, fg_color="#0a0a0a", height=80); self.s_frame.grid(row=1, column=0, sticky="ew")
        ctk.CTkLabel(self.s_frame, text="PROGRESS", font=ctk.CTkFont(size=9, weight="bold"), text_color="#444").pack(side="left", padx=30)
        self.anim_slider = ctk.CTkSlider(self.s_frame, from_=0, to=1, command=self.on_slider, button_color=MANIM_BLUE, progress_color="#111")
        self.anim_slider.set(1.0); self.animation_t = 1.0; self.anim_slider.pack(side="left", fill="x", expand=True, padx=(0, 60))

    def on_slider(self, val):
        self.animation_t = float(val); self.update_plot()

    def update_settings(self):
        try:
            self.viewport_range.set(float(self.range_entry.get()))
            self.update_plot()
        except: pass

    def get_dynamic_grid_spacing(self, view_range):
        """Returns spacing like 0.1, 1, 10 based on view range."""
        exponent = np.floor(np.log10(view_range))
        spacing = 10**exponent
        # If range is very small/large relative to spacing, adjust
        if view_range / spacing < 2: spacing /= 10
        elif view_range / spacing > 10: spacing *= 1
        return spacing

    def transform_point_sequential(self, p, global_t):
        curr_p = np.array(p, dtype=float)
        num_steps = len(self.steps)
        if num_steps == 0: return curr_p
        for i in range(num_steps):
            step_start = i / num_steps; step_end = (i + 1) / num_steps
            if global_t <= step_start: local_t = 0.0
            elif global_t >= step_end: local_t = 1.0
            else: local_t = 0.5 * (1 - np.cos(((global_t - step_start) / (step_end - step_start)) * np.pi))
            try:
                p_val = int(self.steps[i]["p_entry"].get() or 1)
                if self.steps[i]["type"] == "matrix":
                    raw = np.array([[float(e.get() or 0) for e in r] for r in self.steps[i]["entries"]])
                    target = np.linalg.matrix_power(raw, p_val)
                    dim = target.shape[0]
                    eye = np.eye(dim); interp = eye * (1 - local_t) + target * local_t
                    if dim == 2:
                        m3 = np.eye(3); m3[0:2, 0:2] = interp; curr_p = m3 @ curr_p
                    else: curr_p = interp @ curr_p
                else:
                    move = np.array([float(e.get() or 0) for e in self.steps[i]["entries"]]) * p_val * local_t
                    if len(move) == 2: move = np.array([move[0], move[1], 0.0])
                    curr_p = curr_p + move
            except: pass
        return curr_p

    def update_plot(self):
        self.ax.clear(); self.ax.set_facecolor(BLACK)
        t, r_val = self.animation_t, self.viewport_range.get()
        spacing = self.get_dynamic_grid_spacing(r_val)
        grid_r = np.arange(-r_val*2, r_val*2 + spacing, spacing)
        
        if self.view_mode == "3D":
            self.ax.set_xlim([-r_val, r_val]); self.ax.set_ylim([-r_val, r_val]); self.ax.set_zlim([-r_val, r_val]); self.ax.axis('off')
            if self.show_ghost.get():
                for i in grid_r:
                    for j in grid_r:
                        self.ax.plot([grid_r[0], grid_r[-1]], [i, i], [j, j], color=GREY_D, lw=0.2, alpha=0.08)
                        self.ax.plot([i, i], [grid_r[0], grid_r[-1]], [j, j], color=GREY_D, lw=0.2, alpha=0.08)
                        self.ax.plot([i, i], [j, j], [grid_r[0], grid_r[-1]], color=GREY_D, lw=0.2, alpha=0.08)
            for i in grid_r:
                for j in grid_r:
                    p1 = self.transform_point_sequential([grid_r[0], i, j], t)
                    p2 = self.transform_point_sequential([grid_r[-1], i, j], t)
                    self.ax.plot([p1[0], p2[0]], [p1[1], p2[1]], [p1[2], p2[2]], color=MANIM_BLUE, lw=0.5, alpha=0.2)
                    p1 = self.transform_point_sequential([i, grid_r[0], j], t); p2 = self.transform_point_sequential([i, grid_r[-1], j], t)
                    self.ax.plot([p1[0], p2[0]], [p1[1], p2[1]], [p1[2], p2[2]], color=MANIM_BLUE, lw=0.5, alpha=0.2)
            orig = self.transform_point_sequential([0,0,0], t)
            self.draw_v3(self.transform_point_sequential([1,0,0], t) - orig, orig, MANIM_RED)
            self.draw_v3(self.transform_point_sequential([0,1,0], t) - orig, orig, MANIM_GREEN)
            self.draw_v3(self.transform_point_sequential([0,0,1], t) - orig, orig, MANIM_BLUE)
            for v in self.custom_vectors:
                target = self.transform_point_sequential(v, t)
                self.draw_v3(target - orig, orig, MANIM_YELLOW)
                self.ax.text(target[0], target[1], target[2], f"({v[0]:g},{v[1]:g},{v[2]:g})", color=MANIM_YELLOW, fontsize=6)
        else:
            self.ax.set_xlim([-r_val, r_val]); self.ax.set_ylim([-r_val, r_val]); self.ax.set_aspect('equal'); self.ax.axis('off')
            if self.show_ghost.get():
                for i in grid_r:
                    self.ax.plot([grid_r[0], grid_r[-1]], [i, i], color=GREY_D, lw=0.4, alpha=0.1)
                    self.ax.plot([i, i], [grid_r[0], grid_r[-1]], color=GREY_D, lw=0.4, alpha=0.1)
            for i in grid_r:
                p1 = self.transform_point_sequential([grid_r[0], i, 0], t); p2 = self.transform_point_sequential([grid_r[-1], i, 0], t)
                self.ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=MANIM_BLUE, lw=0.7, alpha=0.3)
                p1 = self.transform_point_sequential([i, grid_r[0], 0], t); p2 = self.transform_point_sequential([i, grid_r[-1], 0], t)
                self.ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=MANIM_BLUE, lw=0.7, alpha=0.3)
            orig = self.transform_point_sequential([0,0,0], t)
            self.draw_v2(self.transform_point_sequential([1,0,0], t) - orig, orig, MANIM_RED)
            self.draw_v2(self.transform_point_sequential([0,1,0], t) - orig, orig, MANIM_GREEN)
            for v in self.custom_vectors:
                target = self.transform_point_sequential(v, t)
                self.draw_v2(target - orig, orig, MANIM_YELLOW)
                self.ax.text(target[0], target[1], f"({v[0]:g},{v[1]:g})", color=MANIM_YELLOW, fontsize=7)
        if self.show_eigen.get(): self.draw_eigen(t)
        self.canvas.draw()

    def draw_eigen(self, t):
        combined = np.eye(3)
        for s in self.steps:
            try:
                p = int(s["p_entry"].get() or 1)
                if s["type"] == "matrix":
                    raw = np.array([[float(e.get() or 0) for e in r] for r in s["entries"]])
                    data = np.eye(3); data[0:raw.shape[0], 0:raw.shape[1]] = np.linalg.matrix_power(raw, p)
                    combined = data @ combined
            except: pass
        try:
            vals, vecs = np.linalg.eig(combined)
            for i in range(len(vals)):
                if np.iscomplex(vals[i]): continue
                v = vecs[:, i] * vals[i]; orig = self.transform_point_sequential([0,0,0], t)
                if self.view_mode == "3D": self.ax.quiver(orig[0], orig[1], orig[2], v[0]*t, v[1]*t, v[2]*t, color="white", alpha=0.2, linestyle="--", lw=0.8)
                else: self.ax.quiver(orig[0], orig[1], v[0]*t, v[1]*t, color="white", alpha=0.2, angles='xy', scale_units='xy', scale=1, linestyle="--", width=0.003)
        except: pass

    def draw_v3(self, v, origin, color):
        self.ax.quiver(origin[0], origin[1], origin[2], v[0], v[1], v[2], color=color, arrow_length_ratio=0.1, lw=1.2)
    def draw_v2(self, v, origin, color):
        self.ax.quiver(origin[0], origin[1], v[0], v[1], color=color, angles='xy', scale_units='xy', scale=1, width=0.008, headwidth=4)

if __name__ == "__main__":
    app = MathSimulationApp()
    app.mainloop()
