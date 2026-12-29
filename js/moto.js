// Movimento: GSAP + Lenis. Senza librerie, o con "riduci movimento", la pagina resta ferma e completa.
const tutti = (s) => [...document.querySelectorAll(s)];
if (!document.documentElement.classList.contains('gs') || !window.gsap || !window.Lenis) document.documentElement.classList.remove('gs');
else {
  gsap.registerPlugin(ScrollTrigger, SplitText);
  const lenis = new Lenis({ lerp: .1, anchors: { offset: -60 } }); lenis.on('scroll', ScrollTrigger.update); gsap.ticker.add((t) => lenis.raf(t * 1000)); gsap.ticker.lagSmoothing(0); window.__lenis = lenis;
  document.fonts.ready.then(() => {
    // apertura: il nome sale lettera per lettera, poi scorrendo il video si stringe
    const n = SplitText.create('h1', { type: 'chars', mask: 'chars', charsClass: 'lettera' });
    gsap.timeline().from('.quadro video', { scale: 1.25, duration: 2.4, ease: 'expo.out' }, 0).from(n.chars, { yPercent: 110, duration: 1.3, stagger: .05, ease: 'expo.out' }, .15).from('.riga > *', { y: 30, autoAlpha: 0, duration: .9, stagger: .12, ease: 'power3.out' }, .8);
    gsap.timeline({ scrollTrigger: { trigger: '.apertura', start: 'top top', end: 'bottom top', scrub: true } }).to('.quadro', { scale: .82, borderRadius: 28, ease: 'none' }, 0).to('.sopra', { yPercent: -28, ease: 'none' }, 0);
    // la frase si accende parola per parola
    const f = SplitText.create('.frase p', { type: 'words' }); gsap.from(f.words, { opacity: .13, stagger: .1, ease: 'none', scrollTrigger: { trigger: '.frase', start: 'top 62%', end: 'bottom 72%', scrub: true } });
    // i piatti scorrono di lato (su computer; sul telefono si trascinano col dito)
    gsap.matchMedia().add('(min-width: 820px)', () => {
      const nastro = document.querySelector('.nastro'), corsa = () => nastro.scrollWidth - innerWidth;
      const giro = gsap.to(nastro, { x: () => -corsa(), ease: 'none', scrollTrigger: { trigger: '.giro', pin: true, start: 'top top', end: () => '+=' + corsa(), scrub: 1, invalidateOnRefresh: true } });
      tutti('.piatto img').forEach((i) => gsap.fromTo(i, { xPercent: -7 }, { xPercent: 7, ease: 'none', scrollTrigger: { trigger: i.parentNode, containerAnimation: giro, start: 'left right', end: 'right left', scrub: true } }));
      // menu: la foto del piatto segue il mouse
      const s = document.getElementById('segue'); s.hidden = false; gsap.set(s, { autoAlpha: 0, scale: .8, xPercent: -50, yPercent: -50 }); const x = gsap.quickTo(s, 'x', { duration: .5, ease: 'power3' }), y = gsap.quickTo(s, 'y', { duration: .5, ease: 'power3' });
      const via = new AbortController(); tutti('[data-foto]').forEach((l) => { l.addEventListener('pointerenter', (e) => { if (e.pointerType !== 'mouse') return; s.src = `foto/${l.dataset.foto}-m.webp`; gsap.to(s, { autoAlpha: 1, scale: 1, duration: .35 }); }, via); l.addEventListener('pointermove', (e) => { x(e.clientX); y(e.clientY); }, via); l.addEventListener('pointerleave', () => gsap.to(s, { autoAlpha: 0, scale: .8, duration: .25 }), via); });
      return () => { via.abort(); s.hidden = true; };
    });
    gsap.fromTo('.locale img', { yPercent: -9 }, { yPercent: 9, ease: 'none', scrollTrigger: { trigger: '.locale', scrub: true } });
    // titoli: riga per riga da sotto una maschera
    tutti('main h2').forEach((h) => SplitText.create(h, { type: 'lines', mask: 'lines', linesClass: 'linea', autoSplit: true, onSplit: (s) => gsap.from(s.lines, { yPercent: 115, duration: 1.1, stagger: .1, ease: 'expo.out', scrollTrigger: { trigger: h, start: 'top 88%', once: true } }) }));
    // foto: si aprono come una tenda
    tutti('.tenda').forEach((f) => gsap.timeline({ scrollTrigger: { trigger: f, start: 'top 78%', once: true } }).fromTo(f, { clipPath: 'inset(100% 0 0 0)' }, { clipPath: 'inset(0% 0 0 0)', duration: 1.4, ease: 'expo.inOut', clearProps: 'clipPath' }).from(f.firstElementChild, { scale: 1.35, duration: 1.8, ease: 'expo.out' }, .2));
    ScrollTrigger.refresh();
  });
}
