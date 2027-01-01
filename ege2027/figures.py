"""Рисунки и графики для новогоднего варианта ЕГЭ-2027 по биологии."""
import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Circle, Ellipse, FancyBboxPatch, Polygon, Rectangle
import numpy as np

from data import ALLELE_MODEL, REINDEER_O2, SNOWDROP_GROUPS

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "figures")
os.makedirs(OUT, exist_ok=True)

for f in ("P052-Roman.otf", "P052-Bold.otf", "P052-Italic.otf"):
    font_manager.fontManager.addfont(f"/usr/share/fonts/opentype/urw-base35/{f}")
plt.rcParams.update({
    "font.family": "P052",
    "font.size": 12,
    "axes.unicode_minus": False,
    "savefig.dpi": 220,
})

INK = "#1a1a1a"


def label(ax, num, xy, xytext, fs=15):
    ax.annotate(
        str(num), xy=xy, xytext=xytext, fontsize=fs, fontweight="bold",
        ha="center", va="center", color=INK,
        arrowprops=dict(arrowstyle="-", lw=1.1, color=INK, shrinkA=7, shrinkB=0),
    )


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, bbox_inches="tight", pad_inches=0.08, facecolor="white")
    plt.close(fig)
    return path


# ---------------------------------------------------------------- хлоропласт
def chloroplast():
    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    ax.set_xlim(-6.3, 6.3)
    ax.set_ylim(-3.4, 3.4)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.add_patch(Ellipse((0, 0), 11.0, 5.6, fc="#e9f3df", ec=INK, lw=2.0))
    ax.add_patch(Ellipse((0, 0), 10.5, 5.1, fc="#d9ecc6", ec=INK, lw=1.3))
    grana_x = [-3.4, -1.6, 0.3, 2.2, 3.8]
    grana_y = [0.6, -0.9, 0.9, -0.6, 0.5]
    for gx, gy in zip(grana_x, grana_y):
        for k in range(6):
            ax.add_patch(FancyBboxPatch((gx - 0.55, gy - 0.9 + k * 0.3), 1.1, 0.2,
                                        boxstyle="round,pad=0.02,rounding_size=0.1",
                                        fc="#5d9b3c", ec=INK, lw=0.8))
    for (x1, y1), (x2, y2) in zip(zip(grana_x, grana_y), zip(grana_x[1:], grana_y[1:])):
        ax.plot([x1 + 0.5, x2 - 0.5], [y1 - 0.3, y2 - 0.3], color="#5d9b3c", lw=2.2)
        ax.plot([x1 + 0.5, x2 - 0.5], [y1 + 0.3, y2 + 0.3], color="#5d9b3c", lw=2.2)
    t = np.linspace(0, 2 * np.pi, 300)
    r = 0.42 + 0.06 * np.sin(9 * t)
    ax.plot(-1.0 + r * np.cos(t), 1.55 + r * np.sin(t), color=INK, lw=1.4)
    rng = np.random.default_rng(3)
    for _ in range(40):
        x, y = rng.uniform(-4.6, 4.6), rng.uniform(-2.0, 2.0)
        if (x / 4.9) ** 2 + (y / 2.3) ** 2 < 1 and all(abs(x - gx) > 0.8 or abs(y - gy) > 1.1 for gx, gy in zip(grana_x, grana_y)):
            ax.add_patch(Circle((x, y), 0.07, fc=INK, ec=INK))
    ax.add_patch(Ellipse((1.4, -1.8), 1.3, 0.65, fc="white", ec=INK, lw=1.2, hatch="...."))
    for x, y in [(-0.45, -1.75), (-0.2, -1.95), (0.05, -1.7), (-0.3, -2.15), (0.0, -2.2), (-0.6, -2.05)]:
        ax.add_patch(Circle((x, y), 0.09, fc=INK, ec=INK))

    label(ax, 1, (-3.9, 1.97), (-5.6, 3.15))
    label(ax, 2, (3.8, 0.9), (5.4, 2.6))
    label(ax, 3, (-4.2, -0.5), (-5.95, -1.5))
    label(ax, 4, (-0.6, 1.6), (-0.2, 3.15))
    label(ax, 5, (-0.3, -2.15), (-1.3, -3.2))
    label(ax, 6, (1.9, -1.9), (3.6, -3.1))
    return save(fig, "fig05_chloroplast.png")


