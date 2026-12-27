const timeline = gsap.timeline({ paused: true });
for (const cena of document.querySelectorAll(".cena")) {
  const inicio = Number(cena.dataset.start);
  const duracao = Number(cena.dataset.duration);
  const entrada = inicio ? 0.10 : 0;
  const titulo = cena.querySelector(".cabecalho");

  timeline.fromTo(titulo, { y: inicio ? 29 : 0, opacity: inicio ? .25 : 1 }, {
    y: 0, opacity: 1, duration: .49, ease: "power3.out"
  }, inicio + entrada);
  timeline.fromTo(cena.querySelector(".divisor"), { y: 18, opacity: .25 }, {
    y: 0, opacity: .88, duration: .65, ease: "power2.out"
  }, inicio + .27);

  const imagens = cena.querySelectorAll(".palco-foto img");
  if (imagens.length) {
    const acompanhaPagamento = cena.classList.contains("pedido") || cena.classList.contains("pagamento");
    timeline.fromTo(imagens, { scale: 1, y: acompanhaPagamento ? 0 : 5 }, {
      scale: acompanhaPagamento ? 1 : 1.027, y: acompanhaPagamento ? 0 : -2,
      duration: duracao, ease: "sine.inOut"
    }, inicio);
  }

  if (cena.dataset.troca) {
    const troca = Number(cena.dataset.troca);
    const fotoNova = cena.querySelector("figure.troca-entrada");
    const rotuloNovo = cena.querySelector(".legenda-foto.troca-entrada");
    const rotuloAntigo = cena.querySelector(".legenda-foto.troca-saida");
    timeline.fromTo(fotoNova, { xPercent: cena.classList.contains("escolha") ? 100 : 0, opacity: 0 }, {
      xPercent: 0, opacity: 1, duration: .45, ease: "power3.inOut"
    }, troca - .22);
    timeline.set(rotuloAntigo, { opacity: 0 }, troca);
    timeline.set(rotuloNovo, { opacity: 1 }, troca);
  }

  const elementos = cena.querySelectorAll(".trilha-visual > *");
  if (elementos.length) {
    timeline.fromTo(elementos, { x: 25, opacity: 0 }, {
      x: 0, opacity: 1, duration: .43, stagger: cena.classList.contains("envio") ? 1.85 : .16, ease: "power3.out"
    }, inicio + .32);
  }

  if (cena.classList.contains("encerramento")) {
    timeline.fromTo(cena.querySelector(".marca"), { scale: .86, opacity: .2 }, {
      scale: 1, opacity: 1, duration: .66, ease: "power3.out"
    }, inicio + .11);
    timeline.fromTo(cena.querySelector(".numero"), { y: 21, opacity: 0 }, {
      y: 0, opacity: 1, duration: .46, ease: "power2.out"
    }, inicio + .64);
  }
}

for (const [i, virada] of [...document.querySelectorAll(".virada")].entries()) {
  const sentido = i % 2 ? -1 : 1;
  timeline.fromTo(virada.querySelector(".lamina"), { x: -1690 * sentido }, {
    x: 1690 * sentido, duration: Number(virada.dataset.duration), ease: "power2.inOut"
  }, Number(virada.dataset.start));
}

window.__timelines = { "como-encomendar": timeline };
