"""Calm grounds, one per screen: a flat dark teal wash, crimson past the divider, black scraped paint only where nothing is written."""
import sys
import cv2
import numpy as np
from paint import OUT, hexc, noise, norm, put, sm, stamps

TEAL = ["#203f43", "#28494d", "#305458", "#3b6367"]
RED = ["#1f0b0a", "#2e110f", "#3d1713", "#51211b"]


def calm(name, w, h, seed, split=.7, corners=((0, 1, .34),), teal=TEAL, red=RED, soft=.035, light=1.0, q=58, slope=0.0):
    """corners = [(u, v, radius)]: the only places where the paint is scraped back to black"""
    R = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u, v = xx / w, yy / h
    f = np.clip(norm(noise(R, h, w, w * .45, 3, .45)) * .75 + norm(noise(R, h, w, w * .12, 3)) * .25, 0, 1) * 2.999
    i, t = f.astype(int), (f % 1)[..., None]
    ramp = lambda P: (lambda A: A[i] * (1 - t) + A[np.minimum(i + 1, 3)] * t)(np.stack([hexc(c) for c in P]))
    edge = u + slope * (v - .5) + (norm(noise(R, h, w, 90, 4, .6)) - .5) * soft * 2
    k = sm(edge, split - soft * .5, split + soft * .5)[..., None]
    img = ramp(teal) * (1 - k) + ramp(red) * k
    tools, flow = stamps(R), noise(R, h, w, w * .3, 2) * 360
    for _ in range(int(w * h / 1500)):                               # tone-on-tone knife marks: you feel the paint, you do not read it
        x, y = R.random() * w, R.random() * h
        X, Y = int(min(x, w - 1)), int(min(y, h - 1))
        put(img, tools[int(R.integers(len(tools)))], x, y, float(flow[Y, X] + R.normal(0, 22)), float(R.uniform(.25, .95)), img[Y, X] * float(R.choice([.84, .92, 1.07, 1.13])), float(R.uniform(.25, .6)))
    fine, chip = norm(noise(R, h, w, 30, 5, .72)), noise(R, h, w, 9, 3, .6)      # old plaster: fine mottling and a few chips
    img *= (1 + (fine - .5) * .22 - .16 * sm(chip, np.quantile(chip, .955), np.quantile(chip, .985)) + .10 * sm(-chip, np.quantile(-chip, .97), np.quantile(-chip, .99)))[..., None]
    for _ in range(int(w * h / 52000)):
        x, y, a, l = R.random() * w, R.random() * h, R.random() * 6.28, R.uniform(30, 170)
        L = np.zeros((h, w), np.float32)
        cv2.line(L, (int(x), int(y)), (int(x + np.cos(a) * l), int(y + np.sin(a) * l)), 1.0, 1, cv2.LINE_AA)
        img *= (1 - L * .4)[..., None]
    dark = np.zeros((h, w), np.float32)
    for cu, cv_, r in corners:
        d = np.hypot((u - cu) * w, (v - cv_) * h) / (r * w)
        dark = np.maximum(dark, 1 - d)
    m = sm(dark + (norm(noise(R, h, w, 90, 5, .68)) - .5) * .62, .16, .34) * sm(dark, .02, .16)
    ys, xs = np.where((m > .10) & (m < .96))
    img = img * (1 - m[..., None] * .92) + np.array([5, 9, 10], np.float32) * m[..., None] * .92
    for _ in range(int(len(ys) / 70)):                              # ragged rim of the scraped corner
        j = int(R.integers(len(ys)))
        X, Y = xs[j], ys[j]
        c = np.array([5, 9, 10], np.float32) if R.random() < .62 else (ramp(teal)[Y, X] if u[Y, X] < split else ramp(red)[Y, X]) * float(R.uniform(.7, 1.05))
        put(img, tools[int(R.integers(len(tools)))], X + R.normal(0, 8), Y + R.normal(0, 8), float(flow[Y, X] + R.normal(0, 24)), float(R.choice([.12, .2, .3, .46], p=[.42, .32, .18, .08])), c, float(R.uniform(.45, .95)))
    img = img + (noise(R, h, w, 3, 2) - .5)[..., None] * 7
    vg = 1 - .26 * np.clip(((u - .5) ** 2 * 1.4 + (v - .5) ** 2 * 1.6) * 1.9, 0, 1)
    img = np.clip(img * vg[..., None] * light, 0, 255).astype(np.uint8)
    p = OUT / f"{name}.webp"
    cv2.imwrite(str(p), img[..., ::-1], [cv2.IMWRITE_WEBP_QUALITY, q])
    print(name, w, h, p.stat().st_size // 1024, "KB")


JOBS = dict(
    head=dict(w=1000, h=690, seed=5, split=.80, corners=((0, .0, .16), (.02, .93, .30), (1, 1, .22)), teal=["#3b686b", "#467779", "#548989", "#669a98"], red=["#35100e", "#4a1814", "#61211b", "#7b2d24"], soft=.09, slope=-.25),
    journal=dict(w=1000, h=520, seed=11, split=.66, corners=((0, .62, .10), (1, 0, .14)), soft=.05),
    quests=dict(w=1000, h=1090, seed=23, split=.668, corners=((0, 1, .15), (1, .12, .10), (1, 1, .20)), soft=.02),
    side=dict(w=1000, h=530, seed=27, split=1.2, corners=((0, 1, .10), (1, 0, .12), (1, 1, .18)), soft=.03),
    arch=dict(w=1000, h=570, seed=31, split=.50, corners=((0, 1, .14), (1, 1, .20), (1, .1, .12)), soft=.03),
    cal=dict(w=1000, h=812, seed=43, split=1.2, corners=((0, .74, .12), (0, 1, .2), (1, 1, .2)), soft=.03),
    foot=dict(w=1000, h=180, seed=52, split=.80, corners=((0, 1, .12), (1, 0, .12)), soft=.05))
if __name__ == "__main__":
    for n in sys.argv[1:] or JOBS:
        calm(n, **JOBS[n])
