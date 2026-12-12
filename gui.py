import tkinter as tk
from tkinter import messagebox

from grid import create_grid, EMPTY, OBSTACLE
from validation import validate_grid
from bfs import find_shortest_safe_path

CS = 60  # cell size in pixels
INF = float("inf")


class FloodApp:
    def __init__(self, root):
        self.root = root
        root.title("Flood Escape Planner")
        self.grid = None
        self.result = None
        self.playing = False
        self.tool = tk.StringVar(value="start")
        self.rows_var = tk.StringVar(value="8")
        self.cols_var = tk.StringVar(value="10")
        self.flood_var = tk.StringVar(value="3")
        self.time_var = tk.IntVar(value=0)

        top = tk.Frame(root,bg="lightgray"); top.pack(fill="x", padx=8, pady=4)
        tk.Label(top, text="Rows").pack(side="left")
        tk.Entry(top, textvariable=self.rows_var, width=4).pack(side="left")
        tk.Label(top, text="Cols").pack(side="left")
        tk.Entry(top, textvariable=self.cols_var, width=4).pack(side="left")
        tk.Button(top, text="Generate Grid", command=self.generate).pack(side="left", padx=4)
        tk.Button(top, text="Demo", command=self.demo).pack(side="left")

        tools = tk.Frame(root); tools.pack(fill="x", padx=8)
        for text, val in (("Start", "start"), ("Exit", "exit"),
                          ("Building", "obstacle"), ("Flood time", "flood")):
            tk.Radiobutton(tools, text=text, variable=self.tool, value=val).pack(side="left")
        tk.Entry(tools, textvariable=self.flood_var, width=5).pack(side="left")
        tk.Label(tools, text="(blank/inf = never)").pack(side="left")

        acts = tk.Frame(root); acts.pack(fill="x", padx=8, pady=4)
        tk.Button(acts, text="Run Search", command=self.run_search).pack(side="left")
        self.play_btn = tk.Button(acts, text="Play", command=self.toggle_play)
        self.play_btn.pack(side="left", padx=4)
        tk.Button(acts, text="Reset", command=self.reset).pack(side="left")

        self.canvas = tk.Canvas(root, width=800, height=600, bg="#7cb342", highlightthickness=0)
        self.canvas.pack(padx=8)
        self.canvas.bind("<Button-1>", self.on_click)
        self.scale = tk.Scale(root, orient="horizontal", from_=0, to=10, label="Time t",
                              variable=self.time_var, command=lambda v: self.draw())
        self.scale.pack(fill="x", padx=8)
        self.status = tk.Label(root, text="Generate a grid or press Demo.")
        self.status.pack(pady=4)
        self.grid = create_grid(8, 10)
        self.refresh()
    # actions
    def generate(self):
        try:
            self.grid = create_grid(int(self.rows_var.get()), int(self.cols_var.get()))
        except ValueError:
            messagebox.showerror("Error", "Rows and cols must be positive integers.")
            return
        self.after_edit()

    def reset(self):
        if self.grid:
            self.grid = create_grid(self.grid.rows, self.grid.cols)
            self.after_edit()

    def demo(self):
        self.grid = g = create_grid(8, 10)
        self.rows_var.set("8"); self.cols_var.set("10")
        for r, c in [(1, 2), (1, 3), (2, 5), (2, 6), (4, 1), (4, 2), (5, 6),
                     (6, 3), (6, 4), (3, 8), (5, 8)]:
            g.cells[r][c] = OBSTACLE
        for r in (3, 4, 5):
            for c in range(10):
                if g.cells[r][c] == EMPTY:
                    g.flood_times[r][c] = 20 - 2 * c + (r - 3)
        g.start, g.exit_pos = (0, 0), (7, 9)
        self.after_edit()

    def on_click(self, e):
        g = self.grid
        if not g:
            return
        r, c = e.y // CS, e.x // CS
        if not (0 <= r < g.rows and 0 <= c < g.cols):
            return
        tool = self.tool.get()
        if tool == "start":
            g.start = (r, c)
        elif tool == "exit":
            g.exit_pos = (r, c)
        elif tool == "obstacle":
            g.cells[r][c] = OBSTACLE if g.cells[r][c] == EMPTY else EMPTY
        else:
            txt = self.flood_var.get().strip().lower()
            try:
                g.flood_times[r][c] = INF if txt in ("", "inf") else float(txt)
            except ValueError:
                messagebox.showerror("Error", "Flood time must be a number or inf.")
                return
        self.after_edit()

    def after_edit(self):
        self.result = None
        self.playing = False
        self.play_btn.config(text="Play")
        self.time_var.set(0)
        self.status.config(text="Edit the map, then press Run Search.")
        self.refresh()

    def refresh(self):
        g = self.grid
        self.canvas.config(width=g.cols * CS, height=g.rows * CS)
        finite = [v for row in g.flood_times for v in row if v != INF]
        n = len(self.result.path) - 1 if self.result and self.result.path else 0
        self.scale.config(to=int(max(finite + [n, 1])) + 1)
        self.draw()

    def run_search(self):
        g = self.grid
        if not g:
            return
        errs = validate_grid(g)
        if errs:
            messagebox.showerror("Invalid grid", "\n".join(errs))
            return
        res = find_shortest_safe_path(g)
        self.result = res
        if res.path:
            msg = f"Path found: {len(res.path) - 1} steps"
        else:
            msg = "No safe path exists"
        self.status.config(text=f"{msg} | explored {res.explored_states} | "
                                f"{res.execution_time * 1000:.3f} ms")
        self.time_var.set(0)
        self.refresh()

    def toggle_play(self):
        self.playing = not self.playing
        self.play_btn.config(text="Pause" if self.playing else "Play")
        if self.playing:
            if self.time_var.get() >= int(float(self.scale.cget("to"))):
                self.time_var.set(0)
            self.tick()

    def tick(self):
        if not self.playing:
            return
        if self.time_var.get() >= int(float(self.scale.cget("to"))):
            self.toggle_play()
            return
        self.time_var.set(self.time_var.get() + 1)
        self.draw()
        self.root.after(600, self.tick)

    #  drawing 
    def draw(self):
        c, g = self.canvas, self.grid
        c.delete("all")
        if not g:
            return
        t = self.time_var.get()
        for r in range(g.rows):
            for col in range(g.cols):
                x, y = col * CS, r * CS
                c.create_rectangle(x, y, x + CS, y + CS, outline="",
                                   fill="#8bc34a" if (r + col) % 2 else "#7cb342")
        for r in range(g.rows):
            for col in range(g.cols):
                x, y = col * CS, r * CS
                if g.cells[r][col] == OBSTACLE:
                    self.house(x, y)
                else:
                    self.road(r, col, x, y)
        for r in range(g.rows):
            for col in range(g.cols):
                if g.cells[r][col] != EMPTY:
                    continue
                x, y = col * CS, r * CS
                ft = g.flood_times[r][col]
                if ft <= t:
                    self.water(x, y)
                elif ft != INF:
                    self.drop(x, y, ft)
        p = self.result.path if self.result else None
        if p and len(p) > 1:
            pts = []
            for r, col in p:
                pts += [col * CS + CS / 2, r * CS + CS / 2]
            c.create_line(*pts, fill="#f57f17", width=9, capstyle="round", joinstyle="round")
            c.create_line(*pts, fill="#ffeb3b", width=5, capstyle="round", joinstyle="round")
        if g.start:
            self.badge(g.start, "S", "#2e7d32")
        if g.exit_pos:
            self.badge(g.exit_pos, "EXIT", "#c62828")
        if p:
            r, col = p[min(t, len(p) - 1)]
            cx, cy = col * CS + CS / 2, r * CS + CS / 2
            c.create_line(cx, cy - 4, cx, cy + 7, width=5, fill="#0d47a1")
            c.create_line(cx, cy + 7, cx - 5, cy + 15, cx, cy + 7, cx + 5, cy + 15,
                          width=3, fill="#0d47a1")
            c.create_oval(cx - 6, cy - 15, cx + 6, cy - 3, fill="#ffcc80", outline="#333")

    def road(self, r, col, x, y):
        c, g, m = self.canvas, self.grid, 12
        cx, cy = x + CS / 2, y + CS / 2
        c.create_rectangle(x + m, y + m, x + CS - m, y + CS - m, fill="#505050", outline="")
        for dr, dc, box in ((-1, 0, (x + m, y, x + CS - m, y + m)),
                            (1, 0, (x + m, y + CS - m, x + CS - m, y + CS)),
                            (0, -1, (x, y + m, x + m, y + CS - m)),
                            (0, 1, (x + CS - m, y + m, x + CS, y + CS - m))):
            rr, cc = r + dr, col + dc
            if 0 <= rr < g.rows and 0 <= cc < g.cols and g.cells[rr][cc] == EMPTY:
                c.create_rectangle(*box, fill="#505050", outline="")
                c.create_line(cx, cy, cx + dc * CS / 2, cy + dr * CS / 2,
                              fill="#fdd835", dash=(5, 4), width=2)

    def house(self, x, y):
        c = self.canvas
        c.create_rectangle(x + 8, y + 24, x + CS - 8, y + CS - 6,
                           fill="#d7ccc8", outline="#5d4037", width=2)
        c.create_polygon(x + 4, y + 26, x + CS / 2, y + 6, x + CS - 4, y + 26,
                         fill="#c62828", outline="#7f0000")
        c.create_rectangle(x + CS / 2 - 5, y + CS - 20, x + CS / 2 + 5, y + CS - 6,
                           fill="#6d4c41", outline="")

    def water(self, x, y):
        c = self.canvas
        c.create_rectangle(x, y, x + CS, y + CS, fill="#1e88e5", outline="#1565c0")
        for k in (18, 36):
            pts = []
            for i in range(7):
                pts += [x + 6 + i * (CS - 12) / 6, y + k + (3 if i % 2 else -3)]
            c.create_line(*pts, smooth=True, fill="#90caf9", width=2)

    def drop(self, x, y, ft):
        c = self.canvas
        c.create_oval(x + CS - 24, y + 3, x + CS - 3, y + 24, fill="#81d4fa", outline="#0277bd")
        c.create_text(x + CS - 13.5, y + 13.5, text=f"{ft:g}",
                      font=("Arial", 9, "bold"), fill="#01579b")

    def badge(self, pos, text, color):
        r, col = pos
        x, y = col * CS, r * CS
        self.canvas.create_oval(x + 8, y + 8, x + CS - 8, y + CS - 8,
                                fill=color, outline="white", width=3)
        self.canvas.create_text(x + CS / 2, y + CS / 2, text=text, fill="white",
                                font=("Arial", 8 if len(text) > 1 else 12, "bold"))


def run_app() -> None:
    root = tk.Tk()
    FloodApp(root)
    root.mainloop()

#to choose color shade this function helped me by printing-
#-the shades of a color from lightest to darkest in hex format
# import colorsys
#
# def print_shades(hex_color, n=15):
#     h = hex_color.lstrip("#")
#     r, g, b = (int(h[i:i+2], 16) / 255 for i in (0, 2, 4))
#     hue, light, sat = colorsys.rgb_to_hls(r, g, b)
#     print(hex_color)
#     for i in range(n):
#         l = 0.95 - i * (0.90 / (n - 1))   # from very light to very dark
#         r2, g2, b2 = colorsys.hls_to_rgb(hue, l, sat)
#         print("  #%02x%02x%02x" % (round(r2*255), round(g2*255), round(b2*255)))
