"""Moving camera (../cam_move.py): X, Y are places in the default picture, so everything placed by hand stays on her; the haze lies further back and moves less; the snow streaks with the camera. Animated: args passes_dir out.png sim_frame. Sparks drift down like snow and land on the good-2 positions at the last frame; frame may be wider than 1.6 (same height).
Puts the light layers together: lavender shade, white-hot shoulders with a warm edge, glow, purple haze, sparks, brush and paper texture.
blender -b --factory-startup --python aura_paint_diag.py -- passes_dir out.png"""
import bpy, sys, os, math, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; FR = float(a[2]); NF = 72; TS = (FR - NF) / 24; r = np.random.default_rng(11 + int(round(FR * 10)))
WE = (lambda t: t * t * (3 - 2 * t))(min(max((FR - 28) / 14, 0), 1))      # how far into the final pose: the hand-placed fixes follow it in
def load(n): i = bpy.data.images.load(os.path.abspath(os.path.join(a[0], n + ".exr"))); i.colorspace_settings.name = "Non-Color"; w, h = i.size; q = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(q); return q.reshape(h, w, 4)[::-1].astype(np.float32)
K, SF, PU = load("key"), load("soft"), load("purple"); H, W = K.shape[:2]; u = H / 1250; W0 = 1.6 * H; XL, XR = -(W - W0) / 2 / W0, 1 + (W - W0) / 2 / W0; AL = np.clip(SF[..., 3], 0, 1); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); XS, YS = (xx - (W - W0) / 2) / W0, yy / H
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from cam_move import move
FI = (FR - 1) * 44 / 71; MX, MY, RO = move(FI); RO = math.radians(RO); m0 = move(max(FI - .5, 0)); SX, SY = -(MX - m0[0]) * H, (MY - m0[1]) * H      # SX, SY: how far the picture slides while the shutter is open, in pixels
def scene(mx, my, ro): px, py = (xx + .5 - W / 2) / H, -(yy + .5 - H / 2) / H; x, y = math.cos(ro) * px - math.sin(ro) * py + mx, math.sin(ro) * px + math.cos(ro) * py + my; return ((x * H) + W / 2 - (W - W0) / 2) / W0, .5 - y
X, Y = (q.astype(np.float32) for q in scene(MX, MY, RO)); XB, YB = (q.astype(np.float32) for q in scene(MX * .30, MY * .30, RO))      # on her / in the haze behind her
def ss(x, lo, hi): t = np.clip((x - lo) / (hi - lo), 0, 1); return t * t * (3 - 2 * t)
def blur(A, sg):
    sg = max(sg * u, .3); p = int(min(3 * sg, 400 * u)) + 1; B = np.pad(A, ((p, p), (p, p)) + ((0, 0),) * (A.ndim - 2), 'edge'); fy, fx = np.fft.fftfreq(B.shape[0]), np.fft.rfftfreq(B.shape[1]); G = np.exp(-2 * (math.pi * sg) ** 2 * (fy[:, None] ** 2 + fx[None] ** 2)); G = G.reshape(G.shape + (1,) * (A.ndim - 2)); return np.fft.irfft2(np.fft.rfft2(B, axes=(0, 1)) * G, s=B.shape[:2], axes=(0, 1))[p:p + H, p:p + W].astype(np.float32)
def smear(A, amt=.8):
    """blur along the way the camera slides, as long as the slide itself: the painted light must not stay sharp on a blurred figure"""
    L_ = math.hypot(SX, SY) * amt; n = int(min(L_ / (3 * u), 90)) + 1
    if L_ < 3 * u: return A
    o = np.zeros_like(A)
    for k in range(n): f = (k + .5) / n - .5; o += A[np.clip(np.arange(H) - int(round(SY * amt * f)), 0, H - 1)][:, np.clip(np.arange(W) - int(round(SX * amt * f)), 0, W - 1)]
    return o / n
