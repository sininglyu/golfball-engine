import time
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.widgets import Slider, Button, RadioButtons
from Ball import Ball, METERS_TO_YARDS
from trackman import TRACKMAN

# Interactive shot lab: drag the sliders and the flight redraws.
# Run with:  python3.14 sliders.py

DT = 0.005   # 5x faster than the default 0.001, carry changes by only ~0.1 yd

# fixed view limits in yards, so the plots don't jump around while dragging
MAX_DISTANCE, MAX_HEIGHT, MAX_OFFLINE = 350, 60, 60

# (label, min, max, start, step, unit)
SLIDERS = {
    "speed":  ("Ball speed",  80,   200,  175,  1,     "mph"),
    "launch": ("Launch",      0,    30,   12,   0.5,   "°"),
    "spin":   ("Spin",        0,    10000, 2500, 50,   "rpm"),
    "axis":   ("Spin axis",   -30,  30,   0,    1,     "°"),
    "aim":    ("Aim",         -10,  10,   0,    0.5,   "°"),
    "drag":   ("Drag coeff.", 0.15, 0.35, 0.20, 0.005, ""),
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


fig = plt.figure(figsize=(12, 8))

# ---------- 2D views: side + top-down ----------
side = fig.add_axes([0.06, 0.52, 0.42, 0.42])   # [left, bottom, width, height]
top = fig.add_axes([0.55, 0.52, 0.42, 0.42])

side.set_title("Side view")
side.set_xlim(0, MAX_DISTANCE); side.set_ylim(0, MAX_HEIGHT)
side.set_xlabel("distance (yd)"); side.set_ylabel("height (yd)")
side.axhline(0, color="green", lw=2)

top.set_title("Top-down view")
top.set_xlim(0, MAX_DISTANCE); top.set_ylim(-MAX_OFFLINE, MAX_OFFLINE)
top.set_xlabel("distance (yd)"); top.set_ylabel("offline (yd)  ← left | right →")
top.axhline(0, color="k", ls="--", lw=0.8, alpha=0.5)   # target line

ref_side, = side.plot([], [], color="gray", alpha=0.5, lw=1.5, label="reference")
ref_top, = top.plot([], [], color="gray", alpha=0.5, lw=1.5)
cur_side, = side.plot([], [], color="C0", lw=2, label="current")
cur_top, = top.plot([], [], color="C0", lw=2)
land_top, = top.plot([], [], "o", color="C0", ms=6)     # landing spot
ball_side, = side.plot([], [], "o", color="C0", ms=8)   # moving ball during playback
ball_top, = top.plot([], [], "o", color="C0", ms=8)

# ---------- 3D view (hidden until toggled) ----------
# Ball uses y = up, z = sideways; matplotlib 3D treats the third axis as up,
# so everything is drawn as (downrange, offline, height).
ax3d = fig.add_axes([0.0, 0.49, 1.0, 0.51], projection="3d")


def default_camera():
    """starting 3D view; also used by the Reset camera button"""
    ax3d.set_xlim(0, MAX_DISTANCE)
    ax3d.set_ylim(MAX_OFFLINE, -MAX_OFFLINE)    # flipped: right of target shows on the right
    ax3d.set_zlim(0, MAX_HEIGHT)
    ax3d.set_box_aspect((2.2, 1, 0.6), zoom=1.5)   # stretched so the curve is visible
    ax3d.view_init(elev=18, azim=215)            # behind and above the golfer


default_camera()
ax3d.set_xlabel("downrange (yd)"); ax3d.set_ylabel("offline (yd)"); ax3d.set_zlabel("height (yd)")
gx, gy = np.meshgrid([0, MAX_DISTANCE], [-MAX_OFFLINE, MAX_OFFLINE])
ax3d.plot_surface(gx, gy, np.zeros_like(gx), color="green", alpha=0.08)   # ground
ax3d.plot([0, MAX_DISTANCE], [0, 0], [0, 0], "k--", lw=0.8, alpha=0.5)   # target line
ref_3d, = ax3d.plot([], [], [], color="gray", alpha=0.5, lw=1.5, label="reference")
cur_3d, = ax3d.plot([], [], [], color="C0", lw=2, label="current")
shadow_3d, = ax3d.plot([], [], [], color="C0", lw=1, alpha=0.3)   # path on the ground
land_3d, = ax3d.plot([], [], [], "o", color="C0", ms=6)
ball_3d, = ax3d.plot([], [], [], "o", color="C0", ms=8)
ax3d.set_visible(False)

clock = fig.text(0.97, 0.965, "", ha="right")    # shared by both modes
results = fig.text(0.5, 0.435, "", ha="center", fontsize=12, family="monospace")
ref_results = fig.text(0.5, 0.405, "", ha="center", fontsize=10,
                       family="monospace", color="gray")
tm_results = fig.text(0.5, 0.375, "", ha="center", fontsize=10,
                      family="monospace", color="C3")

# TrackMan target: an X at its carry distance and a dashed line at its apex height
tm_side_carry, = side.plot([], [], "x", color="C3", ms=10, mew=2.5, label="TrackMan")
tm_side_apex = side.axhline(np.nan, color="C3", ls=":", lw=1)
tm_top_carry, = top.plot([], [], "x", color="C3", ms=10, mew=2.5)
tm_3d_carry, = ax3d.plot([], [], [], "x", color="C3", ms=10, mew=2.5, label="TrackMan")
side.legend(loc="upper left")
ax3d.legend(loc="upper left")

# ---------- sliders ----------
sliders = {}
for row, (key, (label, lo, hi, start, step, unit)) in enumerate(SLIDERS.items()):
    ax = fig.add_axes([0.15, 0.31 - row * 0.045, 0.42, 0.03])
    s = Slider(ax, label, lo, hi, valinit=start, valstep=step)
    s.valtext.set_text(f"{start:g} {unit}")
    sliders[key] = s


def current_values():
    return {key: s.val for key, s in sliders.items()}


def summary(ball):
    return (f"Carry {ball.carry_yards:5.1f} yd | Offline {ball.offline_yards:+5.1f} yd | "
            f"Apex {ball.apex_yards:4.1f} yd | Land {ball.land_angle:2.0f}° | "
            f"Time {ball.flight_time:4.2f} s")


# ---------- drawing helpers (always update both 2D and 3D) ----------
# the latest simulated shot, used by the Play button
shot = {}


def draw_path(n):
    """draw the first n points of the current shot"""
    xs, ys, zs = shot["xs"][:n], shot["ys"][:n], shot["zs"][:n]
    cur_side.set_data(xs, ys)
    cur_top.set_data(xs, zs)
    cur_3d.set_data_3d(xs, zs, ys)
    shadow_3d.set_data_3d(xs, zs, np.zeros_like(xs))


def draw_ball(i):
    """moving ball at point i, or hide it with i=None"""
    if i is None:
        for dot in (ball_side, ball_top):
            dot.set_data([], [])
        ball_3d.set_data_3d([], [], [])
        return
    x, y, z = shot["xs"][i], shot["ys"][i], shot["zs"][i]
    ball_side.set_data([x], [y])
    ball_top.set_data([x], [z])
    ball_3d.set_data_3d([x], [z], [y])


def draw_landing(show):
    if show:
        x, z = shot["xs"][-1], shot["zs"][-1]
        land_top.set_data([x], [z])
        land_3d.set_data_3d([x], [z], [0])
    else:
        land_top.set_data([], [])
        land_3d.set_data_3d([], [], [])


def show_full_path():
    draw_path(len(shot["xs"]))
    draw_ball(None)
    draw_landing(True)
    clock.set_text("")


def update(_=None):
    stop_playback()                                # moving a slider cancels playback
    ball, xs, ys, zs = fly(current_values())
    shot.update(xs=xs, ys=ys, zs=zs, ts=np.array(ball.ts))
    show_full_path()
    results.set_text(summary(ball))
    show_trackman(ball)
    for key, s in sliders.items():                 # show units next to values
        s.valtext.set_text(f"{s.val:g} {SLIDERS[key][5]}")
    fig.canvas.draw_idle()


for s in sliders.values():
    s.on_changed(update)

# ---------- TrackMan comparison ----------
trackman = {"club": None}


def show_trackman(ball):
    """compare the simulated shot with the selected club's TrackMan average"""
    club = trackman["club"]
    if club is None:
        tm_results.set_text("")
        return
    tm = TRACKMAN[club]
    matches = (sliders["speed"].val == tm["speed"] and sliders["launch"].val == tm["launch"]
               and sliders["spin"].val == tm["spin"])
    note = "" if matches else "  (launch edited)"
    tm_results.set_text(
        f"TrackMan {club}: Carry {tm['carry']} ({ball.carry_yards - tm['carry']:+.0f}) | "
        f"Apex {tm['apex']} ({ball.apex_yards - tm['apex']:+.0f}) | "
        f"Launch {tm['launch']:g}° ({sliders['launch'].val - tm['launch']:+.1f}°)" + note)


def pick_club(label):
    if label == "Off":
        trackman["club"] = None
        tm_side_carry.set_data([], [])
        tm_side_apex.set_ydata([np.nan, np.nan])
        tm_top_carry.set_data([], [])
        tm_3d_carry.set_data_3d([], [], [])
        update()
        return
    tm = TRACKMAN[label]
    trackman["club"] = label
    tm_side_carry.set_data([tm["carry"]], [0])
    tm_side_apex.set_ydata([tm["apex"], tm["apex"]])
    tm_top_carry.set_data([tm["carry"]], [0])
    tm_3d_carry.set_data_3d([tm["carry"]], [0], [0])
    # load the club's launch conditions (straight shot, default drag)
    for key, value in (("speed", tm["speed"]), ("launch", tm["launch"]), ("spin", tm["spin"]),
                       ("axis", 0), ("aim", 0), ("drag", SLIDERS["drag"][3])):
        sliders[key].set_val(value)                # each change re-runs update()
    update()


club_picker = RadioButtons(fig.add_axes([0.685, 0.03, 0.115, 0.30]),
                           ["Off"] + list(TRACKMAN), active=0)
club_picker.ax.set_title("TrackMan", fontsize=10)
for text in club_picker.labels:
    text.set_fontsize(8)
club_picker.on_clicked(pick_club)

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
    ts = shot["ts"]
    i = min(np.searchsorted(ts, t), len(ts) - 1)

    draw_path(i + 1)
    draw_ball(i)
    clock.set_text(f"t = {min(t, ts[-1]):.2f} s")

    if i == len(ts) - 1:                           # landed
        stop_playback()
        show_full_path()
    fig.canvas.draw_idle()


timer.add_callback(tick)


def play(_):
    stop_playback()
    draw_landing(False)
    playback["start"] = time.perf_counter()
    timer.start()


# ---------- buttons ----------
play_button = Button(fig.add_axes([0.82, 0.32, 0.13, 0.05]), "▶ Play")
ref_button = Button(fig.add_axes([0.82, 0.25, 0.063, 0.05]), "Set ref")
clear_ref_button = Button(fig.add_axes([0.887, 0.25, 0.063, 0.05]), "Clear ref")
reset_button = Button(fig.add_axes([0.82, 0.18, 0.13, 0.05]), "Reset")
view_button = Button(fig.add_axes([0.82, 0.11, 0.13, 0.05]), "3D view")
camera_button = Button(fig.add_axes([0.82, 0.04, 0.13, 0.05]), "Reset camera")
camera_button.ax.set_visible(False)              # only shown in 3D mode


def set_reference(_):
    ball, xs, ys, zs = fly(current_values())
    ref_side.set_data(xs, ys)
    ref_top.set_data(xs, zs)
    ref_3d.set_data_3d(xs, zs, ys)
    ref_results.set_text("reference: " + summary(ball))
    fig.canvas.draw_idle()


def clear_reference(_):
    ref_side.set_data([], [])
    ref_top.set_data([], [])
    ref_3d.set_data_3d([], [], [])
    ref_results.set_text("")
    fig.canvas.draw_idle()


def reset(_):
    for s in sliders.values():
        s.reset()   # each reset triggers update()


def toggle_view(_):
    three_d = not ax3d.get_visible()
    ax3d.set_visible(three_d)
    side.set_visible(not three_d)
    top.set_visible(not three_d)
    camera_button.ax.set_visible(three_d)
    view_button.label.set_text("2D view" if three_d else "3D view")
    fig.canvas.draw_idle()


def reset_camera(_):
    default_camera()
    fig.canvas.draw_idle()


play_button.on_clicked(play)
ref_button.on_clicked(set_reference)
clear_ref_button.on_clicked(clear_reference)
reset_button.on_clicked(reset)
view_button.on_clicked(toggle_view)
camera_button.on_clicked(reset_camera)

update()
plt.show()
