"""Mockups of the Quiz and Condition modes built from the game's own images and bitmap fonts.
usage: python mock_modes.py <game dir> <out dir>"""
import struct, sys, os, random, re
from PIL import Image, ImageDraw

GAME, OUT = sys.argv[1], sys.argv[2]
IMG = os.path.join(GAME, 'images')
random.seed(7)
COINF = 12                      # coin frame that faces the camera


def L(name, alpha, frame=0, fh=None):
    im = Image.open(os.path.join(IMG, name)).convert('RGB')
    m = Image.open(os.path.join(IMG, alpha)).convert('L')
    fh = fh or m.height
    im = im.crop((0, frame * fh, im.width, frame * fh + fh))
    if m.height > fh:
        m = m.crop((0, frame * fh, m.width, frame * fh + fh))
    im.putalpha(m)
    return im


# ---------------------------------------------------------------- game bitmap fonts (fonts/*.txt)
class BMFont:
    def __init__(self, name):
        txt = open(os.path.join(GAME, 'fonts', name + '.txt'), encoding='latin-1').read()
        defs = {}
        for m in re.finditer(r'Define\s+(\w+)\s*\((.*?)\);', txt, re.S):
            defs[m.group(1)] = m.group(2)
        chars = re.findall(r"'(.)'|\"(.)\"", defs['CharList'])
        chars = [a or b for a, b in chars]
        widths = [int(v) for v in re.findall(r'-?\d+', defs['WidthList'])]
        rects = [tuple(map(int, r)) for r in re.findall(r'\(\s*(-?\d+),\s*(-?\d+),\s*(-?\d+),\s*(-?\d+)\s*\)', defs['RectList'])]
        offs = [tuple(map(int, r)) for r in re.findall(r'\(\s*(-?\d+),\s*(-?\d+)\s*\)', defs.get('OffsetList', ''))] or [(0, 0)] * len(chars)
        self.g = {c: (rects[i], widths[i], offs[i]) for i, c in enumerate(chars)}
        sp = re.search(r"LayerSetCharWidths\s+Main\s+\(' '\)\s+\((\d+)\)", txt)
        self.space = int(sp.group(1)) if sp else 6
        self.mask = Image.open(os.path.join(GAME, 'fonts', '_' + name + '.gif')).convert('L')
        self.h = max(r[3] for r in rects)

    def width(self, s, other=None):
        w = 0
        for ch in s:
            f = self if ch in self.g else other
            w += f.g[ch][1] if f and ch in f.g else self.space
        return w

    def draw(self, im, s, x, y, color, shadow=(0, 0, 0), other=None):
        """y = top; characters missing here are taken from `other` (a font of the same family)"""
        for dx, dy, col in ((1, 1, shadow), (0, 0, color)):
            if col is None:
                continue
            px = x
            for ch in s:
                f = self if ch in self.g else other
                if not f or ch not in f.g:
                    px += self.space
                    continue
                (rx, ry, rw, rh), adv, (ox, oy) = f.g[ch]
                m = f.mask.crop((rx, ry, rx + rw, ry + rh))
                top = y + (self.h - f.h) // 2 if f is not self else y
                glyph = Image.new('RGBA', m.size, col + (255,))
                glyph.putalpha(m)
                im.alpha_composite(glyph, (px + ox + dx, top + oy + dy))
                px += adv


DIGITS = BMFont('Cancun13')     # FONT_MONODIGIT: the score in the top bar
MAIN12 = BMFont('Cancun12')     # FONT_MAIN12: '/' and '-' that the digit font lacks


