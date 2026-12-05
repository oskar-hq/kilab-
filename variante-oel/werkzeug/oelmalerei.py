"""Cut an object out of a museum studio photo and re-render it as impasto oil strokes
in a blue / ochre / cream palette on transparent background."""
import sys, math
import numpy as np, cv2

src, dst = sys.argv[1], sys.argv[2]
seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1
margin = float(sys.argv[4]) if len(sys.argv) > 4 else 0.03
FLOOD = float(sys.argv[5]) if len(sys.argv) > 5 else 2.5
FINE = float(sys.argv[6]) if len(sys.argv) > 6 else 1.0
FULL = len(sys.argv) > 7 and sys.argv[7] == 'full'
WORK = int(sys.argv[8]) if len(sys.argv) > 8 else 1500
RELIEF = float(sys.argv[9]) if len(sys.argv) > 9 else 1.0
rng = np.random.default_rng(seed)

img = cv2.imread(src)
h0, w0 = img.shape[:2]
s = WORK / max(h0, w0)
img = cv2.resize(img, (int(w0 * s), int(h0 * s)), interpolation=cv2.INTER_AREA)
H, W = img.shape[:2]

# --- cut-out with GrabCut -------------------------------------------------
mask = np.full((H, W), cv2.GC_PR_BGD, np.uint8)
mx, my = int(W * margin), int(H * margin)
mask[my:H - my, mx:W - mx] = cv2.GC_PR_FGD
mask[:4, :] = mask[-4:, :] = cv2.GC_BGD
mask[:, :4] = mask[:, -4:] = cv2.GC_BGD
# background colour model: pixels close to the border median count as probable bg
border = np.concatenate([img[:8].reshape(-1, 3), img[-8:].reshape(-1, 3), img[:, :8].reshape(-1, 3), img[:, -8:].reshape(-1, 3)])
bgc = np.median(border, 0)
dist = np.linalg.norm(img.astype(float) - bgc, axis=2)
mask[(dist < 12) & (mask == cv2.GC_PR_FGD)] = cv2.GC_PR_BGD
# flood from the border on a blurred copy: catches gradient studio backdrops
blur = cv2.GaussianBlur(img, (0, 0), 3)
flood = np.zeros((H + 2, W + 2), np.uint8)
tol = (FLOOD,) * 3
for sx in range(0, W, max(1, W // 30)):
    for sy in (2, H - 3):
        if flood[sy + 1, sx + 1] == 0:
            cv2.floodFill(blur.copy(), flood, (sx, sy), 0, tol, tol, 4 | (255 << 8) | cv2.FLOODFILL_MASK_ONLY | cv2.FLOODFILL_FIXED_RANGE)
for sy in range(0, H, max(1, H // 30)):
    for sx in (2, W - 3):
        if flood[sy + 1, sx + 1] == 0:
            cv2.floodFill(blur.copy(), flood, (sx, sy), 0, tol, tol, 4 | (255 << 8) | cv2.FLOODFILL_MASK_ONLY | cv2.FLOODFILL_FIXED_RANGE)
fl = flood[1:-1, 1:-1] > 0
mask[fl] = cv2.GC_PR_BGD
mask[cv2.erode(fl.astype(np.uint8), np.ones((25, 25), np.uint8)) > 0] = cv2.GC_BGD
bgd, fgd = np.zeros((1, 65)), np.zeros((1, 65))
if not FULL:
    cv2.grabCut(img, mask, None, bgd, fgd, 6, cv2.GC_INIT_WITH_MASK)
fg = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
n, lab, stats, _ = cv2.connectedComponentsWithStats(fg)
if n > 1:
    keep = 1 + np.argsort(stats[1:, cv2.CC_STAT_AREA])[::-1]
    big = stats[keep[0], cv2.CC_STAT_AREA]
    fg = np.isin(lab, [k for k in keep if stats[k, cv2.CC_STAT_AREA] > big * 0.04]).astype(np.uint8) * 255
# fill holes
ff = fg.copy(); m2 = np.zeros((H + 2, W + 2), np.uint8)
cv2.floodFill(ff, m2, (0, 0), 255)
fg = fg | cv2.bitwise_not(ff)
fg = cv2.erode(fg, np.ones((3, 3), np.uint8))
if FULL:
    fg = np.full((H, W), 255, np.uint8)

# --- tone and palette -----------------------------------------------------
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
clahe = cv2.createCLAHE(clipLimit=2.2, tileGridSize=(8, 8))
L = clahe.apply(gray).astype(np.float32) / 255
inside = fg > 0
lo, hi = np.percentile(L[inside], 3), np.percentile(L[inside], 99)
L = np.clip((L - lo) / (hi - lo + 1e-6), 0, 1)
L = cv2.GaussianBlur(L, (0, 0), 1.2)
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32)
warm = ((hsv[..., 0] > 8) & (hsv[..., 0] < 32)).astype(np.float32) * np.clip(hsv[..., 1] / 160, 0, 1)
warm = cv2.GaussianBlur(warm, (0, 0), 6)

# BGR stops, taken from the reference look (deep blue -> light blue -> cream / ochre -> white)
stops = [(0.00, (88, 52, 22)), (0.22, (140, 85, 38)), (0.42, (186, 132, 74)), (0.58, (222, 190, 150)),
         (0.72, (196, 214, 226)), (0.86, (222, 233, 240)), (1.00, (246, 249, 252))]
xs = np.array([p for p, _ in stops]); cs = np.array([c for _, c in stops], np.float32)
def ramp(v):
    v = np.clip(v, 0, 1)
    return np.stack([np.interp(v, xs, cs[:, k]) for k in range(3)], -1)
ochre = np.array([92, 160, 205], np.float32)  # BGR warm ochre
col = ramp(L)
wmix = (warm * np.clip(1 - np.abs(L - 0.62) * 2.2, 0, 1) * 0.75)[..., None]
col = col * (1 - wmix) + ochre * wmix

# stroke direction: along the contours of the tone field
Ls = cv2.GaussianBlur(L, (0, 0), 5)
gx = cv2.Sobel(Ls, cv2.CV_32F, 1, 0, ksize=5); gy = cv2.Sobel(Ls, cv2.CV_32F, 0, 1, ksize=5)
ang = np.arctan2(gy, gx) + np.pi / 2
mag = np.hypot(gx, gy); mag /= mag.max() + 1e-6

# --- paint ----------------------------------------------------------------
canvas = np.full((H, W, 3), 255, np.float32)
height = np.zeros((H, W), np.float32)
alpha = np.zeros((H, W), np.float32)
fgd_dist = cv2.distanceTransform(fg, cv2.DIST_L2, 5)

def stroke(cx, cy, length, width, a, color, hval):
    dx, dy = math.cos(a) * length / 2, math.sin(a) * length / 2
    nx, ny = -math.sin(a) * width / 2, math.cos(a) * width / 2
    t = 0.55  # taper
    pts = np.array([[cx - dx, cy - dy], [cx - dx * t + nx, cy - dy * t + ny], [cx + dx * t + nx, cy + dy * t + ny],
                    [cx + dx, cy + dy], [cx + dx * t - nx, cy + dy * t - ny], [cx - dx * t - nx, cy - dy * t - ny]])
    p = np.round(pts * 4).astype(np.int32)
    cv2.fillPoly(canvas, [p], color.tolist(), cv2.LINE_AA, shift=2)
    cv2.fillPoly(height, [p], float(hval), cv2.LINE_AA, shift=2)
    # palette-knife streaks: thin ridges running along the stroke
    for off, dh in ((-0.28, 0.25), (0.05, 0.45), (0.3, -0.2)):
        ox, oy = nx * off * 2, ny * off * 2
        a0 = (int((cx - dx * 0.8 + ox) * 4), int((cy - dy * 0.8 + oy) * 4))
        a1 = (int((cx + dx * 0.8 + ox) * 4), int((cy + dy * 0.8 + oy) * 4))
        cv2.line(height, a0, a1, float(hval + dh), max(1, int(width * 0.12)), cv2.LINE_AA, shift=2)
    cv2.fillPoly(alpha, [p], 1.0, cv2.LINE_AA, shift=2)

scale = max(H, W) / 1500 * FINE
layers = [(48, 15, 16), (30, 10, 10), (17, 6, 6)]
for li, (ln, wd, step) in enumerate(layers):
    ln *= scale; wd *= scale; step *= scale
    ys, xs_ = np.mgrid[0:H:step, 0:W:step]
    pts = np.stack([xs_.ravel(), ys.ravel()], 1).astype(np.float32)
    pts += rng.uniform(-step / 2, step / 2, pts.shape)
    rng.shuffle(pts)
    for x, y in pts:
        xi, yi = int(np.clip(x, 0, W - 1)), int(np.clip(y, 0, H - 1))
        if not inside[yi, xi]:
            continue
        # finest layer only where there is detail or near the edge
        if li == 2 and mag[yi, xi] < 0.06 and fgd_dist[yi, xi] > 20 * scale and rng.random() < 0.3:
            continue
        a = ang[yi, xi] + rng.normal(0, 0.22)
        c = col[yi, xi] + rng.normal(0, 9) + rng.normal(0, 2, 3)
        lnj = ln * rng.uniform(0.7, 1.3)
        if fgd_dist[yi, xi] < ln * 0.5:
            lnj *= 0.6
        stroke(x, y, lnj, wd * rng.uniform(0.75, 1.2), a, np.clip(c, 0, 255), rng.uniform(0.3, 1.0))

# --- impasto lighting -----------------------------------------------------
hb = cv2.GaussianBlur(height, (0, 0), 1.1)
noise = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.8) * 0.02
hb = hb + noise
nx_ = cv2.Sobel(hb, cv2.CV_32F, 1, 0, ksize=3); ny_ = cv2.Sobel(hb, cv2.CV_32F, 0, 1, ksize=3)
light = (-nx_ * 0.7 - ny_ * 0.7)  # light from top-left
shade = np.clip(1 + light * 0.55 * RELIEF, 0.8, 1.18)[..., None]
out = np.clip(canvas * shade, 0, 255)
spec = np.clip(light - 0.25, 0, 1)[..., None] * 60 * RELIEF
out = np.clip(out + spec, 0, 255)

a = np.ones_like(alpha) if FULL else np.clip(alpha, 0, 1)
a = cv2.GaussianBlur(a, (0, 0), 0.6)
ys_, xs2 = np.where(a > 0.02)
y0, y1, x0, x1 = ys_.min(), ys_.max() + 1, xs2.min(), xs2.max() + 1
rgba = np.dstack([out, a * 255]).astype(np.uint8)[y0:y1, x0:x1]
cv2.imwrite(dst, rgba)
print(dst, rgba.shape)
