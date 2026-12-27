import { createCanvas, GlobalFonts } from '/CAMINHO/LOCAL/node_modules/@napi-rs/canvas/index.js';
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const W = 1280;
const H = 720;
const FPS = 30;
const TOTAL = 36.5;
const TOTAL_FRAMES = Math.round(TOTAL * FPS);

const MARCA_DIR = '/CAMINHO/LOCAL';
const OUT_DIR = '/CAMINHO/LOCAL';
const WORK_DIR = '/CAMINHO/LOCAL';

GlobalFonts.registerFromPath(path.join(MARCA_DIR, 'BodoniModa.ttf'), 'BodoniModa');
GlobalFonts.registerFromPath(path.join(MARCA_DIR, 'BodoniModa-Italic.ttf'), 'BodoniModaItalic');
GlobalFonts.registerFromPath(path.join(MARCA_DIR, 'manrope.ttf'), 'Manrope');

// Palette — Contas de Ijexa editorial artisanal
const C = {
  bgTop: '#FAF7F2',
  bgBot: '#F2EAE0',
  card: '#FDFBF7',
  cardBorder: '#E3D7C7',
  ink: '#1F1C18',
  inkSoft: '#4A433B',
  muted: '#7B7064',
  terracotta: '#A65233',
  gold: '#9E7328',
  goldBright: '#C89B54',
  wine: '#6E1B22',
};

// Easing helpers
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const lerp = (a, b, t) => a + (b - a) * t;
const smooth = (t) => {
  const x = clamp(t);
  return x * x * (3 - 2 * x);
};
const easeOutCubic = (t) => 1 - Math.pow(1 - clamp(t), 3);
const easeInOutCubic = (t) => {
  const x = clamp(t);
  return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
};
const seg = (t, a, b) => smooth((t - a) / (b - a));

// Timeline v2 — Técnica tradicional de fechamento na firma (5 passos, 36.5s)
const SCENES = [
  { id: 'open',  t0: 0.0,  t1: 2.5 },
  { id: 'step1', t0: 2.5,  t1: 8.5 },
  { id: 'step2', t0: 8.5,  t1: 14.5 },
  { id: 'step3', t0: 14.5, t1: 21.5 },
  { id: 'step4', t0: 21.5, t1: 28.5 },
  { id: 'step5', t0: 28.5, t1: 34.0 },
  { id: 'close', t0: 34.0, t1: 36.5 },
];

// Drawing primitives
function drawBackground(ctx) {
  const g = ctx.createLinearGradient(0, 0, 0, H);
  g.addColorStop(0, C.bgTop);
  g.addColorStop(1, C.bgBot);
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, W, H);

  const rg = ctx.createRadialGradient(W * 0.5, H * 0.48, 40, W * 0.5, H * 0.48, 580);
  rg.addColorStop(0, 'rgba(255,252,246,0.65)');
  rg.addColorStop(1, 'rgba(242,234,224,0)');
  ctx.fillStyle = rg;
  ctx.fillRect(0, 0, W, H);

  ctx.strokeStyle = 'rgba(181,164,142,0.35)';
  ctx.lineWidth = 1.5;
  ctx.strokeRect(18, 18, W - 36, H - 36);
}

function roundRectPath(ctx, x, y, w, h, r) {
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.arcTo(x + w, y, x + w, y + h, r);
  ctx.arcTo(x + w, y + h, x, y + h, r);
  ctx.arcTo(x, y + h, x, y, r);
  ctx.arcTo(x, y, x + w, y, r);
  ctx.closePath();
}

function drawStageCard(ctx, x = 64, y = 148, w = 1152, h = 426) {
  ctx.save();
  ctx.shadowColor = 'rgba(62, 42, 24, 0.07)';
  ctx.shadowBlur = 24;
  ctx.shadowOffsetY = 8;
  roundRectPath(ctx, x, y, w, h, 18);
  ctx.fillStyle = C.card;
  ctx.fill();
  ctx.restore();

  roundRectPath(ctx, x, y, w, h, 18);
  ctx.strokeStyle = C.cardBorder;
  ctx.lineWidth = 1.5;
  ctx.stroke();

  ctx.fillStyle = 'rgba(181,164,142,0.16)';
  for (let gx = x + 36; gx < x + w - 20; gx += 36) {
    for (let gy = y + 36; gy < y + h - 20; gy += 36) {
      ctx.beginPath();
      ctx.arc(gx, gy, 1.1, 0, Math.PI * 2);
      ctx.fill();
    }
  }
}

function drawHeader(ctx, stepNum, title, alpha = 1) {
  ctx.save();
  ctx.globalAlpha = alpha;

  const pillText = `PASSO ${stepNum} DE 5`;
  ctx.font = '700 14px Manrope';
  const pw = ctx.measureText(pillText).width + 28;
  roundRectPath(ctx, 64, 40, pw, 30, 15);
  ctx.fillStyle = '#EFE5D6';
  ctx.fill();
  ctx.strokeStyle = 'rgba(166,82,51,0.35)';
  ctx.lineWidth = 1;
  ctx.stroke();

  ctx.fillStyle = C.terracotta;
  ctx.textAlign = 'left';
  ctx.textBaseline = 'middle';
  ctx.fillText(pillText, 78, 56);

  // 5-segment progress bar top right
  const barX = W - 64 - 246;
  const barY = 55;
  for (let i = 1; i <= 5; i++) {
    const sx = barX + (i - 1) * 51;
    roundRectPath(ctx, sx, barY - 4, 42, 8, 4);
    ctx.fillStyle = i < stepNum ? C.goldBright : (i === stepNum ? C.terracotta : '#E4DACB');
    ctx.fill();
  }

  ctx.font = '40px BodoniModa';
  ctx.fillStyle = C.ink;
  ctx.textAlign = 'left';
  ctx.textBaseline = 'alphabetic';
  ctx.fillText(title, 64, 122);

  drawThreadLegend(ctx, W - 64, 114);
  ctx.restore();
}

function drawThreadLegend(ctx, rightX, cy) {
  ctx.save();
  ctx.font = '600 15px Manrope';
  const t2 = 'Ponta direita';
  const t1 = 'Ponta esquerda';
  const w2 = ctx.measureText(t2).width;
  const w1 = ctx.measureText(t1).width;

  const x2 = rightX - w2;
  ctx.fillStyle = C.inkSoft;
  ctx.textAlign = 'left';
  ctx.textBaseline = 'middle';
  ctx.fillText(t2, x2, cy);
  ctx.beginPath();
  ctx.arc(x2 - 14, cy, 6, 0, Math.PI * 2);
  ctx.fillStyle = C.terracotta;
  ctx.fill();

  const x1 = x2 - 42 - w1;
  ctx.fillStyle = C.inkSoft;
  ctx.fillText(t1, x1, cy);
  ctx.beginPath();
  ctx.arc(x1 - 14, cy, 6, 0, Math.PI * 2);
  ctx.fillStyle = C.gold;
  ctx.fill();
  ctx.restore();
}

function drawCaption(ctx, lines, alpha = 1) {
  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.font = '500 23px Manrope';
  ctx.fillStyle = C.ink;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  const startY = lines.length === 1 ? 634 : 618;
  const lh = 32;
  lines.forEach((line, i) => ctx.fillText(line, W / 2, startY + i * lh));
  ctx.restore();
}

