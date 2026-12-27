/* Movimento da VSL do Brajá de Exu 7 Fios.
   Tudo roda em uma linha de tempo pausada; o render busca o tempo quadro a quadro. */
(function () {
  const tl = gsap.timeline({ paused: true });
  const q = (sel, raiz = document) => raiz.querySelector(sel);
  const qa = (sel, raiz = document) => [...raiz.querySelectorAll(sel)];
  const ENTRADA = { duration: 0.9, ease: "power4.out" };
  const SOBE = { y: 26, opacity: 0 };

  /* ---------- cenas: corte escondido pela lâmina ---------- */
  const cenas = qa(".cena");
  cenas.forEach((cena, i) => {
    const inicio = Number(cena.dataset.start);
    if (i === 0) {
      tl.set(cena, { opacity: 1 }, 0);
      return;
    }
    tl.set(cena, { opacity: 0 }, 0);
    tl.set(cena, { opacity: 1 }, inicio - 0.08);
    tl.set(cenas[i - 1], { opacity: 0 }, inicio - 0.08);
  });

  /* ---------- S1 ---------- */
  const s1 = q(".s1");
  /* o primeiro quadro já mostra a peça: o vídeo abre composto, não no escuro */
  tl.fromTo(q(".s1 .filete"), { scaleX: 0 }, { scaleX: 1, duration: 0.9, ease: "power3.inOut" }, 0);
  tl.fromTo(q(".hero img"), { scale: 1.16, y: -14 }, { scale: 1.02, y: 0, duration: 6.2, ease: "sine.out" }, 0);
  tl.fromTo(q(".s1 .olho"), { y: 22, opacity: 0 }, { y: 0, opacity: 1, duration: 0.5, ease: "power3.out" }, 0.06);
  tl.fromTo(q(".s1 .l1"), { yPercent: 118 }, { yPercent: 0, duration: 0.85, ease: "power4.out" }, 0.12);
  tl.fromTo(q(".s1 .l2"), { yPercent: 112 }, { yPercent: 0, duration: 0.95, ease: "power4.out" }, 0.26);
  tl.fromTo(q(".num-gigante"), { opacity: 0, x: 70 }, { opacity: 0.95, x: 0, duration: 1.4, ease: "power3.out" }, 0.5);
  tl.fromTo(q(".s1 .sete .traco"), { scaleX: 0 }, { scaleX: 1, duration: 0.6, ease: "power2.inOut" }, 0.9);
  tl.fromTo(q(".s1 .sete-txt"), { opacity: 0, x: -14 }, { opacity: 1, x: 0, duration: 0.55, ease: "power2.out" }, 1.0);
  tl.fromTo(qa(".contas i"), { scale: 0, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.4, stagger: 0.07, ease: "back.out(2)" }, 1.24);
  tl.fromTo(q(".brilho .luz"), { xPercent: 260, opacity: 0 }, { xPercent: -120, opacity: 0.8, duration: 1.0, ease: "power2.inOut" }, 0.18);
  tl.to(q(".brilho .luz"), { opacity: 0, duration: 0.3 }, 1.2);
  tl.fromTo(q(".brilho .luz"), { xPercent: 260, opacity: 0 }, { xPercent: -120, opacity: 0.55, duration: 0.9, ease: "power2.inOut" }, 3.55);
  tl.to(q(".brilho .luz"), { opacity: 0, duration: 0.3 }, 4.4);

  /* ---------- S2 ---------- */
  tl.fromTo(q(".s2 .l1"), { yPercent: 118 }, { yPercent: 0, ...ENTRADA }, 6.14);
  tl.fromTo(q(".s2 .l2"), { yPercent: 118 }, { yPercent: 0, ...ENTRADA }, 6.3);
  /* peça já inteira na tela: sobe suave com fade, sem recorte que corte a base da brajá */
  tl.fromTo(q(".s2 .faixa"), { y: 34, opacity: 0 }, { y: 0, opacity: 1, duration: 0.85, ease: "power3.out" }, 6.22);
  tl.fromTo(q(".s2 .faixa img"), { scale: 1.04 }, { scale: 1.0, duration: 4.2, ease: "sine.out" }, 6.22);
  /* régua de 7 fios entra junto, logo abaixo do título */
  tl.fromTo(q(".s2 .frase"), { y: 24, opacity: 0 }, { y: 0, opacity: 1, duration: 0.7, ease: "power3.out" }, 6.7);
  tl.fromTo(qa(".s2 .regua b"), { scale: 0 }, { scale: 1, duration: 0.45, stagger: 0.1, ease: "back.out(2)" }, 6.9);

  /* ---------- S3 · chips pulsam com a narração ---------- */
  tl.fromTo(q(".s3 .olho"), SOBE, { ...ENTRADA, duration: 0.55 }, 10.44);
  tl.fromTo(q(".s3 .l1"), { yPercent: 118 }, { yPercent: 0, ...ENTRADA }, 10.52);
  tl.fromTo(q(".s3 .l2"), { yPercent: 118 }, { yPercent: 0, ...ENTRADA }, 10.68);
  tl.fromTo(q(".s3 .painel"), { y: 34, opacity: 0 }, { y: 0, opacity: 1, duration: 0.8, ease: "power3.out" }, 10.7);
  tl.fromTo(q(".s3 .painel img"), { scale: 1.14 }, { scale: 1.0, duration: 4.2, ease: "sine.out" }, 10.7);
  tl.fromTo(q(".quatro"), { opacity: 0, x: -40 }, { opacity: 1, x: 0, duration: 1.1, ease: "power3.out" }, 10.78);
  tl.fromTo(qa(".chips .chip"), { y: 30, opacity: 0 }, { y: 0, opacity: 1, duration: 0.65, stagger: 0.18, ease: "power3.out" }, 10.98);
  /* pulso no chip preto ("dois pretos" ~12.7) e no vermelho ("dois vermelhos" ~14.0) */
  tl.to(q(".chips .chip:nth-child(1) i"), { scale: 1.4, duration: 0.22, yoyo: true, repeat: 1, ease: "sine.inOut" }, 12.7);
  tl.to(q(".chips .chip:nth-child(2) i"), { scale: 1.4, duration: 0.22, yoyo: true, repeat: 1, ease: "sine.inOut" }, 14.0);

  /* ---------- S4 · cartões alternando lado, título troca com a foto ---------- */
  const h2s4t2 = q(".s4 h2.t2"), h2s4t3 = q(".s4 h2.t3");
  tl.fromTo(q(".s4 h2 .l1"), { yPercent: 118 }, { yPercent: 0, ...ENTRADA }, 15.22);
  tl.fromTo(q(".s4 h2 .l2"), { yPercent: 118 }, { yPercent: 0, ...ENTRADA }, 15.38);
  tl.fromTo(q(".f1"), { opacity: 0, x: -46, y: 0 }, { opacity: 1, x: 0, y: 0, duration: 0.6, ease: "power3.out" }, 15.3);
  tl.fromTo(q(".f1 img"), { scale: 1.08 }, { scale: 1.0, duration: 2.0, ease: "sine.out" }, 15.3);
  tl.set(qa(".pontos i")[0], { backgroundColor: "#8b4a31" }, 15.5);
  tl.to(q(".s4 h2"), { opacity: 0, duration: 0.3, ease: "power1.in" }, 17.2);
  tl.to(q(".f1"), { opacity: 0, x: 46, duration: 0.5, ease: "power2.in" }, 17.28);
  tl.set(h2s4t2, { display: "block" }, 17.5);
  tl.fromTo(h2s4t2, { opacity: 0 }, { opacity: 1, duration: 0.3, ease: "power1.out" }, 17.52);
  tl.fromTo(q(".f2"), { opacity: 0, x: 46, y: 0 }, { opacity: 1, x: 0, y: 0, duration: 0.6, ease: "power3.out" }, 17.52);
  tl.fromTo(q(".f2 img"), { scale: 1.1 }, { scale: 1.0, duration: 2.4, ease: "sine.out" }, 17.52);
  tl.set(qa(".pontos i")[0], { backgroundColor: "rgba(139,74,49,.3)" }, 17.52);
  tl.set(qa(".pontos i")[1], { backgroundColor: "#8b4a31" }, 17.52);
  tl.to(h2s4t2, { opacity: 0, duration: 0.3, ease: "power1.in" }, 20.0);
  tl.to(q(".f2"), { opacity: 0, x: -46, duration: 0.5, ease: "power2.in" }, 19.92);
  tl.set(h2s4t3, { display: "block" }, 20.14);
  tl.fromTo(h2s4t3, { opacity: 0 }, { opacity: 1, duration: 0.3, ease: "power1.out" }, 20.16);
  tl.fromTo(q(".f3"), { opacity: 0, x: -46, y: 0 }, { opacity: 1, x: 0, y: 0, duration: 0.6, ease: "power3.out" }, 20.16);
  tl.fromTo(q(".f3 img"), { scale: 1.12 }, { scale: 1.0, duration: 1.7, ease: "sine.out" }, 20.16);
  tl.set(qa(".pontos i")[1], { backgroundColor: "rgba(139,74,49,.3)" }, 20.16);
  tl.set(qa(".pontos i")[2], { backgroundColor: "#8b4a31" }, 20.16);

  /* ---------- S5 ---------- */
  /* ---------- S5 · foto inteira contain: deriva leve, cauda sempre visível ---------- */
  tl.fromTo(q(".s5 .foto img"), { scale: 1.015 }, { scale: 1.0, duration: 8.2, ease: "sine.inOut" }, 21.9);
  tl.fromTo(q(".s5 .veu"), { opacity: 0 }, { opacity: 1, duration: 1.0, ease: "none" }, 21.9);
  tl.fromTo(q(".s5 .olho"), SOBE, { ...ENTRADA, duration: 0.6 }, 22.12);
  tl.fromTo(q(".s5 .l1"), { yPercent: 118 }, { yPercent: 0, duration: 1.0, ease: "power4.out" }, 22.3);
  tl.fromTo(q(".s5 .l2"), { yPercent: 118 }, { yPercent: 0, ...ENTRADA }, 24.5);
  tl.fromTo(q(".s5 .l3"), { yPercent: 118 }, { yPercent: 0, ...ENTRADA }, 26.4);
  tl.to(q(".s5-texto"), { y: -12, duration: 3.2, ease: "sine.inOut" }, 26.6);

  /* ---------- S6 ---------- */
  tl.fromTo(q(".aneis"), { scale: 0.62, opacity: 0 }, { scale: 1, opacity: 1, duration: 1.1, ease: "power3.out" }, 30.22);
  tl.to(q(".aneis"), { scale: 1.16, opacity: 0, duration: 1.5, ease: "power1.out" }, 30.95);
  tl.fromTo(q(".marca-final"), { scale: 0.84, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.9, ease: "power3.out" }, 30.24);
  tl.fromTo(q(".s6 .kicker"), SOBE, { ...ENTRADA, duration: 0.6 }, 30.5);
  tl.fromTo(q(".s6 .l1"), { yPercent: 118 }, { yPercent: 0, duration: 0.3, ease: "power4.out" }, 30.66);
  tl.fromTo(q(".s6 .l2"), { yPercent: 118 }, { yPercent: 0, duration: 0.3, ease: "power4.out" }, 30.78);
  tl.fromTo(q(".pilula"), { y: 24, opacity: 0 }, { y: 0, opacity: 1, duration: 0.8, ease: "power3.out" }, 31.5);
  tl.fromTo(q(".endereco"), { opacity: 0 }, { opacity: 1, duration: 0.6 }, 32.1);
  tl.fromTo(q(".orne"), { opacity: 0, scale: 0.94 }, { opacity: 0.62, scale: 1, duration: 0.9, ease: "power2.out" }, 32.35);
  tl.fromTo(q(".s6 .nota"), { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: 0.7, ease: "power2.out" }, 33.15);
  tl.to(q(".pilula"), { scale: 1.04, duration: 0.34, yoyo: true, repeat: 3, ease: "sine.inOut" }, 35.6);
  tl.to(q(".marca-final"), { boxShadow: "0 0 0 2px rgba(240,215,155,1),0 0 0 26px rgba(215,183,112,.1),0 26px 90px rgba(215,183,112,.26)", duration: 1.6, ease: "sine.out" }, 36.0);
  tl.to(q(".fim"), { opacity: 1, duration: 0.45, ease: "none" }, 37.9);

  /* ---------- cortes em lâmina ---------- */
  const LA = q(".lamina");
  const CORTES = [
    [5.62, 1],
    [10.12, -1],
    [14.72, 1],
    [21.52, -1],
    [29.72, 1],
  ];
  for (const [t, dir] of CORTES) {
    tl.set(LA, { x: dir > 0 ? -980 : 1980, opacity: 1 }, t);
    tl.to(LA, { x: dir > 0 ? 1980 : -980, duration: 0.66, ease: "power2.inOut" }, t);
    tl.set(LA, { opacity: 0 }, t + 0.68);
  }

  /* ---------- fio de luz (atrás da peça, nunca sobre ela) ---------- */
  const tramos = qa(".fio-luz .tramo");
  const JANELAS = [
    [0, 6.0],
    [6.0, 10.5],
    [10.5, 15.1],
    [15.1, 21.9],
    [21.9, 30.1],
    [30.1, 38.4],
  ];
  tramos.forEach((p, i) => {
    const L = p.getTotalLength();
    const [ini, fim] = JANELAS[i];
    tl.set(p, { strokeDasharray: L + " " + L, strokeDashoffset: L, opacity: 0 }, 0);
    if (i === 4) {
      /* cena 5 é foto full-bleed: o fio some para nunca passar por cima da peça */
      tl.set(p, { opacity: 0 }, 0);
      return;
    }
    /* desenha durante a cena */
    tl.to(p, { strokeDashoffset: 0, duration: (fim - ini) * 0.72, ease: "none" }, ini + 0.25);
    tl.to(p, { opacity: 0.7, duration: 0.45, ease: "power1.out" }, ini + 0.15);
    if (i < tramos.length - 1) {
      tl.to(p, { opacity: 0, duration: 0.4, ease: "power1.in" }, fim - 0.55);
    } else {
      /* no CTA o fio pulsa e permanece até o fim */
      tl.to(p, { opacity: 0.85, duration: 0.6, yoyo: true, repeat: 3, ease: "sine.inOut" }, 34.5);
    }
  });

  /* ---------- ticks de canto ---------- */
  qa(".ticks i").forEach((tick, i) => {
    tl.fromTo(tick, { opacity: 0, scaleX: 0 }, { opacity: 1, scaleX: 1, duration: 0.5, ease: "power2.out" }, 0.4 + i * 0.1);
  });

  /* ---------- legendas palavra a palavra ---------- */
  const caixa = q(".legendas");
  caixa.innerHTML = "";
  const blocos = (window.__legendas || []).filter((b) => {
    const txt = b.palavras.map((p) => p.t).join(" ");
    /* textos já presentes na tela (nota do CTA / título + botão) não viram legenda duplicada */
    return !/^A peça é enviada/i.test(txt) && !/^Chame a Contas/i.test(txt);
  });
  blocos.forEach((bloco, i) => {
    const div = document.createElement("div");
    div.className = "bloco";
    div.id = "bloco-" + i;
    const palavras = bloco.palavras.map((p) => {
      const span = document.createElement("span");
      span.className = "p";
      span.textContent = p.t;
      div.appendChild(span);
      div.appendChild(document.createTextNode(" "));
      return span;
    });
    caixa.appendChild(div);
    tl.fromTo(div, { opacity: 0, y: 16 }, { opacity: 1, y: 0, duration: 0.16, ease: "power2.out" }, bloco.a - 0.04);
    tl.to(div, { opacity: 0, y: -8, duration: 0.14, ease: "power1.in" }, bloco.b - 0.1);
    bloco.palavras.forEach((p, k) => {
      tl.to(palavras[k], { color: "#f7d98d", duration: 0.08 }, p.a);
      tl.to(palavras[k], { color: "#fdf4e6", duration: 0.08 }, p.b);
    });
  });

  /* ---------- poeira dourada ---------- */
  const poeira = q(".poeira");
  const GERADOR = [
    [0.09, 0.16], [0.22, 0.42], [0.35, 0.08], [0.48, 0.55], [0.61, 0.28], [0.74, 0.61],
    [0.87, 0.19], [0.16, 0.72], [0.28, 0.61], [0.41, 0.86], [0.54, 0.75], [0.67, 0.9],
    [0.8, 0.68], [0.93, 0.47], [0.13, 0.9], [0.31, 0.3], [0.46, 0.2], [0.58, 0.44],
    [0.71, 0.13], [0.84, 0.8], [0.06, 0.55], [0.95, 0.7],
  ];
  const pontos = GERADOR.map(([fx, fy], i) => {
    const el = document.createElement("i");
    el.className = "particula";
    el.style.left = fx * 1080 + "px";
    el.style.top = fy * 1400 + "px";
    el.style.width = el.style.height = 3 + (i % 4) + "px";
    poeira.appendChild(el);
    return { el, fx, fy, fase: i * 1.37 };
  });

  /* ---------- grão por quadro ---------- */
  const grao = q(".grao");
  window.__frame = function (t) {
    tl.time(t, false);
    grao.style.backgroundPosition = `${Math.round((t * 173) % 320)}px ${Math.round((t * 91) % 320)}px`;
    for (const p of pontos) {
      const dy = -((t - 21.9) * 16 + (p.fase % 40));
      const dx = 16 * Math.sin(t * 0.55 + p.fase);
      const brilho = 0.16 + 0.34 * Math.abs(Math.sin(t * 0.9 + p.fase));
      p.el.style.transform = `translate(${dx}px, ${dy}px)`;
      p.el.style.opacity = t > 21.9 ? brilho.toFixed(3) : 0;
    }
  };
  window.__desenho = tl;
  window.__duracao = 38.4;
})();
