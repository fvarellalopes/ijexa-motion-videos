const timeline = gsap.timeline({ paused: true });
const shots = [...document.querySelectorAll(".cena")];
shots.forEach((shot, index) => {
  const start = Number(shot.dataset.start);
  const duration = Number(shot.dataset.duration);
  const picture = shot.querySelector(".image-motion");
  const frame = shot.querySelector(".janela");
  const type = shot.querySelector(".titulo span");
  const transition = shot.querySelector(".lamina");
  const sign = shot.querySelector(".assinatura");
  const wide = shot.matches(".inteira, .final");
  const slidePhotos = [...shot.querySelectorAll(".slide-photo")];
  if (slidePhotos.length) {
    const slideStep = duration / slidePhotos.length;
    slidePhotos.forEach((photo, slideIndex) => {
      const slideStart = start + slideStep * slideIndex;
      timeline.set(photo, { opacity: 0 }, start);
      timeline.set(photo, { opacity: 1 }, slideStart);
      if (slideIndex < slidePhotos.length - 1) {
        timeline.set(photo, { opacity: 0 }, slideStart + slideStep);
      }
    });
  }

  const direction = index % 2 ? 1 : -1;
  timeline.set(transition, { scaleX: 0 }, start);
  timeline.fromTo(picture, { scale: wide ? 1 : 1.02, x: 0, y: 0 },
    { scale: wide ? 1 : 1.09, x: wide ? 0 : direction * 15, y: wide ? 0 : -11,
      duration, ease: "sine.inOut" }, start);
  if (index > 0) {
    timeline.fromTo(frame, { y: 36, opacity: .30 },
      { y: 0, opacity: 1, duration: .34, ease: "power3.out" }, start);
    timeline.fromTo(type, { yPercent: 98 },
      { yPercent: 0, duration: .39, ease: "power3.out" }, start + .025);
  }
  if (sign) timeline.fromTo(sign, { y: 26, opacity: 0 },
    { y: 0, opacity: 1, duration: .40, ease: "power3.out" }, start + .40);
  if (index < shots.length - 1 && (index % 3 === 1 || shot.matches(".macro"))) {
    timeline.fromTo(transition, { scaleX: 0, transformOrigin: direction > 0 ? "left center" : "right center" },
      { scaleX: 1, duration: .14, ease: "power3.in" }, start + duration - .14);
  }
});
window.__timelines = window.__timelines || {};
window.__timelines["guia-de-protecao-de-xango-com-micangas-4-mm-cristais-8-mm-e-pingente-marrom-vermelho-e-branco"] = timeline;
