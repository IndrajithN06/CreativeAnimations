/* =====================================================================
   The talking cricket bat (episode 16 narrator): an expressive anime-eyed bat with noodle arms.
   batChar(x, y, sc, o) — origin at the toe of the blade (bottom centre). Options:
     expr:  'smug' | 'normal' | 'scared' | 'squeeze' | 'sad' | 'cry' | 'happy' | 'fire' | 'disgust' | 'wink' | 'closed'
     mouth: 'smirk' | 'grin' | 'o' | 'flat' | 'wobble' | 'pucker' | 'grit' | 'smile' | 'yuck'
     t (time, for blinks and wobble), look (-1..1), rot (deg), sx/sy (squash & stretch), arms: {l:[ang,bend], r:[ang,bend]},
     sweat, blush, tears, band (grip-tape headband), plaster (drought bandage), grease, glow
   ===================================================================== */
const BAT_INK = '#141014';
function batBlink(t, seed = 0) {          // 0 open .. 1 closed, a quick blink every ~2.6s
  const p = ((t + seed) % 2.6) / 2.6;
  return p > .955 ? Math.sin((p - .955) / .045 * Math.PI) : 0;
}
function batEye(cx, side, o) {
  const e = o.expr || 'normal', t = o.t || 0, lk = (o.look || 0) * 9;
  let lid = batBlink(t, side * .7 + (o.seed || 0));
  let out = '';
  const rx = 38, ry = 50, cy = -470;
  if (e === 'squeeze' || e === 'closed' || (e === 'wink' && side > 0)) {
    const d = e === 'squeeze' ? `M${cx - 34},${cy - 10} L${cx + side * 6},${cy + 4} L${cx - 34},${cy + 18}` : `M${cx - 32},${cy + 4} Q${cx},${cy - 24} ${cx + 32},${cy + 4}`;
    out += `<path d="${e === 'squeeze' ? (side > 0 ? `M${cx + 34},${cy - 10} L${cx - 6},${cy + 4} L${cx + 34},${cy + 18}` : d) : d}" fill="none" stroke="${BAT_INK}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>`;
    return out;
  }
  if (e === 'happy') return `<path d="M${cx - 32},${cy + 10} Q${cx},${cy - 34} ${cx + 32},${cy + 10}" fill="none" stroke="${BAT_INK}" stroke-width="10" stroke-linecap="round"/>`;
  let top = 0;                             // upper lid (0 open .. 1 closed)
  if (e === 'smug') top = .45; else if (e === 'sad' || e === 'cry') top = .3; else if (e === 'fire') top = .35; else if (e === 'disgust') top = .5;
  top = Math.max(top, lid);
  const big = e === 'scared' ? 1.12 : 1;
  const id = `bEye${side > 0 ? 'R' : 'L'}${Math.round(top * 20)}${e}`;
  out += `<clipPath id="${id}"><ellipse cx="${cx}" cy="${cy}" rx="${rx * big}" ry="${ry * big}"/></clipPath>`;
  out += `<ellipse cx="${cx}" cy="${cy}" rx="${rx * big}" ry="${ry * big}" fill="#fff" stroke="${BAT_INK}" stroke-width="6"/>`;
  out += `<g clip-path="url(#${id})">`;
  const ir = e === 'scared' ? 13 : 25, iy = cy + 6;
  out += `<circle cx="${cx + lk}" cy="${iy}" r="${ir}" fill="${e === 'fire' ? '#ff5a1f' : '#3b2414'}"/><circle cx="${cx + lk}" cy="${iy}" r="${ir * .5}" fill="#0a0604"/>`;
  out += `<circle cx="${cx + lk + ir * .42}" cy="${iy - ir * .45}" r="${Math.max(4, ir * .3)}" fill="#fff"/><circle cx="${cx + lk - ir * .35}" cy="${iy + ir * .4}" r="${Math.max(2, ir * .14)}" fill="#fff" opacity=".85"/>`;
  if (e === 'fire') out += `<path d="M${cx + lk - 10},${iy + 4} q10,-26 20,0 q-10,-8 -20,0 Z" fill="#ffd21f" opacity=".9"/>`;
  if (top > 0) out += `<rect x="${cx - rx - 4}" y="${cy - ry - 4}" width="${rx * 2 + 8}" height="${f((ry * 2 + 8) * top)}" fill="url(#willowLid)"/><path d="M${cx - rx},${f(cy - ry + (ry * 2) * top)} L${cx + rx},${f(cy - ry + (ry * 2) * top)}" stroke="${BAT_INK}" stroke-width="7" stroke-linecap="round"/>`;
  out += `</g>`;
  if (e === 'cry' || o.tears) for (let i = 0; i < 3; i++) {
    const ph = ((t * 1.5) + i / 3) % 1;
    out += `<path d="M${cx + side * 18},${f(cy + 40 + ph * 160)} q-11,18 0,27 q11,-9 0,-27 Z" fill="#7fd0ff" stroke="#1f6fb3" stroke-width="3" opacity="${f((1 - ph) * 100) / 100}"/>`;
  }
  return out;
}
function batBrow(cx, side, e) {
  const y = -540;
  const a = { smug: [-6, 8], normal: [0, 0], scared: [-22, -6], squeeze: [-8, 10], sad: [-18, 8], cry: [-20, 10], happy: [-10, -4], fire: [16, -16], disgust: [10, -6], wink: [-4, 4], closed: [0, 0] }[e] || [0, 0];
  // a[0] lifts the inner end (negative = up), a[1] the outer end
  const smugLift = e === 'smug' && side > 0 ? -22 : 0;
  return `<path d="M${cx - side * 30},${y + a[0] + smugLift} Q${cx},${y - 14 + (a[0] + a[1]) / 2 + smugLift} ${cx + side * 36},${y + a[1] + smugLift}" fill="none" stroke="${BAT_INK}" stroke-width="15" stroke-linecap="round"/>`;
}
function batMouth(m, t) {
  const y = -372;
  switch (m) {
    case 'smirk': return `<path d="M-38,${y} Q0,${y + 14} 40,${y - 16}" fill="none" stroke="${BAT_INK}" stroke-width="9" stroke-linecap="round"/>`;
    case 'grin': return `<path d="M-52,${y - 12} Q0,${y + 52} 52,${y - 12} Z" fill="#5a1414" stroke="${BAT_INK}" stroke-width="7" stroke-linejoin="round"/><path d="M-46,${y - 9} Q0,${y + 6} 46,${y - 9}" fill="#fff"/><ellipse cx="0" cy="${y + 26}" rx="20" ry="8" fill="#ff7a8a"/>`;
    case 'smile': return `<path d="M-36,${y - 6} Q0,${y + 26} 36,${y - 6}" fill="none" stroke="${BAT_INK}" stroke-width="9" stroke-linecap="round"/>`;
    case 'o': return `<ellipse cx="0" cy="${y + 6}" rx="22" ry="28" fill="#5a1414" stroke="${BAT_INK}" stroke-width="7"/>`;
    case 'pucker': return `<g transform="translate(0,${y + 2})"><path d="M0,-22 Q26,-22 18,0 Q26,22 0,22 Q-10,10 -2,0 Q-10,-10 0,-22 Z" fill="#e0606e" stroke="${BAT_INK}" stroke-width="6"/></g>`;
    case 'grit': return `<rect x="-50" y="${y - 20}" width="100" height="40" rx="12" fill="#fff" stroke="${BAT_INK}" stroke-width="7"/><path d="M-50,${y} L50,${y} M-25,${y - 20} L-25,${y + 20} M0,${y - 20} L0,${y + 20} M25,${y - 20} L25,${y + 20}" stroke="${BAT_INK}" stroke-width="4"/>`;
    case 'wobble': { let d = `M-40,${y}`; for (let i = 1; i <= 8; i++) d += ` L${-40 + i * 10},${f(y + (i % 2 ? -7 : 6) + Math.sin(t * 40 + i) * 2)}`; return `<path d="${d}" fill="none" stroke="${BAT_INK}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>`; }
    case 'yuck': return `<path d="M-40,${y + 6} Q-20,${y - 12} 0,${y + 4} Q20,${y + 18} 40,${y - 2}" fill="none" stroke="${BAT_INK}" stroke-width="9" stroke-linecap="round"/><path d="M6,${y + 8} q8,24 20,4" fill="#ff7a8a" stroke="${BAT_INK}" stroke-width="5"/>`;
    default: return `<path d="M-30,${y} L30,${y}" stroke="${BAT_INK}" stroke-width="9" stroke-linecap="round"/>`;
  }
}
function batArm(side, ang, bend, o) {      // noodle arm from the blade edge with a little white mitten
  const sx = side * 96, sy = -300;
  const a = ang * Math.PI / 180, L = 110;
  const ex = sx + side * Math.cos(a) * L, ey = sy - Math.sin(a) * L;
  const b = (ang + bend) * Math.PI / 180;
  const hx = ex + side * Math.cos(b) * L, hy = ey - Math.sin(b) * L;
  return `<path d="M${sx},${sy} Q${f(ex)},${f(ey)} ${f(hx)},${f(hy)}" fill="none" stroke="${BAT_INK}" stroke-width="20" stroke-linecap="round"/>
    <path d="M${sx},${sy} Q${f(ex)},${f(ey)} ${f(hx)},${f(hy)}" fill="none" stroke="#e9c98a" stroke-width="10" stroke-linecap="round"/>
    <g transform="translate(${f(hx)},${f(hy)})"><circle r="26" fill="#fff" stroke="${BAT_INK}" stroke-width="6"/><circle cx="${side * 16}" cy="-14" r="11" fill="#fff" stroke="${BAT_INK}" stroke-width="5"/></g>`;
}
function batChar(x, y, sc, o = {}) {
  const e = o.expr || 'normal', t = o.t || 0;
  const sx = o.sx || 1, sy = o.sy || 1;
  let g = '';
  if (o.glow) g += `<ellipse cx="0" cy="-450" rx="${f(240 + 20 * Math.sin(t * 5))}" ry="560" fill="${o.glow}" opacity=".28" filter="url(#dof)"/>`;
  // arms behind the blade edge
  const arms = o.arms || { l: [-60, -10], r: [-60, -10] };
  if (o.arms !== false) g += batArm(-1, arms.l[0], arms.l[1], o) + batArm(1, arms.r[0], arms.r[1], o);
  // handle + grip tape with a spiral
  g += `<rect x="-30" y="-930" width="60" height="320" rx="24" fill="#b02a2a" stroke="${BAT_INK}" stroke-width="7"/>`;
  for (let i = 0; i < 8; i++) g += `<path d="M-30,${-900 + i * 36} L30,${-880 + i * 36}" stroke="#7a1414" stroke-width="7"/>`;
  g += `<rect x="-36" y="-948" width="72" height="30" rx="12" fill="#2a2a2a" stroke="${BAT_INK}" stroke-width="6"/>`;
  // the blade: rounded toe, sloping shoulders, willow gradient, grain, edge shading
  const blade = 'M-100,-40 Q-104,0 -60,6 L60,6 Q104,0 100,-40 L100,-560 Q98,-610 40,-626 L-40,-626 Q-98,-610 -100,-560 Z';
  g += `<path d="${blade}" fill="url(#willow)" stroke="${BAT_INK}" stroke-width="8" stroke-linejoin="round"/>`;
  g += `<clipPath id="bladeClip"><path d="${blade}"/></clipPath><g clip-path="url(#bladeClip)">`;
  for (let i = 0; i < 6; i++) g += `<path d="M${-70 + i * 28},-620 Q${-66 + i * 28},-300 ${-74 + i * 28},10" fill="none" stroke="#c8a062" stroke-width="3" opacity=".45"/>`;
  g += `<rect x="58" y="-640" width="60" height="660" fill="#b88a4a" opacity=".35"/><rect x="-118" y="-640" width="40" height="660" fill="#fff6d8" opacity=".35"/>`;
  if (o.grease) g += `<path d="M-40,-200 q10,30 0,60 q-6,-30 0,-60 Z M30,-250 q8,22 0,44 q-5,-22 0,-44 Z" fill="#e0b040" opacity=".7"/><ellipse cx="-10" cy="-160" rx="40" ry="16" fill="#e8b84a" opacity=".45"/>`;
  if (o.plaster) g += `<path d="M-60,-150 L-10,-90 L-40,-40 L10,10" fill="none" stroke="#6a4a2a" stroke-width="6"/><g transform="translate(-20,-110) rotate(-35)"><rect x="-70" y="-24" width="140" height="48" rx="20" fill="#f0c8a0" stroke="${BAT_INK}" stroke-width="5"/><rect x="-24" y="-18" width="48" height="36" rx="8" fill="#e0b088"/></g>`;
  g += `</g>`;
  // face
  if (o.blush) g += `<ellipse cx="-66" cy="-410" rx="24" ry="12" fill="#ff7a8a" opacity=".55"/><ellipse cx="66" cy="-410" rx="24" ry="12" fill="#ff7a8a" opacity=".55"/>`;
  g += batEye(-48, -1, o) + batEye(48, 1, o) + batBrow(-48, -1, e) + batBrow(48, 1, e);
  g += batMouth(o.mouth || 'flat', t);
  if (o.sweat) g += `<path d="M96,-560 q22,34 0,48 q-22,-14 0,-48 Z" fill="#9fe0ff" stroke="#1f6fb3" stroke-width="4"/>`;
  if (o.band) {     // grip tape tied round the top like a headband, tails flapping
    const w = Math.sin(t * 12) * 14;
    g += `<path d="M-102,-600 L102,-600 L102,-556 L-102,-556 Z" fill="#d62020" stroke="${BAT_INK}" stroke-width="6"/>`;
    g += `<path d="M100,-590 Q160,${f(-610 + w)} 210,${f(-580 - w)} L200,${f(-556 - w)} Q150,${f(-580 + w)} 100,-566 Z" fill="#d62020" stroke="${BAT_INK}" stroke-width="5"/>`;
  }
  const rot = o.rot || 0;
  return `<g transform="translate(${f(x)},${f(y)}) rotate(${f(rot)}) scale(${f(sc * sx * 1000) / 1000},${f(sc * sy * 1000) / 1000})">${g}</g>`;
}
const BAT_DEFS = `<linearGradient id="willow" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#f7e2ae"/><stop offset=".55" stop-color="#eccf8e"/><stop offset="1" stop-color="#d4ad66"/></linearGradient>
  <linearGradient id="willowLid" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e6c482"/><stop offset="1" stop-color="#dcb472"/></linearGradient>`;