# ---------------------------------------------------------------- луковица
def bulb():
    fig, ax = plt.subplots(figsize=(4.8, 5.6))
    ax.set_xlim(-4.2, 4.2)
    ax.set_ylim(-3.6, 6.2)
    ax.set_aspect("equal")
    ax.axis("off")

    def scale(w, h, y0=0.0):
        s = np.linspace(0, 1, 200)
        prof = w * np.sin(np.pi * (0.12 + 0.88 * s)) ** 0.9 * (1 - s) ** 0.35 + 0.06 * (1 - s)
        y = y0 + h * s
        return np.concatenate([-prof, prof[::-1]]), np.concatenate([y, y[::-1]])

    x, y = scale(3.0, 5.6)
    ax.fill(x, y, fc="#c9a46a", ec=INK, lw=1.6)
    for w, h, c in [(2.75, 5.2, "#f4ecd2"), (2.3, 4.6, "#efe4c0"), (1.85, 4.0, "#f4ecd2"), (1.4, 3.4, "#efe4c0")]:
        x, y = scale(w, h)
        ax.fill(x, y, fc=c, ec=INK, lw=1.2)
    for w, h, c in [(0.75, 3.0, "#9cc47a"), (0.5, 2.6, "#b9d89c")]:
        x, y = scale(w, h)
        ax.fill(x, y, fc=c, ec=INK, lw=1.0)
    ax.add_patch(Ellipse((0, 1.15), 0.42, 0.75, fc="white", ec=INK, lw=1.0))
    ax.add_patch(Polygon([[-3.0, 0.0], [3.0, 0.0], [2.6, -0.7], [-2.6, -0.7]], closed=True, fc="#b08850", ec=INK, lw=1.4))
    rng = np.random.default_rng(5)
    for x0 in np.linspace(-2.3, 2.3, 9):
        xs = [x0]
        ys = [-0.7]
        for _ in range(12):
            xs.append(xs[-1] + rng.normal(0, 0.12) + x0 * 0.02)
            ys.append(ys[-1] - 0.22)
        ax.plot(xs, ys, color=INK, lw=1.1)

    label(ax, 1, (-2.78, 2.1), (-3.9, 3.2))
    label(ax, 2, (2.15, 1.5), (3.8, 2.7))
    label(ax, 3, (0.1, 1.9), (2.2, 5.6))
    label(ax, 4, (2.4, -0.35), (3.8, -0.35))
    label(ax, 5, (-1.75, -2.4), (-3.5, -2.6))
    return save(fig, "fig09_bulb.png")


