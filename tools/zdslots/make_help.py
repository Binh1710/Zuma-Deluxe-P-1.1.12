"""Builds the Instructions pictures for the Quiz and Condition modes (needs Pillow; uses mock_modes.py):
  images/zdx_helpquiz.png  shown on the game's HelpScreen when a [Modes] QuizHelp level starts
  images/zdx_helpcond.png  same for ConditionHelp
  images/zdx_helptime.png  same for TimelessHelp
  images/zdx_helpballs1..3.png  the new special balls of stage 5 / 7 / 9 ([Help] Balls1..3)
Both are images/helpfront.jpg (title, frame, six panels) with new panel contents, drawn with the
game's own sprites and the Cancun12 font like the stock instructions. 640x480, the game's OK
button sits under the panels."""
import os, sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.argv = [sys.argv[0], GAME, HERE]
src = open(os.path.join(HERE, 'mock_modes.py'), encoding='utf-8').read().split('\nquiz().convert')[0]
exec(src)

TEXT = BMFont('Cancun12')
YEL = (255, 232, 30)
# panel interiors in helpfront.jpg
COLS = [(14, 204), (228, 411), (435, 626)]
ROWS = [(55, 247), (268, 425)]
PANELS = [(x0, y0, x1, y1) for (y0, y1) in ROWS for (x0, x1) in COLS]


TITLE = BMFont('nativealien48')        # the game's title font (same family as "INSTRUCTIONS")
CAP = 23                                 # letter height of "INSTRUCTIONS" in helpfront.jpg
# the font image's 'M' cell (x 511..577) starts with the tail of the 'L' bar: blank that part
ImageDraw.Draw(TITLE.mask).rectangle((511, 0, 535, TITLE.mask.height), fill=0)


