"""Opaque segment clips that put Riz on a p5.brush drawing: rembg cut-out in front of a drawn background ("text behind
him", test-14's 2027), or a split (Riz on top, the drawing below). Run from the shoot's working-files folder:

  T=../../../engine/toolkit
  $T/.venv/bin/python $T/cutout_scene.py behind --start 5.1 --frames work/p5-paper --out work/seg-paper.mp4 \
      [--main work/main/clean.mp4] [--dy 320] [--settle 15] [--wall-above 700] [--drop 800,850,1080,1150,dark] ...
  $T/.venv/bin/python $T/cutout_scene.py split --start 14.6 --frames work/p5-split --out work/seg-split.mp4 [--y 1060] [--top 80]

--frames: the drawing, one PNG per output frame (capture.mjs with FROM=<start>), same size as the main track.
behind: Riz full size, moved down --dy px so his torso runs off the bottom (a scaled-down cut-out shows crop edges).
The mask cleanup is what made test-14 pass the proxy (LEARNINGS in engine/toolkit/README.md):
  * u2net_human_seg on the CPU (~1 s a frame; BiRefNet is 20-37 s a frame on CPU and CoreML hangs on this Mac);
  * no smoothing over time (it ghosts fast hands);
  * --wall-above Y drops bright, colourless pixels above Y (a grey wall caught over the hair);
  * --drop x0,y0,x1,y1,dark|grey drops dark (V<80) or grey (low colour, V 70-170) pixels in a box (a chair beside the beard);
  * a 31 px opening cuts thin necks to leftovers, the largest piece is kept, then the un-opened edge is restored;
  * --settle N: the first N frames are clipped to frame N's head shape, moved with his body (the painting beside the
    hair joined the mask while the head moved in).
These boxes are tuned per room: check 0.5 s around every hand move frame by frame.
"""
import argparse, glob, subprocess, numpy as np, cv2

FPS = 30


def size(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                          '-of', 'csv=p=0', path], capture_output=True, text=True).stdout.strip().split(',')
    return int(out[0]), int(out[1])


def frames(path, t0, n, W, H):
    p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-ss', f'{t0:.4f}', '-i', path, '-frames:v', str(n), '-pix_fmt', 'bgr24',
                          '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    for _ in range(n):
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
    p.stdout.close(); p.wait()


def writer(path, W, H):
    return subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS),
                             '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)


def largest(m):
    k, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    return (lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))).astype(np.uint8) if k > 1 else m


def clean(img, m, a):
    keep = largest((m > 127).astype(np.uint8))
    keep = cv2.morphologyEx(keep, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV); S, V = hsv[..., 1], hsv[..., 2]
    drop = np.zeros(keep.shape, bool)
    if a.wall_above:
        wall = (V > 100) & (S < 40); wall[a.wall_above:] = False; drop |= wall
    for box in a.drop:
        x0, y0, x1, y1, kind = box.split(','); x0, y0, x1, y1 = map(int, (x0, y0, x1, y1))
        sel = (V < 80) if kind == 'dark' else ((S < 45) & (V > 70) & (V < 170))
        region = np.zeros(keep.shape, bool); region[y0:y1, x0:x1] = True; drop |= sel & region
    keep[drop] = 0
    ell = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))
    op = largest(cv2.morphologyEx(keep, cv2.MORPH_OPEN, ell))
    return keep & cv2.dilate(op, ell)


def behind(a):
    from rembg import remove, new_session
    pics = sorted(glob.glob(f'{a.frames}/*.png')); n = len(pics); W, H = size(a.main)
    sess = new_session('u2net_human_seg', providers=['CPUExecutionProvider'])
    imgs = list(frames(a.main, a.start, n, W, H))
    masks = [clean(img, np.asarray(remove(cv2.cvtColor(img, cv2.COLOR_BGR2RGB), session=sess, only_mask=True)), a) for img in imgs]
    if a.settle:
        def centre(m):                                   # body centre below the hair, where the background can't join
            ys, xs = np.nonzero(m[H * 15 // 32:H * 25 // 32]); return np.array([xs.mean(), ys.mean()])
        R = min(a.settle, n - 1); ref = cv2.dilate(masks[R], np.ones((9, 9), np.uint8)); c0 = centre(masks[R])
        for i in range(R):
            dx, dy = centre(masks[i]) - c0
            masks[i] &= cv2.warpAffine(ref, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H))
    out = writer(a.out, W, H); DY = a.dy
    for img, m, pic in zip(imgs, masks, pics):
        al = np.zeros((H, W), np.float32); al[DY:] = cv2.GaussianBlur(m.astype(np.float32), (7, 7), 0)[:H - DY]
        fg = np.zeros_like(img); fg[DY:] = img[:H - DY]; al = al[..., None]
        out.stdin.write((fg * al + cv2.imread(pic).astype(np.float32) * (1 - al)).astype(np.uint8).tobytes())
    out.stdin.close(); out.wait(); print(f'-> {a.out} {n} frames')


def split(a):
    pics = sorted(glob.glob(f'{a.frames}/*.png')); n = len(pics); W, H = size(a.main); Y = a.y
    out = writer(a.out, W, H)
    for img, pic in zip(frames(a.main, a.start, n, W, H), pics):
        bg = cv2.imread(pic)
        bg[:Y] = img[a.top:a.top + Y]                                                 # keep the line below his chin
        cv2.line(bg, (0, Y), (W, Y), (44, 51, 34), 3)                                 # a thin ink edge between the halves
        out.stdin.write(bg.tobytes())
    out.stdin.close(); out.wait(); print(f'-> {a.out} {n} frames')


ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('mode', choices=['behind', 'split'])
ap.add_argument('--main', default='work/main/clean.mp4'); ap.add_argument('--start', type=float, required=True)
ap.add_argument('--frames', required=True); ap.add_argument('--out', required=True)
ap.add_argument('--dy', type=int, default=320); ap.add_argument('--settle', type=int, default=15)
ap.add_argument('--wall-above', type=int, default=0); ap.add_argument('--drop', action='append', default=[])
ap.add_argument('--y', type=int, default=1060); ap.add_argument('--top', type=int, default=80)
args = ap.parse_args()
{'behind': behind, 'split': split}[args.mode](args)
