import time
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.widgets import Slider, Button
from Ball import Ball, METERS_TO_YARDS

# Interactive shot lab: drag the sliders and the flight redraws.
# Run with:  python3.14 sliders.py

DT = 0.005   # 5x faster than the default 0.001, carry changes by only ~0.1 yd

# (label, min, max, start, step, unit)
SLIDERS = {
    "speed":  ("Ball speed",  80,   200,  175,  1,     "mph"),
    "launch": ("Launch",      0,    30,   12,   0.5,   "°"),
    "spin":   ("Spin",        0,    8000, 2500, 50,    "rpm"),
    "axis":   ("Spin axis",   -30,  30,   0,    1,     "°"),
    "aim":    ("Aim",         -10,  10,   0,    0.5,   "°"),
    "drag":   ("Drag coeff.", 0.15, 0.35, 0.22, 0.005, ""),
}


def fly(values):
    """build and simulate a Ball from the slider values, return paths in yards"""
    ball = Ball(values["speed"], values["launch"], spin_rpm=values["spin"],
                spin_axis_deg=values["axis"], aim_deg=values["aim"],
                drag_coefficient=values["drag"]).simulate(dt=DT)
    xs = np.array(ball.xs) * METERS_TO_YARDS
    ys = np.array(ball.ys) * METERS_TO_YARDS
    zs = np.array(ball.zs) * METERS_TO_YARDS
    return ball, xs, ys, zs


# ---------- figure layout ----------
fig = plt.figure(figsize=(12, 8))
side = fig.add_axes([0.06, 0.52, 0.42, 0.42])   # [left, bottom, width, height]
top = fig.add_axes([0.55, 0.52, 0.42, 0.42])

side.set_title("Side view")
side.set_xlim(0, 350); side.set_ylim(0, 60)
side.set_xlabel("distance (yd)"); side.set_ylabel("height (yd)")
side.axhline(0, color="green", lw=2)

top.set_title("Top-down view")
top.set_xlim(0, 350); top.set_ylim(-60, 60)
top.set_xlabel("distance (yd)"); top.set_ylabel("offline (yd)  ← left | right →")
top.axhline(0, color="k", ls="--", lw=0.8, alpha=0.5)   # target line

# reference shot (faint) and current shot (solid)
ref_side, = side.plot([], [], color="gray", alpha=0.5, lw=1.5, label="reference")
ref_top, = top.plot([], [], color="gray", alpha=0.5, lw=1.5)
cur_side, = side.plot([], [], color="C0", lw=2, label="current")
cur_top, = top.plot([], [], color="C0", lw=2)
land_top, = top.plot([], [], "o", color="C0", ms=6)     # landing spot
ball_side, = side.plot([], [], "o", color="C0", ms=8)   # moving ball during playback
ball_top, = top.plot([], [], "o", color="C0", ms=8)
clock = side.text(0.98, 0.95, "", transform=side.transAxes, ha="right", va="top")
side.legend(loc="upper left")

results = fig.text(0.5, 0.445, "", ha="center", fontsize=12, family="monospace")
ref_results = fig.text(0.5, 0.415, "", ha="center", fontsize=10,
                       family="monospace", color="gray")

# ---------- sliders ----------
sliders = {}
for row, (key, (label, lo, hi, start, step, unit)) in enumerate(SLIDERS.items()):
    ax = fig.add_axes([0.15, 0.34 - row * 0.045, 0.5, 0.03])
    s = Slider(ax, label, lo, hi, valinit=start, valstep=step)
    s.valtext.set_text(f"{start:g} {unit}")
    sliders[key] = s


def current_values():
    return {key: s.val for key, s in sliders.items()}


def summary(ball):
    return (f"Carry {ball.carry_yards:5.1f} yd | Offline {ball.offline_yards:+5.1f} yd | "
            f"Apex {ball.apex_yards:4.1f} yd | Time {ball.flight_time:4.2f} s")


# the latest simulated shot, used by the Play button
shot = {}


def show_full_path():
    xs, ys, zs = shot["xs"], shot["ys"], shot["zs"]
    cur_side.set_data(xs, ys)
    cur_top.set_data(xs, zs)
    land_top.set_data([xs[-1]], [zs[-1]])
    ball_side.set_data([], [])
    ball_top.set_data([], [])
    clock.set_text("")


def update(_=None):
    stop_playback()                                # moving a slider cancels playback
    ball, xs, ys, zs = fly(current_values())
    shot.update(xs=xs, ys=ys, zs=zs, ts=np.array(ball.ts))
    show_full_path()
    results.set_text(summary(ball))
    for key, s in sliders.items():                 # show units next to values
        s.valtext.set_text(f"{s.val:g} {SLIDERS[key][5]}")
    fig.canvas.draw_idle()


for s in sliders.values():
    s.on_changed(update)

# ---------- playback ----------
# One timer, created once and kept for the whole session (also avoids the
# macOS bug where a freed animation timer keeps firing).
timer = fig.canvas.new_timer(interval=1000 / 30)   # ~30 frames per second
playback = {"start": None}


def stop_playback():
    if playback["start"] is not None:
        timer.stop()
        playback["start"] = None


def tick(t=None):
    """draw the ball at time t (seconds since Play was pressed)"""
    if t is None:
        t = time.perf_counter() - playback["start"]
    xs, ys, zs, ts = shot["xs"], shot["ys"], shot["zs"], shot["ts"]
    i = min(np.searchsorted(ts, t), len(ts) - 1)

    cur_side.set_data(xs[:i + 1], ys[:i + 1])
    cur_top.set_data(xs[:i + 1], zs[:i + 1])
    ball_side.set_data([xs[i]], [ys[i]])
    ball_top.set_data([xs[i]], [zs[i]])
    clock.set_text(f"t = {min(t, ts[-1]):.2f} s")

    if i == len(ts) - 1:                           # landed
        stop_playback()
        show_full_path()
    fig.canvas.draw_idle()


timer.add_callback(tick)


def play(_):
    stop_playback()
    land_top.set_data([], [])
    playback["start"] = time.perf_counter()
    timer.start()


# ---------- buttons ----------
play_button = Button(fig.add_axes([0.82, 0.32, 0.13, 0.05]), "▶ Play")
ref_button = Button(fig.add_axes([0.82, 0.25, 0.13, 0.05]), "Set reference")
reset_button = Button(fig.add_axes([0.82, 0.18, 0.13, 0.05]), "Reset")


def set_reference(_):
    ball, xs, ys, zs = fly(current_values())
    ref_side.set_data(xs, ys)
    ref_top.set_data(xs, zs)
    ref_results.set_text("reference: " + summary(ball))
    fig.canvas.draw_idle()


def reset(_):
    for s in sliders.values():
        s.reset()   # each reset triggers update()


play_button.on_clicked(play)
ref_button.on_clicked(set_reference)
reset_button.on_clicked(reset)

update()
plt.show()
