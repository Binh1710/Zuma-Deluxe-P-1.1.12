"""Builds the sprites for the special balls (run from the game folder or anywhere):
  images/zdx_rainbow.png   32x32 rainbow ball (drawn over the normal ball, rotated with it)
  images/zdx_skull.png     icon drawn on top of a skull ball
  images/zdx_frog.png      icon drawn on top of a frog ball
  images/zdx_minifrog.png  the little frog that runs out of the skull hole
  images/zdx_bomb.png, zdx_chameleon.png, zdx_lock.png, zdx_lock1.png  bomb / chameleon / lock overlays
  images/zdx_time.png      time ball overlay (Timeless): clock ticks and an up arrow, drawn upright
Needs Pillow."""
import colorsys, math, os
from PIL import Image, ImageDraw, ImageFilter

GAME = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
IMG = os.path.join(GAME, 'images')


def load(name, alpha):
    im = Image.open(os.path.join(IMG, name)).convert('RGB')
    a = Image.open(os.path.join(IMG, alpha)).convert('L')
    im = im.crop((0, 0, a.width, a.height)) if im.height > a.height else im
    im.putalpha(a)
    return im


def rainbow():
    base = load('bWhite.gif', '_b.gif')           # first frame of the white ball
    out = Image.new('RGBA', base.size)
    w, h = base.size
    cx, cy = (w - 1) / 2, (h - 1) / 2
    for y in range(h):
        for x in range(w):
            r, g, b, a = base.getpixel((x, y))
            if not a:
                continue
            lum = (0.3 * r + 0.59 * g + 0.11 * b) / 255
            ang = math.atan2(y - cy, x - cx)
            d = math.hypot(x - cx, y - cy) / (w / 2)
            hue = (ang / (2 * math.pi) + d * 0.35) % 1.0     # swirl
            rr, gg, bb = colorsys.hsv_to_rgb(hue, 0.85, 1.0)
            k = min(1.0, lum * 1.25)
            hi = max(0.0, lum - 0.8) * 3                      # keep the white highlight
            out.putpixel((x, y), tuple(int(min(255, (c * k + hi) * 255)) for c in (rr, gg, bb)) + (a,))
    return out


def disc(size, r, alpha=190):
    im = Image.new('RGBA', (size, size))
    d = ImageDraw.Draw(im)
    c = size / 2
    d.ellipse((c - r, c - r, c + r, c + r), fill=(20, 16, 10, alpha))
    return im


def skull_icon():
    S = 4                                   # draw big, scale down for anti-aliasing
    n = 22 * S
    im = disc(n, 10.5 * S)
    d = ImageDraw.Draw(im)
    W = (245, 240, 225, 255)
    c = n / 2
    # cranium + jaw
    d.ellipse((c - 7 * S, c - 8 * S, c + 7 * S, c + 4 * S), fill=W)
    d.rounded_rectangle((c - 4.5 * S, c + 1 * S, c + 4.5 * S, c + 7.5 * S), radius=1.5 * S, fill=W)
    # eyes, nose
    K = (20, 16, 10, 255)
    d.ellipse((c - 5.5 * S, c - 3.5 * S, c - 1.2 * S, c + 1.2 * S), fill=K)
    d.ellipse((c + 1.2 * S, c - 3.5 * S, c + 5.5 * S, c + 1.2 * S), fill=K)
    d.polygon([(c, c + 1.5 * S), (c - 1.3 * S, c + 3.6 * S), (c + 1.3 * S, c + 3.6 * S)], fill=K)
    # teeth
    for i in (-1.5, 0, 1.5):
        d.line((c + i * S * 1.2, c + 5 * S, c + i * S * 1.2, c + 7.5 * S), fill=K, width=int(0.8 * S))
    return im.resize((22, 22), Image.LANCZOS)


def frog_icon():
    frog = load('toadlives.gif', '_toadlives.gif')
    im = disc(22 * 4, 10.5 * 4).resize((22, 22), Image.LANCZOS)
    f = frog.resize((19, 18), Image.LANCZOS)
    im.alpha_composite(f, (2, 2))
    return im


