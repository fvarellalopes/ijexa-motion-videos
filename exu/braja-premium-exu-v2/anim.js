/* Linha do tempo GSAP determinística do Brajá Premium Exu v2 (37.0s, 30fps, mobile-first). */
(function () {
  const DUR = 37.0;
  const tl = gsap.timeline({ paused: true });
  const q = (sel, raiz = document) => raiz.querySelector(sel);
  const qa = (sel, raiz = document) => [...raiz.querySelectorAll(sel)];
  const ENTRADA = { duration: 0.72, ease: "power4.out" };
  const SOBE = { y: 20, opacity: 0 };
  const APARECE = { y: 0, opacity: 1, duration: 0.48, ease: "power4.out" };

  const CORTES = [
    [4.15, 1],
    [11.10, -1],
    [17.85, 1],
    [26.00, -1],
    [29.95, 1],
  ];
  window.__cortes = CORTES;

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
  tl.fromTo(q(".s1 .olho"), { y: 12, opacity: 0.7 }, { y: 0, opacity: 1, duration: 0.35, ease: "power3.out" }, 0);
  tl.fromTo(q(".s1 .l1"), { yPercent: 18, opacity: 0.85 }, { yPercent: 0, opacity: 1, duration: 0.45, ease: "power3.out" }, 0);
  tl.fromTo(q(".hero img"), { scale: 1.05, y: -8 }, { scale: 1.0, y: 0, duration: 4.3, ease: "sine.out" }, 0);
  tl.fromTo(q(".brilho .luz"), { xPercent: 250, opacity: 0 }, { xPercent: -120, opacity: 0.72, duration: 1.0, ease: "power2.inOut" }, 0.45);
  tl.to(q(".brilho .luz"), { opacity: 0, duration: 0.25 }, 1.5);

  /* ---------- S2 · 7 Fios Trançados (4.35 -> 11.30) ---------- */
  tl.fromTo(q(".s2 .olho"), SOBE, APARECE, 4.44);
  tl.fromTo(q(".s2 .l1"), { yPercent: 118 }, { yPercent: 0, ...ENTRADA }, 4.50);
  tl.fromTo(q(".s2 .inteira img"), { scale: 1.05 }, { scale: 1.0, duration: 2.9, ease: "sine.out" }, 4.45);
  tl.set(q(".s2 .macro"), { opacity: 0 }, 0);
  tl.fromTo(q(".s2 .macro"), { opacity: 0 }, { opacity: 1, duration: 0.55, ease: "power2.inOut" }, 7.05);
  tl.fromTo(q(".s2 .macro img"), { scale: 1.12 }, { scale: 1.02, duration: 4.1, ease: "sine.out" }, 7.05);
  tl.fromTo(qa(".cor-pill"), { y: 24, opacity: 0 }, { y: 0, opacity: 1, duration: 0.42, stagger: 0.14, ease: "power3.out" }, 8.35);
  tl.to(q(".cor-pill.p"), { scale: 1.08, borderColor: "#ffffff", duration: 0.22, yoyo: true, repeat: 1 }, 8.88);
  tl.to(q(".cor-pill.v"), { scale: 1.08, borderColor: "#ff727b", duration: 0.22, yoyo: true, repeat: 1 }, 9.60);
  tl.to(q(".cor-pill.d"), { scale: 1.08, borderColor: "#ffe596", duration: 0.22, yoyo: true, repeat: 1 }, 10.48);

  /* ---------- S3 · Chicote, Howlita e Murano (11.30 -> 18.05) ---------- */
  tl.fromTo(q(".s3 .olho"), SOBE, APARECE, 11.40);
  tl.fromTo(q(".s3 .l1"), { yPercent: 118 }, { yPercent: 0, ...ENTRADA }, 11.46);
  tl.fromTo(q(".s3-foto img"), { scale: 1.12, y: 14 }, { scale: 1.01, y: -10, duration: 6.5, ease: "sine.out" }, 11.45);
  tl.fromTo(q(".mat-card.c1"), { y: 24, opacity: 0 }, { y: 0, opacity: 1, duration: 0.46, ease: "power3.out" }, 12.30);
  tl.fromTo(q(".mat-card.c2"), { y: 24, opacity: 0 }, { y: 0, opacity: 1, duration: 0.46, ease: "power3.out" }, 14.65);
  tl.fromTo(q(".mat-card.c3"), { y: 24, opacity: 0 }, { y: 0, opacity: 1, duration: 0.46, ease: "power3.out" }, 16.70);
  tl.to(q(".mat-card.c1"), { scale: 1.05, borderColor: "#fff1c2", duration: 0.24, yoyo: true, repeat: 1 }, 12.40);
  tl.to(q(".mat-card.c2"), { scale: 1.05, borderColor: "#fff1c2", duration: 0.24, yoyo: true, repeat: 1 }, 14.75);
  tl.to(q(".mat-card.c3"), { scale: 1.05, borderColor: "#fff1c2", duration: 0.24, yoyo: true, repeat: 1 }, 16.80);

  /* ---------- S4 · Búzios, Caixão, Punhal e Tridente 5 cm (18.05 -> 26.20) ---------- */
  tl.fromTo(q(".s4 .olho"), SOBE, APARECE, 18.14);
  tl.fromTo(q(".s4 .l1"), { yPercent: 118 }, { yPercent: 0, ...ENTRADA }, 18.20);

  // Beat 1: 6 Búzios Africanos
  tl.fromTo(q(".s4-beat.b1"), { opacity: 0 }, { opacity: 1, duration: 0.4, ease: "power2.out" }, 18.15);
  tl.fromTo(q(".b1 img"), { scale: 1.08 }, { scale: 1.0, duration: 2.6, ease: "sine.out" }, 18.15);
  tl.to(q(".s4-beat.b1"), { opacity: 0, duration: 0.3, ease: "power2.in" }, 20.65);

  // Beat 2: Caixão + Punhal
  tl.fromTo(q(".s4-beat.b2"), { opacity: 0 }, { opacity: 1, duration: 0.35, ease: "power2.out" }, 20.82);
  tl.fromTo(q(".d1 img"), { scale: 1.12 }, { scale: 1.02, duration: 2.4, ease: "sine.out" }, 20.85);
  tl.fromTo(q(".d2 img"), { scale: 1.12 }, { scale: 1.02, duration: 2.3, ease: "sine.out" }, 21.05);
  tl.to(q(".d1 .tag-d"), { scale: 1.07, borderColor: "#ffffff", duration: 0.22, yoyo: true, repeat: 1 }, 21.63);
  tl.to(q(".d2 .tag-d"), { scale: 1.07, borderColor: "#ffffff", duration: 0.22, yoyo: true, repeat: 1 }, 22.43);
  tl.to(q(".s4-beat.b2"), { opacity: 0, duration: 0.3, ease: "power2.in" }, 23.08);

  // Beat 3: Tridente Dourado 5 cm
  tl.fromTo(q(".s4-beat.b3"), { opacity: 0 }, { opacity: 1, duration: 0.4, ease: "power2.out" }, 23.26);
  tl.fromTo(q(".b3 img"), { scale: 1.16 }, { scale: 1.02, duration: 2.9, ease: "sine.out" }, 23.26);

  /* ---------- S5 · 120 cm · Peça Inteira (26.20 -> 30.15) ---------- */
  tl.fromTo(q(".s5 .olho"), SOBE, APARECE, 26.28);
  tl.fromTo(q(".s5 .l1"), { yPercent: 118 }, { yPercent: 0, ...ENTRADA }, 26.34);
  tl.fromTo(q(".s5 .a1 img"), { scale: 1.05 }, { scale: 1.0, duration: 2.0, ease: "sine.out" }, 26.25);
  tl.set(q(".s5 .a2"), { opacity: 0 }, 0);
  tl.fromTo(q(".s5 .a2"), { opacity: 0 }, { opacity: 1, duration: 0.5, ease: "power2.inOut" }, 28.05);
  tl.fromTo(q(".s5 .a2 img"), { scale: 1.05 }, { scale: 1.0, duration: 2.0, ease: "sine.out" }, 28.05);

  /* ---------- S6 · CTA TikTok Shop (30.15 -> 37.00) ---------- */
  tl.fromTo(q(".aneis"), { scale: 0.68, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.9, ease: "power3.out" }, 30.22);
  tl.to(q(".aneis"), { scale: 1.18, opacity: 0, duration: 1.35, ease: "power1.out" }, 30.88);
  tl.fromTo(q(".marca-final"), { scale: 0.85, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.78, ease: "power3.out" }, 30.24);
  tl.fromTo(q(".s6 .kicker"), SOBE, APARECE, 30.42);
  tl.fromTo(q(".s6 .l1"), { yPercent: 118 }, { yPercent: 0, ...ENTRADA }, 30.52);
  tl.fromTo(q(".s6 .l2"), { yPercent: 118 }, { yPercent: 0, ...ENTRADA }, 30.66);
  tl.fromTo(q(".s6 .spec"), { opacity: 0, y: 12 }, { opacity: 1, y: 0, duration: 0.5, ease: "power2.out" }, 30.90);
  tl.fromTo(q(".pilula"), { y: 22, opacity: 0 }, { y: 0, opacity: 1, duration: 0.65, ease: "power3.out" }, 31.25);
  tl.fromTo(q(".saudacao"), { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: 0.55, ease: "power3.out" }, 33.72);
  tl.fromTo(q(".orne"), { opacity: 0, scale: 0.94 }, { opacity: 0.68, scale: 1, duration: 0.65, ease: "power2.out" }, 31.75);
  tl.fromTo(q(".s6 .nota"), { opacity: 0, y: 12 }, { opacity: 1, y: 0, duration: 0.6, ease: "power2.out" }, 32.00);
  tl.to(q(".pilula"), { scale: 1.04, duration: 0.32, yoyo: true, repeat: 3, ease: "sine.inOut" }, 32.55);
  tl.to(q(".fim"), { opacity: 1, duration: 0.45, ease: "none" }, 36.55);

  /* ---------- cortes em lâmina dourada/vinho ---------- */
  const LA = q(".lamina");
  for (const [t, dir] of CORTES) {
    tl.set(LA, { x: dir > 0 ? -980 : 1980, opacity: 1 }, t);
    tl.to(LA, { x: dir > 0 ? 1980 : -980, duration: 0.54, ease: "power2.inOut" }, t);
    tl.set(LA, { opacity: 0 }, t + 0.56);
  }

  /* ---------- legendas grandes palavra a palavra ---------- */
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
    tl.fromTo(div, { opacity: 0, y: 12 }, { opacity: 1, y: 0, duration: 0.09, ease: "power2.out" }, bloco.a);
    tl.to(div, { opacity: 0, y: -6, duration: 0.08, ease: "power1.in" }, Math.max(bloco.a + 0.12, bloco.b - 0.10));
    bloco.palavras.forEach((p, k) => {
      tl.to(palavras[k], { color: "#ffd978", duration: 0.07 }, p.a);
      tl.to(palavras[k], { color: "#fffaf0", duration: 0.07 }, p.b);
    });
  });

  const grao = q(".grao");
  window.__frame = function (t) {
    tl.time(t, false);
    grao.style.backgroundPosition = `${Math.round((t * 173) % 320)}px ${Math.round((t * 91) % 320)}px`;
    if (typeof window.__renderCrystals === "function") {
      window.__renderCrystals(t);
    }
  };
  window.__desenho = tl;
  window.__duracao = DUR;
})();
