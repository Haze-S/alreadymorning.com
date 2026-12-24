/* 1. 페이지를 내리면 게임 시계가 9시에서 18시로 간다. 2. 서류를 누르면 반려 도장이 찍힌다. */
(() => {
  const clock = document.querySelector('[data-clock]'), bar = document.querySelector('[data-bar]');
  let queued = false;
  const tick = () => {
    queued = false;
    const end = document.documentElement.scrollHeight - innerHeight;
    const k = end > 0 ? Math.min(1, Math.max(0, scrollY / end)) : 0;
    const m = 540 + Math.round(k * 54) * 10;
    clock.textContent = String(m / 60 | 0).padStart(2, '0') + ':' + String(m % 60).padStart(2, '0');
    bar.style.transform = `scaleX(${k})`;
  };
  addEventListener('scroll', () => { if (!queued) { queued = true; requestAnimationFrame(tick); } }, { passive: true });
  addEventListener('resize', tick);
  tick();

  const pile = document.querySelector('[data-pile]'), say = document.querySelector('[data-say]');
  const set = (el, n) => { el.classList.remove('s0', 's1', 's2', 's3'); el.classList.add('s' + n); };
  const at = n => pile.querySelector('.s' + n);
  pile.disabled = false; say.textContent = '서류를 눌러 반려하세요';
  let count = 0, busy = false;
  pile.addEventListener('click', () => {
    if (busy) return;
    busy = true;
    const top = at(1);
    top.classList.add('hit');
    say.textContent = `반려 ${++count}건`;
    setTimeout(() => {
      const old = at(0), two = at(2), three = at(3);
      old.classList.add('back'); old.classList.remove('no');
      set(old, 3); set(three, 2); set(two, 1); set(top, 0);
      top.classList.add('no'); top.classList.remove('hit');
      old.offsetWidth; old.classList.remove('back');
      busy = false;
    }, 360);
  });
})();
