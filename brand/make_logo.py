# Firmiana 厂商标记：掌状五裂梧桐叶（确定性作图，改数字即可迭代）
import math
from PIL import Image, ImageDraw

SS, SIZE = 8, 512
ACCENT = (95, 211, 166, 255)      # #5fd3a6
DARKBG = (13, 15, 18, 255)        # #0d0f12

LOBES  = [(0, 1.00), (-66, 0.92), (66, 0.92)]
NOTCH  = 0.36      # 凹口深度：越小裂得越开
TIPW   = 20         # 裂片尖端两侧的展开角（保住尖端不被磨圆）
NOTCHW = 7         # 凹口两侧的展开角
BASE   = 0.34
STEM_W, STEM_L = 0.085, 0.30
SMOOTH = 2         # Chaikin 迭代：多了会把裂口磨没

def chaikin(pts, it):
    for _ in range(it):
        out = []
        for i in range(len(pts)):
            (x0,y0),(x1,y1) = pts[i], pts[(i+1) % len(pts)]
            out += [(0.75*x0+0.25*x1, 0.75*y0+0.25*y1),
                    (0.25*x0+0.75*x1, 0.25*y0+0.75*y1)]
        pts = out
    return pts

def polar(deg, r, cx, cy, R):
    a = math.radians(deg - 90)
    return (cx + math.cos(a)*r*R, cy + math.sin(a)*r*R)

def leaf(cx, cy, R):
    o = sorted(LOBES, key=lambda t: t[0])
    p = []
    for i, (deg, rad) in enumerate(o):
        if i > 0:                                    # 凹口：三点保住 V 形
            m = (o[i-1][0] + deg) / 2
            p += [polar(m-NOTCHW, NOTCH*1.12, cx,cy,R),
                  polar(m,        NOTCH,      cx,cy,R),
                  polar(m+NOTCHW, NOTCH*1.12, cx,cy,R)]
        p += [polar(deg-TIPW, rad*0.86, cx,cy,R),     # 裂片：三点保住尖端
              polar(deg,      rad,      cx,cy,R),
              polar(deg+TIPW, rad*0.86, cx,cy,R)]
    r_, l_ = o[-1][0], o[0][0]
    p += [polar((r_+180)/2, 0.55, cx,cy,R),
          polar(180,        BASE, cx,cy,R),
          polar((l_-180)/2, 0.55, cx,cy,R)]
    return chaikin(p, SMOOTH)

def render(bg, path):
    S = SIZE*SS
    im = Image.new('RGBA', (S,S), bg or (0,0,0,0))
    d = ImageDraw.Draw(im)
    if bg: d.rounded_rectangle([0,0,S-1,S-1], radius=int(S*0.22), fill=bg)
    cx, cy, R = S*0.5, S*0.44, S*0.36
    bx, by = polar(180, BASE, cx, cy, R); hw = STEM_W*R*0.5
    d.polygon([(bx-hw,by),(bx+hw,by),(bx+hw*0.5,by+STEM_L*R),(bx-hw*0.5,by+STEM_L*R)], fill=ACCENT)
    d.polygon(leaf(cx,cy,R), fill=ACCENT)
    im.resize((SIZE,SIZE), Image.LANCZOS).save(path)

render(None,   'logo_mark_512.png')
render(DARKBG, 'logo_512.png')

im = Image.open('logo_mark_512.png').convert('RGBA')
print('bbox', im.getchannel('A').getbbox())
s = im.resize((34,34), Image.LANCZOS).getchannel('A')
a = list(s.get_flattened_data())
print('\n'.join(''.join('#' if a[y*34+x]>110 else '.' for x in range(34)) for y in range(34)))
