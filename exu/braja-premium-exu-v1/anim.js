/* Linha do tempo GSAP determinística do Brajá Premium Exu (37.0s, 30fps). */
(function () {
  const DUR = 37.0;
  const tl = gsap.timeline({ paused: true });
  const q = (sel, raiz = document) => raiz.querySelector(sel);
  const qa = (sel, raiz = document) => [...raiz.querySelectorAll(sel)];
  const ENTRADA = { duration: 0.78, ease: "power4.out" };
  const SOBE = { y: 22, opacity: 0 };
  const APARECE = { y: 0, opacity: 1, duration: 0.52, ease: "power4.out" };

  const CORTES = [
    [4.15, 1],
    [11.10, -1],
    [17.85, 1],
    [26.00, -1],
    [29.95, 1],
  ];
  window.__cortes = CORTES;
  window.__cenasClaras = [
    [4.35, 11.30],
    [18.05, 26.20],
  ];

  /* ---------- trocas de cena mascaradas pela lâmina + cristais ---------- */
  const cenas = qa(".cena");
  cenas.forEach((cena, i) => {
    const inicio = Number(cena.dataset.start);
    if (i === 0) {
      tl.set(cena, { opacity: 1 }, 0);
      return;
    }
    tl.set(cena, { opacity: 0 }, 0);
    tl.set(cena, { opacity: 1 }, inicio - 0.05);
    tl.set(cenas[i - 1], { opacity: 0 }, inicio - 0.05);
  });

  /* ---------- S1 · Gancho (0.00 -> 4.35) ---------- */
  tl.fromTo(q(".s1 .filete"), { scaleX: 0 }, { scaleX: 1, duration: 0.75, ease: "power3.inOut" }, 0);
  tl.fromTo(q(".hero img"), { scale: 1.07, y: -10 }, { scale: 1.0, y: 0, duration: 4.3, ease: "sine.out" }, 0);
  tl.fromTo(q(".s1 .olho"), { y: 18, opacity: 0 }, { y: 0, opacity: 1, duration: 0.45, ease: "power3.out" }, 0.04);
  tl.fromTo(q(".s1 .l1"), { yPercent: 118 }, { yPercent: 0, duration: 0.72, ease: "power4.out" }, 0.08);
  tl.fromTo(q(".s1 .l2"), { yPercent: 114 }, { yPercent: 0, duration: 0.82, ease: "power4.out" }, 0.18);
  tl.fromTo(q(".s1 .num-gigante"), { opacity: 0, x: 54 }, { opacity: 1, x: 0, duration: 1.1, ease: "power3.out" }, 0.35);
  tl.fromTo(q(".s1-meta .traco"), { scaleX: 0 }, { scaleX: 1, duration: 0.5, ease: "power2.inOut" }, 0.55);
  tl.fromTo(q(".s1-meta .tag"), { opacity: 0, x: -12 }, { opacity: 1, x: 0, duration: 0.48, ease: "power2.out" }, 0.65);
  tl.fromTo(q(".brilho .luz"), { xPercent: 250, opacity: 0 }, { xPercent: -120, opacity: 0.75, duration: 1.0, ease: "power2.inOut" }, 0.4);
  tl.to(q(".brilho .luz"), { opacity: 0, duration: 0.25 }, 1.45);
  tl.fromTo(q(".brilho .luz"), { xPercent: 250, opacity: 0 }, { xPercent: -120, opacity: 0.5, duration: 0.9, ease: "power2.inOut" }, 2.6);
  tl.to(q(".brilho .luz"), { opacity: 0, duration: 0.25 }, 3.55);

  /* ---------- S2 · 7 Fios Trançados (4.35 -> 11.30) ---------- */
  tl.fromTo(q(".s2 .filete"), { scaleX: 0 }, { scaleX: 1, duration: 0.7, ease: "power3.inOut" }, 4.4);
  tl.fromTo(q(".s2 .olho"), SOBE, APARECE, 4.46);
  tl.fromTo(q(".s2 .l1"), { yPercent: 118 }, { yPercent: 0, ...ENTRADA }, 4.52);
  tl.fromTo(q(".s2 .l2"), { yPercent: 118 }, { yPercent: 0, ...ENTRADA }, 4.64);
  tl.fromTo(q(".s2-palco"), { clipPath: "inset(0% 0% 100% 0%)" }, { clipPath: "inset(0% 0% 0% 0%)", duration: 0.8, ease: "power3.out" }, 4.55);
  tl.fromTo(q(".s2 .inteira img"), { scale: 1.05 }, { scale: 1.0, duration: 3.1, ease: "sine.out" }, 4.55);
  tl.set(q(".s2 .macro"), { opacity: 0 }, 0);
  tl.fromTo(q(".s2 .macro"), { opacity: 0 }, { opacity: 1, duration: 0.65, ease: "power2.inOut" }, 7.05);
  tl.fromTo(q(".s2 .macro img"), { scale: 1.14 }, { scale: 1.02, duration: 4.1, ease: "sine.out" }, 7.05);
  tl.fromTo(qa(".fios-7 i"), { scale: 0, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.34, stagger: 0.075, ease: "back.out(2)" }, 7.38);
  tl.fromTo(qa(".cor-pill"), { y: 18, opacity: 0 }, { y: 0, opacity: 1, duration: 0.45, stagger: 0.14, ease: "power3.out" }, 8.35);
  tl.to(q(".cor-pill.p"), { scale: 1.09, backgroundColor: "rgba(43,20,22,.18)", duration: 0.22, yoyo: true, repeat: 1 }, 8.88);
  tl.to(q(".cor-pill.v"), { scale: 1.09, backgroundColor: "rgba(180,34,43,.2)", duration: 0.22, yoyo: true, repeat: 1 }, 9.60);
  tl.to(q(".cor-pill.d"), { scale: 1.09, backgroundColor: "rgba(207,160,66,.26)", duration: 0.22, yoyo: true, repeat: 1 }, 10.48);

  /* ---------- S3 · Chicote, Howlita e Murano (11.30 -> 18.05) ---------- */
  tl.fromTo(q(".s3 .filete"), { scaleX: 0 }, { scaleX: 1, duration: 0.7, ease: "power3.inOut" }, 11.35);
  tl.fromTo(q(".s3 .olho"), SOBE, APARECE, 11.42);
  tl.fromTo(q(".s3 .l1"), { yPercent: 118 }, { yPercent: 0, ...ENTRADA }, 11.48);
  tl.fromTo(q(".s3 .l2"), { yPercent: 118 }, { yPercent: 0, ...ENTRADA }, 11.60);
  tl.fromTo(q(".s3-foto"), { clipPath: "inset(100% 0% 0% 0%)" }, { clipPath: "inset(0% 0% 0% 0%)", duration: 0.8, ease: "power3.out" }, 11.55);
  tl.fromTo(q(".s3-foto img"), { scale: 1.14, y: 12 }, { scale: 1.01, y: -6, duration: 6.4, ease: "sine.out" }, 11.55);
  tl.fromTo(q(".mat-card.c1"), { y: 24, opacity: 0 }, { y: 0, opacity: 1, duration: 0.5, ease: "power3.out" }, 12.30);
  tl.fromTo(q(".mat-card.c2"), { y: 24, opacity: 0 }, { y: 0, opacity: 1, duration: 0.5, ease: "power3.out" }, 14.65);
  tl.fromTo(q(".mat-card.c3"), { y: 24, opacity: 0 }, { y: 0, opacity: 1, duration: 0.5, ease: "power3.out" }, 16.70);
  tl.to(q(".mat-card.c1"), { borderColor: "rgba(240,215,155,.92)", duration: 0.25, yoyo: true, repeat: 1 }, 12.40);
  tl.to(q(".mat-card.c2"), { borderColor: "rgba(240,215,155,.92)", duration: 0.25, yoyo: true, repeat: 1 }, 14.75);
  tl.to(q(".mat-card.c3"), { borderColor: "rgba(240,215,155,.92)", duration: 0.25, yoyo: true, repeat: 1 }, 16.80);

  /* ---------- S4 · Búzios, Caixão, Punhal e Tridente (18.05 -> 26.20) ---------- */
  tl.fromTo(q(".s4 .filete"), { scaleX: 0 }, { scaleX: 1, duration: 0.7, ease: "power3.inOut" }, 18.10);
  tl.fromTo(q(".s4 .olho"), SOBE, APARECE, 18.16);
  tl.fromTo(q(".s4 .l1"), { yPercent: 118 }, { yPercent: 0, ...ENTRADA }, 18.22);
  tl.fromTo(q(".s4 .l2"), { yPercent: 118 }, { yPercent: 0, ...ENTRADA }, 18.34);

  const dots = qa(".pontos i");
  // Beat 1: 6 Búzios Africanos (18.30 -> 20.80)
  tl.fromTo(q(".s4-beat.b1"), { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.55, ease: "power3.out" }, 18.30);
  tl.fromTo(q(".b1 img"), { scale: 1.09 }, { scale: 1.0, duration: 2.5, ease: "sine.out" }, 18.30);
  tl.set(dots[0], { backgroundColor: "#8c3a25" }, 18.30);
  tl.to(q(".s4-beat.b1"), { opacity: 0, y: -20, duration: 0.35, ease: "power2.in" }, 20.60);

  // Beat 2: Caixão + Punhal (20.85 -> 23.30)
  tl.fromTo(q(".s4-beat.b2"), { opacity: 0, y: 22 }, { opacity: 1, y: 0, duration: 0.45, ease: "power3.out" }, 20.85);
  tl.fromTo(q(".d1"), { x: -24, opacity: 0 }, { x: 0, opacity: 1, duration: 0.45, ease: "power3.out" }, 20.90);
  tl.fromTo(q(".d2"), { x: 24, opacity: 0 }, { x: 0, opacity: 1, duration: 0.45, ease: "power3.out" }, 21.15);
  tl.fromTo(q(".d1 img"), { scale: 1.12 }, { scale: 1.02, duration: 2.3, ease: "sine.out" }, 20.90);
  tl.fromTo(q(".d2 img"), { scale: 1.12 }, { scale: 1.02, duration: 2.2, ease: "sine.out" }, 21.15);
  tl.to(q(".d1 .tag-d"), { scale: 1.08, backgroundColor: "rgba(142,42,40,.2)", duration: 0.22, yoyo: true, repeat: 1 }, 21.63);
  tl.to(q(".d2 .tag-d"), { scale: 1.08, backgroundColor: "rgba(142,42,40,.2)", duration: 0.22, yoyo: true, repeat: 1 }, 22.43);
  tl.set(dots[0], { backgroundColor: "rgba(140,71,46,.28)" }, 20.85);
  tl.set(dots[1], { backgroundColor: "#8c3a25" }, 20.85);
  tl.to(q(".s4-beat.b2"), { opacity: 0, y: -20, duration: 0.35, ease: "power2.in" }, 23.08);

  // Beat 3: Tridente Dourado 5 cm (23.30 -> 26.20)
  tl.fromTo(q(".s4-beat.b3"), { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.5, ease: "power3.out" }, 23.30);
  tl.fromTo(q(".b3 img"), { scale: 1.18 }, { scale: 1.04, duration: 2.8, ease: "sine.out" }, 23.30);
  tl.set(dots[1], { backgroundColor: "rgba(140,71,46,.28)" }, 23.30);
  tl.set(dots[2], { backgroundColor: "#8c3a25" }, 23.30);

  /* ---------- S5 · 120 cm · Peça Inteira (26.20 -> 30.15) ---------- */
  tl.fromTo(q(".s5 .filete"), { scaleX: 0 }, { scaleX: 1, duration: 0.65, ease: "power3.inOut" }, 26.25);
  tl.fromTo(q(".s5 .olho"), SOBE, APARECE, 26.30);
  tl.fromTo(q(".s5 .l1"), { yPercent: 118 }, { yPercent: 0, ...ENTRADA }, 26.36);
  tl.fromTo(q(".s5 .l2"), { yPercent: 118 }, { yPercent: 0, ...ENTRADA }, 26.48);
  tl.fromTo(q(".s5 .num-gigante"), { opacity: 0, x: 48 }, { opacity: 1, x: 0, duration: 0.9, ease: "power3.out" }, 26.35);
  tl.fromTo(q(".s5-stage"), { scale: 0.96, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.65, ease: "power3.out" }, 26.28);
  tl.fromTo(q(".s5 .a1 img"), { scale: 1.05 }, { scale: 1.0, duration: 2.1, ease: "sine.out" }, 26.28);
  tl.set(q(".s5 .a2"), { opacity: 0 }, 0);
  tl.fromTo(q(".s5 .a2"), { opacity: 0 }, { opacity: 1, duration: 0.55, ease: "power2.inOut" }, 28.05);
  tl.fromTo(q(".s5 .a2 img"), { scale: 1.05 }, { scale: 1.0, duration: 2.0, ease: "sine.out" }, 28.05);

  /* ---------- S6 · CTA TikTok Shop (30.15 -> 37.00) ---------- */
  tl.fromTo(q(".s6 .filete"), { scaleX: 0 }, { scaleX: 1, duration: 0.7, ease: "power3.inOut" }, 30.20);
  tl.fromTo(q(".aneis"), { scale: 0.65, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.95, ease: "power3.out" }, 30.24);
  tl.to(q(".aneis"), { scale: 1.18, opacity: 0, duration: 1.4, ease: "power1.out" }, 30.90);
  tl.fromTo(q(".marca-final"), { scale: 0.85, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.8, ease: "power3.out" }, 30.26);
  tl.fromTo(q(".s6 .kicker"), SOBE, APARECE, 30.45);
  tl.fromTo(q(".s6 .l1"), { yPercent: 118 }, { yPercent: 0, ...ENTRADA }, 30.56);
  tl.fromTo(q(".s6 .l2"), { yPercent: 118 }, { yPercent: 0, ...ENTRADA }, 30.72);
  tl.fromTo(q(".s6 .spec"), { opacity: 0, y: 12 }, { opacity: 1, y: 0, duration: 0.55, ease: "power2.out" }, 30.95);
  tl.fromTo(q(".pilula"), { y: 22, opacity: 0 }, { y: 0, opacity: 1, duration: 0.7, ease: "power3.out" }, 31.35);
  tl.fromTo(q(".saudacao"), { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: 0.6, ease: "power3.out" }, 33.75);
  tl.fromTo(q(".orne"), { opacity: 0, scale: 0.94 }, { opacity: 0.62, scale: 1, duration: 0.7, ease: "power2.out" }, 31.85);
  tl.fromTo(q(".s6 .nota"), { opacity: 0, y: 12 }, { opacity: 1, y: 0, duration: 0.65, ease: "power2.out" }, 32.15);
  tl.to(q(".pilula"), { scale: 1.04, duration: 0.32, yoyo: true, repeat: 3, ease: "sine.inOut" }, 32.55);
  tl.to(q(".fim"), { opacity: 1, duration: 0.45, ease: "none" }, 36.55);

  /* ---------- cortes em lâmina dourada/vinho ---------- */
  const LA = q(".lamina");
  for (const [t, dir] of CORTES) {
    tl.set(LA, { x: dir > 0 ? -980 : 1980, opacity: 1 }, t);
    tl.to(LA, { x: dir > 0 ? 1980 : -980, duration: 0.56, ease: "power2.inOut" }, t);
    tl.set(LA, { opacity: 0 }, t + 0.58);
  }

  /* ---------- legendas palavra a palavra ---------- */
  const caixa = q(".legendas");
  caixa.innerHTML = "";
  const blocos = window.__legendas || [];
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
    tl.fromTo(div, { opacity: 0, y: 12 }, { opacity: 1, y: 0, duration: 0.10, ease: "power2.out" }, bloco.a);
    tl.to(div, { opacity: 0, y: -6, duration: 0.08, ease: "power1.in" }, Math.max(bloco.a + 0.12, bloco.b - 0.10));
    bloco.palavras.forEach((p, k) => {
      tl.to(palavras[k], { color: "#f7d98d", duration: 0.07 }, p.a);
      tl.to(palavras[k], { color: "#fdf4e6", duration: 0.07 }, p.b);
    });
  });

  /* ---------- poeira dourada na S5 ---------- */
  const poeira = q(".poeira");
  const GERADOR = [
    [0.08, 0.22], [0.14, 0.52], [0.11, 0.78], [0.91, 0.24], [0.87, 0.58], [0.93, 0.76],
    [0.19, 0.14], [0.82, 0.16], [0.06, 0.42], [0.95, 0.44], [0.22, 0.86], [0.81, 0.84],
  ];
  const pontos = GERADOR.map(([fx, fy], i) => {
    const el = document.createElement("i");
    el.className = "particula";
    el.style.left = fx * 1080 + "px";
    el.style.top = fy * 1600 + "px";
    el.style.width = el.style.height = 4 + (i % 4) + "px";
    poeira.appendChild(el);
    return { el, fase: i * 1.4 };
  });

  const grao = q(".grao");
  window.__frame = function (t) {
    tl.time(t, false);
    grao.style.backgroundPosition = `${Math.round((t * 173) % 320)}px ${Math.round((t * 91) % 320)}px`;
    for (const p of pontos) {
      const dy = -((t - 26.2) * 18 + (p.fase % 30));
      const dx = 12 * Math.sin(t * 0.7 + p.fase);
      const brilho = 0.2 + 0.35 * Math.abs(Math.sin(t * 1.1 + p.fase));
      p.el.style.transform = `translate(${dx}px, ${dy}px)`;
      p.el.style.opacity = t > 26.2 && t < 30.15 ? brilho.toFixed(3) : 0;
    }
    if (typeof window.__renderCrystals === "function") {
      window.__renderCrystals(t);
    }
  };
  window.__desenho = tl;
  window.__duracao = DUR;
})();
