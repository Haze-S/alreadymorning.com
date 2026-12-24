"""오버타임 페이지의 게임 화면 다섯 장을 새 캡처로 바꾼다.
쓰기: python scripts/overtime-shots.py <캡처 폴더>
폴더의 그림을 이름 순서대로 다섯 장 읽는다. 순서는 아래 SLOTS 와 같아야 한다.
1280x720 webp 로 줄이고 한 장이 200KB 를 넘지 않게 품질을 낮춘다. Pillow 가 필요하다."""
import pathlib, sys
from PIL import Image

SLOTS = ['swarm', 'levelup', 'lunch', 'boss', 'clockout']   # 몰려오는 직원, 레벨업, 점심시간 상점, 보스, 정시 퇴근
OUT = pathlib.Path(__file__).resolve().parent.parent / 'assets/img/overtime'
LIMIT = 200_000

src = sorted(p for p in pathlib.Path(sys.argv[1]).iterdir() if p.suffix.lower() in ('.png', '.jpg', '.jpeg', '.webp'))
if len(src) != len(SLOTS):
    sys.exit(f'그림이 다섯 장이어야 합니다. 지금 {len(src)}장: {[p.name for p in src]}')
OUT.mkdir(parents=True, exist_ok=True)
for p, name in zip(src, SLOTS):
    im = Image.open(p).convert('RGB')
    if abs(im.width / im.height - 16 / 9) > .01:
        sys.exit(f'{p.name} 이 16:9 가 아닙니다: {im.size}')
    im = im.resize((1280, 720), Image.LANCZOS)
    for q in range(84, 40, -6):
        im.save(OUT / f'{name}.webp', quality=q, method=6)
        if (OUT / f'{name}.webp').stat().st_size <= LIMIT:
            break
    print(f'{p.name} -> {name}.webp 품질 {q} {(OUT / f"{name}.webp").stat().st_size // 1000}KB')
