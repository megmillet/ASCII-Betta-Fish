"""ASCII betta: a little fish that lives on your desktop.

Run:    double-click betta.pyw  (Python 3.9+, no extra packages)
Feed:   left-click the food jar
Move:   drag the jar
Quit:   right-click the jar
"""
import json
import math
import random
import sys
import time
import tkinter as tk
from pathlib import Path

SAVE_FILE = Path.home() / ".ascii_betta.json"
ALWAYS_ON_TOP = False       # True: swim over your apps; False: stay behind them
HOURS_UNTIL_HUNGRY = 8      # real hours to go from full to empty
FOOD_VALUE = 8              # fullness gained per pellet (0-100 scale)
TICK = 0.033                # seconds per frame

# The fish faces right; the left-facing version is mirrored automatically.
# Add more frames here for smoother fins.
FRAMES = [
    r"""
 ~~~.    _/|||\_
~~~~~\.-' ))    `o.
 ~~~~~ (( ))  )   _>
~~~~~/`-._))___.-'
 ~~~'    \\\||/
""",
    r"""
~~~.     _/|||\_
 ~~~~\.-' ))    `o.
~~~~~~ (( ))  )   _>
 ~~~~/`-._))___.-'
~~~'     \\|||/
""",
]
MIRROR = str.maketrans("/\\()<>`'", "\\/)(><'`")


def clean(art):
    lines = art.strip("\n").split("\n")
    width = max(map(len, lines))
    return [line.ljust(width) for line in lines]


def mirror(lines):
    return [line[::-1].translate(MIRROR) for line in lines]


RIGHT = ["\n".join(clean(f)) for f in FRAMES]
LEFT = ["\n".join(mirror(clean(f))) for f in FRAMES]


# ---------- game rules (no window code, so it is easy to change and test) ----

class Betta:
    def __init__(self, x, y, fullness=70.0, meals=0):
        self.x, self.y = x, y            # centre of the fish
        self.vx = self.vy = 0.0
        self.facing = 1
        self.fullness = fullness
        self.meals = meals
        self.goal = (x, y)
        self.rest = 0.0

    def get_hungry(self, seconds):
        lost = 100 * seconds / (HOURS_UNTIL_HUNGRY * 3600)
        self.fullness = max(0.0, self.fullness - max(0.0, lost))

    def eat(self):
        self.fullness = min(100.0, self.fullness + FOOD_VALUE)
        self.meals += 1

    def update(self, dt, bounds, pellets):
        """Move one step. pellets is a list of (x, y); bounds is l, t, r, b."""
        self.get_hungry(dt)
        left, top, right, bottom = bounds
        if pellets:
            self.goal = min(pellets, key=lambda p: math.dist(p, (self.x, self.y)))
            self.rest, speed = 0.0, 260
        else:
            speed = 45 + 0.5 * self.fullness      # a hungry fish is sluggish
            if self.rest > 0:
                self.rest -= dt
                speed = 0
            elif math.dist(self.goal, (self.x, self.y)) < 30:
                self.rest = random.uniform(0.5, 4)
                self.goal = (random.uniform(left, right),
                             random.uniform(top, bottom))

        dx, dy = self.goal[0] - self.x, self.goal[1] - self.y
        dist = math.hypot(dx, dy) or 1.0
        speed = min(speed, dist * 3)              # slow down on arrival
        ease = min(1.0, 3 * dt)                   # glide, don't snap
        self.vx += (dx / dist * speed - self.vx) * ease
        self.vy += (dy / dist * speed - self.vy) * ease
        self.x = min(max(self.x + self.vx * dt, left), right)
        self.y = min(max(self.y + self.vy * dt, top), bottom)
        if abs(self.vx) > 8:
            self.facing = 1 if self.vx > 0 else -1


def load():
    """Return (fullness, meals), counting the hours the app was closed."""
    try:
        data = json.loads(SAVE_FILE.read_text())
        fish = Betta(0, 0, float(data["fullness"]), int(data["meals"]))
        fish.get_hungry(time.time() - float(data["saved_at"]))
        return fish.fullness, fish.meals
    except (OSError, ValueError, KeyError, TypeError):
        return 70.0, 0


def save(fish):
    SAVE_FILE.write_text(json.dumps({
        "fullness": fish.fullness, "meals": fish.meals, "saved_at": time.time()}))


# ---------- windows ----------------------------------------------------------

def set_layer(win):
    """Keep a window above everything, or push it behind every other app."""
    if ALWAYS_ON_TOP:
        win.attributes("-topmost", True)
    else:
        win.lower()


def make_sprite(root, size, color):
    """A borderless, see-through window holding some text."""
    win = tk.Toplevel(root)
    win.overrideredirect(True)
    bg = "#0b1420"
    try:
        if sys.platform == "win32":
            win.attributes("-transparentcolor", bg)
        elif sys.platform == "darwin":
            win.attributes("-transparent", True)
            bg = "systemTransparent"
    except tk.TclError:
        pass                                     # keep the plain dark box
    win.configure(bg=bg)
    label = tk.Label(win, font=("Courier", size, "bold"), fg=color, bg=bg,
                     justify="left", bd=0, padx=0, pady=0)
    label.pack()
    set_layer(win)
    return win, label