def title(im, text):
    """replaces "INSTRUCTIONS" with text, same look: olive gradient, dark edge, soft shadow"""
    from PIL import ImageFilter
    # stone behind the old title: tiles of the empty strip at the left, mirrored every other time
    src = im.crop((0, 0, 150, 37))
    for i, x in enumerate(range(150, 500, 150)):
        im.paste(src.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if i % 2 == 0 else src, (x, 0))
    m = Image.new('RGBA', (TITLE.width(text) + 20, TITLE.h + 10), (0, 0, 0, 0))
    TITLE.draw(m, text, 10, 5, (255, 255, 255), shadow=None)
    m = m.crop(m.getchannel('A').getbbox())
    k = CAP / m.height
    big = m.getchannel('A').resize((max(1, int(m.width * k * 1.3)) * 2, CAP * 2), Image.Resampling.LANCZOS)
    big = big.filter(ImageFilter.MinFilter(3))                 # thinner strokes, wider letters, like the original
    m = Image.new('RGBA', (big.width // 2, CAP))
    m.putalpha(big.resize(m.size, Image.Resampling.LANCZOS))
    pad = 4
    a = Image.new('L', (m.width + 2 * pad, m.height + 2 * pad))
    a.paste(m.getchannel('A'), (pad, pad))
    grad = Image.new('RGBA', a.size)
    gd = ImageDraw.Draw(grad)
    for y in range(a.height):                                  # light yellow-green to olive
        t = min(1.0, max(0.0, (y - pad) / CAP))
        gd.line((0, y, a.width, y), fill=(int(238 - 70 * t), int(242 - 62 * t), int(175 - 90 * t), 255))
    body = Image.new('RGBA', a.size, (0, 0, 0, 0))
    body.paste(grad, (0, 0), a)
    edge = Image.new('RGBA', a.size, (80, 76, 12, 0))
    edge.putalpha(a.filter(ImageFilter.MaxFilter(3)))
    shadow = Image.new('RGBA', a.size, (0, 0, 0, 0))
    shadow.paste(Image.new('RGBA', a.size, (20, 20, 0, 140)), (2, 2), a.filter(ImageFilter.MaxFilter(3)))
    out = Image.new('RGBA', a.size, (0, 0, 0, 0))
    for layer in (shadow, edge, body):
        out.alpha_composite(layer)
    im.alpha_composite(out, (320 - out.width // 2, 11 - pad))


def blank(name, head='NEW GAME MODE: '):
    im = Image.open(os.path.join(IMG, 'helpfront.jpg')).convert('RGBA')
    title(im, head + name.upper())
    back = Image.open(os.path.join(IMG, 'helpback.jpg')).convert('RGBA')
    for i, (x0, y0, x1, y1) in enumerate(PANELS):
        w, h = x1 - x0 + 1, y1 - y0 + 1
        sx, sy = (i % 3) * 50 + 8, (i // 3) * 20 + 8               # a different patch of stone for each
        im.paste(back.crop((sx, sy, sx + w, sy + h)), (x0, y0))
        TEXT.draw(im, '%d.' % (i + 1), x0 + 4, y1 - TEXT.h - 2, YEL)
    return im


def lines(im, p, rows, y=None):
    """centred lines of text in panel p, from y (default: lower part of the panel)"""
    x0, y0, x1, y1 = PANELS[p]
    lh = TEXT.h + 3
    if y is None:
        y = y1 - 10 - lh * len(rows)
    for r in rows:
        TEXT.draw(im, r, (x0 + x1) // 2 - TEXT.width(r) // 2, y, YEL)
        y += lh


def centre(p):
    x0, y0, x1, y1 = PANELS[p]
    return (x0 + x1) // 2, (y0 + y1) // 2 + 12


def ball(im, c, x, y, k=1.0):
    put(im, scaled(BALL[c], k) if k != 1.0 else BALL[c], x, y)


def row_of(im, cols, x, y, k=1.0, gap=None):
    gap = gap or int(32 * k)
    x -= gap * (len(cols) - 1) / 2
    for c in cols:
        if c:
            ball(im, c, x, y, k)
        x += gap


def arrow(im, x0, y0, x1, y1, col=YEL):
    d = ImageDraw.Draw(im)
    d.line((x0, y0, x1, y1), fill=(0, 0, 0, 255), width=5)
    d.line((x0, y0, x1, y1), fill=col + (255,), width=3)
    import math
    a = math.atan2(y1 - y0, x1 - x0)
    pts = [(x1, y1), (x1 - 10 * math.cos(a - 0.5), y1 - 10 * math.sin(a - 0.5)),
           (x1 - 10 * math.cos(a + 0.5), y1 - 10 * math.sin(a + 0.5))]
    d.polygon(pts, fill=col + (255,), outline=(0, 0, 0, 255))


def hole(im, x, y, k=0.8):
    h = L('Hole.gif', '_Hole.gif')
    put(im, h.resize((int(h.width * k), int(h.height * k)), Image.Resampling.LANCZOS), x, y)


def icon(im, cell, x, y, size=22):
    ic = Image.open(os.path.join(IMG, 'zdx_goalicons.png')).convert('RGBA').crop((cell * 22, 0, cell * 22 + 22, 22))
    put(im, ic.resize((size, size), Image.Resampling.LANCZOS) if size != 22 else ic, x, y)


def gauge(im, x, y, cell, num, frac):
    """the top bar's gauge as Condition shows it: icon at the left end, the number still needed"""
    mb = L('Menubar.jpg', '_Menubar.gif').crop((366, 0, 528, 28))
    put(im, mb, x, y)
    gx, gy = x - mb.width // 2 + 8, y - mb.height // 2 + 5
    if frac > 0:
        im.alpha_composite(L('gaugegreen.gif', '_gauge.gif').crop((0, 0, int(144 * frac), 18)), (gx, gy))
    icon(im, cell, gx + 2, gy + 9)
    DIGITS.draw(im, num, gx + 16, gy + 9 - DIGITS.h // 2, (255, 255, 255))


def quiz():
    im = blank('quiz')
    # 1. the chain rolls in and stops
    cx, cy = centre(0)
    row_of(im, ['Red', 'Red', 'Blue', 'Green', 'Green', 'Yellow'], cx, cy - 40, 0.8)
    d = ImageDraw.Draw(im)
    sx = cx + 3 * 26 - 2
    d.rectangle((sx - 3, cy - 62, sx + 3, cy - 18), fill=(0, 0, 0, 255))
    d.rectangle((sx - 2, cy - 61, sx + 2, cy - 19), fill=(230, 40, 30, 255))
    lines(im, 0, ['THE CHAIN STOPS', 'CLEAR EVERY BALL', 'TO WIN'])
    # 2. the ammo groove: shots come in this order
    cx, cy = centre(1)
    g = Image.open(os.path.join(IMG, 'zdx_quizgroove.png')).convert('RGBA')
    g = g.resize((g.width * 3 // 2, g.height * 3 // 2), Image.Resampling.LANCZOS)
    put(im, g, cx, cy - 40)
    gx0 = cx - g.width // 2
    for i, c in enumerate(['Green', 'Red', 'Red', 'Blue', 'Yellow', 'Green', 'Blue', 'Red']):
        ball(im, c, gx0 + 28 + i * 16, cy - 40, 0.5)
    lines(im, 1, ['YOUR BALLS COME', 'IN THIS ORDER.', 'NO NEW ONES'])
    # 3. think where each ball goes
    cx, cy = centre(2)
    fr = L('frog.gif', '_frog.gif')
    fr = fr.resize((fr.width * 2 // 3, fr.height * 2 // 3), Image.Resampling.LANCZOS)
    put(im, fr, cx, cy - 40)
    ball(im, 'Blue', cx, cy - 30, 0.7)
    arrow(im, cx + 22, cy - 28, cx + 62, cy - 58)
    lines(im, 2, ['PLAN EVERY SHOT', 'DONT WASTE', 'A SINGLE BALL'])
    # 4. out of balls: the chain goes into the pit
    cx, cy = centre(3)
    hole(im, cx - 50, cy - 30)
    row_of(im, ['Green', 'Purple', 'Purple', 'Red'], cx + 30, cy - 30, 0.75)
    arrow(im, cx - 2, cy - 2, cx - 34, cy - 2)
    lines(im, 3, ['OUT OF BALLS?', 'THE REST ROLLS', 'INTO THE PIT'])
    # 5. combos save shots
    cx, cy = centre(4)
    row_of(im, ['Yellow', 'Yellow', 'Blue', 'Blue', 'Yellow'], cx, cy - 48, 0.75)
    row_of(im, ['Yellow', 'Yellow', None, None, 'Yellow'], cx, cy - 12, 0.75)
    ball(im, 'Blue', cx + 12, cy + 12 - 24 + 8, 0.75)
    arrow(im, cx + 12, cy + 20, cx + 12, cy + 2)
    lines(im, 4, ['CLEAR THE MIDDLE', 'TO JOIN THE ENDS'])
    # 6. no power-ups, no special balls
    cx, cy = centre(5)
    d = ImageDraw.Draw(im)
    rb = Image.open(os.path.join(IMG, 'zdx_rainbow.png')).convert('RGBA')
    put(im, rb.resize((30, 30), Image.Resampling.LANCZOS), cx - 22, cy - 40)
    icon(im, 7, cx + 22, cy - 40, 30)
    d.ellipse((cx - 50, cy - 74, cx + 50, cy - 6), outline=(0, 0, 0, 255), width=6)
    d.ellipse((cx - 50, cy - 74, cx + 50, cy - 6), outline=(230, 40, 30, 255), width=4)
    d.line((cx - 36, cy - 64, cx + 36, cy - 16), fill=(230, 40, 30, 255), width=4)
    lines(im, 5, ['NO POWER-UPS', 'NO SPECIAL BALLS'])
    return im


def condition():
    im = blank('condition')
    # 1. the bar shows the goal, not the score
    cx, cy = centre(0)
    gauge(im, cx, cy - 45, 2, '60', 0.0)
    lines(im, 0, ['THE BAR SHOWS', 'YOUR GOAL', 'NOT THE SCORE'])
    # 2. a colour goal
    cx, cy = centre(1)
    icon(im, 2, cx - 52, cy - 45, 28)
    arrow(im, cx - 34, cy - 45, cx - 14, cy - 45)
    row_of(im, ['Red', 'Red', 'Red'], cx + 22, cy - 45, 0.8)
    lines(im, 1, ['DESTROY BALLS', 'OF THIS COLOUR'])
    # 3. special balls / coins
    cx, cy = centre(2)
    icon(im, 6, cx - 40, cy - 48, 30)
    TEXT.draw(im, 'OR', cx - TEXT.width('OR') // 2, cy - 48 - TEXT.h // 2, YEL)
    icon(im, 7, cx + 40, cy - 48, 30)
    lines(im, 2, ['OR SPECIAL BALLS', 'OR COINS'])
    # 4. the number counts down
    cx, cy = centre(3)
    for i, (n, x) in enumerate((('60', cx - 56), ('57', cx), ('0', cx + 56))):
        DIGITS.draw(im, n, x - DIGITS.width(n) // 2, cy - 40 - DIGITS.h // 2, (255, 255, 255))
    arrow(im, cx - 40, cy - 40, cx - 18, cy - 40)
    arrow(im, cx + 18, cy - 40, cx + 40, cy - 40)
    lines(im, 3, ['THE NUMBER SHOWS', 'WHAT IS LEFT'])
    # 5. at 0 the chain stops growing
    cx, cy = centre(4)
    gauge(im, cx, cy - 55, 2, '0', 1.0)
    row_of(im, ['Blue', 'Green', 'Yellow', None], cx, cy - 18, 0.7)
    d = ImageDraw.Draw(im)
    x = cx + 33
    d.ellipse((x - 11, cy - 29, x + 11, cy - 7), outline=(0, 0, 0, 255), width=4)
    d.ellipse((x - 11, cy - 29, x + 11, cy - 7), outline=(230, 40, 30, 255), width=2)
    d.line((x - 7, cy - 25, x + 7, cy - 11), fill=(230, 40, 30, 255), width=2)
    lines(im, 4, ['AT 0 NO NEW', 'BALLS COME'])
    # 6. clear the rest to win
    cx, cy = centre(5)
    hole(im, cx - 50, cy - 35)
    row_of(im, ['Green', 'Green', 'Purple'], cx + 30, cy - 35, 0.75)
    lines(im, 5, ['CLEAR THE REST', 'TO WIN'])
    return im


def time_ball(im, c, x, y, k=1.0):
    b = BALL[c].copy()
    b.alpha_composite(Image.open(os.path.join(IMG, 'zdx_time.png')).convert('RGBA'))
    put(im, b.resize((int(32 * k), int(32 * k)), Image.Resampling.LANCZOS) if k != 1.0 else b, x, y)


def clock(im, x, y, s, col=(255, 255, 255)):
    DIGITS.draw(im, s, x - DIGITS.width(s, MAIN12) // 2, y - DIGITS.h // 2, col, other=MAIN12)


def timeless():
    im = blank('timeless')
    # 1. a countdown on the bar
    cx, cy = centre(0)
    mb = L('Menubar.jpg', '_Menubar.gif').crop((366, 0, 528, 28))
    put(im, mb, cx, cy - 45)
    clock(im, cx, cy - 45, '95.4')
    lines(im, 0, ['BEAT THE CLOCK', 'CLEAR THE LEVEL', 'BEFORE IT ENDS'])
    # 2. at 0.0 the balls rush into the pit
    cx, cy = centre(1)
    clock(im, cx, cy - 70, '0.0', (255, 70, 50))
    hole(im, cx - 50, cy - 30)
    row_of(im, ['Red', 'Green', 'Blue', 'Yellow'], cx + 30, cy - 30, 0.75)
    arrow(im, cx - 2, cy - 2, cx - 34, cy - 2)
    lines(im, 1, ['AT 0.0 THE BALLS', 'RUSH INTO THE PIT'])
    # 3. the arrow ball
    cx, cy = centre(2)
    row_of(im, ['Blue', None, 'Green'], cx, cy - 45, 0.9, 50)
    time_ball(im, 'Red', cx, cy - 45, 1.4)
    lines(im, 2, ['DESTROY BALLS', 'WITH AN ARROW'])
    # 4. +2 seconds each
    cx, cy = centre(3)
    time_ball(im, 'Yellow', cx - 30, cy - 35, 1.2)
    arrow(im, cx - 8, cy - 35, cx + 14, cy - 35)
    clock(im, cx + 44, cy - 35, '+2s', YEL)
    lines(im, 3, ['EACH ONE GIVES', '2 MORE SECONDS'])
    # 5. time up costs a life
    cx, cy = centre(4)
    t = L('ToadLives.gif', '_toadlives.gif')
    t = t.resize((t.width * 3 // 2, t.height * 3 // 2), Image.Resampling.LANCZOS)
    for i in range(3):
        put(im, t, cx - 40 + i * 40, cy - 40)
    d = ImageDraw.Draw(im)
    x = cx + 40
    d.line((x - 16, cy - 56, x + 16, cy - 24), fill=(0, 0, 0, 255), width=7)
    d.line((x - 16, cy - 24, x + 16, cy - 56), fill=(0, 0, 0, 255), width=7)
    d.line((x - 16, cy - 56, x + 16, cy - 24), fill=(230, 40, 30, 255), width=4)
    d.line((x - 16, cy - 24, x + 16, cy - 56), fill=(230, 40, 30, 255), width=4)
    lines(im, 4, ['TIME UP', 'COSTS A LIFE'])
    # 6. the clock starts again
    cx, cy = centre(5)
    clock(im, cx - 40, cy - 40, '0.0', (255, 70, 50))
    arrow(im, cx - 18, cy - 40, cx + 8, cy - 40)
    clock(im, cx + 40, cy - 40, '108.0')
    lines(im, 5, ['THE CLOCK STARTS', 'AGAIN EACH TRY'])
    return im


def special(im, kind, c, x, y, k=1.0, num=None):
    """a ball of colour c with the kind's overlay, like the game draws it (scale k)"""
    b = BALL['White' if kind == 'rainbow' else c].copy()
    files = {'rainbow': 'zdx_rainbow', 'skull': 'zdx_skull', 'frog': 'zdx_frog', 'bomb': 'zdx_bomb',
             'chameleon': 'zdx_chameleon', 'lock': 'zdx_lock'}
    o = Image.open(os.path.join(IMG, files[kind] + '.png')).convert('RGBA')
    b.alpha_composite(o, ((32 - o.width) // 2, (32 - o.height) // 2))
    if num:
        f = BMFont('Cancun10')
        f.draw(b, num, 16 - f.width(num) // 2, 16 - f.h // 2, (255, 240, 200))
    if k != 1.0:
        b = b.resize((int(32 * k), int(32 * k)), Image.Resampling.LANCZOS)
    put(im, b, x, y)


def name_panel(im, p, kind, c, name, num=None):
    cx, cy = centre(p)
    special(im, kind, c, cx, cy - 40, 1.8, num)
    lines(im, p, [name])


def balls1():
    im = blank('NEW SPECIAL BALLS', head='')
    # rainbow
    name_panel(im, 0, 'rainbow', 'White', 'RAINBOW BALL')
    cx, cy = centre(1)
    row_of(im, ['Red', 'Red', None, 'Red'], cx, cy - 45, 0.8)
    special(im, 'rainbow', 'White', cx + 13, cy - 45, 0.8)
    lines(im, 1, ['MATCHES', 'ANY COLOUR'])
    cx, cy = centre(2)
    row_of(im, ['Blue', 'Blue', None, 'Green', 'Green'], cx, cy - 45, 0.8)
    special(im, 'rainbow', 'White', cx, cy - 45, 0.8)
    lines(im, 2, ['IT JOINS THE', 'BIGGER RUN'])
    # frog
    name_panel(im, 3, 'frog', 'Green', 'FROG BALL')
    cx, cy = centre(4)
    row_of(im, ['Yellow', 'Blue', 'Yellow', 'Red', 'Yellow'], cx, cy - 50, 0.75)
    arrow(im, cx, cy - 34, cx, cy - 20)
    row_of(im, [None, 'Blue', None, 'Red', None], cx, cy - 4, 0.75)
    lines(im, 4, ['CLEARS EVERY BALL', 'OF ITS COLOUR'])
    cx, cy = centre(5)
    clock(im, cx, cy - 40, '+10', YEL)
    lines(im, 5, ['POINTS FOR', 'EACH BALL'])
    return im


def balls2():
    im = blank('NEW SPECIAL BALLS', head='')
    # skull
    name_panel(im, 0, 'skull', 'Purple', 'SKULL BALL')
    cx, cy = centre(1)
    hole(im, cx - 50, cy - 40, 0.7)
    m = Image.open(os.path.join(IMG, 'zdx_minifrog.png')).convert('RGBA')
    put(im, m, cx - 10, cy - 40)
    arrow(im, cx + 8, cy - 40, cx + 30, cy - 40)
    lines(im, 1, ['A LITTLE FROG', 'JUMPS OUT', 'OF THE PIT'])
    cx, cy = centre(2)
    row_of(im, ['Red', 'Green', 'Blue', 'Yellow'], cx + 16, cy - 40, 0.75)
    put(im, m, cx - 52, cy - 40)
    lines(im, 2, ['IT EATS BALLS', 'AT THE FRONT'])
    # chameleon
    name_panel(im, 3, 'chameleon', 'Green', 'CHAMELEON')
    cx, cy = centre(4)
    special(im, 'chameleon', 'Green', cx - 50, cy - 40, 1.0)
    arrow(im, cx - 32, cy - 40, cx - 12, cy - 40)
    special(im, 'chameleon', 'Blue', cx + 6, cy - 40, 1.0)
    arrow(im, cx + 24, cy - 40, cx + 44, cy - 40)
    special(im, 'chameleon', 'Red', cx + 62, cy - 40, 1.0)
    lines(im, 4, ['CHANGES COLOUR', 'EVERY 3 SECONDS'])
    cx, cy = centre(5)
    b = BALL['Yellow'].copy()
    b = Image.blend(b, Image.new('RGBA', b.size, (255, 255, 255, 0)), 0.5)
    b.putalpha(BALL['Yellow'].getchannel('A'))
    put(im, b.resize((58, 58), Image.Resampling.LANCZOS), cx, cy - 40)
    lines(im, 5, ['IT FLASHES WHITE', 'JUST BEFORE'])
    return im


def balls3():
    im = blank('NEW SPECIAL BALLS', head='')
    # bomb
    name_panel(im, 0, 'bomb', 'Red', 'BOMB BALL', '10')
    cx, cy = centre(1)
    special(im, 'bomb', 'Blue', cx - 30, cy - 40, 1.2, '3')
    clock(im, cx + 34, cy - 40, '+50', YEL)
    lines(im, 1, ['CLEAR IT BEFORE', 'THE COUNT ENDS'])
    cx, cy = centre(2)
    clock(im, cx - 40, cy - 40, '0', (255, 70, 50))
    arrow(im, cx - 26, cy - 40, cx - 6, cy - 40)
    row_of(im, ['Green', 'Yellow', 'Purple'], cx + 34, cy - 40, 0.7)
    arrow(im, cx + 6, cy - 22, cx + 64, cy - 22, (255, 90, 60))
    lines(im, 2, ['AT 0 THE CHAIN', 'SPEEDS UP'])
    # lock
    name_panel(im, 3, 'lock', 'Yellow', 'LOCK BALL')
    cx, cy = centre(4)
    row_of(im, ['Yellow', None, 'Yellow'], cx, cy - 40, 0.8, 30)
    special(im, 'lock', 'Yellow', cx, cy - 40, 0.8)
    d = ImageDraw.Draw(im)
    d.line((cx - 34, cy - 60, cx + 34, cy - 20), fill=(0, 0, 0, 255), width=6)
    d.line((cx - 34, cy - 60, cx + 34, cy - 20), fill=(230, 40, 30, 255), width=3)
    lines(im, 4, ['IT MATCHES', 'NOTHING'])
    cx, cy = centre(5)
    special(im, 'lock', 'Purple', cx - 20, cy - 40, 1.0)
    ball(im, 'Green', cx + 12, cy - 40, 1.0)
    arrow(im, cx + 50, cy - 40, cx + 30, cy - 40)
    clock(im, cx + 62, cy - 40, 'x2', YEL)
    lines(im, 5, ['HIT NEXT TO IT', 'TWICE TO OPEN'])
    return im


if __name__ == '__main__':
    quiz().convert('RGB').save(os.path.join(IMG, 'zdx_helpquiz.png'))
    condition().convert('RGB').save(os.path.join(IMG, 'zdx_helpcond.png'))
    timeless().convert('RGB').save(os.path.join(IMG, 'zdx_helptime.png'))
    balls1().convert('RGB').save(os.path.join(IMG, 'zdx_helpballs1.png'))
    balls2().convert('RGB').save(os.path.join(IMG, 'zdx_helpballs2.png'))
    balls3().convert('RGB').save(os.path.join(IMG, 'zdx_helpballs3.png'))
    print('ok')