function drawBadge(ctx, cx, cy, text, bg = '#FFF7EC', border = C.terracotta, fg = C.terracotta, alpha = 1) {
  if (alpha <= 0.01) return;
  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.font = '700 17px Manrope';
  const tw = ctx.measureText(text).width;
  const pw = tw + 30;
  const ph = 36;
  ctx.shadowColor = 'rgba(62,42,24,0.10)';
  ctx.shadowBlur = 12;
  ctx.shadowOffsetY = 3;
  roundRectPath(ctx, cx - pw / 2, cy - ph / 2, pw, ph, ph / 2);
  ctx.fillStyle = bg;
  ctx.fill();
  ctx.restore();

  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.font = '700 17px Manrope';
  const tw2 = ctx.measureText(text).width;
  const pw2 = tw2 + 30;
  const ph2 = 36;
  roundRectPath(ctx, cx - pw2 / 2, cy - ph2 / 2, pw2, ph2, ph2 / 2);
  ctx.strokeStyle = border;
  ctx.lineWidth = 1.8;
  ctx.stroke();

  ctx.fillStyle = fg;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(text, cx, cy + 1);
  ctx.restore();
}

// Glossy bead
function drawBead(ctx, x, y, r = 14, tint = 'cream') {
  ctx.save();
  ctx.beginPath();
  ctx.arc(x, y + r * 0.16, r * 0.96, 0, Math.PI * 2);
  ctx.fillStyle = 'rgba(65, 46, 28, 0.14)';
  ctx.fill();

  const g = ctx.createRadialGradient(x - r * 0.32, y - r * 0.34, r * 0.12, x, y, r);
  if (tint === 'gold') {
    g.addColorStop(0, '#FFF5DC');
    g.addColorStop(0.45, '#DFBA77');
    g.addColorStop(1, '#9E7328');
  } else {
    g.addColorStop(0, '#FFFFFF');
    g.addColorStop(0.55, '#F3ECE0');
    g.addColorStop(1, '#CBBBA4');
  }
  ctx.beginPath();
  ctx.arc(x, y, r, 0, Math.PI * 2);
  ctx.fillStyle = g;
  ctx.fill();

  ctx.strokeStyle = tint === 'gold' ? 'rgba(120,84,24,0.45)' : 'rgba(150,132,110,0.45)';
  ctx.lineWidth = 1.1;
  ctx.stroke();

  ctx.beginPath();
  ctx.ellipse(x - r * 0.3, y - r * 0.32, r * 0.28, r * 0.18, -0.5, 0, Math.PI * 2);
  ctx.fillStyle = 'rgba(255,255,255,0.85)';
  ctx.fill();
  ctx.restore();
}

// Horizontal translucent Firma (bore runs left <-> right)
function drawFirmaHorizBack(ctx, cx, cy, w, h, alpha = 1) {
  if (alpha <= 0.01) return;
  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.shadowColor = 'rgba(62, 42, 24, 0.18)';
  ctx.shadowBlur = 18;
  ctx.shadowOffsetY = 6;
  roundRectPath(ctx, cx - w / 2, cy - h / 2, w, h, h * 0.42);
  const g = ctx.createLinearGradient(cx, cy - h / 2, cx, cy + h / 2);
  g.addColorStop(0, '#D4AC7F');
  g.addColorStop(0.30, '#F5E7D3');
  g.addColorStop(0.58, '#E0BD91');
  g.addColorStop(1, '#9C683D');
  ctx.fillStyle = g;
  ctx.fill();
  ctx.restore();

  ctx.save();
  ctx.globalAlpha = alpha;
  roundRectPath(ctx, cx - w / 2, cy - h / 2, w, h, h * 0.42);
  ctx.strokeStyle = '#8C5B33';
  ctx.lineWidth = 2;
  ctx.stroke();

  // Horizontal inner bore tunnel
  const boreH = h * 0.42;
  ctx.fillStyle = 'rgba(94, 59, 34, 0.20)';
  ctx.fillRect(cx - w / 2 + 2, cy - boreH / 2, w - 4, boreH);
  ctx.strokeStyle = 'rgba(94, 59, 34, 0.48)';
  ctx.lineWidth = 1.4;
  ctx.setLineDash([6, 4]);
  ctx.beginPath();
  ctx.moveTo(cx - w / 2 + 4, cy - boreH / 2);
  ctx.lineTo(cx + w / 2 - 4, cy - boreH / 2);
  ctx.moveTo(cx - w / 2 + 4, cy + boreH / 2);
  ctx.lineTo(cx + w / 2 - 4, cy + boreH / 2);
  ctx.stroke();
  ctx.setLineDash([]);

  // Left & right bore mouths
  ctx.fillStyle = '#5E3B22';
  ctx.beginPath();
  ctx.ellipse(cx - w / 2 + 3, cy, 5.5, boreH * 0.52, 0, 0, Math.PI * 2);
  ctx.fill();
  ctx.beginPath();
  ctx.ellipse(cx + w / 2 - 3, cy, 5.5, boreH * 0.52, 0, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();
}

function drawFirmaHorizFrontGlass(ctx, cx, cy, w, h, alpha = 1) {
  if (alpha <= 0.01) return;
  ctx.save();
  ctx.globalAlpha = alpha;
  roundRectPath(ctx, cx - w / 2, cy - h / 2, w, h, h * 0.42);
  const g = ctx.createLinearGradient(cx, cy - h / 2, cx, cy + h / 2);
  g.addColorStop(0, 'rgba(212,172,127,0.44)');
  g.addColorStop(0.26, 'rgba(255,248,236,0.42)');
  g.addColorStop(0.60, 'rgba(224,189,145,0.20)');
  g.addColorStop(1, 'rgba(156,104,61,0.45)');
  ctx.fillStyle = g;
  ctx.fill();

  // Horizontal top sheen
  ctx.fillStyle = 'rgba(255,255,255,0.45)';
  roundRectPath(ctx, cx - w * 0.40, cy - h * 0.34, w * 0.80, h * 0.14, 6);
  ctx.fill();

  roundRectPath(ctx, cx - w / 2, cy - h / 2, w, h, h * 0.42);
  ctx.strokeStyle = '#8C5B33';
  ctx.lineWidth = 2;
  ctx.stroke();
  ctx.restore();
}

function strokeThread(ctx, pts, color, width = 7, halo = false) {
  if (pts.length < 2) return;
  ctx.save();
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';
  if (halo) {
    ctx.beginPath();
    ctx.moveTo(pts[0][0], pts[0][1]);
    for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1]);
    ctx.strokeStyle = C.card;
    ctx.lineWidth = width + 7;
    ctx.stroke();
  }
  ctx.beginPath();
  ctx.moveTo(pts[0][0], pts[0][1]);
  for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1]);
  ctx.strokeStyle = color;
  ctx.lineWidth = width;
  ctx.stroke();

  ctx.strokeStyle = 'rgba(255,250,240,0.30)';
  ctx.lineWidth = Math.max(1.5, width * 0.24);
  ctx.stroke();
  ctx.restore();
}