def noise(scale, seed, oct_=5, stretch=1., warp=0., far=False):
    g = np.random.default_rng(seed); o = np.zeros((H, W), np.float32); am = 1; xa, ya = (XB if far else X) * W0 / H, (YB if far else Y).copy()
    if warp: xa = xa + warp * (noise(scale * .7, seed + 50, 3, far=far) - .5); ya = ya + warp * (noise(scale * .7, seed + 51, 3, far=far) - .5)
    tot = 0
    for k in range(oct_):
        n = 64; T = g.random((n, n)); px, py = (xa * scale * 2 ** k) % n, (ya * scale * stretch * 2 ** k) % n; i, j = px.astype(int) % n, py.astype(int) % n; fx, fy = px - px.astype(int), py - py.astype(int); fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy); i1, j1 = (i + 1) % n, (j + 1) % n; o += am * ((T[j, i] * (1 - fx) + T[j, i1] * fx) * (1 - fy) + (T[j1, i] * (1 - fx) + T[j1, i1] * fx) * fy); tot += am; am *= .5
    return (o / tot).astype(np.float32)
def kuwahara(I, rad):
    """flat brush-like patches that keep the edges"""
    R_ = max(int(rad * u), 2); g = np.arange(-R_, R_ + 1); gx, gy = np.meshgrid(g, g); d = np.hypot(gx, gy); an = np.arctan2(gy, gx); num, den = 0, 0; P = np.pad(np.dstack([I, I ** 2]), ((R_, R_), (R_, R_), (0, 0)), 'edge'); FP = np.fft.rfft2(P, axes=(0, 1))
    for k in range(8):
        dl = np.abs((an - k * math.pi / 4 + math.pi) % (2 * math.pi) - math.pi); w_ = np.exp(-(d / (R_ * .6)) ** 2) * np.exp(-(dl / .42) ** 2) * (d <= R_) + (d < 1) * .12; w_ /= w_.sum(); Z = np.zeros(P.shape[:2]); Z[:2 * R_ + 1, :2 * R_ + 1] = w_[::-1, ::-1]; C = np.fft.irfft2(FP * np.fft.rfft2(Z)[..., None], s=P.shape[:2], axes=(0, 1))[2 * R_:2 * R_ + H, 2 * R_:2 * R_ + W]; m = C[..., :3]; v = np.maximum(C[..., 3:] - m ** 2, 0).sum(-1); q = 1 / (1e-5 + v) ** 1.6; num = num + m * q[..., None]; den = den + q
    return (num / den[..., None]).astype(np.float32)
