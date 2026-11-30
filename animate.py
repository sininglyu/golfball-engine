import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FuncAnimation
from Ball import METERS_TO_YARDS, MPH_TO_MS

# Animation timers we hold onto. On the macOS backend, when an animation with
# repeat=False finishes, matplotlib drops its only reference to the timer while
# the native timer is still scheduled, so the timer gets freed and the next tick
# crashes ("'TimerMac' object has no attribute 'callbacks'"). Keeping a
# reference here lets the timer stop itself cleanly instead.
# Written by Claude Opus 5.5
_timers = []


def animate(shots, side_by_side=True, fps=30, speed=1.0, save=None):
    """
    shots:        dict of {name: Ball}, already simulated
    side_by_side: True = one panel per shot, False = all shots on one plot
    speed:        playback speed (0.5 = slow motion)
    save:         filename like "flight.gif" to also save the animation
    """
    names = list(shots)
    n = len(names)

    if side_by_side:
        fig, axes = plt.subplots(1, n, figsize=(5 * n, 4), sharex=True, sharey=True)
        axes = list(np.atleast_1d(axes))
    else:
        fig, ax = plt.subplots(figsize=(10, 4))
        axes = [ax] * n

    # same fixed limits on every panel so shots are comparable
    max_x = max(b.xs[-1] for b in shots.values()) * METERS_TO_YARDS
    max_y = max(max(b.ys) for b in shots.values()) * METERS_TO_YARDS
    for ax in axes:
        ax.set_xlim(0, max_x * 1.05)
        ax.set_ylim(0, max_y * 1.25)
        ax.axhline(0, color="green", lw=2)
        ax.set_xlabel("distance (yd)")
    axes[0].set_ylabel("height (yd)")

    tracks = []
    for i, (ax, name) in enumerate(zip(axes, names)):
        b = shots[name]
        xs = np.array(b.xs) * METERS_TO_YARDS
        ys = np.array(b.ys) * METERS_TO_YARDS
        ts = np.array(b.ts)
        # speed at each point, from how fast the position changes
        mph = np.hypot(np.gradient(b.xs, b.ts), np.gradient(b.ys, b.ts)) / MPH_TO_MS

        color = f"C{i}"
        ax.plot(xs, ys, ":", color=color, alpha=0.25)          # faint full path
        trail, = ax.plot([], [], color=color, lw=1.5, label=name)
        dot, = ax.plot([], [], "o", color=color, ms=7)
        # one line per shot, stacked, when everything shares one plot
        y_text = 0.95 if side_by_side else 0.95 - 0.07 * i
        info = ax.text(0.98, y_text, "", transform=ax.transAxes,
                       ha="right", va="top", fontsize=9, color=color)
        if side_by_side:
            ax.set_title(name)
        tracks.append((name, xs, ys, ts, mph, trail, dot, info))

    clock = axes[0].text(0.02, 0.95, "", transform=axes[0].transAxes, va="top")

    longest = max(b.ts[-1] for b in shots.values())
    n_frames = int(longest / speed * fps) + fps   # +1 s pause at the end

    def update(frame):
        t = min(frame * speed / fps, longest)
        artists = [clock]
        for name, xs, ys, ts, mph, trail, dot, info in tracks:
            i = min(np.searchsorted(ts, t), len(ts) - 1)   # point closest to time t
            trail.set_data(xs[:i + 1], ys[:i + 1])
            dot.set_data([xs[i]], [ys[i]])
            landed = i == len(ts) - 1
            if side_by_side:
                info.set_text(f"carry {xs[-1]:.0f} yd\napex {ys.max():.1f} yd\n{ts[-1]:.2f} s"
                              if landed else f"height {ys[i]:.1f} yd\n{mph[i]:.0f} mph")
            else:
                info.set_text(f"{name}: carry {xs[-1]:.0f} yd, apex {ys.max():.1f} yd"
                              if landed else f"{name}: {ys[i]:.1f} yd high, {mph[i]:.0f} mph")
            artists += [trail, dot, info]
        #clock.set_text(f"t = {t:.2f} s")
        return artists

    anim = FuncAnimation(fig, update, frames=n_frames, interval=1000 / fps,
                         blit=True, repeat=False)
    _timers.append(anim.event_source)
    fig.tight_layout()
    if save:
        anim.save(save, writer="pillow", fps=fps)
    plt.show()
    return anim
