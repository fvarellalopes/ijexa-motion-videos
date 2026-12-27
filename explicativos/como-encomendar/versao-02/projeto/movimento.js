const timeline = gsap.timeline({ paused: true });

for (const cena of document.querySelectorAll(".cena")) {
  const inicio = Number(cena.dataset.start);
  const duracao = Number(cena.dataset.duration);
  const macro = cena.classList.contains("macro-cena");
  const abertura = cena.classList.contains("abertura");
  const titulo = cena.querySelector(".cabecalho");

  if (!abertura) {
    timeline.fromTo(titulo, { y: 28, opacity: 0 }, {
      y: 0, opacity: 1, duration: .54, ease: "power3.out"
    }, inicio + .06);
  }
  const regua = cena.querySelector(".regua");
  if (regua) timeline.fromTo(regua, { scaleX: .12 }, {
    scaleX: 1, duration: .55, ease: "power2.out"
  }, inicio + .22);

  const fotos = cena.querySelectorAll(".palco-foto img");
  if (fotos.length) {
    const fotoContinua = cena.classList.contains("pedido") || cena.classList.contains("pagamento");
    if (!fotoContinua) {
      timeline.fromTo(fotos, { scale: macro ? 1.025 : abertura ? 1.045 : 1, x: macro ? -18 : 0 }, {
        scale: macro ? 1.115 : abertura ? 1 : 1.012, x: macro ? 19 : 0,
        duration: duracao, ease: "sine.inOut"
      }, inicio);
    }
  }

  if (cena.dataset.troca) {
    const troca = Number(cena.dataset.troca);
    const fotoNova = cena.querySelector("figure.troca-entrada");
    const rotuloNovo = cena.querySelector(".legenda-foto.troca-entrada");
    const rotuloAntigo = cena.querySelector(".legenda-foto.troca-saida");
    timeline.fromTo(fotoNova, { xPercent: macro ? 0 : 85, opacity: 0 }, {
      xPercent: 0, opacity: 1, duration: macro ? .34 : .56, ease: "power3.inOut"
    }, troca - .18);
    timeline.to(cena.querySelector("figure.troca-saida"), { opacity: 0, duration: .27 }, troca - .06);
    timeline.set(rotuloAntigo, { opacity: 0 }, troca);
    timeline.fromTo(rotuloNovo, { opacity: 0, y: 12 }, {
      opacity: 1, y: 0, duration: .31
    }, troca);
  }

  const elementos = cena.querySelectorAll(".trilha-visual > *");
  if (elementos.length) {
    timeline.fromTo(elementos, { x: -20, opacity: 0 }, {
      x: 0, opacity: 1, duration: .39, stagger: cena.classList.contains("envio") ? 2 : .12, ease: "power3.out"
    }, inicio + .42);
  }

  const marca = cena.querySelector(".marca");
  if (marca) {
    timeline.fromTo(marca, { scale: .76, opacity: .2, rotate: -5 }, {
      scale: 1, opacity: 1, rotate: 0, duration: .66, ease: "power3.out"
    }, inicio + .10);
    timeline.fromTo(cena.querySelector(".numero"), { y: 23, opacity: 0 }, {
      y: 0, opacity: 1, duration: .53, ease: "power3.out"
    }, inicio + .51);
  }
}

for (const [i, virada] of [...document.querySelectorAll(".virada")].entries()) {
  const sentido = i % 2 ? -1 : 1;
  timeline.fromTo(virada.querySelector(".lamina"), { x: -1760 * sentido }, {
    x: 1760 * sentido, duration: Number(virada.dataset.duration), ease: "power2.inOut"
  }, Number(virada.dataset.start));
}
window.__timelines = { "como-encomendar": timeline };