def up_by(A, n): B = np.zeros_like(A); B[:H - n] = A[n:]; return B      # moved up without coming back in at the bottom
c3 = lambda *c: np.array(c, np.float32); lum = lambda A: A[..., 0] * .25 + A[..., 1] * .6 + A[..., 2] * .15
# a few hair tips hang just under the nose and read as a drip: faded out (measured on the 2400 x 1500 frame)
cx_, cy_ = (X * 2400 - 1400) * 3, (Y * 1500 - 150) * 3; und = ((cx_ > 372) & (cx_ <= 482) & (cy_ > 358 + (482 - cx_) * .765) & (cy_ < 520)).astype(np.float32); rt = (cx_ > 482) * (cx_ < 620) * ss(cy_, 285, 345) * (cy_ < 520); keep = 1 - 0 * WE * np.maximum(und, rt).astype(np.float32)  # off: the head ends lower than in good 2, so this cut sliced into her hair; AL = AL * keep; K, SF, PU = (q * keep[..., None] for q in (K, SF, PU))
# ---- body: greyed lavender shade, colours still hers
alb = SF[..., :3] / np.maximum(AL, .02)[..., None]; g = lum(alb)[..., None]; cs = ((alb.max(-1) - alb.min(-1)) / np.maximum(alb.max(-1), 1e-3))[..., None]; kp = .55 + .40 * ss(cs, .12, .45); tan = (ss(alb[..., 0] - alb[..., 2], .015, .05) * ss(Y, .60, .64) * (1 - ss(X - .4 * ss(Y, .93, 1.02), .600, .620)))[..., None]; tan = smear(tan); mid = np.zeros((H, W, 1), np.float32); body = (alb * kp + g * (1 - kp)) * (c3(1.0, .965, 1.20) * (1 - mid) + c3(1.06, .97, 1.02) * mid) * (1.08 + .40 * ss(cs, .12, .45))
body = body * (1 - tan) + tan * g * c3(.80, .66, .98) * .84      # the dress at her waist: muted mauve cloth, so it does not read as skin
pl = lum(PU)[..., None] / np.maximum(AL, .02)[..., None]; fall = ss(Y, .05, .95)[..., None]; body = body * (1 - .22 * fall * (1 - np.clip(pl * 2, 0, 1))) + pl * (.30 + 1.0 * fall) * c3(.36, .17, 1.0) * 1.25
body += (blur(noise(3, 5, 3, warp=.2), 8)[..., None] - .5) * c3(-.05, .02, .07) * ss(g, .05, .2)
# ---- white-hot light with a painted edge and a warm fringe
warm = blur(ss((alb[..., 0] - alb[..., 2]) / np.maximum(alb.max(-1), 1e-3), .10, .30) * AL, 2.5); k = lum(K) / np.maximum(AL, .02) * (1 - .62 * warm); seam = WE * np.exp(-(((X - .614) / .028) ** 2 + ((Y - .515) / .050) ** 2) ** 2); k = k * (1 - seam) + blur(k, 16) * seam; k = k + (noise(22, 3, 4, warp=.05) - .5) * .16 * ss(k, .02, .2); sat = (K[..., :3].max(-1) - K[..., :3].min(-1)) / np.maximum(K[..., :3].max(-1), 1e-3); lit = ss(blur(k, 1.6), .20, .36) * AL; red = ss(sat, .6, .8); lit *= 1 - .75 * red; soft_ = WE * np.exp(-(((X - .635) / .075) ** 2 + ((Y - .13) / .16) ** 2) ** 2); lit *= 1 - .72 * soft_; lit *= 1 - .55 * np.exp(-(((X - .655) / .05) ** 2 + ((Y - .88) / .08) ** 2) ** 2); core = smear(ss(blur(lit, 13), .66, .99) * lit); lit = smear(lit) * AL; core = np.minimum(core, lit); fr = np.clip(lit - core, 0, 1)
body = body * (1 - lit[..., None]) + lit[..., None] * (c3(1.05, .58, .21) * fr[..., None] + c3(.50, .455, .50) * core[..., None] + .38 * body); body += (np.clip(k, 0, .35) * (1 - lit))[..., None] * c3(.42, .40, .62)
# ---- air: black, purple haze low and to the right
hz = noise(1.6, 21, 6, warp=.5, far=True); h2 = noise(3.4, 33, 6, warp=.7, far=True); hb = blur(noise(1.1, 41, 3, warp=.6, far=True), 60); veil = np.clip((YB + .30 * np.clip(XB - .45, 0, 1) + .55 * (hb - .5) - .02) / 1.12, 0, 1) ** 2.6 * 1.05; dens = veil * (.35 + 1.1 * hz) * (.6 + .4 * ss(XB, .0, .55)) + .9 * np.exp(-(((XB - .76) / .10) ** 2 + ((YB - .88) / .27) ** 2)) * (.4 + hz); dens = dens * (1 - .60 * ss(X, 1.25, 2.0)); bg = c3(.0060, .0058, .0085) + dens[..., None] * (.25 + .75 * ss(hz * .6 + h2 * .5, .22, .85))[..., None] * c3(.075, .028, .22)
img = bg * (1 - AL[..., None]) + body * AL[..., None]; img += blur(AL, 60)[..., None] * (1 - AL[..., None]) * c3(.010, .006, .030)
P_ = img ** (1 / 2.2); P_ = .30 * P_ + .70 * kuwahara(P_, 7); img = np.clip(P_, 0, None) ** 2.2
# ---- aura: glow off the lit shoulders and drifting light smoke
g1, g2, g3, g4 = blur(lit, 7), blur(lit, 26), blur(lit, 75), blur(lit, 190); sm = ss(noise(5.5, 71, 6, stretch=.45, warp=1.1) * .70 + noise(2.2, 72, 5, warp=.8) * .45, .50, .80); sm = sm * (1 - .9 * WE * np.exp(-(((X - .683) / .026) ** 2 + ((Y - .588) / .042) ** 2) ** 2)) * (1 - .9 * WE * np.exp(-(((X - .645) / .014) ** 2 + ((Y - .33) / .040) ** 2) ** 2)); ed_ = blur(AL, 5) * (1 - AL) * ss(blur(lit, 70), .0, .16); up = blur(up_by(lit, int(55 * u)), 40); up2 = blur(up_by(lit, int(130 * u)), 70); img += (ed_ * .40)[..., None] * c3(1.0, .88, .95) + (up2 * sm * .55 * (1 - .8 * AL))[..., None] * c3(.50, .40, 1.0); img += (g1 * .10)[..., None] * c3(1, .93, .86) + (g2 * .13)[..., None] * c3(.95, .88, 1.0) + (g3 * .13)[..., None] * c3(.52, .44, .95) + (g4 * .10)[..., None] * c3(.20, .11, .55); img += (up * sm * .55 * (1 - .65 * AL))[..., None] * c3(.80, .74, 1.0)
# ---- sparks: short flecks riding a slow swirl
def flecks(n, fx, fy, smax, col, en, seed, around=True):
    g = np.random.default_rng(seed); L_ = np.zeros((H, W), np.float32); x, y = fx(g, n), fy(g, n); z = g.random(n) ** 4; g2 = np.random.default_rng(seed + 900); vy = (.030 + .030 * g2.random(n)) * (1 + .8 * z); ph = g2.random(n) * 6.28; vx = -(.010 + .008 * g2.random(n)) * (1 + .8 * z); LF = 4.; p_ = (TS / LF + g2.random(n)) % 1; y = y + vy * LF * (p_ - .5); x = x + vx * LF * (p_ - .5) + .006 * np.sin(1.1 * TS + ph)      # falling, and carried slowly right to left by the breeze
    dp = .75 + .5 * z; PX, PY = (XR - XL) + .16, 1.16      # nearer flecks slide more; what leaves on one side comes back on the other, so the amount of snow stays the same
    x = x - MX * dp * H / W0; y = y + MY * dp      # the bright cluster keeps its place beside her (around=False)
    if around: x = XL - .08 + (x - XL + .08) % PX; y = -.08 + (y + .08) % PY
    ax, ay = (x - .5) * W0, (y - .5) * H; x, y = .5 + (ax * math.cos(RO) - ay * math.sin(RO)) / W0, .5 + (ax * math.sin(RO) + ay * math.cos(RO)) / H
    fade = np.clip(np.minimum(p_, 1 - p_) / .12, 0, 1); th = -.9 + 1.5 * np.sin(x * 5 + y * 3) + g.normal(0, .55, n); PD = 40; LP = np.zeros((H + 2 * PD, W + 2 * PD), np.float32); sl, sa = math.hypot(SX, SY) / 2, math.atan2(SY, SX)
    for i in range(n):
        ln, wd = (1.2 + smax * z[i]) * u, (.50 + .75 * z[i]) * u; st = sl * dp[i]; am = en * fade[i] * (.25 + .75 * g.random()); tq = th[i]
        if st > .5 * ln: k_ = min((st / ln - .5) / 1.0, 1); tq = sa + (1 - k_) * ((th[i] - sa + math.pi / 2) % math.pi - math.pi / 2); am *= (ln + wd) / (ln + wd + .45 * st); ln = ln + st
        cx, cy = (W - W0) / 2 + x[i] * W0 - SX * dp[i] / 2 + PD, y[i] * H - SY * dp[i] / 2 + PD; ex, ey = ln * abs(math.cos(tq)) + 3 * wd + 2, ln * abs(math.sin(tq)) + 3 * wd + 2; x0, x1, y0, y1 = max(int(cx - ex), 0), min(int(cx + ex) + 1, W + 2 * PD), max(int(cy - ey), 0), min(int(cy + ey) + 1, H + 2 * PD)
        if x0 >= x1 or y0 >= y1: continue
        gx, gy = np.meshgrid(np.arange(x0, x1) - cx, np.arange(y0, y1) - cy); t = gx * math.cos(tq) + gy * math.sin(tq); q = -gx * math.sin(tq) + gy * math.cos(tq); e = np.maximum(np.abs(t) - ln, 0); LP[y0:y1, x0:x1] += np.exp(-(q / (wd * (1.05 - .6 * np.clip(np.abs(t) / ln, 0, 1)))) ** 2 - (e / wd) ** 2) * am
    L_ = LP[PD:-PD, PD:-PD]; return (L_ + .9 * blur(L_, 5))[..., None] * c3(*col)