# ---------------------------------------------------------------- кожа
def skin():
    fig, ax = plt.subplots(figsize=(7.2, 5.0))
    ax.set_xlim(0, 12)
    ax.set_ylim(-0.3, 8.4)
    ax.set_aspect("equal")
    ax.axis("off")
    x = np.linspace(0.5, 10.0, 400)
    top = 7.5 + 0.08 * np.sin(x * 3)
    ed = 6.7 + 0.25 * np.sin(x * 4)
    dh = 3.2 + 0.1 * np.sin(x * 1.3)
    ax.fill_between(x, 0.3, dh, color="#fbe9b8")
    ax.fill_between(x, dh, ed, color="#f6d3c4")
    ax.fill_between(x, ed, top, color="#e8b49a")
    for yy in (top, ed, dh):
        ax.plot(x, yy, color=INK, lw=1.2)
    ax.plot([0.5, 0.5], [0.3, 7.5], color=INK, lw=1.2)
    ax.plot([10.0, 10.0], [0.3, 7.5], color=INK, lw=1.2)
    ax.plot([0.5, 10.0], [0.3, 0.3], color=INK, lw=1.2)
    rng = np.random.default_rng(1)
    for cx in np.arange(1.0, 9.8, 0.75):
        for cy in np.arange(0.75, 2.9, 0.7):
            ax.add_patch(Circle((cx + rng.uniform(-0.1, 0.1), cy + rng.uniform(-0.08, 0.08)), 0.31, fc="#fff6d8", ec="#a08850", lw=0.8))

    # волос с волосяной сумкой
    hx = 3.4
    ax.add_patch(Polygon([[hx - 0.35, 6.9], [hx + 0.35, 6.9], [hx + 0.3, 3.7], [hx - 0.3, 3.7]], fc="#f2c1ab", ec=INK, lw=1))
    ax.plot([hx, hx + 0.6, hx + 1.3], [3.8, 7.6, 8.3], color="#4b2e1a", lw=3.2, solid_capstyle="round")
    ax.add_patch(Ellipse((hx, 3.7), 0.85, 0.7, fc="#6b4226", ec=INK, lw=1))
    # сальная железа
    for dx, dy in [(0.85, 5.75), (1.15, 5.35), (0.85, 4.95)]:
        ax.add_patch(Circle((hx + dx, dy), 0.32, fc="#fff3a6", ec=INK, lw=1))
    # потовая железа
    sx = 7.2
    tt = np.linspace(0, 6 * np.pi, 300)
    ax.plot(sx + 0.55 * np.cos(tt) * (1 + 0.1 * tt / 6), 4.1 + 0.35 * np.sin(tt) + 0.03 * tt, color=INK, lw=2.6)
    ax.plot([sx + 0.3, sx + 0.3, sx + 0.1, sx + 0.35, sx + 0.25], [4.6, 5.6, 6.4, 7.0, 7.55], color=INK, lw=2.2)
    # сосуд
    vx = np.linspace(0.5, 10, 200)
    vy = 3.6 + 0.15 * np.sin(vx * 1.7)
    ax.plot(vx, vy, color="#b3202a", lw=5.5, solid_capstyle="butt")
    ax.plot(vx, vy, color="#e2525b", lw=3.0, solid_capstyle="butt")

    label(ax, 1, (9.6, 7.15), (11.2, 7.6))
    label(ax, 2, (9.6, 5.2), (11.2, 5.4))
    label(ax, 3, (9.6, 1.6), (11.2, 1.6))
    label(ax, 4, (hx + 1.0, 7.95), (hx - 0.6, 8.25))
    label(ax, 5, (hx + 1.15, 5.35), (5.6, 6.0))
    label(ax, 6, (sx + 0.6, 4.1), (8.7, 4.6))
    label(ax, 7, (1.6, 3.62), (1.3, 5.2))
    return save(fig, "fig13_skin.png")


# ---------------------------------------------------------------- мейоз (задание 24)
def chromosome(ax, cx, cy, length, direction, color, tip_color=None, gap=0.15):
    """Двухроматидная V-образная хромосома в анафазе I: центромера обращена к полюсу,
    каждое плечо образовано двумя параллельными сестринскими хроматидами."""
    sign = 1 if direction == "up" else -1
    for arm in (-1, 1):
        ang = math.radians(-90 * sign + arm * 28)
        ux, uy = math.cos(ang), math.sin(ang)
        nx, ny = -uy, ux
        for k, side in enumerate((-1, 1)):
            x0, y0 = cx + side * gap * nx, cy + side * gap * ny
            x1, y1 = x0 + ux * length, y0 + uy * length
            ax.plot([x0, x1], [y0, y1], color=INK, lw=7.0, solid_capstyle="round", zorder=3)
            ax.plot([x0, x1], [y0, y1], color=color, lw=4.6, solid_capstyle="round", zorder=4)
            if tip_color and arm == 1 and k == 1:
                xm, ym = x0 + ux * length * 0.6, y0 + uy * length * 0.6
                ax.plot([xm, x1], [ym, y1], color=INK, lw=7.0, solid_capstyle="round", zorder=5)
                ax.plot([xm, x1], [ym, y1], color=tip_color, lw=4.6, solid_capstyle="round", zorder=6)
    ax.add_patch(Circle((cx, cy), 0.17, fc=INK, zorder=7))


