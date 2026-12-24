/* 아파트 선 그림: 손가락이나 마우스가 지나가면 창에 불이 켜지고, 옥상 시계가 밤 10시에서 아침 6시로 간다.
   손을 떼면 처음 모습으로 돌아가 멈춘다. 쉬는 동안에는 아무 일도 하지 않는다. */
(() => {
  const svg = document.querySelector('[data-fig]');
  if (!svg) return;
  const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
  const clock = svg.querySelector('.ck');
  const wins = [...svg.querySelectorAll('.w')].map(el => {
    const b = el.getBBox();
    return { el, x: b.x + b.width / 2, y: b.y + b.height / 2, home: el.classList.contains('on'), off: 0 };
  });
  const homes = [...svg.querySelectorAll('.hs')].map(el => {
    const [x, y] = el.dataset.c.split(' ').map(Number);
    return { el, x, y, z: 0, v: 0 };
  });
  const REACH = 72, STAY = 1600;
  let at = null, last = 0, passed = 0, frame = 0;

  const show = min => {
    const t = (22 * 60 + min) % 1440;
    clock.textContent = String(t / 60 | 0).padStart(2, '0') + ':' + String(t % 60).padStart(2, '0');
  };
  function touch(x, y) {
    const now = performance.now();
    if (!at && passed === 0) wins.forEach(w => { if (w.home) w.off = now + 200; });
    at = { x, y }; last = now;
    for (const w of wins) {
      if (Math.hypot(w.x - x, w.y - y) > REACH) continue;
      if (!w.el.classList.contains('on')) { w.el.classList.add('on'); passed++; }
      w.off = now + STAY;
    }
    show(Math.min(480, passed * 5));
    if (!frame) frame = requestAnimationFrame(step);
  }
  function step(now) {
    frame = 0;
    const idle = now - last > 1200;
    if (idle) at = null;
    let busy = !!at || now - last < STAY + 200;
    for (const w of wins) if (w.off && now > w.off) { w.el.classList.remove('on'); w.off = 0; }
    if (!calm) for (const h of homes) {
      const near = at ? Math.max(0, 1 - Math.hypot(h.x - at.x, h.y - at.y) / 150) : 0;
      h.v = (h.v + (near * 20 - h.z) * .06) * .8; h.z += h.v;
      if (Math.abs(h.v) + Math.abs(h.z) > .05) busy = true;
      h.el.setAttribute('transform', `translate(0 ${(-h.z).toFixed(2)})`);
    }
    if (busy) frame = requestAnimationFrame(step);
    else {                                  // 처음 모습: 아침 6시
      wins.forEach(w => { w.el.classList.toggle('on', w.home); w.off = 0; });
      homes.forEach(h => { h.z = h.v = 0; h.el.removeAttribute('transform'); });
      passed = 0; show(480);
    }
  }
  const point = e => {
    const m = svg.getScreenCTM().inverse(), q = new DOMPoint(e.clientX, e.clientY).matrixTransform(m);
    demo = 0; touch(q.x, q.y);
  };
  svg.addEventListener('pointermove', point);
  svg.addEventListener('pointerdown', point);

  /* 마우스가 없는 폰을 위해 처음 보일 때 한 번만 스스로 훑는다 */
  let demo = 0;
  if (!calm && 'IntersectionObserver' in window) {
    const io = new IntersectionObserver(([e]) => {
      if (!e.isIntersecting) return;
      io.disconnect();
      const v = svg.viewBox.baseVal, t0 = demo = performance.now();
      const run = now => {
        if (demo !== t0) return;
        const k = (now - t0) / 1800;
        if (k > 1) return;
        touch(v.x + v.width * (.2 + .6 * k), v.y + v.height * (.62 - .3 * Math.sin(k * 3.14)));
        requestAnimationFrame(run);
      };
      requestAnimationFrame(run);
    }, { threshold: .6 });
    io.observe(svg);
  }
})();
