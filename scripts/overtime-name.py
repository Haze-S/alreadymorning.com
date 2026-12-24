"""overtime.html 의 게임 이름을 한 번에 바꾼다.
이름을 적는 곳은 overtime.html 맨 위의 한 줄뿐이다: <!-- 게임 이름: ... -->
쓰기: 그 줄을 고친 뒤 python scripts/overtime-name.py
또는 python scripts/overtime-name.py "새 이름" (그 줄까지 고쳐 준다)
제목, 공유 글(og), 설명글, 큰 제목이 따라 바뀐다. 이름에 「: 」 가 있으면 큰 제목은 앞을 작게 두 줄로 보인다."""
import html, pathlib, re, sys

f = pathlib.Path(__file__).resolve().parent.parent / 'overtime.html'
t = f.read_text(encoding='utf-8')
MARK = re.compile(r'<!-- 게임 이름: (.+?) -->')
name = (sys.argv[1] if len(sys.argv) > 1 else MARK.search(t)[1]).strip()
if not name or '--' in name:
    sys.exit('이름이 비었거나 쓸 수 없는 글자가 있습니다')
n = html.escape(name)
head, sep, tail = n.partition(': ')
h1 = f'<small>{head}:</small> {tail}' if sep else n
title = f'{n}, 18:00 정시 퇴근을 노리는 아레나 서바이버'
desc = f'{n}. 결재를 요구하며 몰려드는 직원에게 반려 도장을 던지고 18:00 정시 퇴근을 노리는 데스크톱 아레나 서바이버입니다. 벌써아침 개발, Windows.'

def put(pattern, value):
    global t
    t, k = re.subn(pattern, lambda m: m[1] + value + m[2], t)
    if k != 1:
        sys.exit(f'한 곳이어야 하는데 {k}곳: {pattern}')

put(r'(<!-- 게임 이름: ).+?( -->)', name)
put(r'(<title>).*?(</title>)', title)
put(r'(<meta name="description" content=").*?(">)', desc)
put(r'(<meta property="og:title" content=").*?(">)', title)
put(r'(<meta property="og:description" content=").*?(">)', desc)
put(r'(<h1 id="ot-title">).*?(</h1>)', h1)
f.write_text(t, encoding='utf-8', newline='\n')
print('이름:', name)
try:                                        # 손글씨 글꼴은 쓰는 글자만 뽑아 둔 것이라 없는 글자를 알려 준다
    from fontTools.ttLib import TTFont
    cmap = TTFont(f.parent / 'assets/fonts/gaegu-overtime.woff').getBestCmap()
    miss = [c for c in name if ord(c) not in cmap]
    print('손글씨 글꼴에 없는 글자:', ' '.join(miss) or '없음')
except ImportError:
    print('fontTools 가 없어 글꼴 글자는 확인하지 못했습니다')