def meiosis():
    fig, ax = plt.subplots(figsize=(4.6, 5.6))
    ax.set_xlim(-3.6, 3.6)
    ax.set_ylim(-4.6, 4.6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.add_patch(Ellipse((0, 0), 6.4, 8.6, fc="#f7f7f2", ec=INK, lw=2))
    poles = [(0, 3.6), (0, -3.6)]
    for px, py in poles:
        ax.add_patch(Rectangle((px - 0.2, py - 0.06), 0.4, 0.12, fc=INK))
        ax.add_patch(Rectangle((px - 0.06, py - 0.2), 0.12, 0.4, fc=INK))
        for a in np.linspace(-60, 60, 7):
            ax.plot([px + 0.3 * math.sin(math.radians(a)), px + 0.75 * math.sin(math.radians(a))],
                    [py + (0.3 if py > 0 else -0.3) * math.cos(math.radians(a)), py + (0.75 if py > 0 else -0.75) * math.cos(math.radians(a))],
                    color="#777", lw=0.8)
    DARK, LIGHT = "#4a4a4a", "#ffffff"
    up = [(-0.95, 1.9, 1.35, DARK, LIGHT), (1.0, 1.9, 0.8, LIGHT, None)]
    down = [(-0.95, -1.9, 1.35, LIGHT, DARK), (1.0, -1.9, 0.8, DARK, None)]
    for (cx, cy, L, col, tip), d in [(c, "up") for c in up] + [(c, "down") for c in down]:
        py = 3.6 if d == "up" else -3.6
        ax.plot([cx, 0], [cy, py], color="#888", lw=1.0, zorder=1)
        chromosome(ax, cx, cy, L, d, col, tip)
    for x in np.linspace(-2.8, 2.8, 15):
        ax.plot([x, x + 0.18], [0, 0], color="#aaa", lw=1)
    return save(fig, "fig24_meiosis.png")


# ---------------------------------------------------------------- графики
def reindeer_graph():
    t, o2 = zip(*REINDEER_O2)
    fig, ax = plt.subplots(figsize=(6.6, 4.0))
    ax.plot(t, o2, "-o", color=INK, lw=2, ms=6, mfc="white", mew=1.8)
    ax.set_xlabel("Температура воздуха, °C")
    ax.set_ylabel("Потребление кислорода,\n% от уровня при 0 °C")
    ax.set_xticks(list(range(-60, 11, 10)))
    ax.set_xticklabels([str(v).replace("-", "−") for v in range(-60, 11, 10)])
    ax.set_yticks(range(80, 201, 20))
    ax.set_ylim(80, 200)
    ax.set_xlim(-63, 13)
    ax.grid(True, color="#bbb", lw=0.6)
    ax.set_title("Потребление кислорода северным оленем\n(данные условные)", fontsize=12)
    return save(fig, "fig21_reindeer_o2.png")


def snowdrop_chart():
    weeks = [g[0] for g in SNOWDROP_GROUPS]
    spr = [g[1] for g in SNOWDROP_GROUPS]
    flw = [g[2] for g in SNOWDROP_GROUPS]
    x = np.arange(len(weeks))
    fig, ax = plt.subplots(figsize=(6.6, 3.9))
    b1 = ax.bar(x - 0.19, spr, 0.36, color="#cfe2f3", ec=INK, label="Число проросших луковиц")
    b2 = ax.bar(x + 0.19, flw, 0.36, color="#5b7fa6", ec=INK, hatch="//", label="Число зацветших растений")
    for bars in (b1, b2):
        for b in bars:
            ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 1, str(int(b.get_height())), ha="center", va="bottom", fontsize=11)
    ax.set_xticks(x)
    ax.set_xticklabels([f"{w} нед." for w in weeks])
    ax.set_xlabel("Продолжительность выдерживания луковиц при +5 °C")
    ax.set_ylabel("Число растений, шт.")
    ax.set_ylim(0, 70)
    ax.axhline(60, color="#888", ls="--", lw=1)
    ax.text(-0.45, 61.2, "высажено в каждой группе: 60 луковиц", fontsize=10, color="#444")
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, 0.86), fontsize=10, frameon=False)
    ax.set_title("Результаты опыта с подснежниками (данные условные)", fontsize=12)
    return save(fig, "fig22_snowdrop.png")


