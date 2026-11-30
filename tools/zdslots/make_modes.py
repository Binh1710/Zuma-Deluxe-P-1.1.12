"""Builds the images for the Quiz and Condition modes (needs Pillow; uses mock_modes.py):
  images/zdx_quizgroove.png the ammo groove (1/3 size), drawn centred at (320, 463)
  images/zdx_qballs.png     small balls for the groove: 6 colour columns x 16 roll frames of 11x11
  images/zdx_goalicons.png  8 icons of 22x22 for the Condition gauge: 6 ball colours, special, coin"""
import os, sys
from PIL import Image, ImageFilter, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.argv = [sys.argv[0], GAME, HERE]
src = open(os.path.join(HERE, 'mock_modes.py'), encoding='utf-8').read().split('\nquiz().convert')[0]
exec(src)

S = 3                        # drawn at 3x, saved at 1x
QB = 11                      # small ball size


def groove_small():
    """capsule groove with a rim and the hole at the left end; 9 ball places at 32/3 px"""
    W, H = 340, 48
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 4, 6, 336, 42
    d.rounded_rectangle((x0 - 4, y0 - 4, x1 + 4, y1 + 4), radius=22, fill=(60, 54, 44, 255))          # outer edge
    d.rounded_rectangle((x0 - 2, y0 - 2, x1 + 2, y1 + 2), radius=20, fill=(214, 206, 184, 255))       # stone rim
    d.rounded_rectangle((x0, y0, x1, y1), radius=18, fill=(22, 26, 32, 255))                          # channel
    for i in range(7):                                                                                  # shadow under the top lip
        d.rounded_rectangle((x0, y0 + i, x1, y1), radius=18, outline=(0, 0, 0, 90 - i * 12), width=1)
    d.line((x0 + 18, y1, x1 - 18, y1), fill=(120, 126, 132, 255), width=2)                            # light on the floor edge
    cx, cy = 24, (y0 + y1) // 2
    for r, col in ((15, (70, 78, 86)), (13, (14, 16, 20)), (9, (2, 2, 4))):
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col + (255,))
    d.arc((cx - 15, cy - 15, cx + 15, cy + 15), 20, 160, fill=(190, 198, 205, 255), width=2)
    return im.resize((W // S, H // S), Image.LANCZOS)


def small_balls():
    out = Image.new('RGBA', (QB * 6, QB * 16))
    for i, c in enumerate(['Blue', 'Yellow', 'Red', 'Green', 'Purple', 'White']):
        for f in range(16):
            b = L('b%s.gif' % c, '_b.gif', f * 3, 32).resize((QB, QB), Image.LANCZOS)
            out.alpha_composite(b, (i * QB, f * QB))
    return out


def icons():
    out = Image.new('RGBA', (22 * 8, 22))
    for i, c in enumerate(['Blue', 'Yellow', 'Red', 'Green', 'Purple', 'White']):   # the game's colour order
        out.alpha_composite(BALL[c].resize((22, 22), Image.LANCZOS), (i * 22, 0))
    rb = Image.open(os.path.join(IMG, 'zdx_rainbow.png')).convert('RGBA').resize((22, 22), Image.LANCZOS)
    out.alpha_composite(rb, (6 * 22, 0))
    coin = L('COIN.gif', '_COIN.gif', COINF, 36).resize((22, 22), Image.LANCZOS)
    out.alpha_composite(coin, (7 * 22, 0))
    return out


if __name__ == '__main__':
    g = groove_small()
    g.save(os.path.join(IMG, 'zdx_quizgroove.png'))
    small_balls().save(os.path.join(IMG, 'zdx_qballs.png'))
    icons().save(os.path.join(IMG, 'zdx_goalicons.png'))
    print('ok', g.size)