function sampleCubic(p0, p1, p2, p3, steps = 36) {
  const out = [];
  for (let i = 0; i <= steps; i++) {
    const t = i / steps;
    const u = 1 - t;
    out.push([
      u * u * u * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t * t * t * p3[0],
      u * u * u * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t * t * t * p3[1],
    ]);
  }
  return out;
}

function slicePolyline(pts, frac) {
  const f = clamp(frac);
  if (f <= 0 || pts.length < 2) return [];
  if (f >= 1) return pts;
  const dists = [0];
  let total = 0;
  for (let i = 1; i < pts.length; i++) {
    total += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
    dists.push(total);
  }
  const target = total * f;
  const out = [pts[0]];
  for (let i = 1; i < pts.length; i++) {
    if (dists[i] <= target) {
      out.push(pts[i]);
    } else {
      const segLen = dists[i] - dists[i - 1] || 1;
      const r = (target - dists[i - 1]) / segLen;
      out.push([
        lerp(pts[i - 1][0], pts[i][0], r),
        lerp(pts[i - 1][1], pts[i][1], r),
      ]);
      break;
    }
  }
  return out;
}

function drawArrow(ctx, x1, y1, x2, y2, color, alpha = 1) {
  if (alpha <= 0.01) return;
  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.strokeStyle = color;
  ctx.fillStyle = color;
  ctx.lineWidth = 2.8;
  ctx.lineCap = 'round';
  ctx.beginPath();
  ctx.moveTo(x1, y1);
  ctx.lineTo(x2, y2);
  ctx.stroke();

  const ang = Math.atan2(y2 - y1, x2 - x1);
  const hl = 10;
  ctx.beginPath();
  ctx.moveTo(x2, y2);
  ctx.lineTo(x2 - hl * Math.cos(ang - 0.45), y2 - hl * Math.sin(ang - 0.45));
  ctx.lineTo(x2 - hl * Math.cos(ang + 0.45), y2 - hl * Math.sin(ang + 0.45));
  ctx.closePath();
  ctx.fill();
  ctx.restore();
}

function drawScissors(ctx, x, y, angle, openAmt, alpha = 1) {
  if (alpha <= 0.01) return;
  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.translate(x, y);
  ctx.rotate(angle);
  const spread = lerp(0.04, 0.34, clamp(openAmt));

  for (const dir of [-1, 1]) {
    ctx.save();
    ctx.rotate(dir * spread);
    ctx.beginPath();
    ctx.moveTo(0, 0);
    ctx.lineTo(42, dir * 4);
    ctx.lineTo(46, 0);
    ctx.lineTo(0, -dir * 3);
    ctx.closePath();
    ctx.fillStyle = dir === -1 ? '#575049' : '#7A7168';
    ctx.fill();
    ctx.beginPath();
    ctx.moveTo(0, 0);
    ctx.lineTo(-22, dir * 10);
    ctx.strokeStyle = '#3B342E';
    ctx.lineWidth = 4;
    ctx.stroke();
    ctx.beginPath();
    ctx.ellipse(-30, dir * 14, 11, 8, dir * 0.3, 0, Math.PI * 2);
    ctx.strokeStyle = C.terracotta;
    ctx.lineWidth = 3.2;
    ctx.stroke();
    ctx.restore();
  }
  ctx.beginPath();
  ctx.arc(0, 0, 3.2, 0, Math.PI * 2);
  ctx.fillStyle = C.goldBright;
  ctx.fill();
  ctx.restore();
}

// Clean minimalist editorial flame icon for sealing tip
function drawFlame(ctx, x, y, scale = 1, alpha = 1, phase = 0) {
  if (alpha <= 0.01) return;
  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.translate(x, y);
  const wobble = Math.sin(phase * 12) * 0.05;
  ctx.scale(scale * (1 + wobble), scale * (1 - wobble * 0.6));

  // Soft warm glow
  const rg = ctx.createRadialGradient(0, -14, 2, 0, -14, 30);
  rg.addColorStop(0, 'rgba(244, 168, 72, 0.42)');
  rg.addColorStop(1, 'rgba(244, 168, 72, 0)');
  ctx.fillStyle = rg;
  ctx.beginPath();
  ctx.arc(0, -14, 30, 0, Math.PI * 2);
  ctx.fill();

  // Outer flame teardrop
  ctx.beginPath();
  ctx.moveTo(0, -34);
  ctx.bezierCurveTo(14, -18, 16, -2, 0, 6);
  ctx.bezierCurveTo(-16, -2, -14, -18, 0, -34);
  ctx.closePath();
  const fg = ctx.createLinearGradient(0, -34, 0, 6);
  fg.addColorStop(0, '#E89238');
  fg.addColorStop(0.6, '#C95B2B');
  fg.addColorStop(1, '#9E3E1E');
  ctx.fillStyle = fg;
  ctx.fill();

  // Inner bright core
  ctx.beginPath();
  ctx.moveTo(0, -21);
  ctx.bezierCurveTo(7, -12, 8, -2, 0, 3);
  ctx.bezierCurveTo(-8, -2, -7, -12, 0, -21);
  ctx.closePath();
  ctx.fillStyle = '#FFE39E';
  ctx.fill();
  ctx.restore();
}

// Draw horizontal beaded strand on left or right
function drawHorizBeadStrand(ctx, startX, endX, y, color, beadCount, beadR = 14) {
  strokeThread(ctx, [[startX, y], [endX, y]], color, 6);
  for (let i = 0; i < beadCount; i++) {
    const t = beadCount === 1 ? 0.5 : i / (beadCount - 1);
    const bx = lerp(startX + (endX > startX ? beadR : -beadR), endX - (endX > startX ? beadR : -beadR), t);
    drawBead(ctx, bx, y, beadR, i % 4 === 0 ? 'gold' : 'cream');
  }
}

// Draw small "bolinha" loop next to last bead
// side: 'left' (loop center at lx, tail extends right) or 'right' (loop center at rx, tail extends left)
// formP: 0 -> straight line, 1 -> full crisp "bolinha" loop
function drawSideLoop(ctx, anchorX, y, side, color, formP, loopR = 26, tailLen = 90) {
  const dir = side === 'left' ? 1 : -1;
  const cx = anchorX + dir * (loopR + 6);
  const r = lerp(2, loopR, formP);
  const topY = y - r * 1.45;

  if (formP <= 0.04) {
    strokeThread(ctx, [[anchorX, y], [anchorX + dir * tailLen, y]], color, 7);
    return { loopCx: cx, loopCy: y - loopR * 0.72, tailEnd: [anchorX + dir * tailLen, y] };
  }

  // Incoming from last bead into bottom-left of loop, sweeping up and around
  const arcPts = [];
  const steps = 36;
  // Parametric smooth teardrop/circle loop above the horizontal line
  const loopCy = y - r * 0.88;
  for (let i = 0; i <= steps; i++) {
    const u = i / steps;
    // angle goes from bottom (PI/2) all the way around (-3*PI/2) so it crosses neatly at bottom
    const ang = side === 'left'
      ? lerp(Math.PI * 0.62, -Math.PI * 1.62, u)
      : lerp(Math.PI * 0.38, Math.PI * 2.62, u);
    const px = cx + Math.cos(ang) * r;
    const py = loopCy + Math.sin(ang) * r;
    arcPts.push([px, py]);
  }

  // Segment from last bead to loop start
  strokeThread(ctx, [[anchorX, y], arcPts[0]], color, 7);
  // First 70% of loop (back part)
  strokeThread(ctx, arcPts.slice(0, Math.floor(steps * 0.78)), color, 7);
  // Last 22% of loop + outgoing tail (crosses OVER with crisp halo!)
  const exitTail = [
    ...arcPts.slice(Math.floor(steps * 0.76)),
    [cx + dir * (r + tailLen * 0.62), y],
  ];
  strokeThread(ctx, exitTail, color, 7, true);

  return {
    loopCx: cx,
    loopCy,
    tailEnd: [cx + dir * (r + tailLen * 0.62), y],
  };
}

