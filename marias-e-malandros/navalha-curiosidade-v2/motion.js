const timeline = gsap.timeline({ paused: true });
document.querySelectorAll(".cena").forEach((scene, index, scenes) => {
  const start = Number(scene.dataset.start);
  const duration = Number(scene.dataset.duration);
  const image = scene.querySelector(".movimento");
  const windowFrame = scene.querySelector(".janela");
  const title = scene.querySelector(".titulo span");
  const edge = scene.querySelector(".corte");
  const isReveal = scene.id === "revelacao";

  timeline.set(edge, { scaleX: 0 }, start);
  timeline.fromTo(image, { scale: isReveal ? .92 : index === 0 ? 1.11 : 1.035, x: 0, y: 0 },
    { scale: isReveal ? 1 : 1.12, x: isReveal ? 0 : index % 2 ? 16 : -16,
      y: isReveal ? 0 : index % 2 ? 10 : -16,
      duration: duration - .08, ease: "sine.inOut" }, start);
  timeline.fromTo(scene.querySelector(".orbita"), { rotate: index % 2 ? 9 : -12 },
    { rotate: index % 2 ? -7 : 8, duration: duration - .05, ease: "sine.inOut" }, start);
  if (index > 0) {
    timeline.fromTo(windowFrame, { y: 42, opacity: .28 },
      { y: 0, opacity: 1, duration: .42, ease: "power3.out" }, start);
    timeline.fromTo(title, { yPercent: 105 },
      { yPercent: 0, duration: .48, ease: "power4.out" }, start + .07);
  }
  if (index < scenes.length - 1) {
    timeline.fromTo(edge, { scaleX: 0 },
      { scaleX: 1, duration: .17, ease: "power3.in" }, start + duration - .17);
  }
});
window.__timelines = window.__timelines || {};
window.__timelines.curiosidade = timeline;