def minifrog():
    frog = load('toadlives.gif', '_toadlives.gif')
    big = frog.resize((36, 34), Image.LANCZOS)
    # soft dark outline so it reads on any background
    a = big.getchannel('A').filter(ImageFilter.MaxFilter(3))
    sh = Image.new('RGBA', big.size, (10, 25, 5, 0))
    sh.putalpha(a.point(lambda v: v * 200 // 255))
    out = Image.new('RGBA', (38, 36))
    out.alpha_composite(sh, (1, 1))
    out.alpha_composite(big, (1, 1))
    return out


def bomb_icon():
    """32x32, drawn upright: dark disc for the countdown number, red ring, fuse with a spark"""
    S = 4
    n = 32 * S
    c = n / 2
    im = Image.new('RGBA', (n, n))
    d = ImageDraw.Draw(im)
    d.ellipse((c - 15 * S, c - 15 * S, c + 15 * S, c + 15 * S), outline=(200, 30, 20, 230), width=int(2.2 * S))
    d.ellipse((c - 8.5 * S, c - 8.5 * S, c + 8.5 * S, c + 8.5 * S), fill=(25, 15, 10, 215))
    # fuse at the top right of the ring, spark on its tip
    d.line((c + 8 * S, c - 12 * S, c + 11 * S, c - 15.5 * S), fill=(120, 80, 40, 255), width=int(1.6 * S))
    sx, sy = c + 12 * S, c - 16.5 * S
    for a in range(0, 360, 45):
        r = (3.2 if a % 90 == 0 else 2.2) * S
        d.line((sx, sy, sx + r * math.cos(math.radians(a)), sy + r * math.sin(math.radians(a))), fill=(255, 220, 80, 255), width=int(0.8 * S))
    d.ellipse((sx - 1.2 * S, sy - 1.2 * S, sx + 1.2 * S, sy + 1.2 * S), fill=(255, 255, 220, 255))
    return im.resize((32, 32), Image.LANCZOS)


def chameleon_icon():
    """22x22 reptile eye: green-gold iris with a slit pupil (rotates with the ball)"""
    S = 4
    n = 22 * S
    c = n / 2
    im = disc(n, 10.5 * S, 170)
    d = ImageDraw.Draw(im)
    for i in range(18, 0, -1):                       # iris: gold centre to green rim
        t = i / 18
        col = (int(230 - 150 * t), int(200 + 20 * t), int(40 + 20 * t), 255)
        r = 8.5 * S * t
        d.ellipse((c - r, c - r, c + r, c + r), fill=col)
    d.ellipse((c - 1.6 * S, c - 7 * S, c + 1.6 * S, c + 7 * S), fill=(10, 10, 5, 255))
    d.ellipse((c + 2 * S, c - 5 * S, c + 4.2 * S, c - 2.8 * S), fill=(255, 255, 255, 220))
    return im.resize((22, 22), Image.LANCZOS)


def lock_icon(chains=2):
    """32x32: chains across the ball and a padlock in the middle; chains=1 is the cracked state"""
    S = 4
    n = 32 * S
    c = n / 2
    im = Image.new('RGBA', (n, n))
    d = ImageDraw.Draw(im)
    dirs = [(1, 1), (1, -1)][:chains]
    for dx, dy in dirs:
        for k in range(-3, 4):
            if k == 0:
                continue
            x, y = c + dx * k * 4.2 * S, c + dy * k * 4.2 * S
            if math.hypot(x - c, y - c) > 14 * S:
                continue
            w, h = 3.2 * S, 2.0 * S
            d.ellipse((x - w, y - w, x + w, y + w), outline=(40, 40, 45, 255), width=int(1.9 * S))
            d.ellipse((x - w, y - w, x + w, y + w), outline=(190, 195, 205, 255), width=int(1.0 * S))
    # padlock
    d.arc((c - 4 * S, c - 9 * S, c + 4 * S, c - 1 * S), 180, 360, fill=(40, 40, 45, 255), width=int(2.4 * S))
    d.arc((c - 4 * S, c - 9 * S, c + 4 * S, c - 1 * S), 180, 360, fill=(200, 200, 210, 255), width=int(1.2 * S))
    d.rounded_rectangle((c - 6 * S, c - 4.5 * S, c + 6 * S, c + 5.5 * S), radius=1.5 * S, fill=(215, 170, 50, 255), outline=(60, 40, 10, 255), width=int(1 * S))
    d.ellipse((c - 1.3 * S, c - 1.8 * S, c + 1.3 * S, c + 0.8 * S), fill=(40, 25, 5, 255))
    d.line((c, c, c, c + 3 * S), fill=(40, 25, 5, 255), width=int(1 * S))
    if chains == 1:                                  # crack across the padlock
        d.line((c - 5 * S, c - 3 * S, c - 1 * S, c + 1 * S, c - 2 * S, c + 2.5 * S, c + 3 * S, c + 5 * S), fill=(40, 25, 5, 255), width=int(0.9 * S))
    return im.resize((32, 32), Image.LANCZOS)


def time_icon():
    """32x32, drawn upright: dark glass disc with clock ticks, a gold up arrow with a light edge"""
    S = 4
    n = 32 * S
    c = n / 2
    im = Image.new('RGBA', (n, n))
    d = ImageDraw.Draw(im)
    d.ellipse((c - 12.5 * S, c - 12.5 * S, c + 12.5 * S, c + 12.5 * S), fill=(10, 20, 30, 185))
    d.ellipse((c - 12.5 * S, c - 12.5 * S, c + 12.5 * S, c + 12.5 * S), outline=(120, 230, 255, 235), width=int(1.3 * S))
    for k in range(12):                                   # clock ticks
        a = math.radians(k * 30)
        r0, r1 = (8.6 if k % 3 == 0 else 9.6) * S, 11 * S
        d.line((c + r0 * math.sin(a), c - r0 * math.cos(a), c + r1 * math.sin(a), c - r1 * math.cos(a)),
               fill=(190, 245, 255, 230), width=int((1.1 if k % 3 == 0 else 0.7) * S))
    arrow = [(0, -9.5), (7.2, -1.2), (2.9, -1.2), (2.9, 8.5), (-2.9, 8.5), (-2.9, -1.2), (-7.2, -1.2)]
    pts = [(c + x * S, c + y * S) for x, y in arrow]
    sh = [(x + 0.8 * S, y + 0.9 * S) for x, y in pts]
    d.polygon(sh, fill=(0, 0, 0, 160))
    # gold body: draw the arrow as a mask and fill it with a vertical gradient
    m = Image.new('L', (n, n))
    ImageDraw.Draw(m).polygon(pts, fill=255)
    grad = Image.new('RGBA', (n, n))
    gd = ImageDraw.Draw(grad)
    for y in range(n):
        t = min(1.0, max(0.0, (y - (c - 9.5 * S)) / (18 * S)))
        gd.line((0, y, n, y), fill=(255, int(250 - 110 * t), int(150 - 140 * t), 255))
    im.paste(grad, (0, 0), m)
    d = ImageDraw.Draw(im)
    d.line(pts + [pts[0]], fill=(90, 45, 0, 255), width=int(0.9 * S), joint='curve')
    d.line([pts[6], pts[0], pts[1]], fill=(255, 255, 230, 255), width=int(0.6 * S))   # light on the tip
    return im.resize((32, 32), Image.LANCZOS)


if __name__ == '__main__':
    rainbow().save(os.path.join(IMG, 'zdx_rainbow.png'))
    skull_icon().save(os.path.join(IMG, 'zdx_skull.png'))
    frog_icon().save(os.path.join(IMG, 'zdx_frog.png'))
    minifrog().save(os.path.join(IMG, 'zdx_minifrog.png'))
    bomb_icon().save(os.path.join(IMG, 'zdx_bomb.png'))
    chameleon_icon().save(os.path.join(IMG, 'zdx_chameleon.png'))
    lock_icon(2).save(os.path.join(IMG, 'zdx_lock.png'))
    lock_icon(1).save(os.path.join(IMG, 'zdx_lock1.png'))
    time_icon().save(os.path.join(IMG, 'zdx_time.png'))
    print('ok')