// ============================================================================
// SCENE 0: ABERTURA (0.0 – 2.5s)
// ============================================================================
function renderOpen(ctx, p) {
  drawBackground(ctx);
  const fade = seg(p, 0.0, 0.24);
  const rise = lerp(16, 0, easeOutCubic(clamp(p / 0.36)));

  ctx.save();
  ctx.globalAlpha = fade;
  const cx = W / 2;
  const cy = 235;
  const rx = 200;
  const ry = 100;

  ctx.beginPath();
  ctx.ellipse(cx, cy, rx, ry, 0, 0, Math.PI * 2);
  ctx.strokeStyle = C.gold;
  ctx.lineWidth = 3.5;
  ctx.stroke();

  const count = 36;
  for (let i = 0; i < count; i++) {
    const a = (i / count) * Math.PI * 2 - Math.PI / 2;
    const distFromBot = Math.abs(Math.atan2(Math.sin(a - Math.PI / 2), Math.cos(a - Math.PI / 2)));
    if (distFromBot < 0.24) continue;
    drawBead(ctx, cx + Math.cos(a) * rx, cy + Math.sin(a) * ry, 10.5, i % 9 === 0 ? 'gold' : 'cream');
  }

  drawFirmaHorizBack(ctx, cx, cy + ry, 72, 34);
  drawFirmaHorizFrontGlass(ctx, cx, cy + ry, 72, 34);

  ctx.font = '700 15px Manrope';
  ctx.fillStyle = C.terracotta;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText('GUIA PRÁTICO  ·  CONTAS DE IJEXÁ', W / 2, 412 + rise * 0.6);

  ctx.font = '56px BodoniModa';
  ctx.fillStyle = C.ink;
  ctx.fillText('Como amarrar e fechar sua guia', W / 2, 476 + rise);

  const rw = lerp(0, 120, easeOutCubic(clamp((p - 0.1) / 0.35)));
  ctx.strokeStyle = C.goldBright;
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.moveTo(W / 2 - rw, 518);
  ctx.lineTo(W / 2 + rw, 518);
  ctx.stroke();

  ctx.font = '500 25px Manrope';
  ctx.fillStyle = C.inkSoft;
  ctx.fillText('Fechamento seguro com nó escondido na firma', W / 2, 560 + rise * 0.5);
  ctx.restore();
}

// ============================================================================
// SCENE 1: PASSO 1 DE 5 — FAZER UMA LAÇADA EM CADA PONTA (2.5 – 8.5s)
// ============================================================================
function renderStep1(ctx, p) {
  drawBackground(ctx);
  const fade = seg(p, 0.0, 0.12);
  drawHeader(ctx, 1, 'Fazer uma laçada em cada ponta', fade);
  drawStageCard(ctx);

  const y = 374;
  const formL = easeInOutCubic(clamp((p - 0.14) / 0.38));
  const formR = easeInOutCubic(clamp((p - 0.34) / 0.38));

  // Left and right beaded strands (no firma in center yet!)
  drawHorizBeadStrand(ctx, 130, 410, y, C.gold, 9, 14);
  drawHorizBeadStrand(ctx, W - 130, W - 410, y, C.terracotta, 9, 14);

  // Small loop ("bolinha") formed snugly next to the last bead on each side
  const leftInfo = drawSideLoop(ctx, 410, y, 'left', C.gold, formL, 30, 110);
  const rightInfo = drawSideLoop(ctx, W - 410, y, 'right', C.terracotta, formR, 30, 110);

  // Callout labels above each loop
  const labL = seg(p, 0.44, 0.58);
  if (labL > 0.01) {
    ctx.save();
    ctx.globalAlpha = labL;
    ctx.strokeStyle = C.gold;
    ctx.lineWidth = 1.6;
    ctx.setLineDash([4, 3]);
    ctx.beginPath();
    ctx.moveTo(leftInfo.loopCx, leftInfo.loopCy - 36);
    ctx.lineTo(leftInfo.loopCx, 252);
    ctx.stroke();
    ctx.restore();
    drawBadge(ctx, leftInfo.loopCx, 232, 'Laçada ("bolinha")', '#FFF7EC', C.gold, C.ink, labL);
  }

  const labR = seg(p, 0.62, 0.76);
  if (labR > 0.01) {
    ctx.save();
    ctx.globalAlpha = labR;
    ctx.strokeStyle = C.terracotta;
    ctx.lineWidth = 1.6;
    ctx.setLineDash([4, 3]);
    ctx.beginPath();
    ctx.moveTo(rightInfo.loopCx, rightInfo.loopCy - 36);
    ctx.lineTo(rightInfo.loopCx, 252);
    ctx.stroke();
    ctx.restore();
    drawBadge(ctx, rightInfo.loopCx, 232, 'Laçada ("bolinha")', '#FFF5E6', C.terracotta, C.terracotta, labR);
  }

  // Bottom stage note
  drawBadge(
    ctx,
    W / 2,
    514,
    'Bem encostada na última conta de cada lado',
    '#FFF7EC',
    C.goldBright,
    C.ink,
    seg(p, 0.55, 0.72)
  );

  drawCaption(ctx, [
    'Faça uma pequena laçada ("bolinha") encostada',
    'na última conta de cada lado.',
  ], fade);
}

