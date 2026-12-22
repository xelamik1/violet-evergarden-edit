"""Camera move for the 45-frame, 15 fps shot. move(i) -> (right, up) slide of the camera in picture heights, and roll in degrees; (0, 0) is the default aura view.
0-15 swing in from the skirt on a sharp "in" graph; by frame 15 sideways and upwards have slowed to the same gentle speed, and both keep easing off together from there (GLIDE). 37-44 swipe right on a steep "out" graph: barely moving at first, fastest on the last frame.
A handheld sway runs under all of it, first frame to last."""
import math
N = 45; IN_END = 15; OUT_START = 37; OUT_POW = 6.0; GLIDE = .25; GLIDE_T = 8.; START = (-1.52, -.80); END = (1.60, 0.0)      # START: skirt in the lower right corner, as in the user's screenshot      # GLIDE: part of the swing in, equal both ways, that fades out slowly instead of ending
def graph(t, x1=.10, y1=.80, x2=.32, y2=1.0):      # the user's graph, sharper; it lands at rest instead of at a crawl, so no stop is felt
    if t <= 0: return 0.
    if t >= 1: return 1.
    a, b = 0., 1.
    for _ in range(40):
        s = (a + b) / 2; x = 3 * s * (1 - s) ** 2 * x1 + 3 * s * s * (1 - s) * x2 + s ** 3; a, b = (s, b) if x < t else (a, s)
    return 3 * s * (1 - s) ** 2 * y1 + 3 * s * s * (1 - s) * y2 + s ** 3
def sway(t):      # one slow, wide drift (a full cycle takes about 5.5 s) that turns round while she is on screen, so it reads as a sway; no quick wobble
    w = lambda f, p: math.sin(2 * math.pi * f * t + p)
    return .055 * w(.18, -.32), .040 * w(.18, -.10), 1.1 * w(.18, -.20)
def move(i):
    g = GLIDE * math.exp(-i / GLIDE_T); k = 1 - graph(i / IN_END); o = max((i - OUT_START) / (N - 1 - OUT_START), 0.) ** OUT_POW; sx, sy, r = sway(i / 15)
    return (START[0] + GLIDE) * k - g + END[0] * o + sx, (START[1] + GLIDE) * k - g + END[1] * o + sy, r
