window.__timelines = window.__timelines || {};

function animarCena(id, duracao, tipo) {
  const cena = document.querySelector('[data-composition-id="' + id + '"]');
  const selecao = seletor => [...cena.querySelectorAll(seletor)];
  const tl = gsap.timeline({ paused: true });

  const abertura = tipo === "abertura";
  const macro = tipo === "macro";
  const montagem = selecao(".montagem");
  if (montagem.length) {
    tl.fromTo(montagem, {
      x: abertura ? 0 : tipo === "rosa" ? 100 : -76,
      y: abertura ? 0 : 22, opacity: abertura ? 1 : 0.14,
    }, { x: 0, y: 0, opacity: 1, duration: 0.54, ease: "power3.out" }, 0);
    tl.fromTo(selecao(".imagem"), {
      scale: abertura ? 1.14 : macro ? 1.06 : 1,
      x: macro ? -27 : 0, y: abertura ? -18 : 0,
    }, {
      scale: abertura ? 1.025 : macro ? 1.14 : 1.035,
      x: macro ? 14 : 0, y: abertura ? 6 : macro ? -18 : 0,
      duration: duracao, ease: abertura ? "power2.out" : "sine.inOut",
    }, 0);
  }
  tl.fromTo(selecao(".linha > span"), {
    yPercent: abertura ? 22 : 62, opacity: abertura ? 1 : 0.10,
  }, { yPercent: 0, opacity: 1, duration: 0.55, stagger: 0.09, ease: "power3.out" }, abertura ? 0 : 0.12);
  tl.fromTo(selecao(".adorno"), { y: i => i % 2 === 0 ? -45 : 40, opacity: 0.1 }, {
    y: 0, opacity: 1, duration: 0.89, stagger: 0.10, ease: "power2.out",
  }, 0.11);

  if (tipo === "fecho") {
    tl.fromTo(selecao(".medalhao"), { scale: 0.82, y: -22, opacity: 0.1 }, {
      scale: 1, y: 0, opacity: 1, duration: 0.82, ease: "power3.out",
    }, 0.03);
    tl.fromTo(selecao(".canal"), { y: 39, opacity: 0.1 }, {
      y: 0, opacity: 1, duration: 0.46, stagger: 0.13, ease: "power3.out",
    }, 0.5);
    tl.fromTo(selecao(".orientacao"), { y: 18, opacity: 0.1 }, {
      y: 0, opacity: 1, duration: 0.45, ease: "power2.out",
    }, 0.4);
  } else {
    const modelo = selecao(".modelo");
    if (modelo.length) tl.fromTo(modelo, { x: -28, opacity: 0.1 }, {
      x: 0, opacity: 1, duration: 0.45, ease: "power2.out",
    }, 0.13);
    tl.fromTo(selecao(".filete"), { scaleX: 0.06, opacity: 0.2 }, {
      scaleX: 1, opacity: 1, duration: 0.76, ease: "power2.out",
    }, 0.25);
  }
  window.__timelines[id] = tl;
}