def number(im, s, cx, cy, color):
    w = DIGITS.width(s, MAIN12)
    DIGITS.draw(im, s, cx - w // 2, cy - DIGITS.h // 2, color, other=MAIN12)


# ---------------------------------------------------------------- map, path and balls
def curve(path):
    d = open(path, 'rb').read()
    o = 8
    if struct.unpack_from('<I', d, 8)[0] == 1:          # editor control points first
        o = 12 + 4 + struct.unpack_from('<I', d, 12)[0]
    n = struct.unpack_from('<I', d, o)[0]
    x, y = struct.unpack_from('<ff', d, o + 4)
    pts = [(x, y)]
    p = o + 12
    for _ in range(n - 1):
        f, pri, dx, dy = struct.unpack_from('<BBbb', d, p)
        p += 4
        x += dx / 100.0
        y += dy / 100.0
        pts.append((x, y))
    return pts


COL = ['Blue', 'Red', 'Green', 'Yellow', 'Purple', 'White']
BALL = {c: L('b%s.gif' % c, '_b.gif', 0, 32) for c in COL}


def chain(im, pts, front, colors, spacing=32):
    """balls from path index `front` backwards"""
    for k, c in enumerate(colors):
        i = front - k * spacing
        if i < 0:
            break
        x, y = pts[i]
        im.alpha_composite(BALL[c], (int(x - 16), int(y - 16)))


def runs(n, ncol=4, maxrun=3):
    s, last = [], None
    while len(s) < n:
        c = random.choice(COL[:ncol])
        if c == last:
            continue
        s += [c] * random.randint(1, maxrun)
        last = c
    return s[:n]


def base(level, cfile, img):
    bg = Image.open(os.path.join(GAME, 'levels', level, img)).convert('RGBA')
    pts = curve(os.path.join(GAME, 'levels', level, cfile))
    hx, hy = pts[-1]
    bg.alpha_composite(L('Hole.gif', '_Hole.gif'), (int(hx - 44), int(hy - 44)))
    return bg, pts


def frog(im, xy, ball):
    im.alpha_composite(L('frog.gif', '_frog.gif'), (xy[0] - 54, xy[1] - 54))
    im.alpha_composite(BALL[ball], (xy[0] - 16, xy[1] - 4))


def hud(im, level, score, frac, lives=3):
    """the stock top bar: lives, level number, score, progress gauge"""
    im.alpha_composite(L('Menubar.jpg', '_Menubar.gif'))
    t = L('ToadLives.gif', '_toadlives.gif')
    for i in range(lives):
        im.alpha_composite(t, (30 + i * 25, 3))
    number(im, level, 200, 14, (255, 220, 90))
    number(im, score, 319, 14, (255, 240, 0))
    if frac > 0:
        im.alpha_composite(L('gaugegreen.gif', '_gauge.gif').crop((0, 0, int(144 * frac), 18)), (374, 5))


# ---------------------------------------------------------------- Quiz
# ammo groove carved into the bottom edge of the board: a hole at the left end, the balls lie in
# it touching each other. After a shot the leftmost ball rolls into the hole and comes up as the
# frog's spare ball (the slot on its back); the rest roll one place left.
GX0, GX1, GY = 145, 472, 444          # groove span and centre line
HOLE_X = GX0 + 20                     # hole at the left end
SLOT0 = HOLE_X + 32                   # first ball
NSLOT = 9
FROG = (327, 233)
MOUTH = (FROG[0], FROG[1] + 20)       # frog sprite faces down: mouth below, spare slot on its back
BACK = (FROG[0], FROG[1] - 28)


def ball_frame(c, fr):
    return L('b%s.gif' % c, '_b.gif', fr % 47, 32)


def scaled(img, k, dark=0.0):
    sz = max(1, int(32 * k))
    b = img.resize((sz, sz), Image.LANCZOS)
    if dark:
        rgb = Image.blend(b.convert('RGB'), Image.new('RGB', b.size, (0, 0, 0)), dark)
        rgb.putalpha(b.getchannel('A'))
        b = rgb
    return b


def put(im, img, cx, cy):
    im.alpha_composite(img, (int(round(cx - img.width / 2)), int(round(cy - img.height / 2))))


def groove_mask():
    m = Image.new('L', (640, 480), 0)
    ImageDraw.Draw(m).rounded_rectangle((GX0, GY - 18, GX1, GY + 18), radius=18, fill=255)
    return m


def draw_plate(im):
    """carved stone plate around the groove, trimmed with the board frame's own ornaments"""
    mb = L('Menubar.jpg', '_Menubar.gif')
    PX0, PX1, PY0, PY1 = GX0 - 52, GX1 + 52, GY - 32, 472
    plate = Image.new('L', im.size, 0)
    ImageDraw.Draw(plate).rounded_rectangle((PX0, PY0, PX1, PY1 + 20), radius=16, fill=255)
    # stone: the board texture, lighter and warmer like the frame
    stone = Image.blend(im, Image.new('RGBA', im.size, (196, 188, 166, 255)), 0.55)
    shade = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(shade)
    for i in range(PY0, PY1):                                   # light at the top, darker below
        k = (i - PY0) / (PY1 - PY0)
        d.line((PX0, i, PX1, i), fill=(0, 0, 0, int(70 * k)))
    stone.alpha_composite(shade)
    # drop shadow on the board, then the plate
    sh = Image.new('L', im.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle((PX0 + 3, PY0 + 4, PX1 + 3, PY1 + 24), radius=16, fill=150)
    from PIL import ImageFilter
    sh = sh.filter(ImageFilter.GaussianBlur(4))
    im.paste(Image.new('RGBA', im.size, (10, 12, 16, 255)), (0, 0), sh)
    im.paste(stone, (0, 0), plate)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((PX0, PY0, PX1, PY1 + 20), radius=16, outline=(60, 54, 44), width=2)
    d.rounded_rectangle((PX0 + 2, PY0 + 2, PX1 - 2, PY1 + 18), radius=14, outline=(232, 226, 208), width=1)
    # meander band from the bottom frame along the top of the plate
    band = mb.crop((60, 468, 580, 479))
    bx0, bx1 = PX0 + 40, PX1 - 40
    x = bx0
    while x < bx1:
        piece = band.crop((0, 0, min(band.width, bx1 - x), band.height))
        im.alpha_composite(piece, (x, PY0 + 4))
        x += piece.width
    d.line((bx0, PY0 + 15, bx1, PY0 + 15), fill=(70, 62, 50), width=1)
    # spiral medallions from the top bar on both ends, mirrored on the right
    spiral = mb.crop((240, 1, 276, 31))
    sm = Image.new('L', spiral.size, 0)
    ImageDraw.Draw(sm).ellipse((1, 0, spiral.width - 2, spiral.height - 1), fill=255)
    sp = spiral.copy()
    sp.putalpha(Image.composite(spiral.getchannel('A'), Image.new('L', spiral.size, 0), sm))
    for cx, img in ((PX0 + 24, sp), (PX1 - 24, sp.transpose(Image.FLIP_LEFT_RIGHT))):
        d.ellipse((cx - 19, GY - 17, cx + 19, GY + 19), fill=(40, 36, 30))
        put(im, img, cx, GY)
        d.ellipse((cx - 19, GY - 18, cx + 19, GY + 18), outline=(232, 226, 208), width=1)
    # small studs between band and groove ends
    for cx in (PX0 + 44, PX1 - 44):
        for cy in (PY0 + 8,):
            d.ellipse((cx - 3, cy - 3, cx + 3, cy + 3), fill=(232, 226, 208), outline=(60, 54, 44))


def draw_groove(im):
    draw_plate(im)
    m = groove_mask()
    # carved channel: the board darkened, shadow under the top lip, light on the bottom lip
    dark = Image.blend(im, Image.new('RGBA', im.size, (12, 16, 22, 255)), 0.62)
    im.paste(dark, (0, 0), m)
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(sh)
    for i in range(8):
        d.rounded_rectangle((GX0, GY - 18 + i, GX1, GY + 18), radius=18, outline=(0, 0, 0, 70 - i * 8), width=1)
    shm = Image.composite(sh, Image.new('RGBA', im.size, (0, 0, 0, 0)), m)
    im.alpha_composite(shm)
    d = ImageDraw.Draw(im)
    d.arc((GX0, GY - 18, GX0 + 36, GY + 18), 90, 270, fill=(20, 24, 30), width=2)
    d.line((GX0 + 18, GY - 18, GX1 - 18, GY - 18), fill=(25, 30, 36), width=2)            # top lip
    d.line((GX0 + 18, GY + 19, GX1 - 18, GY + 19), fill=(200, 208, 214), width=2)         # bottom lip
    d.arc((GX0, GY - 18, GX0 + 36, GY + 19), 90, 180, fill=(200, 208, 214), width=2)
    d.arc((GX1 - 36, GY - 18, GX1, GY + 19), 0, 90, fill=(200, 208, 214), width=2)
    d.arc((GX1 - 36, GY - 18, GX1, GY + 18), 270, 360, fill=(25, 30, 36), width=2)
    # the hole
    for r, col in ((16, (70, 78, 86)), (14, (14, 16, 20)), (10, (4, 4, 6))):
        d.ellipse((HOLE_X - r, GY - r, HOLE_X + r, GY + r), fill=col)
    d.arc((HOLE_X - 16, GY - 16, HOLE_X + 16, GY + 16), 20, 160, fill=(190, 198, 205), width=2)


def quiz_frame(t, queue, spare, mouth, shot_to, base_im):
    """t: frame number of the shot animation (0 = at rest)"""
    im = base_im.copy()
    draw_groove(im)
    # timeline
    SHOT0, SHOT1 = 6, 14            # mouth ball flies to the chain
    UP0, UP1 = 11, 17               # spare ball moves into the mouth
    ROLL0, ROLL1 = 15, 33           # groove rolls one place left
    NEW0, NEW1 = 32, 37             # dropped ball comes up as the new spare

    def ease(a, b):
        if t <= a: return 0.0
        if t >= b: return 1.0
        x = (t - a) / (b - a)
        return x * x * (3 - 2 * x)

    # groove balls (clipped to the channel); slot -1 is the hole
    s = ease(ROLL0, ROLL1)
    layer = Image.new('RGBA', im.size, (0, 0, 0, 0))
    for k, c in enumerate(queue[:NSLOT + 1]):
        x = SLOT0 + 32 * k - 32 * s
        fr = int(-(32 * s) / 100 * 47) + 3 * k            # roll to the left
        img = ball_frame(c, fr)
        if k == 0 and s > 0:                              # falls into the hole
            if s >= 0.98:
                continue
            k_ = 1 - 0.6 * s
            put(layer, scaled(img, k_, 0.75 * s), x, GY + 3 * s)
        else:
            put(layer, img, x, GY)
    m = groove_mask()
    ImageDraw.Draw(m).ellipse((HOLE_X - 16, GY - 16, HOLE_X + 16, GY + 16), fill=255)
    im.alpha_composite(Image.composite(layer, Image.new('RGBA', im.size, (0, 0, 0, 0)), m))

    # frog, its mouth ball and the spare on its back
    im.alpha_composite(L('frog.gif', '_frog.gif'), (FROG[0] - 54, FROG[1] - 54))
    a = ease(SHOT0, SHOT1)
    if a < 1:
        put(im, ball_frame(mouth, 0), MOUTH[0] + (shot_to[0] - MOUTH[0]) * a, MOUTH[1] + (shot_to[1] - MOUTH[1]) * a)
    u = ease(UP0, UP1)
    if u > 0:                                             # spare slides into the mouth and grows
        put(im, scaled(ball_frame(spare, 0), 0.45 + 0.55 * u), BACK[0], BACK[1] + (MOUTH[1] - BACK[1]) * u)
    else:
        put(im, scaled(ball_frame(spare, 0), 0.45), *BACK)
    n = ease(NEW0, NEW1)
    if n > 0:
        put(im, scaled(ball_frame(queue[0], 0), 0.45 * n), *BACK)
    hud(im, '7-3', '1250', 0.35)
    return im


def quiz():
    im, pts = base('spiral', 'a.dat', 'a.jpg')
    N = len(pts)
    front = int(N * 0.60)                        # where the chains stop
    gap = 3 * 32
    for n in (9, 7, 8):                          # several fixed chains with gaps between them
        chain(im, pts, front, runs(n, 5, 2))
        front -= n * 32 + gap
    shot_to = pts[int(N * 0.60) - 2 * 32]
    queue = runs(12, 5, 2)
    frames = [quiz_frame(t, queue, 'Green', 'Purple', shot_to, im) for t in range(0, 40)]
    frames += [frames[-1]] * 25 + [frames[0]] * 20
    gif = [f.convert('RGB').quantize(colors=255, method=Image.MEDIANCUT) for f in frames]
    gif[0].save(os.path.join(OUT, 'mock_quiz.gif'), save_all=True, append_images=gif[1:], duration=33, loop=0)
    return frames[0]


# ---------------------------------------------------------------- Condition
def condition():
    im, pts = base('cleopatra', 'cleopatra.dat', 'cleopatra.jpg')
    N = len(pts)
    chain(im, pts, int(N * 0.42), runs(40, 5, 3))
    coin = L('COIN.gif', '_COIN.gif', COINF, 36)
    for cx, cy in ((470, 330), (90, 400)):
        im.alpha_composite(coin, (cx - 18, cy - 18))
    frog(im, (178, 213), 'Blue')
    have, need = 214, 300                        # one goal per level; the gauge counts it, not the score
    hud(im, '10-4', '12450', have / need)
    im.alpha_composite(BALL['Blue'].resize((22, 22), Image.LANCZOS), (366, 3))
    number(im, '%d/%d' % (have, need), 452, 14, (255, 255, 255))
    return im


quiz().convert('RGB').save(os.path.join(OUT, 'mock_quiz.png'))
condition().convert('RGB').save(os.path.join(OUT, 'mock_condition.png'))
print('ok')