beta = lambda a_, b_, lo, hi: (lambda g, n: lo + (hi - lo) * g.beta(a_, b_, n))
def wide(n, fx_lo_hi, *r_):
    a_, b_, lo, hi = fx_lo_hi; lo2 = lo + (XL - 0) * (lo < .1); hi2 = hi + (XR - 1) * (hi > .95); return (int(round(n * (hi2 - lo2) / (hi - lo))), beta(a_, b_, lo2, hi2)) + r_
img += (1 - AL[..., None]) * (flecks(*wide(520, (1.5, 1.9, .64, 1.02), beta(1.0, 2.6, -.03, .55), 5.5, (1.0, .95, .90), .95, 1, False)) + flecks(*wide(420, (1.2, 1.2, .05, 1.0), beta(2.6, 1.0, .40, 1.03), 5.5, (.50, .33, 1.25), 1.0, 2)) + flecks(130, beta(1.6, 1.6, .22, .86), beta(1.2, 1.4, .05, 1.0), 4.0, (1.0, .92, 1.0), .75, 3) + flecks(*wide(45, (1.3, 1.3, .02, .40), beta(1, 1.6, .0, .6), 3.5, (.9, .85, 1.0), .40, 4)))      # all the snow is behind her
# ---- print: soft shoulder, slight colour split, paper, grain
img = np.clip(img, 0, None); out = np.where(img < .55, img, .55 + .45 * (1 - np.exp(-(img - .55) / .45))); out = np.where(out <= .0031308, out * 12.92, 1.055 * np.maximum(out, 1e-6) ** (1 / 2.4) - .055); s1 = max(int(round(1.3 * u)), 1); out[..., 0] = .5 * out[..., 0] + .5 * np.pad(out[..., 0], ((0, 0), (s1, 0)), 'edge')[:, :-s1]; out[..., 2] = .5 * out[..., 2] + .5 * np.pad(out[..., 2], ((0, 0), (0, s1)), 'edge')[:, s1:]
pa = blur(r.normal(0, 1, (H, W)).astype(np.float32), 1.5); pa = pa / pa.std(); pa = pa - np.roll(pa, 1, 0); m_ = lum(out); out = out * (1 + .017 * pa * ss(m_, .04, .3) * (1 - ss(m_, .9, 1)))[..., None] + r.normal(0, .009, out.shape); out = np.maximum(out, 0) * .985 + .015 * c3(.10, .09, .12)
A = np.dstack([np.clip(out, 0, 1), np.ones((H, W))])[::-1]; o = bpy.data.images.new("o", W, H); o.pixels.foreach_set(A.astype(np.float32).ravel()); o.filepath_raw = os.path.abspath(a[1]); o.file_format = 'PNG'; o.save(); print("A painted", W, H, "lit share", round(float(lit.mean()), 4))