def allele_graph():
    s, q0, n = ALLELE_MODEL["s"], ALLELE_MODEL["q0"], ALLELE_MODEL["generations"]
    q = [q0]
    for _ in range(n):
        qq = q[-1]
        q.append(((1 - qq) * qq * (1 - s) + qq * qq) / (1 - s * (1 - qq * qq)))
    gen = ALLELE_MODEL["read_generation"]
    fig, ax = plt.subplots(figsize=(6.6, 4.0))
    ax.plot(range(n + 1), q, color=INK, lw=2.2)
    ax.plot(range(0, n + 1, 5), q[::5], "o", color=INK, mfc="white", mew=1.6, ms=6)
    ax.plot([gen, gen], [0, q[gen]], ls="--", color="#666", lw=1)
    ax.plot([0, gen], [q[gen], q[gen]], ls="--", color="#666", lw=1)
    ax.annotate(f"{q[gen]:.2f}".replace(".", ","), (gen, q[gen]), xytext=(gen - 9, q[gen] + 0.12), fontsize=12,
                arrowprops=dict(arrowstyle="->", color=INK))
    ax.set_xlim(0, n)
    ax.set_ylim(0, 1)
    ax.set_xticks(range(0, n + 1, 5))
    ax.set_yticks(np.arange(0, 1.01, 0.1))
    ax.set_yticklabels([f"{v:.1f}".replace(".", ",") for v in np.arange(0, 1.01, 0.1)])
    ax.grid(True, color="#ccc", lw=0.6)
    ax.set_xlabel("Поколения после сокращения продолжительности снежного покрова")
    ax.set_ylabel("Частота аллеля a")
    ax.set_title("Изменение частоты аллеля бурой зимней окраски a\n(данные условные)", fontsize=12)
    return save(fig, "fig26_allele.png")


# ---------------------------------------------------------------- брендинг
def snowflake():
    fig, ax = plt.subplots(figsize=(1.2, 1.2))
    ax.set_xlim(-1.1, 1.1)
    ax.set_ylim(-1.1, 1.1)
    ax.set_aspect("equal")
    ax.axis("off")
    col = "#2f6fa8"
    for k in range(6):
        a = math.radians(90 + 60 * k)
        ax.plot([0, math.cos(a)], [0, math.sin(a)], color=col, lw=3, solid_capstyle="round")
        for r, l in ((0.45, 0.3), (0.7, 0.22)):
            bx, by = r * math.cos(a), r * math.sin(a)
            for d in (-1, 1):
                b = a + d * math.radians(45)
                ax.plot([bx, bx + l * math.cos(b)], [by, by + l * math.sin(b)], color=col, lw=2.4, solid_capstyle="round")
    ax.add_patch(Circle((0, 0), 0.12, fc=col))
    fig.savefig(os.path.join(OUT, "snowflake.png"), dpi=300, transparent=True, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


def logo():
    fig, ax = plt.subplots(figsize=(3.4, 1.0))
    ax.set_xlim(0, 3.4)
    ax.set_ylim(0, 1)
    ax.set_aspect("equal")
    ax.axis("off")
    t = np.linspace(0, 2 * np.pi, 300)
    cx, cy = 0.5, 0.5
    x = cx + 0.42 * np.cos(t)
    y = cy + 0.2 * np.sin(t) * (1 + 0.25 * np.cos(t)) - 0.04 * np.cos(2 * t)
    col = "#2e8b57"
    ax.fill(x, y, fc="#dff2e6", ec=col, lw=1.6)
    for k in range(0, 300, 9):
        nx, ny = x[k] - cx, y[k] - cy
        nrm = math.hypot(nx, ny)
        ax.plot([x[k], x[k] + 0.07 * nx / nrm], [y[k], y[k] + 0.07 * ny / nrm], color=col, lw=0.8)
    ax.add_patch(Ellipse((0.52, 0.5), 0.2, 0.12, fc="#7fbf94", ec=col, lw=1))
    for vx in (0.22, 0.8):
        ax.add_patch(Circle((vx, 0.52), 0.04, fc="white", ec=col, lw=1))
        for a in range(0, 360, 60):
            ax.plot([vx, vx + 0.08 * math.cos(math.radians(a))], [0.52, 0.52 + 0.08 * math.sin(math.radians(a))], color=col, lw=0.7)
    ax.plot([0.45, 0.6, 0.66], [0.38, 0.4, 0.47], color=col, lw=1.2)
    ax.text(1.02, 0.5, "lizchenbio", fontsize=19, color=col, va="center", ha="left", fontweight="bold")
    fig.savefig(os.path.join(OUT, "logo.png"), dpi=300, transparent=True, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


def build_all():
    chloroplast()
    bulb()
    skin()
    meiosis()
    reindeer_graph()
    snowdrop_chart()
    allele_graph()
    snowflake()
    logo()


if __name__ == "__main__":
    build_all()
    print("figures ok")