// ============================================================================
// SCENE 2: PASSO 2 DE 5 — CRUZAR NA FIRMA EM SENTIDOS OPOSTOS (8.5 – 14.5s)
// ============================================================================
function renderStep2(ctx, p) {
  drawBackground(ctx);
  const fade = seg(p, 0.0, 0.12);
  drawHeader(ctx, 2, 'Cruzar na firma em sentidos opostos', fade);
  drawStageCard(ctx);

  const cx = W / 2;
  const y = 368;
  const firmaW = 196;
  const firmaH = 78;

  const firmaIn = easeOutCubic(clamp(p / 0.22));
  const passP = easeInOutCubic(clamp((p - 0.22) / 0.58));

  // Beaded strands & loops stay anchored left & right
  drawHorizBeadStrand(ctx, 115, 370, y, C.gold, 8, 14);
  drawHorizBeadStrand(ctx, W - 115, W - 370, y, C.terracotta, 8, 14);

  // Draw the two small loops right beside the last beads
  drawSideLoop(ctx, 370, y, 'left', C.gold, 1.0, 28, 36);
  drawSideLoop(ctx, W - 370, y, 'right', C.terracotta, 1.0, 28, 36);

  // Firma enters smoothly in center
  const fY = lerp(y - 46, y, firmaIn);
  drawFirmaHorizBack(ctx, cx, fY, firmaW, firmaH, firmaIn);

  // Opposite-direction threads passing INSIDE the firma bore!
  if (passP > 0.01) {
    // Gold (left end): enters LEFT mouth (upper lane y-10), exits RIGHT mouth
    const goldFull = [
      [440, y],
      [cx - firmaW / 2 - 14, y - 8],
      [cx - firmaW / 2, y - 10],
      [cx + firmaW / 2, y - 10],
      [cx + firmaW / 2 + 54, y - 12],
    ];
    // Terracotta (right end): enters RIGHT mouth (lower lane y+10), exits LEFT mouth
    const terraFull = [
      [W - 440, y],
      [cx + firmaW / 2 + 14, y + 8],
      [cx + firmaW / 2, y + 10],
      [cx - firmaW / 2, y + 10],
      [cx - firmaW / 2 - 54, y + 12],
    ];
    strokeThread(ctx, slicePolyline(goldFull, passP), C.gold, 7);
    strokeThread(ctx, slicePolyline(terraFull, passP), C.terracotta, 7);
  }

  // Translucent glass shell over the crossing threads inside
  drawFirmaHorizFrontGlass(ctx, cx, fY, firmaW, firmaH, firmaIn);

  // Opposite directional arrows clearly labeled above & below firma
  const arrA = seg(p, 0.30, 0.45);
  if (arrA > 0.01) {
    // Top arrow: Gold left -> right
    drawArrow(ctx, cx - 86, y - 64, cx + 86, y - 64, C.gold, arrA);
    ctx.save();
    ctx.globalAlpha = arrA;
    ctx.font = '700 16px Manrope';
    ctx.fillStyle = C.gold;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText('Ponta esquerda atravessa para a direita', cx, y - 88);

    // Bottom arrow: Terracotta right -> left
    drawArrow(ctx, cx + 86, y + 64, cx - 86, y + 64, C.terracotta, arrA);
    ctx.fillStyle = C.terracotta;
    ctx.fillText('Ponta direita atravessa para a esquerda', cx, y + 88);
    ctx.restore();
  }

  drawBadge(
    ctx,
    cx,
    522,
    'Um fio contra o outro dentro da firma',
    '#FFF5E6',
    C.goldBright,
    C.ink,
    seg(p, 0.56, 0.72)
  );

  drawCaption(ctx, [
    'Passe as duas pontas por dentro da firma',
    'em sentidos opostos.',
  ], fade);
}

// ============================================================================
// SCENE 3: PASSO 3 DE 5 — LAÇAR NO LADO OPOSTO E PUXAR (14.5 – 21.5s)
// ============================================================================
function renderStep3(ctx, p) {
  drawBackground(ctx);
  const fade = seg(p, 0.0, 0.12);
  drawHeader(ctx, 3, 'Laçar no lado oposto e puxar', fade);
  drawStageCard(ctx);

  const cx = W / 2;
  const y = 368;
  const firmaW = 192;
  const firmaH = 78;

  // Phase A (0.0 -> 0.46): each emerging tail threads through the OPPOSITE loop ("bolinha")
  // Phase B (0.50 -> 0.90): pull outward firmly -> loops close, beads slide flush to firma, lock hides INSIDE firma!
  const threadP = easeInOutCubic(clamp(p / 0.44));
  const pullP = easeInOutCubic(clamp((p - 0.50) / 0.38));

  // As we pull, left and right bead ends slide smoothly flush against the firma mouths
  const leftEndX = lerp(370, cx - firmaW / 2 - 4, pullP);
  const rightEndX = lerp(W - 370, cx + firmaW / 2 + 4, pullP);
  const loopR = lerp(28, 3, pullP);

  drawHorizBeadStrand(ctx, leftEndX - 255, leftEndX, y, C.gold, 8, 14);
  drawHorizBeadStrand(ctx, rightEndX + 255, rightEndX, y, C.terracotta, 8, 14);

  // Draw firma back
  drawFirmaHorizBack(ctx, cx, y, firmaW, firmaH, 1);

  // Threads inside firma bore (interlocking center when pulled!)
  strokeThread(ctx, [[leftEndX, y], [cx - firmaW / 2, y - 9], [cx + firmaW / 2, y - 9]], C.gold, 7);
  strokeThread(ctx, [[rightEndX, y], [cx + firmaW / 2, y + 9], [cx - firmaW / 2, y + 9]], C.terracotta, 7);

  // When pulled tight, draw compact interlocked knot cleanly INSIDE firma bore
  if (pullP > 0.35) {
    const lockA = clamp((pullP - 0.35) / 0.50);
    ctx.save();
    ctx.globalAlpha = lockA;
    strokeThread(ctx, [[cx - 22, y - 9], [cx + 22, y + 9]], C.gold, 7, false);
    strokeThread(ctx, [[cx - 22, y + 9], [cx + 22, y - 9]], C.terracotta, 7, false);
    strokeThread(ctx, [[cx - 10, y - 13], [cx - 4, y + 13]], C.gold, 6, false);
    strokeThread(ctx, [[cx + 10, y - 13], [cx + 4, y + 13]], C.terracotta, 6, false);
    ctx.restore();
  }

  // Draw open loops while pullP < 0.88 (shrinking smoothly into firma)
  if (pullP < 0.90) {
    const loopAlpha = 1 - seg(pullP, 0.72, 0.90);
    ctx.save();
    ctx.globalAlpha = loopAlpha;

    // Left loop (gold) center
    const lCx = leftEndX + loopR + 6;
    const lCy = y - loopR * 0.88;
    // Right loop (terracotta) center
    const rCx = rightEndX - loopR - 6;
    const rCy = y - loopR * 0.88;

    // Back halves of both loops
    drawSideLoop(ctx, leftEndX, y, 'left', C.gold, 1.0, loopR, 20);
    drawSideLoop(ctx, rightEndX, y, 'right', C.terracotta, 1.0, loopR, 20);

    // Phase A: Gold tail (exiting right of firma) threads UP and THROUGH the right terracotta loop!
    const goldIntoRightLoop = sampleCubic(
      [cx + firmaW / 2, y - 9],
      [rCx - 22, y - 20],
      [rCx - 4, rCy - 4],
      [rCx + 68, rCy - 16],
      32
    );
    // Phase A: Terracotta tail (exiting left of firma) threads UP and THROUGH the left gold loop!
    const terraIntoLeftLoop = sampleCubic(
      [cx - firmaW / 2, y + 9],
      [lCx + 22, y - 20],
      [lCx + 4, lCy - 4],
      [lCx - 68, lCy - 16],
      32
    );

    if (threadP > 0.01) {
      strokeThread(ctx, slicePolyline(goldIntoRightLoop, threadP), C.gold, 7, true);
      strokeThread(ctx, slicePolyline(terraIntoLeftLoop, threadP), C.terracotta, 7, true);
    }
    ctx.restore();
  } else {
    // Pulled taut: emerging tails cleanly exit left and right from the firma mouths, ready for Step 4!
    strokeThread(ctx, [[cx + firmaW / 2, y - 6], [cx + firmaW / 2 + 12, y - 48], [cx + firmaW / 2 + 76, y - 64]], C.gold, 7);
    strokeThread(ctx, [[cx - firmaW / 2, y + 6], [cx - firmaW / 2 - 12, y - 48], [cx - firmaW / 2 - 76, y - 64]], C.terracotta, 7);
  }

  // Firma front glass over interlocked bore
  drawFirmaHorizFrontGlass(ctx, cx, y, firmaW, firmaH, 1);

  // Pull-outward arrows during Phase B
  const pullArrA = seg(p, 0.50, 0.62);
  if (pullArrA > 0.01) {
    drawArrow(ctx, cx - 160, y - 78, cx - 260, y - 78, C.terracotta, pullArrA);
    drawArrow(ctx, cx + 160, y - 78, cx + 260, y - 78, C.gold, pullArrA);
    ctx.save();
    ctx.globalAlpha = pullArrA;
    ctx.font = '700 16px Manrope';
    ctx.fillStyle = C.inkSoft;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText('Puxe para fora com firmeza', cx, y - 102);
    ctx.restore();
  }

  // Stage badges
  if (p < 0.54) {
    drawBadge(ctx, cx, 518, 'Cada ponta entra na laçada do lado oposto', '#FFF7EC', C.terracotta, C.terracotta, seg(p, 0.16, 0.30));
  } else {
    drawBadge(ctx, cx, 518, 'Travamento escondido dentro da firma', '#FFF5E6', C.goldBright, C.ink, seg(p, 0.64, 0.78));
  }

  drawCaption(ctx, [
    'Passe cada ponta na laçada do lado oposto',
    'e puxe até travar na firma.',
  ], fade);
}

