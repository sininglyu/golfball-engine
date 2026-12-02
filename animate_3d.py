import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FuncAnimation
from Ball import Ball, METERS_TO_YARDS

# Same macOS timer fix as animate.py: keep the timer alive after it finishes.
_timers = []


def animate_3d(shots, fps=30, speed=1.0, rotate=True, save=None):
    """
    shots:  dict of {name: Ball}, already simulated
    speed:  playback speed (0.5 = slow motion)
    rotate: slowly swing the camera around during the flight
    save:   filename like "flight3d.gif" to also save the animation

    Ball uses y = up and z = sideways, but matplotlib's 3D plots treat the
    third axis as up, so everything is drawn as (downrange, sideways, height).
    """
    fig = plt.figure(figsize=(10, 7))
    ax = fig.add_subplot(projection="3d")

    # fixed limits from every shot, in yards
    to_yd = lambda values: np.array(values) * METERS_TO_YARDS
    max_x = max(to_yd(b.xs).max() for b in shots.values()) * 1.05
    max_h = max(to_yd(b.ys).max() for b in shots.values()) * 1.15
    max_side = max(max(np.abs(to_yd(b.zs)).max() for b in shots.values()), 25) * 1.2

    ax.set_xlim(0, max_x)
    # flipped so +offline (right of target) shows on the right when viewed from behind
    ax.set_ylim(max_side, -max_side)
    ax.set_zlim(0, max_h)
    # stretched sideways and up so the curve is visible (true scale is a thin sliver)
    ax.set_box_aspect((2.2, 1, 0.6), zoom=1.25)
    ax.set_xlabel("downrange (yd)")
    ax.set_ylabel("offline (yd)")
    ax.set_zlabel("height (yd)")

    # ground: a green fairway strip and the target line
    gx, gy = np.meshgrid([0, max_x], [-max_side, max_side])
    ax.plot_surface(gx, gy, np.zeros_like(gx), color="green", alpha=0.08)
    ax.plot([0, max_x], [0, 0], [0, 0], "k--", lw=0.8, alpha=0.5)

    tracks = []
    for i, (name, b) in enumerate(shots.items()):
        color = f"C{i}"
        xs, hs, ss = to_yd(b.xs), to_yd(b.ys), to_yd(b.zs)   # downrange, height, side
        ax.plot(xs, ss, hs, ":", color=color, alpha=0.25)    # faint full path
        trail, = ax.plot([], [], [], color=color, lw=2,
                         label=f"{name}: {b.carry_yards:.0f} yd, {b.offline_yards:+.0f} offline")
        shadow, = ax.plot([], [], [], color=color, lw=1, alpha=0.35)   # path on the ground
        dot, = ax.plot([], [], [], "o", color=color, ms=7)
        tracks.append((xs, hs, ss, np.array(b.ts), trail, shadow, dot))

    fig.legend(loc="upper center", ncol=len(shots), frameon=False)
    clock = fig.text(0.03, 0.04, "")
    fig.subplots_adjust(left=0, right=1, bottom=0, top=1)

    longest = max(b.ts[-1] for b in shots.values())
    n_frames = int(longest / speed * fps) + fps   # +1 s pause at the end

    def update(frame):
        t = min(frame * speed / fps, longest)
        for xs, hs, ss, ts, trail, shadow, dot in tracks:
            i = min(np.searchsorted(ts, t), len(ts) - 1)
            trail.set_data_3d(xs[:i + 1], ss[:i + 1], hs[:i + 1])
            shadow.set_data_3d(xs[:i + 1], ss[:i + 1], np.zeros(i + 1))
            dot.set_data_3d([xs[i]], [ss[i]], [hs[i]])
        clock.set_text(f"t = {t:.2f} s")
        if rotate:
            # start behind the golfer, swing around toward a side view
            ax.view_init(elev=22 - 8 * frame / n_frames, azim=195 + 55 * frame / n_frames)

    ax.view_init(elev=22, azim=195)
    # blit doesn't work with 3D axes, so the whole figure redraws each frame
    anim = FuncAnimation(fig, update, frames=n_frames, interval=1000 / fps,
                         blit=False, repeat=False)
    _timers.append(anim.event_source)
    if save:
        anim.save(save, writer="pillow", fps=fps)
    plt.show()
    return anim


if __name__ == "__main__":
    shots = {
        "straight": Ball(175, 12, spin_rpm=2500),
        "draw":     Ball(175, 12, spin_rpm=2500, aim_deg=3, spin_axis_deg=-15),
        "slice":    Ball(175, 12, spin_rpm=2500, aim_deg=-2, spin_axis_deg=25),
    }
    for name, ball in shots.items():
        ball.simulate()
        print(f"{name:9} carry {ball.carry_yards:5.0f} yd  offline {ball.offline_yards:+5.0f} yd  "
              f"apex {ball.apex_yards:4.1f} yd  time {ball.flight_time:.2f} s")
    animate_3d(shots)