def place(win, x, y):
    win.geometry(f"+{int(x - win.winfo_reqwidth() / 2)}"
                 f"+{int(y - win.winfo_reqheight() / 2)}")


def sharp_text_on_windows():
    """Stop Windows from blurring the text when display scaling is above 100%."""
    if sys.platform == "win32":
        import ctypes
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except (AttributeError, OSError):
            pass


class Aquarium:
    def __init__(self):
        sharp_text_on_windows()                  # must come before tk.Tk()
        self.root = tk.Tk()
        self.scale = max(1.0, self.root.winfo_fpixels("1i") / 96)
        self.root.withdraw()
        self.w = self.root.winfo_screenwidth()
        self.h = self.root.winfo_screenheight()
        self.fish = Betta(self.w / 2, self.h / 2, *load())
        self.fish_win, self.fish_label = make_sprite(self.root, 12, "#ff5c8a")
        self.pellets = []                        # each: {x, y, win}
        self.make_jar()
        self.clock = 0.0
        self.last = time.monotonic()
        self.next_save = 30.0
        self.next_layer = 0.0
        self.tick()

    def make_jar(self):
        self.jar = tk.Toplevel(self.root)
        self.jar.overrideredirect(True)
        self.jar_label = tk.Label(self.jar, font=("Courier", 10, "bold"),
                                  fg="#ffd479", bg="#16202e", padx=8, pady=6,
                                  cursor="hand2")
        self.jar_label.pack()
        self.jar.geometry(f"+{int(self.w - 190 * self.scale)}"
                          f"+{int(self.h - 160 * self.scale)}")
        set_layer(self.jar)
        self.jar_label.bind("<ButtonPress-1>", self.jar_press)
        self.jar_label.bind("<B1-Motion>", self.jar_drag)
        self.jar_label.bind("<ButtonRelease-1>", self.jar_release)
        for button in ("<Button-2>", "<Button-3>"):   # right-click differs on Mac
            self.jar_label.bind(button, lambda _event: self.quit())

    def jar_press(self, event):
        self.grab, self.dragged = (event.x, event.y), False

    def jar_drag(self, event):
        if self.dragged or math.dist(self.grab, (event.x, event.y)) > 5:
            self.dragged = True
            self.jar.geometry(f"+{event.x_root - self.grab[0]}"
                              f"+{event.y_root - self.grab[1]}")

    def jar_release(self, _event):
        if not self.dragged:
            self.feed()

    def feed(self):
        if self.fish.fullness > 95 or len(self.pellets) >= 12:
            return
        x = random.uniform(self.w * 0.15, self.w * 0.85)
        for _ in range(3):
            win, label = make_sprite(self.root, 12, "#ffb347")
            label.config(text="o")
            pellet = {"x": x + random.uniform(-50, 50),
                      "y": random.uniform(0, 40), "win": win}
            place(win, pellet["x"], pellet["y"])
            self.pellets.append(pellet)

    def tick(self):
        now = time.monotonic()
        dt, self.last = min(now - self.last, 0.1), now
        self.clock += dt

        for p in self.pellets:                   # sink, then lie on the floor
            p["y"] = min(p["y"] + 55 * dt, self.h - 90 * self.scale)
            p["x"] += math.sin(self.clock * 3 + p["y"] / 20) * 12 * dt
            place(p["win"], p["x"], p["y"])

        fish = self.fish
        s = self.scale
        fish.update(dt, (110 * s, 80 * s, self.w - 110 * s, self.h - 90 * s),
                    [(p["x"], p["y"]) for p in self.pellets])
        for p in self.pellets[:]:
            if math.dist((p["x"], p["y"]), (fish.x, fish.y)) < 40 * s:
                fish.eat()
                p["win"].destroy()
                self.pellets.remove(p)

        frames = RIGHT if fish.facing > 0 else LEFT
        flap = 6 if self.pellets else 3          # frames per second
        self.fish_label.config(
            text=frames[int(self.clock * flap) % len(frames)],
            fg="#ff5c8a" if fish.fullness > 25 else "#a8788a")
        place(self.fish_win, fish.x, fish.y + math.sin(self.clock * 2) * 5)

        bar = "#" * round(fish.fullness / 10)
        self.jar_label.config(text=f" _____ \n|BETTA|\n|FOOD |\n"
                                   f"[{bar:<10}]\nmeals: {fish.meals}")
        if self.clock > self.next_layer:         # clicking can raise a window
            self.next_layer = self.clock + 0.5
            for win in [self.jar, self.fish_win] + [p["win"] for p in self.pellets]:
                set_layer(win)
        if self.clock > self.next_save:
            self.next_save = self.clock + 30
            save(fish)
        self.root.after(int(TICK * 1000), self.tick)

    def quit(self):
        save(self.fish)
        self.root.destroy()


if __name__ == "__main__":
    Aquarium().root.mainloop()