// Helper: draw 1 to 4 neat alternating half-hitch knots (frente / trás) on a horizontal strand
function drawAlternatingKnots(ctx, startX, y, dir, color, countFloat) {
  const full = Math.floor(countFloat);
  const partial = countFloat - full;
  const spacing = 16;

  for (let i = 0; i < 4; i++) {
    const progress = i < full ? 1 : (i === full ? partial : 0);
    if (progress <= 0.02) continue;

    const kx = startX + dir * (12 + i * spacing);
    const isFrente = i % 2 === 0; // 1=frente, 2=trás, 3=frente, 4=trás
    const loopH = lerp(34, 15, easeOutCubic(progress));

    // Draw the hitch loop wrapping around the main thread at kx
    ctx.save();
    ctx.lineCap = 'round';
    if (isFrente) {
      // Passes IN FRONT (over) on the downward stroke
      strokeThread(ctx, [[kx - dir * 5, y - loopH], [kx + dir * 5, y + loopH]], color, 6.5, true);
      // Small collar dot to signify neat half-hitch
      ctx.beginPath();
      ctx.arc(kx, y - loopH * 0.7, 3.2, 0, Math.PI * 2);
      ctx.fillStyle = color;
      ctx.fill();
    } else {
      // Passes BEHIND (under) — subtle dashed/darker back arc + crisp knot ridge at bottom
      ctx.strokeStyle = color;
      ctx.lineWidth = 6;
      ctx.beginPath();
      ctx.moveTo(kx - dir * 4, y + loopH);
      ctx.lineTo(kx + dir * 4, y - loopH);
      ctx.stroke();
      // Re-draw tiny main thread bridge OVER it so "trás" reads clearly
      strokeThread(ctx, [[kx - 7, y], [kx + 7, y]], '#C8B49A', 5.5, false);
      ctx.beginPath();
      ctx.arc(kx, y + loopH * 0.75, 3.4, 0, Math.PI * 2);
      ctx.fillStyle = color;
      ctx.fill();
    }
    ctx.restore();
  }
}

// ============================================================================
// SCENE 4: PASSO 4 DE 5 — 4 NÓS ALTERNADOS DE CADA LADO (21.5 – 28.5s)
// ============================================================================
function renderStep4(ctx, p) {
  drawBackground(ctx);
  const fade = seg(p, 0.0, 0.12);
  drawHeader(ctx, 4, '4 nós alternados de cada lado', fade);
  drawStageCard(ctx);

  const cx = W / 2;
  const y = 350;
  const firmaW = 166;
  const firmaH = 74;

  // Phase A (0.0 -> 0.54): 4 alternating half-hitches on RIGHT side (gold tail)
  // Phase B (0.54 -> 0.96): 4 alternating half-hitches on LEFT side (terracotta tail)
  const rightCount = clamp((p - 0.04) / 0.48) * 4;
  const leftCount = clamp((p - 0.54) / 0.40) * 4;

  // Magnified working gap between firma mouth and first bead on each side (88 px)
  const gap = 88;
  const leftBeadEnd = cx - firmaW / 2 - gap;
  const rightBeadStart = cx + firmaW / 2 + gap;

  // Main continuous thread running through the magnified gap
  strokeThread(ctx, [[135, y], [W - 135, y]], '#BFA98B', 6.5);

  // Beads on left and right
  drawHorizBeadStrand(ctx, 135, leftBeadEnd, y, C.gold, 8, 15);
  drawHorizBeadStrand(ctx, W - 135, rightBeadStart, y, C.terracotta, 8, 15);

  // Firma centered with hidden lock inside
  drawFirmaHorizBack(ctx, cx, y, firmaW, firmaH, 1);
  strokeThread(ctx, [[cx - firmaW / 2, y], [cx + firmaW / 2, y]], C.gold, 6);
  strokeThread(ctx, [[cx - 16, y - 8], [cx + 16, y + 8]], C.terracotta, 6);
  drawFirmaHorizFrontGlass(ctx, cx, y, firmaW, firmaH, 1);

  // Draw right-side 4 alternating knots (gold tail)
  drawAlternatingKnots(ctx, cx + firmaW / 2, y, 1, C.gold, rightCount);
  const rTailX = cx + firmaW / 2 + 12 + Math.min(4, rightCount) * 16;
  strokeThread(ctx, [[rTailX, y + 8], [rTailX + 24, y + 54], [rTailX + 54, y + 78]], C.gold, 6.5);

  // Draw left-side 4 alternating knots (terracotta tail)
  drawAlternatingKnots(ctx, cx - firmaW / 2, y, -1, C.terracotta, leftCount);
  const lTailX = cx - firmaW / 2 - 12 - Math.min(4, leftCount) * 16;
  strokeThread(ctx, [[lTailX, y + 8], [lTailX - 24, y + 54], [lTailX - 54, y + 78]], C.terracotta, 6.5);

  // Active side highlight bracket above the working zone
  const rightActive = p < 0.54;
  const activeCx = rightActive ? (cx + firmaW / 2 + gap / 2) : (cx - firmaW / 2 - gap / 2);
  ctx.save();
  ctx.strokeStyle = rightActive ? C.gold : C.terracotta;
  ctx.lineWidth = 2;
  ctx.setLineDash([6, 4]);
  roundRectPath(ctx, activeCx - 48, y - 54, 96, 108, 12);
  ctx.stroke();
  ctx.setLineDash([]);
  ctx.font = '700 15px Manrope';
  ctx.fillStyle = rightActive ? C.gold : C.terracotta;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(rightActive ? 'Lado direito (4 nós)' : 'Lado esquerdo (4 nós)', activeCx, y - 72);
  ctx.restore();

  // Interactive sequence pills: "1 frente · 2 trás · 3 frente · 4 trás"
  const seqLabels = ['1 frente', '2 trás', '3 frente', '4 trás'];
  const activeStep = rightActive
    ? Math.min(3, Math.floor(rightCount))
    : Math.min(3, Math.floor(leftCount));
  const totalW = 4 * 126 + 3 * 14;
  const startPx = cx - totalW / 2;
  seqLabels.forEach((lbl, idx) => {
    const bx = startPx + idx * 140 + 63;
    const isCur = idx === activeStep;
    const isDone = idx < activeStep;
    drawBadge(
      ctx,
      bx,
      514,
      lbl,
      isCur ? '#A65233' : (isDone ? '#EFE5D6' : '#FAF7F2'),
      isCur ? '#A65233' : (isDone ? C.goldBright : '#D7CBB9'),
      isCur ? '#FAF7F2' : C.ink,
      fade
    );
  });

  drawCaption(ctx, [
    'Arremate com 4 nós alternados (frente e trás)',
    'de cada lado da firma.',
  ], fade);
}

