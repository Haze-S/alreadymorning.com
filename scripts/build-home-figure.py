"""홈 첫 화면의 아파트 선 그림(SVG)을 만들어 index.html 의 표식 사이에 넣는다.
쓰기: python scripts/build-home-figure.py
좌표는 등각 투영. 그림은 이 파일이 전부 계산하고, 스크립트가 꺼져도 그대로 보인다."""
import re, pathlib
C, S, F, B = .866, .5, 32, 32            # 투영 값, 층 높이, 창 한 칸 너비

def p(x, y, z=0): return (round((x - y) * C, 1), round((x + y) * S - z, 1))
def poly(pts, cls): return f'<path class="{cls}" d="M' + 'L'.join(f'{a:g} {b:g}' for a, b in pts) + 'Z"/>'
def line(a, b, cls='ln'): return f'<path class="{cls}" d="M{a[0]:g} {a[1]:g}L{b[0]:g} {b[1]:g}"/>'

def box(x, y, w, d, z0, z1, a='fa', b='fb', r='rf'):
    X, Y = x + w, y + d
    return (poly([p(x, Y, z0), p(X, Y, z0), p(X, Y, z1), p(x, Y, z1)], a)
          + poly([p(X, Y, z0), p(X, y, z0), p(X, y, z1), p(X, Y, z1)], b)
          + poly([p(x, y, z1), p(X, y, z1), p(X, Y, z1), p(x, Y, z1)], r))

# 이름, x, y, 가로 칸, 세로 칸, 층, 아침까지 불이 켜진 창(면, 칸, 층)
HOMES = [
 ('a', 24, 24, 3, 3, 8, {('l',0,6),('l',2,5),('l',1,3),('r',1,6),('r',2,4),('r',0,7)}),
 ('b', 176, 24, 5, 2, 5, {('l',1,3),('l',3,4),('r',0,2),('l',4,2),('r',1,4)}),
 ('c', 24, 176, 2, 5, 5, {('l',0,3),('r',1,4),('r',3,3),('r',4,1),('l',1,1)}),
 ('d', 160, 160, 3, 3, 3, {('l',1,1),('r',2,2),('r',0,1),('l',0,2)}),
 ('e', 312, 224, 2, 4, 2, {('l',0,1),('r',2,1)}),
]
out = [box(0, 0, 400, 368, -16, 0, 'fa', 'fb', 'gd')]
for y in (144,):                                   # 길
    out += [line(p(8, y), p(392, y), 'rd')]
out += [line(p(136, 8), p(136, 360), 'rd')]
for n, x, y, bw, bd, fl, lit in HOMES:
    w, d, h = bw * B, bd * B, fl * F + 8
    out.append(poly([p(x, y), p(x + w, y), p(x + w, y + d), p(x, y + d)], 'ft'))
for n, x, y, bw, bd, fl, lit in HOMES:
    w, d, h = bw * B, bd * B, fl * F + 8
    cx, cy = p(x + w / 2, y + d / 2, h / 2)
    g = [box(x, y, w, d, 0, h)]
    for f in range(fl):
        z = f * F + 9
        for i in range(bw):
            u = x + i * B + 8
            pts = [p(u, y + d, z), p(u + 16, y + d, z), p(u + 16, y + d, z + 18), p(u, y + d, z + 18)]
            g.append(poly(pts, 'w on' if ('l', i, f) in lit else 'w'))
        for i in range(bd):
            v = y + d - i * B - 8
            pts = [p(x + w, v, z), p(x + w, v - 16, z), p(x + w, v - 16, z + 18), p(x + w, v, z + 18)]
            g.append(poly(pts, 'w on' if ('r', i, f) in lit else 'w'))
    if n == 'a':                                    # 옥상 시계판
        g.append(line(p(x + 16, y + 80, h), p(x + 16, y + 80, h + 16)) + line(p(x + 80, y + 80, h), p(x + 80, y + 80, h + 16)))
        g.append(box(x + 4, y + 76, 88, 6, h + 14, h + 54, 'bd', 'fb', 'rf'))
        tx, ty = p(x + 48, y + 82, h + 23)
        g.append(f'<text class="ck" transform="matrix(.866 .5 0 1 {tx:g} {ty:g})" text-anchor="middle">06:00</text>')
    elif n in 'bc':                                 # 옥상 계단실과 안테나
        g.append(box(x + 16, y + 16, 32, 32, h, h + 24))
        a = p(x + 24, y + 24, h + 24); b = p(x + 24, y + 24, h + 64)
        g.append(line(a, b) + line((b[0] - 8, b[1] + 8), (b[0] + 8, b[1] + 8)) + line((b[0] - 5, b[1] + 16), (b[0] + 5, b[1] + 16)))
    elif n == 'e':
        g.append(box(x + 16, y + 72, 32, 40, h, h + 14))
    out.append(f'<g class="hs" data-c="{cx:g} {cy:g}">' + ''.join(g) + '</g>')
x0, x1 = p(0, 368)[0] - 4, p(400, 0)[0] + 4
y0, y1 = p(24, 24, 8 * F + 8)[1] - 20, p(400, 368, -16)[1] + 4
svg = (f'<svg class="hm-fig" data-fig viewBox="{x0:g} {y0:g} {x1 - x0:g} {y1 - y0:g}" role="img" '
       'aria-label="아침 6시, 아직 불이 켜진 창이 남은 아파트 단지를 가는 선으로 그린 그림">' + ''.join(out) + '</svg>')
f = pathlib.Path(__file__).parent.parent / 'index.html'
t = f.read_text(encoding='utf-8')
t = re.sub(r'(<!-- fig -->).*?(<!-- /fig -->)', lambda m: m[1] + svg + m[2], t, flags=re.S)
f.write_text(t, encoding='utf-8', newline='\n')
print(len(svg), svg[:120])