// ============================================================================
// SCENE 5: PASSO 5 DE 5 — CORTAR E SELAR COM CUIDADO (28.5 – 34.0s)
// ============================================================================
function renderStep5(ctx, p) {
  drawBackground(ctx);
  const fade = seg(p, 0.0, 0.12);
  drawHeader(ctx, 5, 'Cortar e selar com cuidado', fade);
  drawStageCard(ctx);

  const cx = W / 2;
  const y = 328;
  const firmaW = 166;
  const firmaH = 74;
  const gap = 82;

  // Sub-phases:
  // 0.00 -> 0.42: scissors approach and snip both tails leaving ~5 mm
  // 0.44 -> 0.62: scissors withdraw, "~5 mm" bracket appears cleanly
  // 0.56 -> 1.00: clean editorial flame seals ONLY the ~5 mm tip on each side
  const scisIn = seg(p, 0.04, 0.18);
  const snipP = easeInOutCubic(clamp((p - 0.24) / 0.14));
  const isCut = p >= 0.36;
  const fallP = easeOutCubic(clamp((p - 0.36) / 0.22));
  const scisOut = 1 - seg(p, 0.42, 0.52);

  const flameIn = seg(p, 0.56, 0.68);
  const sealedP = easeOutCubic(clamp((p - 0.72) / 0.18));

  // Main thread + beads + firma + completed 4 knots on both sides
  strokeThread(ctx, [[135, y], [W - 135, y]], '#BFA98B', 6.5);
  drawHorizBeadStrand(ctx, 135, cx - firmaW / 2 - gap, y, C.gold, 8, 15);
  drawHorizBeadStrand(ctx, W - 135, cx + firmaW / 2 + gap, y, C.terracotta, 8, 15);

  drawFirmaHorizBack(ctx, cx, y, firmaW, firmaH, 1);
  strokeThread(ctx, [[cx - firmaW / 2, y], [cx + firmaW / 2, y]], C.gold, 6);
  strokeThread(ctx, [[cx - 16, y - 8], [cx + 16, y + 8]], C.terracotta, 6);
  drawFirmaHorizFrontGlass(ctx, cx, y, firmaW, firmaH, 1);

  drawAlternatingKnots(ctx, cx + firmaW / 2, y, 1, C.gold, 4);
  drawAlternatingKnots(ctx, cx - firmaW / 2, y, -1, C.terracotta, 4);

  // Stub coordinates (~5 mm extending downward from the 4th knot on each side)
  const rKnotX = cx + firmaW / 2 + 68;
  const lKnotX = cx - firmaW / 2 - 68;
  const stubBotY = y + 42;
  const excessBotY = y + 128;

  // Kept ~5 mm stubs
  strokeThread(ctx, [[rKnotX, y + 10], [rKnotX, stubBotY]], C.gold, 6.5);
  strokeThread(ctx, [[lKnotX, y + 10], [lKnotX, stubBotY]], C.terracotta, 6.5);

  // Neat tiny sealed tip bead after flame seals the tip
  if (sealedP > 0.01) {
    ctx.save();
    ctx.globalAlpha = sealedP;
    ctx.fillStyle = '#7A541C';
    ctx.beginPath();
    ctx.arc(rKnotX, stubBotY + 2, 5.2, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = '#7C361D';
    ctx.beginPath();
    ctx.arc(lKnotX, stubBotY + 2, 5.2, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }

  // Excess cut pieces falling/fading away
  const exAlpha = isCut ? 1 - fallP : 1;
  const exDy = isCut ? fallP * 44 : 0;
  if (exAlpha > 0.02) {
    ctx.save();
    ctx.globalAlpha = exAlpha;
    strokeThread(ctx, [[rKnotX, stubBotY + exDy], [rKnotX + 12, excessBotY + exDy]], C.gold, 6.5);
    strokeThread(ctx, [[lKnotX, stubBotY + exDy], [lKnotX - 12, excessBotY + exDy]], C.terracotta, 6.5);
    ctx.restore();
  }

  // Scissors snipping cleanly at stubBotY
  const scisA = scisIn * scisOut;
  const scisOpen = p < 0.24 ? 1 : (1 - snipP);
  drawScissors(ctx, lKnotX - 54, stubBotY + 2, 0.02, scisOpen, scisA);
  drawScissors(ctx, rKnotX + 54, stubBotY + 2, Math.PI - 0.02, scisOpen, scisA);

  // Dimension bracket "~5 mm" (appears after scissors withdraw, zero overlap!)
  const dimA = seg(p, 0.44, 0.56);
  if (dimA > 0.01) {
    ctx.save();
    ctx.globalAlpha = dimA;
    const bx = rKnotX + 26;
    ctx.strokeStyle = C.terracotta;
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(bx - 6, y + 12);
    ctx.lineTo(bx, y + 12);
    ctx.lineTo(bx, stubBotY);
    ctx.lineTo(bx - 6, stubBotY);
    ctx.moveTo(bx, (y + 12 + stubBotY) / 2);
    ctx.lineTo(bx + 24, (y + 12 + stubBotY) / 2);
    ctx.stroke();
    ctx.restore();
    drawBadge(ctx, rKnotX + 106, (y + 12 + stubBotY) / 2, '~5 mm', '#FFF5E6', C.terracotta, C.terracotta, dimA);
  }

  // Clean minimalist flame icon approaching ONLY the very tip of each stub!
  if (flameIn > 0.01) {
    const flameY = lerp(stubBotY + 62, stubBotY + 34, flameIn);
    drawFlame(ctx, lKnotX, flameY, 0.85, flameIn, p);
    drawFlame(ctx, rKnotX, flameY, 0.85, flameIn, p + 0.3);
  }

  // Safety note badge at bottom of stage
  drawBadge(
    ctx,
    cx,
    520,
    'Sele só a pontinha, sem encostar no fio principal',
    '#FFF5E6',
    C.terracotta,
    C.terracotta,
    seg(p, 0.58, 0.72)
  );

  drawCaption(ctx, [
    'Deixe cerca de 5 mm de sobra',
    'e sele a pontinha com cuidado.',
  ], fade);
}

// ============================================================================
// SCENE 6: ENCERRAMENTO (34.0 – 36.5s)
// ============================================================================
function renderClose(ctx, p) {
  drawBackground(ctx);
  const fade = seg(p, 0.0, 0.24);
  const rise = lerp(14, 0, easeOutCubic(clamp(p / 0.35)));

  ctx.save();
  ctx.globalAlpha = fade;
  const cx = W / 2;
  const cy = 192;
  const rx = 185;
  const ry = 80;
  ctx.beginPath();
  ctx.ellipse(cx, cy, rx, ry, 0, 0, Math.PI * 2);
  ctx.strokeStyle = C.gold;
  ctx.lineWidth = 3.5;
  ctx.stroke();

  const count = 34;
  for (let i = 0; i < count; i++) {
    const a = (i / count) * Math.PI * 2 - Math.PI / 2;
    const distFromBot = Math.abs(Math.atan2(Math.sin(a - Math.PI / 2), Math.cos(a - Math.PI / 2)));
    if (distFromBot < 0.25) continue;
    drawBead(ctx, cx + Math.cos(a) * rx, cy + Math.sin(a) * ry, 10, i % 8 === 0 ? 'gold' : 'cream');
  }
  drawFirmaHorizBack(ctx, cx, cy + ry, 68, 32);
  drawFirmaHorizFrontGlass(ctx, cx, cy + ry, 68, 32);

  ctx.font = '54px BodoniModa';
  ctx.fillStyle = C.ink;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText('Pronto.', W / 2, 358 + rise);

  ctx.font = '700 26px Manrope';
  ctx.fillStyle = C.terracotta;
  ctx.fillText('Nó travado e escondido na firma.', W / 2, 414 + rise * 0.8);

  ctx.font = '500 24px Manrope';
  ctx.fillStyle = C.inkSoft;
  ctx.fillText('Siga sempre a orientação do seu terreiro.', W / 2, 456 + rise * 0.6);

  const rw = lerp(0, 96, easeOutCubic(clamp((p - 0.1) / 0.35)));
  ctx.strokeStyle = C.goldBright;
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.moveTo(W / 2 - rw, 506);
  ctx.lineTo(W / 2 + rw, 506);
  ctx.stroke();

  ctx.font = '34px BodoniModa';
  ctx.fillStyle = C.ink;
  ctx.fillText('Contas de Ijexá', W / 2, 558);

  ctx.font = '600 18px Manrope';
  ctx.fillStyle = C.terracotta;
  ctx.fillText('contasdeijexa.com.br', W / 2, 598);
  ctx.restore();
}

function renderFrame(ctx, t) {
  let sc = SCENES[SCENES.length - 1];
  for (const s of SCENES) {
    if (t < s.t1) {
      sc = s;
      break;
    }
  }
  const p = clamp((t - sc.t0) / (sc.t1 - sc.t0));

  switch (sc.id) {
    case 'open':  renderOpen(ctx, p);  break;
    case 'step1': renderStep1(ctx, p); break;
    case 'step2': renderStep2(ctx, p); break;
    case 'step3': renderStep3(ctx, p); break;
    case 'step4': renderStep4(ctx, p); break;
    case 'step5': renderStep5(ctx, p); break;
    case 'close': renderClose(ctx, p); break;
  }

  const edgeIn = clamp((t - sc.t0) / 0.16);
  const edgeOut = sc.id === 'close' ? 1 : clamp((sc.t1 - t) / 0.16);
  const fadeOverlay = 1 - Math.min(edgeIn, edgeOut);
  if (fadeOverlay > 0.01) {
    ctx.save();
    ctx.fillStyle = `rgba(250, 247, 242, ${fadeOverlay * 0.85})`;
    ctx.fillRect(0, 0, W, H);
    ctx.restore();
  }
}

async function run() {
  const mode = process.argv[2] || '--preview';
  fs.mkdirSync(OUT_DIR, { recursive: true });
  fs.mkdirSync(WORK_DIR, { recursive: true });

  const canvas = createCanvas(W, H);
  const ctx = canvas.getContext('2d');

  if (mode === '--preview') {
    // 10 key moments covering Opening, Steps 1-5 (including sub-phases), and Closing
    const times = [1.4, 7.2, 13.0, 17.5, 20.6, 24.4, 27.6, 30.2, 33.2, 35.6];
    const sw = 640, sh = 360;
    const sheet = createCanvas(sw * 2, sh * 5);
    const sctx = sheet.getContext('2d');
    for (let i = 0; i < times.length; i++) {
      renderFrame(ctx, times[i]);
      const col = i % 2;
      const row = Math.floor(i / 2);
      sctx.drawImage(canvas, 0, 0, W, H, col * sw, row * sh, sw, sh);
      sctx.fillStyle = 'rgba(31,28,24,0.78)';
      sctx.fillRect(col * sw + sw - 82, row * sh + sh - 30, 74, 24);
      sctx.fillStyle = '#FAF7F2';
      sctx.font = '700 13px Manrope';
      sctx.textAlign = 'left';
      sctx.textBaseline = 'middle';
      sctx.fillText(`t=${times[i].toFixed(1)}s`, col * sw + sw - 74, row * sh + sh - 18);
    }
    const previewPath = path.join(WORK_DIR, 'preview-v2-contact.png');
    fs.writeFileSync(previewPath, sheet.toBuffer('image/png'));
    console.log('Saved preview:', previewPath);
    return;
  }

  if (mode === '--render') {
    // 1. Save updated poster PNG (t=1.6s)
    renderFrame(ctx, 1.6);
    const posterPath = path.join(OUT_DIR, 'como-amarrar-guia-poster.png');
    fs.writeFileSync(posterPath, canvas.toBuffer('image/png'));
    console.log('Saved poster:', posterPath);

    // 2. Pipe raw RGBA directly to ffmpeg (zero temp disk usage)
    const mp4Path = path.join(OUT_DIR, 'como-amarrar-guia.mp4');
    const ff = spawn('ffmpeg', [
      '-y', '-v', 'error',
      '-f', 'rawvideo',
      '-pix_fmt', 'rgba',
      '-s', `${W}x${H}`,
      '-r', String(FPS),
      '-i', 'pipe:0',
      '-an',
      '-c:v', 'libx264',
      '-profile:v', 'high',
      '-level', '4.0',
      '-pix_fmt', 'yuv420p',
      '-crf', '19',
      '-preset', 'medium',
      '-movflags', '+faststart',
      mp4Path,
    ], { stdio: ['pipe', 'inherit', 'inherit'] });

    for (let f = 0; f < TOTAL_FRAMES; f++) {
      renderFrame(ctx, f / FPS);
      const raw = Buffer.from(ctx.getImageData(0, 0, W, H).data.buffer);
      if (!ff.stdin.write(raw)) {
        await new Promise((r) => ff.stdin.once('drain', r));
      }
      if (f % 200 === 0) console.log(`frame ${f}/${TOTAL_FRAMES}`);
    }
    ff.stdin.end();
    await new Promise((resolve, reject) => {
      ff.on('close', (code) => code === 0 ? resolve() : reject(new Error(`ffmpeg exited ${code}`)));
    });
    console.log('Saved MP4:', mp4Path);
  }
}

run().catch((err) => {
  console.error(err);
  process.exit(1);
});
