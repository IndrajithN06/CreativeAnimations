/* Shared cartoon rig + backgrounds for CricAnimeBuzz episodes (used by kohli.html, dhoni.html). */
const INK = '#141414';

/* ---------- helpers ---------- */
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const lerp = (a, b, u) => a + (b - a) * u;
const prog = (t, a, b) => clamp((t - a) / (b - a));
const easeInOut = u => u < .5 ? 4*u*u*u : 1 - Math.pow(-2*u + 2, 3) / 2;
const easeOut = u => 1 - Math.pow(1 - u, 3);
const backOut = u => { const c1 = 1.9, c3 = c1 + 1; return 1 + c3*Math.pow(u-1,3) + c1*Math.pow(u-1,2); };
function rng(seed) { return () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let x = Math.imul(seed ^ seed >>> 15, 1 | seed); x = x + Math.imul(x ^ x >>> 7, 61 | x) ^ x; return ((x ^ x >>> 14) >>> 0) / 4294967296; }; }
const f = n => (Math.round(n * 10) / 10);
function mixHex(a, b, u) {
  const pa = [1, 3, 5].map(i => parseInt(a.substr(i, 2), 16)), pb = [1, 3, 5].map(i => parseInt(b.substr(i, 2), 16));
  return '#' + pa.map((v, i) => Math.round(lerp(v, pb[i], clamp(u))).toString(16).padStart(2, '0')).join('');
}
const OL = `stroke="${INK}" stroke-width="6" stroke-linejoin="round" stroke-linecap="round"`;
function limb(pts, w, color) {
  const d = 'M' + pts.map(p => f(p[0]) + ',' + f(p[1])).join(' L');
  return `<path d="${d}" fill="none" stroke="${INK}" stroke-width="${w + 12}" stroke-linecap="round" stroke-linejoin="round"/>` +
         `<path d="${d}" fill="none" stroke="${color}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"/>`;
}
function txt(x, y, s, size, fill, opts = {}) {
  return `<text x="${f(x)}" y="${f(y)}" font-family="Inter" font-weight="900" font-size="${f(size)}" text-anchor="${opts.anchor || 'middle'}"
    fill="${fill}" stroke="${opts.stroke || INK}" stroke-width="${f(size * (opts.sw ?? .16))}" stroke-linejoin="round" paint-order="stroke"
    ${opts.rot ? `transform="rotate(${opts.rot} ${f(x)} ${f(y)})"` : ''}>${s}</text>`;
}
function caption(lines, t, start, end, opts = {}) {
  if (t < start || t > end) return '';
  const pop = backOut(prog(t, start, start + 0.3));
  const out = prog(t, end - 0.15, end);
  const y = opts.y || 290, size = opts.size || 88;
  let s = '';
  lines.forEach((ln, i) => s += txt(540, y + i * size * 1.1, ln, size, i === lines.length - 1 && lines.length > 1 ? (opts.accent || '#ffd21f') : '#fff'));
  return `<g opacity="${f((1 - out) * 100) / 100}" transform="translate(540,${y}) scale(${f(pop * (1 - out * .3) * 100) / 100}) translate(-540,-${y})">${s}</g>`;
}
function bubble(x, y, w, h, text, size, tailX, tailY, s = 1) {
  if (s <= 0) return '';
  return `<g transform="translate(${f(x)},${f(y)}) scale(${f(s * 100) / 100})">
    <path d="M${-w / 2 + 40},${h / 2 - 4} L${f(tailX)},${f(tailY)} L${-w / 2 + 110},${h / 2 - 4} Z" fill="#fff" ${OL}/>
    <rect x="${-w / 2}" y="${-h / 2}" width="${w}" height="${h}" rx="${h / 2.4}" fill="#fff" ${OL}/>
    <path d="M${-w / 2 + 44},${h / 2 - 8} L${-w / 2 + 106},${h / 2 - 8}" stroke="#fff" stroke-width="10"/>
    ${txt(0, size * .35, text, size, INK, { sw: 0 })}</g>`;
}
function burst(x, y, r, n, color, rot = 0) {
  let d = '';
  for (let i = 0; i < n * 2; i++) { const a = (i / (n * 2)) * Math.PI * 2 + rot, rr = i % 2 ? r * .55 : r; d += (i ? 'L' : 'M') + f(x + Math.cos(a) * rr) + ',' + f(y + Math.sin(a) * rr); }
  return `<path d="${d}Z" fill="${color}" ${OL}/>`;
}
function rays(cx, cy, rot, c1, c2, n = 16) {
  let o = `<rect width="1080" height="1920" fill="${c1}"/>`;
  for (let i = 0; i < n; i++) { const a = rot + i * Math.PI * 2 / n, b = a + Math.PI / n;
    o += `<path d="M${cx},${cy} L${f(cx + Math.cos(a) * 2600)},${f(cy + Math.sin(a) * 2600)} L${f(cx + Math.cos(b) * 2600)},${f(cy + Math.sin(b) * 2600)} Z" fill="${c2}"/>`; }
  return o;
}
function ball(x, y, r, rot = 0) {
  return `<g transform="translate(${f(x)},${f(y)}) rotate(${f(rot)})"><circle r="${f(r)}" fill="#d0182b" stroke="${INK}" stroke-width="${f(Math.max(2, r * .14))}"/>
    <path d="M${f(-r * .2)},${f(-r * .95)} Q${f(r * .25)},0 ${f(-r * .2)},${f(r * .95)}" fill="none" stroke="#fff" stroke-width="${f(Math.max(1, r * .08))}" stroke-dasharray="${f(r * .15)} ${f(r * .1)}"/>
    <circle cx="${f(-r * .35)}" cy="${f(-r * .35)}" r="${f(r * .22)}" fill="#fff" opacity=".45"/></g>`;
}
function bat(x, y, angle, s = 1) {
  return `<g transform="translate(${f(x)},${f(y)}) rotate(${f(angle)}) scale(${s})">
    <rect x="-8" y="-20" width="16" height="95" rx="7" fill="#2b2b2b" ${OL}/>
    <path d="M-26,75 L26,75 L30,300 Q30,322 0,324 Q-30,322 -30,300 Z" fill="#efcf8f" ${OL}/>
    <path d="M-14,90 L-16,300" stroke="#fff3d6" stroke-width="8" stroke-linecap="round"/></g>`;
}
function bird(x, y, s, flap, scared) {
  const wy = Math.sin(flap) * 18;
  return `<g transform="translate(${f(x)},${f(y)}) scale(${s})">
    <path d="M-10,-10 Q-60,${f(-40 + wy)} -70,${f(-5 + wy)} Q-40,0 -10,6 Z" fill="#3fa9f5" ${OL}/>
    <ellipse cx="0" cy="0" rx="40" ry="32" fill="#59c1ff" ${OL}/>
    <path d="M36,-6 L60,0 L36,8 Z" fill="#ffb300" ${OL}/>
    ${scared ? `<circle cx="18" cy="-10" r="11" fill="#fff" ${OL}/><circle cx="18" cy="-10" r="3" fill="${INK}"/>` : `<path d="M10,-12 Q18,-20 26,-12" fill="none" stroke="${INK}" stroke-width="5" stroke-linecap="round"/>`}
    <path d="M10,-10 Q-30,${f(-50 - wy)} -40,${f(-10 - wy)} Q-15,-2 10,0 Z" fill="#3fa9f5" ${OL}/></g>`;
}


/* ---------- Kohli-specific caricature head ----------
   long angular face, skin-fade sides + textured side-parted quiff,
   thick straight low brows, almond intense eyes, straight nose,
   dense sharp-lined beard joined to the moustache. */
function kohliBrow(ex, side, yi, yo, arch, wi) {    // tapered brow: thick at the inner end, fine at the tail
  const xi = ex - side * 30, xo = ex + side * 30, xm = (xi + xo) / 2, ym = (yi + yo) / 2 - arch;
  return `<path d="M${f(xi)},${f(yi - wi / 2)} Q${f(xm)},${f(ym - wi * .45)} ${f(xo)},${f(yo)} Q${f(xm)},${f(ym + wi * .2)} ${f(xi)},${f(yi + wi / 2)} Z" fill="#141010" stroke="#141010" stroke-width="2" stroke-linejoin="round"/>`;
}
function kohliEye(ex, side, lk, squint, iy) {      // almond eye, brown iris with highlights, lash line, lower lid
  const top = -740 - 18 * (1 - squint), bot = -740 + 12 * (1 - squint * .6);
  let o = `<path d="M${ex - 25},-740 Q${ex},${f(top)} ${ex + 25},-740 Q${ex},${f(bot)} ${ex - 25},-740 Z" fill="#fbf7f2" stroke="${INK}" stroke-width="3"/>`;
  o += `<clipPath id="ke${side > 0 ? 'r' : 'l'}${Math.round(squint * 10)}"><path d="M${ex - 25},-740 Q${ex},${f(top)} ${ex + 25},-740 Q${ex},${f(bot)} ${ex - 25},-740 Z"/></clipPath>`;
  o += `<g clip-path="url(#ke${side > 0 ? 'r' : 'l'}${Math.round(squint * 10)})"><circle cx="${f(ex + lk)}" cy="${iy}" r="11.5" fill="url(#kIris) #5a3420"/><circle cx="${f(ex + lk)}" cy="${iy}" r="5.6" fill="#120806"/>
    <circle cx="${f(ex + lk + 4)}" cy="${iy - 4}" r="3.2" fill="#fff"/><circle cx="${f(ex + lk - 3)}" cy="${iy + 4}" r="1.4" fill="#fff" opacity=".8"/>
    <path d="M${ex - 26},${f(top + 6)} Q${ex},${f(top - 4)} ${ex + 26},${f(top + 6)}" fill="none" stroke="#000" stroke-width="7" opacity=".14"/></g>`;
  o += `<path d="M${ex - 26},-739 Q${ex},${f(top - 1)} ${ex + 26},-739" fill="none" stroke="${INK}" stroke-width="4.5" stroke-linecap="round"/>`;
  o += `<path d="M${ex - 16},${f(bot + 2)} Q${ex},${f(bot + 6)} ${ex + 16},${f(bot + 2)}" fill="none" stroke="#7a4a36" stroke-width="2" opacity=".4"/>`;
  return o;
}
// anime glowing eyes drawn in head space, so they stay on the eyes through head bob, tilt and batting-rig transforms.
// s.glow (0..1), s.glowCol; ex/ey = the eye centre for that head.
function headGlow(s, ex, ey) {
  const k = s.glow || 0;
  if (k <= 0) return '';
  const col = s.glowCol || '#ffd21f', t = s.t || 0;
  return [-1, 1].map((side, i) => { const fl = 1 + .15 * Math.sin(t * 30 + i);
    return `<g transform="translate(${side * ex},${ey}) scale(${f(k * fl * 100) / 100})" filter="url(#glowFx)"><ellipse rx="26" ry="12" fill="${col}"/><path d="M${side * 16},-3 L${side * 100},-26 L${side * 24},7 Z" fill="${col}" opacity=".8"/><ellipse rx="12" ry="6" fill="#fff"/></g>`; }).join('');
}
function kohliHead(p, s, skin) {
  const open = s.mouth === 'roar' ? (s.open == null ? 1 : s.open) : 0;
  const ch = open * 60;                       // jaw drop when roaring
  const hc = p.hairColor, e = s.expr || 'normal';
  const shade = mixHex(skin, '#3a1a10', .35);
  let o = '';
  o += `<ellipse cx="0" cy="${-582 + ch}" rx="58" ry="24" fill="#2a120a" opacity=".3"/>`;                      // shadow on the neck
  // ears with inner detail
  o += `<path d="M-90,-748 Q-118,-752 -116,-716 Q-114,-684 -88,-686" fill="${skin}" ${OL}/><path d="M90,-748 Q118,-752 116,-716 Q114,-684 88,-686" fill="${skin}" ${OL}/>`;
  o += `<path d="M-96,-738 Q-108,-726 -104,-708 Q-100,-698 -94,-700 M96,-738 Q108,-726 104,-708 Q100,-698 94,-700" fill="none" stroke="${shade}" stroke-width="4" stroke-linecap="round"/>`;
  // face: long, high cheekbones, angular jaw
  o += `<path d="M-90,-790 Q-96,-720 -88,-672 Q-80,-630 -50,${-596 + ch} Q0,${-574 + ch} 50,${-596 + ch} Q80,-630 88,-672 Q96,-720 90,-790 Q86,-892 0,-898 Q-86,-892 -90,-790 Z" fill="${skin}" ${OL}/>`;
  // soft modelling: temples, under-brow, cheek hollows, blush
  o += `<path d="M-88,-800 Q-84,-740 -70,-716 Q-80,-760 -76,-806 Z M88,-800 Q84,-740 70,-716 Q80,-760 76,-806 Z" fill="${shade}" opacity=".35"/>`;
  [-1, 1].forEach(sd => {
    o += `<ellipse cx="${sd * 38}" cy="-756" rx="28" ry="9" fill="${shade}" opacity=".3"/>`;
    o += `<ellipse cx="${sd * 58}" cy="-706" rx="16" ry="7" fill="#ff7a6b" opacity=".12"/>`;
  });
  // skin-fade sides with stipple
  o += `<path d="M-91,-806 Q-92,-760 -88,-728 L-80,-728 Q-80,-770 -78,-812 Z" fill="${hc}" opacity=".4"/><path d="M91,-806 Q92,-760 88,-728 L80,-728 Q80,-770 78,-812 Z" fill="${hc}" opacity=".4"/>`;
  // beard: gradient, sharp cheek line, strand texture, stubble edge; none for young Kohli
  if (p.hardik || (p.siraj && !p.young)) {   // Hardik: short, trimmed beard (Siraj: the same shape, a touch fuller) hugging the jaw, low sharp cheek line, skin showing through
    const bp = `M-91,-764 L-84,-764 Q-82,-716 -66,-690 Q-52,-668 -36,-664 Q-16,-670 0,-668 Q16,-670 36,-664 Q52,-668 66,-690 Q82,-716 84,-764 L91,-764
          Q96,-700 84,-646 Q70,${-600 + ch} 28,${-578 + ch} Q0,${-568 + ch} -28,${-578 + ch} Q-70,${-600 + ch} -84,-646 Q-96,-700 -91,-764 Z`;
    o += `<path d="${bp}" fill="#1c1410" opacity="${p.siraj ? .9 : .82}"/><path d="${bp}" fill="none" stroke="${INK}" stroke-width="3" opacity=".7"/>`;
    const r = rng(9);
    for (let i = 0; i < 40; i++) { const u = r() * 2 - 1, x = u * 80, y = lerp(-664 + Math.abs(u) * -60, -590 + ch - Math.abs(u) * 40, r());
      o += `<path d="M${f(x)},${f(y)} l${f(-u * 3)},6" stroke="#3e3029" stroke-width="2.2" opacity=".6" stroke-linecap="round"/>`; }
  } else if (!p.young) {
    const bd = 0;            // Hardik keeps it shorter and boxed
    o += `<path d="M-90,-736 L-82,-736 Q-74,-690 -48,-668 Q-20,-676 0,-672 Q20,-676 48,-668 Q74,-690 82,-736 L90,-736
          Q96,-680 ${84 + bd * .2},-640 Q${70 + bd * .3},${-596 + ch + bd * .4} ${30 + bd * .6},${-574 + ch + bd} Q0,${-562 + ch + bd} ${-30 - bd * .6},${-574 + ch + bd} Q${-70 - bd * .3},${-596 + ch + bd * .4} ${-84 - bd * .2},-640 Q-96,-680 -90,-736 Z" fill="url(#kBeard) ${hc}" ${OL}/>`;
    const r = rng(7);
    for (let i = 0; i < 46; i++) {
      const u = r() * 2 - 1, x = u * 82, topY = -736 + (1 - Math.abs(u)) * 64 + (Math.abs(u) < .55 ? 4 : 0), botY = lerp(-640, -566 + ch, Math.pow(1 - Math.abs(u), 1.3));
      const y = lerp(topY + 8, botY - 8, r());
      o += `<path d="M${f(x)},${f(y)} q${f(-u * 4)},7 ${f(-u * 2)},13" fill="none" stroke="${i % 3 ? '#3e2e26' : '#000'}" stroke-width="2.6" opacity="${i % 3 ? .55 : .35}" stroke-linecap="round"/>`;
    }
  }
  // mouth (with a lower lip when closed)
  if (open > 0) {
    const bot = -640 + 100 * open;
    o += `<path d="M-44,-652 Q0,-664 44,-652 Q54,${f(bot - 24)} 0,${f(bot)} Q-54,${f(bot - 24)} -44,-652 Z" fill="#5a0f12" ${OL}/>`;
    o += `<path d="M-38,-652 Q0,-662 38,-652 L35,-638 Q0,-648 -35,-638 Z" fill="#fff"/>`;
    o += `<path d="M-30,${f(bot - 8)} Q0,${f(bot - 22)} 30,${f(bot - 8)} Q0,${f(bot + 2)} -30,${f(bot - 8)} Z" fill="#fff"/>`;
    o += `<ellipse cx="0" cy="${f(bot - 30)}" rx="22" ry="${f(8 * open + 3)}" fill="#ff6b7a"/>`;
  } else if (s.mouth === 'smile' || s.mouth === 'grin') {
    o += `<path d="M-36,-645 Q0,-616 36,-645 Q0,-634 -36,-645 Z" fill="#fff" ${OL}/><path d="M-20,-626 Q0,-618 20,-626" fill="none" stroke="#b06258" stroke-width="5" stroke-linecap="round" opacity=".8"/>`;
  } else if (s.mouth === 'o') {
    o += `<ellipse cx="0" cy="-634" rx="12" ry="15" fill="#5a0f12" ${OL}/>`;
  } else if (s.mouth === 'frown') {
    o += `<path d="M-28,-628 Q0,-648 28,-628" fill="none" stroke="#7a2a22" stroke-width="7" stroke-linecap="round"/>`;
  } else {
    o += `<ellipse cx="0" cy="-632" rx="${p.hardik ? 22 : 17}" ry="${p.hardik ? 9 : 6}" fill="${p.hardik ? '#8a4a3e' : '#b06258'}" opacity=".75"/>`;
    o += `<path d="M-26,-640 Q0,${s.mouth === 'tight' ? -646 : -636} 26,-640" fill="none" stroke="#6a221c" stroke-width="6" stroke-linecap="round"/>`;
  }
  // moustache (joined to beard) with strands
  if (!p.young) {
    o += p.hardik || (p.siraj && !p.young) ? `<path d="M-44,-660 Q-22,-680 0,-670 Q22,-680 44,-660 L40,-652 Q20,-664 0,-658 Q-20,-664 -40,-652 Z" fill="#1c1410" opacity=".85" stroke="${INK}" stroke-width="3"/>` : `<path d="M-50,-660 Q-24,-684 0,-670 Q24,-684 50,-660 L46,-650 Q22,-664 0,-656 Q-22,-664 -46,-650 Z" fill="url(#kBeard) ${hc}" ${OL}/>`;
    o += `<path d="M-38,-666 l-5,8 M-26,-671 l-4,9 M-12,-670 l-3,9 M12,-670 l3,9 M26,-671 l4,9 M38,-666 l5,8" stroke="#3e2e26" stroke-width="2.5" stroke-linecap="round" opacity=".7"/>`;
  }
  // nose: long, straight, with bridge highlight and side shadow
  o += `<path d="M-4,-752 L-14,-698 Q-6,-690 -2,-700 Z" fill="${shade}" opacity=".35"/>`;
  o += `<path d="M-6,-748 L-16,-694 Q-14,-680 0,-682 Q12,-680 16,-692" fill="${skin}" stroke="${INK}" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/>`;
  o += `<path d="M2,-746 L-4,-712" stroke="#fff" stroke-width="4" opacity=".35" stroke-linecap="round"/>`;
  o += `<path d="M-11,-689 Q-6,-684 -2,-689 M4,-689 Q8,-684 13,-689" stroke="${INK}" stroke-width="3" fill="none"/>`;
  // eyes + brows
  [-1, 1].forEach(side => {
    const ex = side * 38;
    if (e === 'sad') {
      o += kohliEye(ex, side, 0, .3, -737);
      o += kohliBrow(ex, side, -782, -768, -4, 15);
    } else if (e === 'cry') {
      o += `<path d="M${ex - 22},-748 L${ex + 4 * side},-738 L${ex - 22},-728" fill="none" stroke="${INK}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" transform="${side > 0 ? `scale(-1,1) translate(${-2 * ex},0)` : ''}"/>`;
      o += `<path d="M${ex + side * 30},-770 L${ex - side * 22},-794" stroke="${hc}" stroke-width="13" stroke-linecap="round"/>`;
      const tt = s.t || 0;
      // teardrops arcing out of the eyes: round end leads, pointed tail trails behind
      for (let i = 0; i < 6; i++) { const ph = (tt * 2.2 + i / 6) % 1;
        const x = ex + side * (24 + ph * 190), y = -738 - Math.sin(ph * Math.PI) * 90 + ph * 140;
        const vx = side * 190, vy = -Math.cos(ph * Math.PI) * Math.PI * 90 + 140, ang = Math.atan2(vy, vx) * 180 / Math.PI - 90;
        const r = 15 - ph * 5;
        o += `<g transform="translate(${f(x)},${f(y)}) rotate(${f(ang)})" opacity="${f((1 - ph * .5) * 100) / 100}">
          <path d="M0,${f(-r * 2.3)} Q${f(r * 1.05)},${f(-r * .3)} ${f(r)},${f(r * .2)} A${f(r)},${f(r)} 0 0 1 ${f(-r)},${f(r * .2)} Q${f(-r * 1.05)},${f(-r * .3)} 0,${f(-r * 2.3)} Z" fill="#6fd0ff" stroke="#1f6fb3" stroke-width="3" stroke-linejoin="round"/>
          <ellipse cx="${f(-r * .35)}" cy="${f(-r * .1)}" rx="${f(r * .22)}" ry="${f(r * .38)}" fill="#fff" opacity=".85"/></g>`; }
    } else if (e === 'calm') {
      o += `<path d="M${ex - 24},-738 Q${ex},-726 ${ex + 24},-738" fill="none" stroke="${INK}" stroke-width="6.5" stroke-linecap="round"/><path d="M${ex - 18},-733 Q${ex},-724 ${ex + 18},-733" fill="none" stroke="#7a4a36" stroke-width="2" opacity=".6"/>`;
      o += kohliBrow(ex, side, -770, -772, 3, 15);
    } else if (e === 'angry') {
      o += kohliEye(ex, side, clamp(s.look || 0, -1, 1) * 7, .55, -741);
      o += kohliBrow(ex, side, -752, -786, -2, 17);
      o += `<path d="M${ex - side * 4},-770 L${ex + side * 2},-760" stroke="#8a4a32" stroke-width="3"/>`;
    } else if (e === 'twitch') {
      const big = side > 0;
      o += big ? `<path d="M${ex - 26},-740 Q${ex},-772 ${ex + 26},-740 Q${ex},-718 ${ex - 26},-740 Z" fill="#fff" ${OL}/><circle cx="${ex}" cy="-742" r="5" fill="#2a170c"/>`
               : `<path d="M${ex - 22},-738 L${ex + 22},-738" stroke="${INK}" stroke-width="7" stroke-linecap="round"/>`;
      o += `<path d="M${ex - side * 28},${big ? -792 : -758} L${ex + side * 24},${big ? -786 : -748}" stroke="${hc}" stroke-width="13" stroke-linecap="round"/>`;
    } else if (p.hardik) {
      o += kohliEye(ex, side, clamp(s.look || 0, -1, 1) * 7, .22, -742);
      o += kohliBrow(ex, side, -766, -770, 1, 19);
    } else {
      o += kohliEye(ex, side, clamp(s.look || 0, -1, 1) * 7, 0, -743);
      o += kohliBrow(ex, side, -768, -774, 4, 15);
    }
  });
  if (p.hardik) {                             // Hardik: short textured crop, high skin fade, sharp line-up, diamond stud
    let top = 'M-90,-800 Q-96,-836 -88,-858';     // spiky textured crop: tufts flicking up and forward
    const tufts = [[-88, -858], [-74, -890, -94, -884], [-58, -900, -64, -914], [-38, -914, -48, -930], [-18, -920, -24, -940], [4, -924, -2, -944], [26, -920, 22, -942], [46, -912, 46, -934], [64, -900, 68, -920], [80, -882, 86, -898], [90, -850, 96, -866]];
    tufts.slice(1).forEach(tp => { top += tp.length === 4 ? ` Q${tp[2]},${tp[3]} ${tp[0]},${tp[1]}` : ` L${tp[0]},${tp[1]}`; });
    top += ' Q98,-830 90,-800 Q84,-824 70,-834 Q30,-848 -14,-846 Q-58,-844 -76,-828 Q-86,-816 -90,-800 Z';
    o += `<path d="M-92,-800 Q-94,-760 -90,-736 L-84,-736 Q-84,-776 -80,-818 Z M92,-800 Q94,-760 90,-736 L84,-736 Q84,-776 80,-818 Z" fill="${hc}" opacity=".22"/>`;
    o += `<path d="M-91,-818 Q-92,-790 -90,-772 L-82,-772 Q-82,-796 -80,-824 Z M91,-818 Q92,-790 90,-772 L82,-772 Q82,-796 80,-824 Z" fill="${hc}" opacity=".45"/>`;
    const tc = p.topColor || hc;
    const gid = 'hTop' + tc.replace('#', '');
    o += `<linearGradient id="${gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${mixHex(tc, '#ffffff', .25)}"/><stop offset=".7" stop-color="${tc}"/><stop offset="1" stop-color="${mixHex(tc, '#6a6258', .45)}"/></linearGradient>`;
    o += `<path d="${top}" fill="url(#${gid})" ${OL}/>`;
    o += `<clipPath id="hHairClip"><path d="${top}"/></clipPath><g clip-path="url(#hHairClip)">`;
    o += `<path d="M-60,-872 Q-30,-904 10,-908 M-40,-860 Q-6,-892 40,-902 M-74,-846 Q-56,-880 -22,-896 M20,-856 Q46,-886 78,-878 M-10,-852 Q20,-890 62,-898 M50,-848 Q66,-868 84,-862" fill="none" stroke="${p.topColor ? '#9c968c' : '#56443a'}" stroke-width="4" stroke-linecap="round" opacity=".85"/>`;
    o += `<path d="M-40,-896 Q0,-914 46,-904" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" opacity="${p.topColor ? .6 : .2}"/>`;
    if (p.topColor) o += `<path d="M-92,-820 Q-80,-846 -40,-856 Q0,-862 40,-856 Q80,-846 92,-820" fill="none" stroke="#4a3f36" stroke-width="20" opacity=".5"/>`;
    o += `</g>`;
    o += `<path d="${top}" fill="none" ${OL}/>`;
    o += `<path d="M-76,-830 Q-60,-846 -30,-848" fill="none" stroke="#000" stroke-width="3" opacity=".5"/>`;   // crisp front line-up
    o += `<path d="M104,-706 l7,7 l-7,7 l-7,-7 Z" fill="#e8f6ff" stroke="${INK}" stroke-width="2.5"/><circle cx="102" cy="-702" r="2" fill="#fff"/>`;   // stud
    return o;
  }
  if (p.siraj) {                              // Siraj: short black hair with volume on top, soft waves brushed up and back, faded sides
    o += `<path d="M-92,-806 Q-94,-762 -90,-736 L-84,-736 Q-84,-776 -80,-816 Z M92,-806 Q94,-762 90,-736 L84,-736 Q84,-776 80,-816 Z" fill="${hc}" opacity=".5"/>`;
    const top = 'M-90,-800 Q-98,-856 -72,-884 Q-60,-906 -34,-910 Q-14,-924 10,-918 Q34,-926 52,-910 Q78,-904 84,-882 Q98,-852 90,-800 Q80,-834 56,-846 Q20,-858 -14,-856 Q-56,-852 -78,-832 Q-88,-818 -90,-800 Z';
    o += `<path d="${top}" fill="url(#kHair) ${hc}" ${OL}/>`;
    o += `<clipPath id="sHairClip"><path d="${top}"/></clipPath><g clip-path="url(#sHairClip)">`;
    o += `<path d="M-74,-846 q10,-18 24,-12 q12,6 22,-10 q10,-14 26,-6 q14,8 26,-8 q12,-12 26,-2 M-62,-874 q12,-16 26,-8 q12,8 24,-8 q12,-12 26,-4 q12,8 22,-4 M-36,-898 q12,-12 24,-4 q12,6 24,-6 q10,-8 20,0" fill="none" stroke="#4a3a32" stroke-width="5" stroke-linecap="round" opacity=".9"/>`;
    o += `<path d="M-40,-904 Q0,-922 46,-906" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round" opacity=".2"/>`;
    o += `</g><path d="${top}" fill="none" ${OL}/>`;
    return o;
  }
  // hair: textured quiff swept up and to screen-left, side part on screen-right
  const qf = s.quiff == null ? 1 : s.quiff;
  o += `<g transform="translate(0,-806) scale(${f((2 - qf) * 100) / 100},${f(qf * 100) / 100}) translate(0,806)">`;
  o += `<path d="M-88,-806 Q-100,-884 -62,-926 Q-28,-984 34,-972 Q92,-960 94,-902 Q96,-858 88,-808 Q74,-846 52,-856 Q12,-870 -30,-866 Q-66,-856 -88,-806 Z" fill="url(#kHair) ${hc}" ${OL}/>`;
  o += `<clipPath id="kHairClip"><path d="M-88,-806 Q-100,-884 -62,-926 Q-28,-984 34,-972 Q92,-960 94,-902 Q96,-858 88,-808 Q74,-846 52,-856 Q12,-870 -30,-866 Q-66,-856 -88,-806 Z"/></clipPath><g clip-path="url(#kHairClip)">`;
  o += `<path d="M-54,-900 Q-22,-952 30,-954 M-34,-882 Q0,-930 52,-936 M-70,-860 Q-50,-912 -12,-940 M54,-858 Q50,-900 60,-950 M-80,-830 Q-70,-880 -40,-912 M10,-862 Q30,-910 76,-924 M-20,-870 Q8,-918 70,-946" fill="none" stroke="#5a4636" stroke-width="4.5" stroke-linecap="round" opacity=".85"/>`;
  o += `<path d="M-44,-930 Q0,-962 50,-950" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round" opacity=".22"/>`;
  o += `<path d="M58,-860 Q62,-900 66,-940" fill="none" stroke="#0a0606" stroke-width="5" stroke-linecap="round" opacity=".7"/>`;     // the side part
  o += `</g><path d="M-88,-806 Q-100,-884 -62,-926 Q-28,-984 34,-972 Q92,-960 94,-902 Q96,-858 88,-808 Q74,-846 52,-856 Q12,-870 -30,-866 Q-66,-856 -88,-806 Z" fill="none" ${OL}/></g>`;
  return o;
}


/* ---------- Mohammed Siraj: his own head (not the Kohli rig) ----------
   longer oval face, round expressive eyes under thick straight brows, broad rounded nose,
   full rounded beard joined to the moustache, dense short black hair with a rounded front hairline. */
function sirajEye(ex, side, lk, squint, iy) {
  const top = -742 - 26 * (1 - squint), bot = -742 + 18 * (1 - squint * .7), w = 26;
  const shape = `M${ex - w},-742 Q${ex - 4 * side},${f(top)} ${ex + w},${-742 + 3 * side * 0 + 2} Q${ex},${f(bot)} ${ex - w},-742 Z`;
  const id = `se${side > 0 ? 'r' : 'l'}${Math.round(squint * 10)}`;
  let o = `<path d="${shape}" fill="#fbf7f2" stroke="${INK}" stroke-width="3"/><clipPath id="${id}"><path d="${shape}"/></clipPath>`;
  o += `<g clip-path="url(#${id})"><circle cx="${f(ex + lk)}" cy="${iy}" r="13" fill="#3a2214"/><circle cx="${f(ex + lk)}" cy="${iy}" r="6.5" fill="#0c0604"/>
    <circle cx="${f(ex + lk + 4.5)}" cy="${iy - 4.5}" r="3.6" fill="#fff"/><circle cx="${f(ex + lk - 3)}" cy="${iy + 4}" r="1.5" fill="#fff" opacity=".8"/></g>`;
  o += `<path d="M${ex - w - 1},-741 Q${ex - 4 * side},${f(top - 1)} ${ex + w + 1},-740" fill="none" stroke="${INK}" stroke-width="5" stroke-linecap="round"/>`;
  o += `<path d="M${ex - 18},${f(bot + 5)} Q${ex},${f(bot + 10)} ${ex + 18},${f(bot + 5)}" fill="none" stroke="#5a3422" stroke-width="2.5" opacity=".55"/>`;   // under-eye
  return o;
}
function sirajBrow(ex, side, yi, yo, th = 15) {   // thick, nearly straight, squared ends
  const xi = ex - side * 32, xo = ex + side * 30;
  return `<path d="M${f(xi)},${f(yi - th / 2)} L${f(xo)},${f(yo - th / 2 + 3)} Q${f(xo + side * 4)},${f(yo)} ${f(xo)},${f(yo + th / 2 - 3)} L${f(xi)},${f(yi + th / 2)} Z" fill="#0e0a08" stroke="#0e0a08" stroke-width="2" stroke-linejoin="round"/>`;
}
function sirajHead(p, s, skin) {
  const open = s.mouth === 'roar' ? (s.open == null ? 1 : s.open) : 0, ch = open * 60;
  const hc = p.hairColor, e = s.expr || 'normal', young = !!p.young;
  const shade = mixHex(skin, '#2a1208', .38), lk = clamp(s.look || 0, -1, 1) * 7;
  let o = `<ellipse cx="0" cy="${-580 + ch}" rx="56" ry="22" fill="#1a0a04" opacity=".3"/>`;
  // ears: a little larger, set lower
  o += `<path d="M-84,-752 Q-120,-758 -118,-716 Q-116,-676 -84,-680" fill="${skin}" ${OL}/><path d="M84,-752 Q120,-758 118,-716 Q116,-676 84,-680" fill="${skin}" ${OL}/>`;
  o += `<path d="M-92,-740 Q-106,-726 -102,-704 M92,-740 Q106,-726 102,-704" fill="none" stroke="${shade}" stroke-width="4" stroke-linecap="round"/>`;
  // face: long oval, narrow at the temples, rounded chin
  const chinY = young ? -588 : -570;
  o += `<path d="M-84,-800 Q-92,-730 -84,-676 Q-74,-626 -44,${chinY - 18 + ch} Q0,${chinY + 4 + ch} 44,${chinY - 18 + ch} Q74,-626 84,-676 Q92,-730 84,-800 Q80,-902 0,-906 Q-80,-902 -84,-800 Z" fill="${skin}" ${OL}/>`;
  o += `<path d="M-82,-806 Q-80,-750 -66,-716 Q-76,-762 -72,-810 Z M82,-806 Q80,-750 66,-716 Q76,-762 72,-810 Z" fill="${shade}" opacity=".35"/>`;
  [-1, 1].forEach(sd => o += `<ellipse cx="${sd * 54}" cy="-702" rx="15" ry="7" fill="#ff7a6b" opacity=".1"/>`);
  // beard: full and rounded, high soft cheek line, joined to the moustache
  if (!young) {
    const bp = `M-88,-722 Q-80,-690 -62,-676 Q-44,-664 -24,-666 Q0,-672 24,-666 Q44,-664 62,-676 Q80,-690 88,-722
      Q92,-676 82,-636 Q70,${-590 + ch} 36,${-562 + ch} Q0,${-550 + ch} -36,${-562 + ch} Q-70,${-590 + ch} -82,-636 Q-92,-676 -88,-722 Z`;
    o += `<path d="${bp}" fill="#120c09" opacity=".88"/><path d="${bp}" fill="none" stroke="${INK}" stroke-width="3.5"/>`;
    const r = rng(15);
    for (let i = 0; i < 55; i++) { const u = r() * 2 - 1, x = u * 78, y = lerp(-672 + Math.abs(u) * -40, -570 + ch - Math.abs(u) * 50, r());
      o += `<path d="M${f(x)},${f(y)} q${f(-u * 3)},6 ${f(-u * 2)},11" fill="none" stroke="#3a2c24" stroke-width="2.4" opacity=".6" stroke-linecap="round"/>`; }
    o += `<path d="M-48,-662 Q-24,-684 0,-674 Q24,-684 48,-662 L44,-652 Q22,-666 0,-660 Q-22,-666 -44,-652 Z" fill="#120c09" stroke="${INK}" stroke-width="3"/>`;
  } else o += `<path d="M-30,-664 Q0,-672 30,-664" stroke="${shade}" stroke-width="5" fill="none" opacity=".5"/>`;
  // mouth: a wide grin is his trademark
  if (open > 0) {
    const bot = -640 + 100 * open;
    o += `<path d="M-46,-652 Q0,-664 46,-652 Q56,${f(bot - 24)} 0,${f(bot)} Q-56,${f(bot - 24)} -46,-652 Z" fill="#5a0f12" ${OL}/>`;
    o += `<path d="M-40,-652 Q0,-662 40,-652 L37,-638 Q0,-648 -37,-638 Z" fill="#fff"/><ellipse cx="0" cy="${f(bot - 30)}" rx="22" ry="${f(8 * open + 3)}" fill="#ff6b7a"/>`;
  } else if (s.mouth === 'smile' || s.mouth === 'grin') {
    o += `<path d="M-44,-648 Q0,-610 44,-648 Q0,-634 -44,-648 Z" fill="#fff" ${OL}/><path d="M-30,-640 L30,-640" stroke="#d9d4cc" stroke-width="2"/>`;
  } else if (s.mouth === 'frown') {
    o += `<path d="M-26,-628 Q0,-646 26,-628" fill="none" stroke="#6a1e18" stroke-width="7" stroke-linecap="round"/>`;
  } else {
    o += `<ellipse cx="0" cy="-633" rx="20" ry="7" fill="#8a3a32" opacity=".7"/><path d="M-26,-641 Q0,${s.mouth === 'tight' ? -646 : -637} 26,-641" fill="none" stroke="#4a140e" stroke-width="6" stroke-linecap="round"/>`;
  }
  // nose: broad, rounded tip, visible nostrils
  o += `<path d="M-4,-756 L-10,-704 Q-24,-698 -24,-686 Q-22,-674 -8,-678 Q0,-672 8,-678 Q22,-674 24,-686 Q24,-698 10,-704" fill="${skin}" stroke="${INK}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>`;
  o += `<path d="M-14,-686 Q-9,-682 -5,-686 M5,-686 Q9,-682 14,-686" stroke="${INK}" stroke-width="3.5" fill="none" stroke-linecap="round"/><path d="M2,-750 L-2,-712" stroke="#fff" stroke-width="4" opacity=".28" stroke-linecap="round"/>`;
  // eyes + brows by expression
  [-1, 1].forEach(side => {
    const ex = side * 38;
    if (e === 'cry' || e === 'sad') {
      o += sirajEye(ex, side, 0, e === 'cry' ? .55 : .35, -738);
      o += `<path d="M${ex - side * 32},-770 L${ex + side * 28},-788" stroke="#0e0a08" stroke-width="14" stroke-linecap="round"/>`;
      if (e === 'cry') for (let i = 0; i < 3; i++) { const ph = ((s.t || 0) * 1.6 + i / 3) % 1;
        o += `<path d="M${ex + side * 10},${f(-724 + ph * 90)} q-7,12 0,18 q7,-6 0,-18 Z" fill="#7fd0ff" stroke="#1f6fb3" stroke-width="2.5" opacity="${f((1 - ph) * 100) / 100}"/>`; }
    } else if (e === 'angry') {
      o += sirajEye(ex, side, lk, .45, -740);
      o += `<path d="M${ex - side * 32},-760 L${ex + side * 30},-786" stroke="#0e0a08" stroke-width="16" stroke-linecap="round"/>`;
    } else if (e === 'calm') {
      o += `<path d="M${ex - 24},-740 Q${ex},-728 ${ex + 24},-740" fill="none" stroke="${INK}" stroke-width="6.5" stroke-linecap="round"/>`;
      o += sirajBrow(ex, side, -774, -776);
    } else {
      o += sirajEye(ex, side, lk, e === 'focus' ? .25 : 0, -740);
      o += sirajBrow(ex, side, -776, -780);
    }
  });
  // hair: dense short black crop, rounded front hairline, gentle volume and texture on top, tight sides
  o += `<path d="M-86,-812 Q-90,-770 -86,-744 L-80,-744 Q-80,-780 -76,-818 Z M86,-812 Q90,-770 86,-744 L80,-744 Q80,-780 76,-818 Z" fill="${hc}" opacity=".6"/>`;
  const top = 'M-86,-806 Q-96,-870 -62,-904 Q-30,-934 10,-930 Q56,-930 80,-898 Q98,-866 86,-806 Q78,-832 60,-842 Q34,-852 0,-850 Q-36,-852 -60,-842 Q-78,-832 -86,-806 Z';
  o += `<path d="${top}" fill="${hc}" ${OL}/><clipPath id="sjHair"><path d="${top}"/></clipPath><g clip-path="url(#sjHair)">`;
  const r2 = rng(33);
  for (let i = 0; i < 46; i++) { const x = -78 + r2() * 156, y = -850 - r2() * 76; o += `<path d="M${f(x)},${f(y)} q5,-7 11,-2 q5,5 10,-1" fill="none" stroke="#3a2e28" stroke-width="3.2" stroke-linecap="round" opacity=".85"/>`; }
  o += `<path d="M-40,-912 Q0,-930 44,-914" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" opacity=".16"/></g><path d="${top}" fill="none" ${OL}/>`;
  return o;
}

/* ---------- Shreyas Iyer: his own head (matched to reference photos) ----------
   lean, longish face with high cheekbones and a tapering jaw; dense black beard with a clean angled cheek line,
   extending a little below the chin in a soft V, full moustache; deep-set almond eyes under thick, low, nearly
   straight brows; straight nose; wide bright grin; short textured crop over a high skin fade with angular
   temple corners; diamond studs in both ears. */
function shreyasEye(ex, side, lk, squint, iy) {
  const w = 24, top = -743 - 17 * (1 - squint), bot = -743 + 11 * (1 - squint * .6);
  const shape = `M${ex - w},-742 Q${ex - 2 * side},${f(top)} ${ex + w},-743 Q${ex + 2 * side},${f(bot)} ${ex - w},-742 Z`;
  const id = `shE${side > 0 ? 'r' : 'l'}${Math.round(squint * 10)}`;
  let o = `<ellipse cx="${ex}" cy="-750" rx="32" ry="16" fill="#5a3020" opacity=".22"/>`;   // deep-set socket shadow
  o += `<path d="${shape}" fill="#fbf7f2" stroke="${INK}" stroke-width="3"/><clipPath id="${id}"><path d="${shape}"/></clipPath>`;
  o += `<g clip-path="url(#${id})"><circle cx="${f(ex + lk)}" cy="${iy}" r="11.5" fill="#2a160c"/><circle cx="${f(ex + lk)}" cy="${iy}" r="5.8" fill="#080403"/>
    <circle cx="${f(ex + lk + 4)}" cy="${iy - 4}" r="3.2" fill="#fff"/><rect x="${ex - w}" y="${f(top - 4)}" width="${2 * w}" height="8" fill="${INK}" opacity=".2"/></g>`;
  o += `<path d="M${ex - w - 1},-741 Q${ex - 2 * side},${f(top - 2)} ${ex + w + 1},-742" fill="none" stroke="${INK}" stroke-width="6" stroke-linecap="round"/>`;
  o += `<path d="M${ex - 16},${f(bot + 5)} Q${ex},${f(bot + 9)} ${ex + 16},${f(bot + 5)}" fill="none" stroke="#5a3422" stroke-width="2.4" opacity=".5"/>`;
  return o;
}
function shreyasBrow(ex, side, yi, yo) {   // thick, low, nearly straight, slight taper
  const xi = ex - side * 32, xo = ex + side * 32;
  return `<path d="M${f(xi)},${f(yi - 8)} Q${f(ex)},${f((yi + yo) / 2 - 11)} ${f(xo)},${f(yo - 3)} L${f(xo - side * 2)},${f(yo + 3)} Q${f(ex)},${f((yi + yo) / 2 - 1)} ${f(xi)},${f(yi + 7)} Z" fill="#0c0806" stroke="#0c0806" stroke-width="2" stroke-linejoin="round"/>`;
}
function shreyasHead(p, s, skin) {
  const open = s.mouth === 'roar' ? (s.open == null ? 1 : s.open) : 0, ch = open * 60;
  const hc = p.hairColor, e = s.expr || 'normal';
  const shade = mixHex(skin, '#2a1208', .38), lk = clamp(s.look || 0, -1, 1) * 7;
  let o = `<ellipse cx="0" cy="${-578 + ch}" rx="54" ry="22" fill="#1a0a04" opacity=".3"/>`;
  // ears + diamond studs
  o += `<path d="M-84,-754 Q-116,-758 -114,-718 Q-112,-682 -84,-686" fill="${skin}" ${OL}/><path d="M84,-754 Q116,-758 114,-718 Q112,-682 84,-686" fill="${skin}" ${OL}/>`;
  o += `<path d="M-92,-742 Q-104,-728 -100,-708 M92,-742 Q104,-728 100,-708" fill="none" stroke="${shade}" stroke-width="4" stroke-linecap="round"/>`;
  [-1, 1].forEach(sd => o += `<path d="M${sd * 104},-700 l6,6 l-6,6 l-6,-6 Z" fill="#e8f6ff" stroke="${INK}" stroke-width="2.5"/><circle cx="${sd * 103 - 1}" cy="-698" r="1.8" fill="#fff"/>`);
  // face: lean and long, high cheekbones, tapering jaw
  o += `<path d="M-86,-804 Q-92,-734 -84,-684 Q-74,-630 -42,${-590 + ch} Q0,${-564 + ch} 42,${-590 + ch} Q74,-630 84,-684 Q92,-734 86,-804 Q82,-906 0,-910 Q-82,-906 -86,-804 Z" fill="${skin}" ${OL}/>`;
  o += `<path d="M-84,-808 Q-82,-752 -68,-716 Q-78,-764 -74,-812 Z M84,-808 Q82,-752 68,-716 Q78,-764 74,-812 Z" fill="${shade}" opacity=".35"/>`;
  [-1, 1].forEach(sd => o += `<path d="M${sd * 44},-722 Q${sd * 66},-728 ${sd * 78},-708" fill="none" stroke="#fff" stroke-width="5" opacity=".18" stroke-linecap="round"/>`);   // cheekbone highlight
  o += `<path d="M-30,-800 Q0,-806 30,-800" fill="none" stroke="#fff" stroke-width="7" opacity=".12" stroke-linecap="round"/>`;
  // beard: clean angled cheek line, dense, a soft V just below the chin
  const bp = `M-87,-730 L-81,-730 Q-74,-700 -58,-680 Q-46,-668 -30,-664 Q0,-670 30,-664 Q46,-668 58,-680 Q74,-700 81,-730 L87,-730
        Q91,-686 80,-646 Q66,${-604 + ch} 30,${-582 + ch} Q0,${-570 + ch} -30,${-582 + ch} Q-66,${-604 + ch} -80,-646 Q-91,-686 -87,-730 Z`;
  o += `<path d="${bp}" fill="#110c09" opacity=".9"/><path d="${bp}" fill="none" stroke="${INK}" stroke-width="3"/>`;
  const r = rng(27);
  for (let i = 0; i < 55; i++) { const u = r() * 2 - 1, x = u * 76, y = lerp(-664 + Math.abs(u) * -50, -580 + ch - Math.abs(u) * 50, r());
    o += `<path d="M${f(x)},${f(y)} q${f(-u * 2)},5 ${f(-u * 1.5)},9" fill="none" stroke="#3a2c24" stroke-width="2.2" opacity=".55" stroke-linecap="round"/>`; }
  o += `<path d="M-48,-668 Q-24,-690 0,-680 Q24,-690 48,-668 L44,-656 Q22,-672 0,-666 Q-22,-672 -44,-656 Z" fill="#110c09" stroke="${INK}" stroke-width="3"/>`;   // full moustache
  // mouth: the wide bright grin is his trademark
  if (open > 0) {
    const bot = -646 + 100 * open;
    o += `<path d="M-48,-656 Q0,-668 48,-656 Q58,${f(bot - 24)} 0,${f(bot)} Q-58,${f(bot - 24)} -48,-656 Z" fill="#5a0f12" ${OL}/><path d="M-42,-656 Q0,-666 42,-656 L39,-642 Q0,-652 -39,-642 Z" fill="#fff"/>`;
  } else if (s.mouth === 'smile' || s.mouth === 'grin') {
    o += `<path d="M-58,-658 Q0,-646 58,-658 Q48,${s.mouth === 'grin' ? -606 : -616} 0,${s.mouth === 'grin' ? -600 : -610} Q-48,${s.mouth === 'grin' ? -606 : -616} -58,-658 Z" fill="#5a0f12" ${OL}/><path d="M-52,-655 Q0,-644 52,-655 L48,-634 Q0,-626 -48,-634 Z" fill="#fff"/><path d="M-40,-638 L-40,-652 M-20,-634 L-20,-650 M0,-632 L0,-648 M20,-634 L20,-650 M40,-638 L40,-652" stroke="#ddd6cc" stroke-width="1.6"/>`;
    
  } else {
    o += `<ellipse cx="0" cy="-638" rx="20" ry="7" fill="#8a3a32" opacity=".7"/><path d="M-24,-646 Q0,${s.mouth === 'tight' ? -650 : -642} 24,-646" fill="none" stroke="#3a100c" stroke-width="6" stroke-linecap="round"/>`;
  }
  // nose: straight, fairly prominent, rounded tip
  o += `<path d="M-3,-762 L-8,-710 Q-21,-704 -21,-692 Q-19,-680 -6,-684 Q0,-679 6,-684 Q19,-680 21,-692 Q21,-704 8,-710" fill="${skin}" stroke="${INK}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>`;
  o += `<path d="M-12,-692 Q-8,-688 -4,-692 M4,-692 Q8,-688 12,-692" stroke="${INK}" stroke-width="3.2" fill="none" stroke-linecap="round"/><path d="M2,-756 L-1,-716" stroke="#fff" stroke-width="4" opacity=".3" stroke-linecap="round"/>`;
  [-1, 1].forEach(side => {
    const ex = side * 37;
    if (e === 'angry') o += shreyasEye(ex, side, lk, .4, -742) + `<path d="M${ex - side * 32},-762 L${ex + side * 30},-786" stroke="#0c0806" stroke-width="15" stroke-linecap="round"/>`;
    else if (e === 'sad') o += shreyasEye(ex, side, 0, .35, -740) + `<path d="M${ex - side * 32},-772 L${ex + side * 28},-786" stroke="#0c0806" stroke-width="13" stroke-linecap="round"/>`;
    else o += shreyasEye(ex, side, lk, e === 'happy' ? .3 : .1, -742) + shreyasBrow(ex, side, -770, -774);
  });
  // hair: high skin fade (stipple) on the sides, angular temple corners, short textured crop on top
  const rr = rng(52);
  for (let i = 0; i < 70; i++) { const sd = i % 2 ? 1 : -1, x = sd * (78 + rr() * 10), y = -846 + rr() * 90; o += `<circle cx="${f(x)}" cy="${f(y)}" r="1.6" fill="${hc}" opacity="${f(.25 + .5 * (1 - (y + 846) / 90))}"/>`; }
  o += `<path d="M-88,-830 Q-90,-800 -86,-776 L-80,-776 Q-80,-806 -78,-836 Z M88,-830 Q90,-800 86,-776 L80,-776 Q80,-806 78,-836 Z" fill="${hc}" opacity=".35"/>`;
  const top = 'M-84,-842 Q-94,-874 -78,-896 Q-68,-914 -48,-914 Q-36,-926 -16,-922 Q-2,-930 16,-924 Q34,-928 48,-916 Q70,-914 80,-896 Q92,-874 86,-842 L78,-852 L70,-834 Q52,-842 34,-844 Q14,-850 -6,-846 Q-28,-852 -48,-844 Q-62,-842 -70,-834 L-78,-852 Z';
  o += `<path d="${top}" fill="url(#kHair) ${hc}" ${OL}/><clipPath id="shHair"><path d="${top}"/></clipPath><g clip-path="url(#shHair)">`;
  const r2 = rng(61);
  for (let i = 0; i < 34; i++) { const x = -70 + r2() * 140, y = -852 - r2() * 62; o += `<path d="M${f(x)},${f(y)} q4,-8 10,-10" fill="none" stroke="#3a2e28" stroke-width="3.2" stroke-linecap="round" opacity=".85"/>`; }
  o += `<path d="M-44,-906 Q0,-924 44,-910" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" opacity=".16"/></g><path d="${top}" fill="none" ${OL}/>`;
  return o + headGlow(s, 37, -743);
}

function gambhirHead(p, s, skin) {
  const open = s.mouth === 'roar' ? (s.open == null ? 1 : s.open) : 0, ch = open * 30;
  const hc = p.hairColor, e = s.expr || 'normal';
  const shade = mixHex(skin, '#2a1208', .38), lk = clamp(s.look || 0, -1, 1) * 7;
  let o = `<ellipse cx="0" cy="${-578 + ch}" rx="54" ry="22" fill="#1a0a04" opacity=".3"/>`;
  // ears: fairly prominent
  o += `<path d="M-84,-760 Q-122,-766 -120,-720 Q-116,-678 -84,-684" fill="${skin}" ${OL}/><path d="M84,-760 Q122,-766 120,-720 Q116,-678 84,-684" fill="${skin}" ${OL}/>`;
  o += `<path d="M-92,-742 Q-104,-728 -100,-708 M92,-742 Q104,-728 100,-708" fill="none" stroke="${shade}" stroke-width="4" stroke-linecap="round"/>`;
  // face: lean and long, high cheekbones, tapering jaw
  o += `<path d="M-86,-804 Q-92,-734 -84,-684 Q-72,-628 -40,${-592 + ch} Q-20,${-574 + ch} 0,${-572 + ch} Q20,${-574 + ch} 40,${-592 + ch} Q72,-628 84,-684 Q92,-734 86,-804 Q82,-906 0,-910 Q-82,-906 -86,-804 Z" fill="${skin}" ${OL}/>`;
  o += `<path d="M-84,-808 Q-82,-752 -68,-716 Q-78,-764 -74,-812 Z M84,-808 Q82,-752 68,-716 Q78,-764 74,-812 Z" fill="${shade}" opacity=".35"/>`;
  [-1, 1].forEach(sd => o += `<path d="M${sd * 44},-722 Q${sd * 66},-728 ${sd * 78},-708" fill="none" stroke="#fff" stroke-width="5" opacity=".18" stroke-linecap="round"/>`);   // cheekbone highlight
  o += `<path d="M-30,-800 Q0,-806 30,-800" fill="none" stroke="#fff" stroke-width="7" opacity=".12" stroke-linecap="round"/>`;
  // clean-shaven with a light stubble shadow along the jaw and upper lip
  const bp = `M-86,-716 Q-80,-664 -58,-628 Q-30,${-584 + ch} 0,${-578 + ch} Q30,${-584 + ch} 58,-628 Q80,-664 86,-716 Q76,-680 56,-662 Q30,-654 0,-656 Q-30,-654 -56,-662 Q-76,-680 -86,-716 Z`;
  o += `<path d="${bp}" fill="#3a4050" opacity=".16"/><path d="M-40,-668 Q0,-680 40,-668 L38,-660 Q0,-670 -38,-660 Z" fill="#3a4050" opacity=".14"/>`;
  const r = rng(27);
  for (let i = 0; i < 70; i++) { const u = r() * 2 - 1, x = u * 70, y = lerp(-660, -590 + ch - Math.abs(u) * 40, r()); o += `<circle cx="${f(x)}" cy="${f(y)}" r="1.3" fill="#2a2e38" opacity=".35"/>`; }
  // mouth: the wide bright grin is his trademark
  if (open > 0) {          // a narrower shout: his mouth is small, thin-lipped
    const bot = -650 + 70 * open;
    o += `<path d="M-32,-654 Q0,-662 32,-654 Q38,${f(bot - 18)} 0,${f(bot)} Q-38,${f(bot - 18)} -32,-654 Z" fill="#5a0f12" ${OL}/><path d="M-27,-654 Q0,-661 27,-654 L25,-644 Q0,-650 -25,-644 Z" fill="#fff"/>`;
  } else if (s.mouth === 'o') {   // a gasp: small round open mouth
    o += `<ellipse cx="0" cy="-632" rx="20" ry="27" fill="#5a0f12" ${OL}/><ellipse cx="0" cy="-616" rx="11" ry="7" fill="#c0505a"/>`;
  } else if (s.mouth === 'smile' || s.mouth === 'grin') {   // a modest smile, only a little teeth
    const d = s.mouth === 'grin' ? -620 : -630;
    o += `<path d="M-34,-654 Q0,-646 34,-654 Q26,${d} 0,${d - 2} Q-26,${d} -34,-654 Z" fill="#5a0f12" ${OL}/><path d="M-29,-652 Q0,-645 29,-652 L26,-642 Q0,-637 -26,-642 Z" fill="#fff"/><path d="M-12,-640 L-12,-650 M0,-638 L0,-648 M12,-640 L12,-650" stroke="#ddd6cc" stroke-width="1.4"/>`;
  } else {
    o += `<path d="M-26,-646 Q0,${s.mouth === 'tight' ? -650 : -640} 26,-646" fill="none" stroke="#4a1a14" stroke-width="5" stroke-linecap="round"/><path d="M-16,-636 Q0,-632 16,-636" fill="none" stroke="#a0584a" stroke-width="3" opacity=".6"/>`;
  }
  // nose: straight, fairly prominent, rounded tip
  o += `<path d="M-3,-768 L-7,-704 Q-19,-700 -20,-690 Q-19,-680 -6,-684 Q0,-679 6,-684 Q18,-680 20,-690 Q19,-700 7,-704" fill="${skin}" stroke="${INK}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>`;
  o += `<path d="M-12,-692 Q-8,-688 -4,-692 M4,-692 Q8,-688 12,-692" stroke="${INK}" stroke-width="3.2" fill="none" stroke-linecap="round"/><path d="M2,-756 L-1,-716" stroke="#fff" stroke-width="4" opacity=".3" stroke-linecap="round"/>`;
  [-1, 1].forEach(side => {
    const ex = side * 37;
    if (e === 'angry') o += shreyasEye(ex, side, lk, .4, -742) + `<path d="M${ex - side * 32},-762 L${ex + side * 30},-786" stroke="#0c0806" stroke-width="15" stroke-linecap="round"/>`;
    else if (e === 'sad') o += shreyasEye(ex, side, 0, .35, -740) + `<path d="M${ex - side * 32},-772 L${ex + side * 28},-786" stroke="#0c0806" stroke-width="13" stroke-linecap="round"/>`;
    else if (e === 'shock') o += `<ellipse cx="${ex}" cy="-742" rx="25" ry="29" fill="#fff" ${OL}/><circle cx="${ex + lk * .4}" cy="-740" r="7" fill="#0c0806"/><circle cx="${ex + lk * .4 + 3}" cy="-744" r="2.4" fill="#fff"/><path d="M${ex - side * 30},-792 Q${ex},-812 ${ex + side * 30},-796" fill="none" stroke="#0c0806" stroke-width="12" stroke-linecap="round"/>`;
    else o += shreyasEye(ex, side, lk, e === 'happy' ? .4 : .32, -742) + shreyasBrow(ex, side, -768, -780);
  });
  // hair: jet black, short tidy sides with sideburns, a tall swept-up quiff with a side part (his trademark)
  o += `<path d="M-88,-842 Q-92,-790 -86,-748 L-80,-750 Q-80,-796 -78,-846 Z M88,-842 Q92,-790 86,-748 L80,-750 Q80,-796 78,-846 Z" fill="${hc}"/>`;   // sideburns
  const top = 'M-88,-836 Q-96,-878 -80,-906 Q-62,-944 -18,-952 Q30,-962 66,-944 Q94,-926 92,-878 Q92,-860 90,-842 L82,-856 L76,-836 Q62,-858 36,-864 Q6,-872 -22,-866 Q-50,-860 -66,-842 L-78,-858 Z';
  o += `<path d="${top}" fill="${hc}" ${OL}/><clipPath id="gbHair"><path d="${top}"/></clipPath><g clip-path="url(#gbHair)">`;
  const r2 = rng(61);
  for (let i = 0; i < 24; i++) { const x = -70 + r2() * 150, y = -870 - r2() * 70; o += `<path d="M${f(x)},${f(y)} q16,-16 38,-20" fill="none" stroke="#3a3a44" stroke-width="3.5" stroke-linecap="round" opacity=".8"/>`; }
  o += `<path d="M-40,-906 Q0,-940 52,-938" fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round" opacity=".22"/></g><path d="${top}" fill="none" ${OL}/>`;
  o += `<path d="M-50,-866 Q-46,-900 -34,-930" fill="none" stroke="#000" stroke-width="4" opacity=".6" stroke-linecap="round"/>`;   // side part
  return o + headGlow(s, 37, -743);
}


/* ---------- Dhoni-specific caricature head ----------
   long flowing hair (behind + framing the face), broad face, half-lidded
   "Captain Cool" eyes, broad rounded nose, big dimpled grin,
   trimmed salt-and-pepper beard + moustache. */
function dhoniBackHair(p, s) {
  const hc = p.hairColor, sway = Math.sin((s.t || 0) * 2.2) * 6;
  if (p.look === 'short') return `<path d="M-108,-790 Q-124,-900 0,-912 Q124,-900 108,-790 L104,-730 L-104,-730 Z" fill="${hc}" ${OL}/>
    <ellipse cx="-104" cy="-724" rx="18" ry="30" fill="${p.skin}" ${OL}/><ellipse cx="104" cy="-724" rx="18" ry="30" fill="${p.skin}" ${OL}/>
    <path d="M-106,-738 Q-98,-724 -104,-708 M106,-738 Q98,-724 104,-708" fill="none" stroke="${INK}" stroke-width="3.5" opacity=".45"/>`;
  if (p.look === 'long') {   // 2004-07: straight dark hair to the shoulders, layered flicked ends
    const hl = p.hairLight || '#4a3426';
    return `<path d="M-118,-800 Q-140,-930 0,-940 Q140,-930 118,-800 Q146,-720 ${f(156 + sway)},-640 Q${f(166 + sway)},-580 ${f(172 + sway)},-530 L${f(150 + sway)},-544 L${f(152 + sway)},-512 L${f(128 + sway)},-534 L120,-506 L104,-548 Q92,-600 84,-620 L-84,-620 Q-92,-600 -104,-548 L-120,-506 L${f(-128 + sway)},-534 L${f(-152 + sway)},-512 L${f(-150 + sway)},-544 L${f(-172 + sway)},-530 Q${f(-166 + sway)},-580 ${f(-156 + sway)},-640 Q-146,-720 -118,-800 Z" fill="${hc}" ${OL}/>
      <path d="M-118,-720 Q-126,-640 ${f(-136 + sway)},-560 M118,-720 Q126,-640 ${f(136 + sway)},-560 M-104,-680 Q-108,-610 -100,-556 M104,-680 Q108,-610 100,-556" fill="none" stroke="${hl}" stroke-width="5" stroke-linecap="round" opacity=".9"/>
      `;
  }

  return `<path d="M-116,-800 Q-134,-910 0,-924 Q134,-910 116,-800 L128,-650 Q${f(140 + sway)},-580 ${f(118 + sway)},-548 Q100,-572 92,-552 Q82,-590 70,-600 L-70,-600 Q-82,-590 -92,-552 Q-100,-572 ${f(-118 + sway)},-548 Q${f(-140 + sway)},-580 -128,-650 Z" fill="${hc}" ${OL}/>
    <path d="M-112,-700 Q-118,-630 -104,-584 M112,-700 Q118,-630 104,-584 M-120,-760 Q-126,-690 -118,-640 M120,-760 Q126,-690 118,-640" fill="none" stroke="#6b4a2e" stroke-width="6" stroke-linecap="round"/>`;
}
function dhoniHead(p, s, skin) {
  const hc = p.hairColor, e = s.expr || 'sleepy', m = s.mouth || 'smile';
  const open = m === 'roar' ? (s.open == null ? 1 : s.open) : 0, ch = open * 50;
  let o = '';
  // broad, square-ish face
  if (p.look) o += `<path d="M-96,-790 Q-102,-712 -90,-664 Q-74,-614 -40,${-588 + ch} Q0,${-570 + ch} 40,${-588 + ch} Q74,-614 90,-664 Q102,-712 96,-790 Q92,-884 0,-890 Q-92,-884 -96,-790 Z" fill="${skin}" ${OL}/>`;
  else o += `<path d="M-100,-784 Q-108,-704 -98,-660 Q-86,-612 -50,${-590 + ch} Q0,${-574 + ch} 50,${-590 + ch} Q86,-612 98,-660 Q108,-704 100,-784 Q96,-884 0,-890 Q-96,-884 -100,-784 Z" fill="${skin}" ${OL}/>`;
  if (p.look) {   // stubble along the jaw, darker on the chin, plus sideburns
    const bc = p.beardColor || hc;
    o += `<path d="M-94,-750 Q-94,-690 -80,-650 Q-62,-612 -36,${-596 + ch} Q0,${-582 + ch} 36,${-596 + ch} Q62,-612 80,-650 Q94,-690 94,-750 L84,-748 Q84,-690 66,-660 Q36,-640 0,-646 Q-36,-640 -66,-660 Q-84,-690 -84,-748 Z" fill="${bc}" opacity=".42"/>`;
    o += `<path d="M-34,-628 Q0,-622 34,-628 Q30,${-590 + ch} 0,${-580 + ch} Q-30,${-590 + ch} -34,-628 Z" fill="${bc}" opacity=".55"/>`;
    const sr = rng(21);
    for (let i = 0; i < 46; i++) { const a2 = Math.PI * (.08 + sr() * .84), rr = 60 + sr() * 30, x = Math.cos(a2) * rr * 1.2, y = -690 + Math.sin(a2) * rr * .95 + ch * .5;
      o += `<circle cx="${f(x)}" cy="${f(y)}" r="${f(1.6 + sr() * 1.4)}" fill="${bc}" opacity=".7"/>`; }
    if (p.look === 'short') o += `<path d="M-95,-796 Q-94,-770 -91,-750 Q-87,-760 -86,-796 Z M95,-796 Q94,-770 91,-750 Q87,-760 86,-796 Z" fill="${hc}" opacity=".7"/>`;
  }
  // trimmed beard with grey flecks
  if (!p.look) o += `<path d="M-98,-708 Q-92,-640 -52,${-602 + ch} Q0,${-582 + ch} 52,${-602 + ch} Q92,-640 98,-708 L88,-700 Q80,-664 44,-650 Q0,-656 -44,-650 Q-80,-664 -88,-700 Z" fill="${p.beardColor || hc}" opacity="${p.look === 'short' ? .55 : .85}" ${OL}/>`;
  const r = rng(13);
  if (!p.look) for (let i = 0; i < 9; i++) { const a = Math.PI * (0.15 + r() * 0.7), rr = 74 + r() * 14, x = Math.cos(a) * rr * 1.05, y = -680 + Math.sin(a) * rr * .9 + ch * .6;
    o += `<path d="M${f(x)},${f(y)} l3,7" stroke="#a89f96" stroke-width="3" stroke-linecap="round"/>`; }
  // mouth: the famous easy grin
  if (open > 0) {
    const bot = -640 + 90 * open;
    o += `<path d="M-46,-650 Q0,-662 46,-650 Q54,${f(bot - 22)} 0,${f(bot)} Q-54,${f(bot - 22)} -46,-650 Z" fill="#5a0f12" ${OL}/><path d="M-40,-650 Q0,-660 40,-650 L37,-638 Q0,-648 -37,-638 Z" fill="#fff"/>`;
  } else if (m === 'smile' || m === 'grin') {
    o += `<path d="M-50,-648 Q0,${m === 'grin' ? -596 : -610} 50,-648 Q0,-632 -50,-648 Z" fill="#fff" ${OL}/>`;
    o += `<path d="M-60,-656 Q-66,-646 -60,-636 M60,-656 Q66,-646 60,-636" stroke="${INK}" stroke-width="4" fill="none" stroke-linecap="round"/>`;
  } else if (m === 'o') {
    o += `<ellipse cx="0" cy="-632" rx="13" ry="16" fill="#5a0f12" ${OL}/>`;
  } else {
    o += `<path d="M-26,-640 Q0,-634 26,-640" fill="none" stroke="${INK}" stroke-width="6" stroke-linecap="round"/>`;
  }
  // moustache
  o += `<path d="M-54,-660 Q-26,-682 0,-670 Q26,-682 54,-660 Q58,-646 50,-638 Q28,-660 0,-654 Q-28,-660 -50,-638 Q-58,-646 -54,-660 Z" fill="${hc}" ${OL}/>`;
  // broad rounded nose
  o += `<path d="M-4,-748 Q-12,-716 -24,-692 Q-28,-674 -10,-674 Q0,-668 10,-674 Q28,-674 24,-692 Q14,-712 10,-730" fill="${skin}" stroke="${INK}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>`;
  o += `<ellipse cx="-10" cy="-680" rx="5" ry="3" fill="${INK}"/><ellipse cx="10" cy="-680" rx="5" ry="3" fill="${INK}"/>`;
  // eyes + brows
  [-1, 1].forEach(side => {
    const ex = side * 40, lk = clamp(s.look || 0, -1, 1) * 6;
    if (e === 'happy') {
      o += `<path d="M${ex - 20},-734 Q${ex},-754 ${ex + 20},-734" fill="none" stroke="${INK}" stroke-width="8" stroke-linecap="round"/>`;
      o += `<path d="M${ex - side * 26},-776 Q${ex},-790 ${ex + side * 26},-780" fill="none" stroke="${hc}" stroke-width="11" stroke-linecap="round"/>`;
    } else if (e === 'focus' || e === 'normal') {
      // almond eyes: flat-ish lower lid, heavy upper lid, iris tucked under it
      const eye = `M${ex - 24},-736 Q${ex - 6},-752 ${ex + 24},-738 Q${ex + 4},-726 ${ex - 24},-736 Z`;
      o += `<clipPath id="dEye${side}${Math.round(ex)}"><path d="${eye}"/></clipPath><path d="${eye}" fill="#fff"/>`;
      o += `<g clip-path="url(#dEye${side}${Math.round(ex)})"><circle cx="${ex + lk}" cy="-739" r="9.5" fill="#2a170c"/><circle cx="${ex + lk + 3}" cy="-742" r="2.5" fill="#fff"/></g>`;
      o += `<path d="${eye}" fill="none" stroke="${INK}" stroke-width="4.5" stroke-linejoin="round"/>`;
      o += `<path d="M${ex - 26},-737 Q${ex - 6},-755 ${ex + 26},-739" fill="none" stroke="${INK}" stroke-width="8" stroke-linecap="round"/>`;
      o += `<path d="M${ex - 20},-756 Q${ex},-762 ${ex + 20},-754" fill="none" stroke="${INK}" stroke-width="3" opacity=".35" stroke-linecap="round"/>`;
      o += `<path d="M${ex - side * 28},${e === 'focus' ? -770 : -778} Q${ex},-786 ${ex + side * 26},${e === 'focus' ? -764 : -778}" fill="none" stroke="${hc}" stroke-width="11" stroke-linecap="round"/>`;
    } else {  // sleepy / calm: half-lidded, unbothered
      const eye = `M${ex - 24},-734 Q${ex - 4},-744 ${ex + 24},-736 Q${ex + 4},-726 ${ex - 24},-734 Z`;
      o += `<clipPath id="dEyeS${side}${Math.round(ex)}"><path d="${eye}"/></clipPath><path d="${eye}" fill="#fff"/>`;
      o += `<g clip-path="url(#dEyeS${side}${Math.round(ex)})"><circle cx="${ex + lk}" cy="-733" r="9" fill="#2a170c"/></g>`;
      o += `<path d="${eye}" fill="none" stroke="${INK}" stroke-width="4.5" stroke-linejoin="round"/>`;
      o += `<path d="M${ex - 26},-734 Q${ex - 4},-747 ${ex + 26},-737" fill="none" stroke="${INK}" stroke-width="8" stroke-linecap="round"/>`;
      o += `<path d="M${ex - 20},-752 Q${ex},-758 ${ex + 20},-750" fill="none" stroke="${INK}" stroke-width="3" opacity=".35" stroke-linecap="round"/>`;
      o += `<path d="M${ex - side * 28},-770 Q${ex},-780 ${ex + side * 26},-772" fill="none" stroke="${hc}" stroke-width="11" stroke-linecap="round"/>`;
    }
  });
  if (p.look === 'short') {   // 2011: short, neat crop with a soft fringe
    // short, messy, spiky crop (gelled spikes on top, tight on the sides)
    o += `<path d="M-100,-790 Q-112,-850 -98,-884 L-106,-906 L-80,-904 L-78,-930 L-54,-914 L-42,-946 L-22,-920 L-2,-954 L16,-922 L40,-950 L52,-916 L80,-934 L82,-904 L106,-900 L98,-872 Q112,-832 100,-790 Q94,-830 70,-848 Q40,-838 14,-856 Q-6,-842 -30,-850 Q-64,-844 -84,-826 Q-96,-812 -100,-790 Z" fill="${hc}" ${OL}/>`;
    o += `<path d="M-60,-880 L-46,-922 M-18,-884 L-4,-930 M24,-884 L38,-926 M60,-870 L76,-908" fill="none" stroke="#4a3a30" stroke-width="5" stroke-linecap="round" opacity=".8"/>`;
    return o;
  }
  if (p.look === 'long') {    // 2004-07: swept back off the forehead, straight locks falling past the ears
    const hl = p.hairLight || '#4a3426';
    o += `<path d="M-100,-780 Q-112,-904 -4,-916 Q108,-910 100,-780 Q96,-840 62,-862 Q20,-870 -10,-864 Q-60,-862 -88,-830 Q-98,-810 -100,-780 Z" fill="${hc}" ${OL}/>`;
    o += `<path d="M-100,-800 Q-128,-760 -134,-690 Q-120,-700 -108,-740 Q-100,-770 -94,-780 Z M100,-800 Q128,-760 134,-690 Q120,-700 108,-740 Q100,-770 94,-780 Z" fill="${hc}" ${OL}/>`;
    o += `<path d="M-70,-878 Q-20,-902 40,-892 M-50,-862 Q0,-882 60,-874 M20,-900 Q60,-896 86,-866" fill="none" stroke="${hl}" stroke-width="5" stroke-linecap="round"/>`;
    return o;
  }
  // front hair: middle-parted fringe + locks framing the face
  o += `<path d="M-110,-770 Q-120,-904 -6,-914 Q114,-916 110,-770 Q104,-826 70,-850 Q34,-846 6,-872 Q-16,-846 -60,-850 Q-98,-826 -110,-770 Z" fill="${hc}" ${OL}/>`;
  o += `<path d="M-108,-790 Q-124,-720 -110,-650 Q-100,-712 -100,-776 Z" fill="${hc}" ${OL}/><path d="M108,-790 Q124,-720 110,-650 Q100,-712 100,-776 Z" fill="${hc}" ${OL}/>`;
  o += `<path d="M-70,-880 Q-40,-900 -10,-880 M20,-884 Q50,-900 80,-874 M6,-866 L4,-906" fill="none" stroke="#7a5536" stroke-width="5" stroke-linecap="round"/>`;
  return o;
}


/* ---------- Rohit-specific caricature head ----------
   round full face with soft cheeks, short neat hair with a small front
   quiff, full trimmed beard, warm smiling eyes, rounded nose. */
function rohitHead(p, s, skin) {
  const hc = p.hairColor, e = s.expr || 'normal', m = s.mouth || 'smile';
  const open = m === 'roar' ? (s.open == null ? 1 : s.open) : 0, ch = open * 50;
  let o = '';
  o += `<ellipse cx="-110" cy="-718" rx="18" ry="30" fill="${skin}" ${OL}/><ellipse cx="110" cy="-718" rx="18" ry="30" fill="${skin}" ${OL}/>`;
  o += `<path d="M-110,-760 Q-118,-668 -92,-626 Q-62,${-588 + ch} 0,${-578 + ch} Q62,${-588 + ch} 92,-626 Q118,-668 110,-760 Q102,-876 0,-880 Q-102,-876 -110,-760 Z" fill="${skin}" ${OL}/>`;
  // short faded sides
  o += `<path d="M-108,-790 Q-110,-750 -106,-724 L-98,-724 Q-98,-760 -94,-800 Z" fill="${hc}" opacity=".45"/><path d="M108,-790 Q110,-750 106,-724 L98,-724 Q98,-760 94,-800 Z" fill="${hc}" opacity=".45"/>`;
  // full trimmed beard
  o += `<path d="M-108,-728 Q-108,-640 -62,${-602 + ch} Q0,${-568 + ch} 62,${-602 + ch} Q108,-640 108,-728 L96,-720 Q90,-668 50,-652 Q0,-662 -50,-652 Q-90,-668 -96,-720 Z" fill="${hc}" opacity=".9" ${OL}/>`;
  // soft round cheeks
  if (!p.noBlush) o += `<ellipse cx="-66" cy="-684" rx="24" ry="14" fill="#ff7a6b" opacity=".35"/><ellipse cx="66" cy="-684" rx="24" ry="14" fill="#ff7a6b" opacity=".35"/>`;
  // mouth
  if (open > 0) {
    const bot = -640 + 90 * open;
    o += `<path d="M-46,-650 Q0,-662 46,-650 Q54,${f(bot - 22)} 0,${f(bot)} Q-54,${f(bot - 22)} -46,-650 Z" fill="#5a0f12" ${OL}/><path d="M-40,-650 Q0,-660 40,-650 L37,-638 Q0,-648 -37,-638 Z" fill="#fff"/>`;
  } else if (m === 'smile' || m === 'grin') {
    o += `<path d="M-46,-648 Q0,${m === 'grin' ? -600 : -614} 46,-648 Q0,-634 -46,-648 Z" fill="#fff" ${OL}/>`;
  } else if (m === 'side') {
    o += `<path d="M-24,-632 Q4,-640 30,-652" fill="none" stroke="${INK}" stroke-width="7" stroke-linecap="round"/>`;
  } else if (m === 'o') {
    o += `<ellipse cx="0" cy="-632" rx="13" ry="16" fill="#5a0f12" ${OL}/>`;
  } else {
    o += `<path d="M-26,-640 Q0,-632 26,-640" fill="none" stroke="${INK}" stroke-width="6" stroke-linecap="round"/>`;
  }
  o += `<path d="M-46,-660 Q-22,-676 0,-666 Q22,-676 46,-660 Q22,-656 0,-652 Q-22,-656 -46,-660 Z" fill="${hc}" ${OL}/>`;
  // rounded nose
  o += `<path d="M-4,-744 Q-10,-712 -20,-694 Q-24,-676 -8,-676 Q0,-672 8,-676 Q24,-676 20,-694 Q12,-712 8,-730" fill="${skin}" stroke="${INK}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>`;
  // eyes + brows
  [-1, 1].forEach(side => {
    const ex = side * 42, lk = clamp(s.look || 0, -1, 1) * 6;
    if (e === 'happy' || e === 'calm') {
      o += `<path d="M${ex - 18},-734 Q${ex},-752 ${ex + 18},-734" fill="none" stroke="${INK}" stroke-width="8" stroke-linecap="round"/>`;
      o += `<path d="M${ex - side * 26},-774 Q${ex},-786 ${ex + side * 24},-776" fill="none" stroke="${hc}" stroke-width="11" stroke-linecap="round"/>`;
    } else if (e === 'sad') {
      o += `<path d="M${ex - 18},-738 Q${ex},-752 ${ex + 18},-738 Q${ex},-726 ${ex - 18},-738 Z" fill="#fff" ${OL}/><circle cx="${ex}" cy="-738" r="7" fill="#2a170c"/>`;
      o += `<path d="M${ex + side * 26},-768 L${ex - side * 20},-788" stroke="${hc}" stroke-width="11" stroke-linecap="round"/>`;
    } else if (e === 'confused') {
      const up = side < 0;
      o += `<ellipse cx="${ex}" cy="-738" rx="18" ry="${up ? 18 : 9}" fill="#fff" ${OL}/><circle cx="${ex - 5}" cy="${up ? -744 : -739}" r="${up ? 7.5 : 5}" fill="#2a170c"/>`;
      o += `<path d="M${ex - side * 26},${up ? -796 : -768} Q${ex},${up ? -812 : -770} ${ex + side * 24},${up ? -794 : -764}" fill="none" stroke="${hc}" stroke-width="11" stroke-linecap="round"/>`;
    } else if (e === 'angry') {
      o += `<ellipse cx="${ex}" cy="-738" rx="18" ry="13" fill="#fff" ${OL}/><circle cx="${ex - side * 3}" cy="-738" r="6.5" fill="#2a170c"/>`;
      o += `<path d="M${ex + side * 28},-784 L${ex - side * 20},-754" stroke="${hc}" stroke-width="13" stroke-linecap="round"/>`;
    } else {
      o += `<ellipse cx="${ex}" cy="-738" rx="18" ry="16" fill="#fff" ${OL}/><circle cx="${ex + lk}" cy="-737" r="7.5" fill="#2a170c"/><circle cx="${ex + lk + 3}" cy="-740" r="2.5" fill="#fff"/>`;
      o += `<path d="M${ex - side * 26},-772 Q${ex},-782 ${ex + side * 24},-774" fill="none" stroke="${hc}" stroke-width="11" stroke-linecap="round"/>`;
    }
  });
  // short neat hair with a small quiff swept to screen-right
  o += `<path d="M-106,-786 Q-114,-878 -30,-900 Q40,-922 96,-890 Q114,-860 108,-786 Q98,-830 62,-846 Q24,-842 -6,-858 Q-44,-842 -76,-836 Q-98,-818 -106,-786 Z" fill="${hc}" ${OL}/>`;
  o += `<path d="M-40,-884 Q10,-910 70,-896 M-70,-860 Q-30,-886 20,-882" fill="none" stroke="#4a3a30" stroke-width="5" stroke-linecap="round"/>`;
  if (e === 'confused') o += txt(150, -880, '?', 110, '#ffd21f', { sw: .12 });
  return o;
}
/* Sachin Tendulkar: round boyish face, clean-shaven, small rounded nose, big smile.
   Hair by age: p.kid = big mop of curls; p.young (1989-99) = full curly crop; default (2011-13) = short neat crop;
   p.grey (today) = short salt-and-pepper hair, a touch receded. */
function sachinHead(p, s, skin) {
  const hc = p.hairColor, e = s.expr || 'normal', m = s.mouth || 'smile';
  const open = m === 'roar' ? (s.open == null ? 1 : s.open) : 0, ch = open * 50;
  let o = '';
  o += `<ellipse cx="-110" cy="-718" rx="18" ry="30" fill="${skin}" ${OL}/><ellipse cx="110" cy="-718" rx="18" ry="30" fill="${skin}" ${OL}/>`;
  o += `<path d="M-110,-760 Q-118,-668 -92,-626 Q-62,${-588 + ch} 0,${-578 + ch} Q62,${-588 + ch} 92,-626 Q118,-668 110,-760 Q102,-876 0,-880 Q-102,-876 -110,-760 Z" fill="${skin}" ${OL}/>`;
  // soft round cheeks
  if (p.kid) o += `<ellipse cx="-66" cy="-684" rx="24" ry="14" fill="#ff7a6b" opacity=".35"/><ellipse cx="66" cy="-684" rx="24" ry="14" fill="#ff7a6b" opacity=".35"/>`;
  // mouth
  if (open > 0) {
    const bot = -640 + 90 * open;
    o += `<path d="M-46,-650 Q0,-662 46,-650 Q54,${f(bot - 22)} 0,${f(bot)} Q-54,${f(bot - 22)} -46,-650 Z" fill="#5a0f12" ${OL}/><path d="M-40,-650 Q0,-660 40,-650 L37,-638 Q0,-648 -37,-638 Z" fill="#fff"/>`;
  } else if (m === 'smile' || m === 'grin') {
    o += `<path d="M-46,-648 Q0,${m === 'grin' ? -600 : -614} 46,-648 Q0,-634 -46,-648 Z" fill="#fff" ${OL}/>`;
  } else if (m === 'side') {
    o += `<path d="M-24,-632 Q4,-640 30,-652" fill="none" stroke="${INK}" stroke-width="7" stroke-linecap="round"/>`;
  } else if (m === 'o') {
    o += `<ellipse cx="0" cy="-632" rx="13" ry="16" fill="#5a0f12" ${OL}/>`;
  } else {
    o += `<path d="M-26,-640 Q0,-632 26,-640" fill="none" stroke="${INK}" stroke-width="6" stroke-linecap="round"/>`;
  }
  // small rounded nose
  o += `<g transform="translate(0,-700) scale(.78) translate(0,700)"><path d="M-4,-744 Q-10,-712 -20,-694 Q-24,-676 -8,-676 Q0,-672 8,-676 Q24,-676 20,-694 Q12,-712 8,-730" fill="${skin}" stroke="${INK}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></g>`;
  // eyes + brows
  [-1, 1].forEach(side => {
    const ex = side * 42, lk = clamp(s.look || 0, -1, 1) * 6;
    if (e === 'happy' || e === 'calm') {
      o += `<path d="M${ex - 18},-734 Q${ex},-752 ${ex + 18},-734" fill="none" stroke="${INK}" stroke-width="8" stroke-linecap="round"/>`;
      o += `<path d="M${ex - side * 26},-774 Q${ex},-786 ${ex + side * 24},-776" fill="none" stroke="${hc}" stroke-width="11" stroke-linecap="round"/>`;
    } else if (e === 'sad') {
      o += `<path d="M${ex - 18},-738 Q${ex},-752 ${ex + 18},-738 Q${ex},-726 ${ex - 18},-738 Z" fill="#fff" ${OL}/><circle cx="${ex}" cy="-738" r="7" fill="#2a170c"/>`;
      o += `<path d="M${ex + side * 26},-768 L${ex - side * 20},-788" stroke="${hc}" stroke-width="11" stroke-linecap="round"/>`;
    } else if (e === 'confused') {
      const up = side < 0;
      o += `<ellipse cx="${ex}" cy="-738" rx="18" ry="${up ? 18 : 9}" fill="#fff" ${OL}/><circle cx="${ex - 5}" cy="${up ? -744 : -739}" r="${up ? 7.5 : 5}" fill="#2a170c"/>`;
      o += `<path d="M${ex - side * 26},${up ? -796 : -768} Q${ex},${up ? -812 : -770} ${ex + side * 24},${up ? -794 : -764}" fill="none" stroke="${hc}" stroke-width="11" stroke-linecap="round"/>`;
    } else if (e === 'angry') {
      o += `<ellipse cx="${ex}" cy="-738" rx="18" ry="13" fill="#fff" ${OL}/><circle cx="${ex - side * 3}" cy="-738" r="6.5" fill="#2a170c"/>`;
      o += `<path d="M${ex + side * 28},-784 L${ex - side * 20},-754" stroke="${hc}" stroke-width="13" stroke-linecap="round"/>`;
    } else {
      o += `<ellipse cx="${ex}" cy="-738" rx="18" ry="16" fill="#fff" ${OL}/><circle cx="${ex + lk}" cy="-737" r="7.5" fill="#2a170c"/><circle cx="${ex + lk + 3}" cy="-740" r="2.5" fill="#fff"/>`;
      o += `<path d="M${ex - side * 26},-772 Q${ex},-782 ${ex + side * 24},-774" fill="none" stroke="${hc}" stroke-width="11" stroke-linecap="round"/>`;
    }
  });
  // hair by age
  const curls = (pts, r, col) => pts.map(([x, y], i) => `<circle cx="${x}" cy="${y}" r="${r + (i % 3) * 3}" fill="${col}" ${OL}/>`).join('');
  if (p.kid || p.young) {
    const big = p.kid ? 1.18 : 1.0, sc = (x, y) => [Math.round(x * big), Math.round(-760 + (y + 760) * big)];
    const back = [[-118, -760], [-112, -812], [-90, -860], [-56, -892], [-14, -906], [30, -902], [70, -884], [100, -848], [116, -800], [120, -756]].map(([x, y]) => sc(x, y));
    o = curls(back, 34, hc).replace(/stroke-width="[^"]*"/g, 'stroke-width="6"') + o;              // curls behind the ears/head
    const front = [[-92, -800], [-62, -838], [-26, -852], [12, -850], [48, -838], [80, -808], [-74, -872], [-36, -890], [6, -894], [46, -880], [82, -852]].map(([x, y]) => sc(x, y));
    o += curls(front, 28, hc);
    o += front.map(([x, y]) => `<path d="M${x - 10},${y + 2} q10,-14 20,0" fill="none" stroke="#4a3a30" stroke-width="4" stroke-linecap="round"/>`).join('');
  } else {
    const gc = p.grey ? '#8a8680' : hc;
    o += `<path d="M-108,-780 Q-116,-872 -30,-896 Q44,-914 100,-882 Q116,-852 108,-780 Q100,-820 70,-832 Q30,-${p.grey ? 822 : 836} -6,-842 Q-46,-834 -78,-826 Q-100,-812 -108,-780 Z" fill="${gc}" ${OL}/>`;
    o += `<path d="M-60,-872 q12,-10 24,0 M-20,-884 q12,-10 24,0 M20,-882 q12,-10 24,0 M56,-868 q12,-10 24,0" fill="none" stroke="${p.grey ? '#5a5650' : '#4a3a30'}" stroke-width="4" stroke-linecap="round"/>`;
    if (p.grey) o += `<path d="M-104,-776 Q-108,-740 -104,-720 M104,-776 Q108,-740 104,-720" stroke="#c9c4bc" stroke-width="10" stroke-linecap="round"/>`;
  }
  if (e === 'confused') o += txt(150, -880, '?', 110, '#ffd21f', { sw: .12 });
  return o;
}



/* ---------- Travis Head caricature ----------
   ginger-blond mullet, the famous thick moustache, sunburnt freckled
   cheeks, narrow cheeky blue eyes, big grin. */
function travBackHair(p, s) {
  const hc = p.hairColor;
  return `<path d="M-102,-800 Q-116,-906 0,-914 Q116,-906 102,-800 L100,-690 Q104,-632 124,-590 Q100,-598 90,-580 Q80,-600 66,-598 L-66,-598 Q-80,-600 -90,-580 Q-100,-598 -124,-590 Q-104,-632 -100,-690 Z" fill="${hc}" ${OL}/>
    <path d="M-104,-640 Q-110,-614 -118,-596 M104,-640 Q110,-614 118,-596" fill="none" stroke="#e8b070" stroke-width="6" stroke-linecap="round"/>`;
}
function travHead(p, s, skin) {
  const hc = p.hairColor, e = s.expr || 'smug', m = s.mouth || 'grin';
  const open = m === 'roar' ? (s.open == null ? 1 : s.open) : 0, ch = open * 50;
  let o = '';
  o += `<ellipse cx="-102" cy="-716" rx="17" ry="28" fill="${skin}" ${OL}/><ellipse cx="102" cy="-716" rx="17" ry="28" fill="${skin}" ${OL}/>`;
  o += `<path d="M-98,-772 Q-104,-680 -82,-628 Q-50,${-588 + ch} 0,${-580 + ch} Q50,${-588 + ch} 82,-628 Q104,-680 98,-772 Q94,-880 0,-886 Q-94,-880 -98,-772 Z" fill="${skin}" ${OL}/>`;
  // light stubble + sunburn + freckles
  o += `<path d="M-90,-700 Q-84,-630 -48,${-600 + ch} Q0,${-584 + ch} 48,${-600 + ch} Q84,-630 90,-700 L80,-690 Q72,-650 40,-640 Q0,-648 -40,-640 Q-72,-650 -80,-690 Z" fill="${hc}" opacity=".28"/>`;
  o += `<ellipse cx="-58" cy="-690" rx="26" ry="15" fill="#ff6b5b" opacity=".45"/><ellipse cx="58" cy="-690" rx="26" ry="15" fill="#ff6b5b" opacity=".45"/><ellipse cx="0" cy="-702" rx="16" ry="10" fill="#ff6b5b" opacity=".3"/>`;
  [[-66, -700], [-52, -688], [-70, -684], [60, -700], [50, -686], [68, -682], [-8, -716], [8, -714]].forEach(([x, y]) => o += `<circle cx="${x}" cy="${y}" r="2.6" fill="#b5653a" opacity=".7"/>`);
  // mouth
  if (open > 0) {
    const bot = -640 + 90 * open;
    o += `<path d="M-46,-650 Q0,-662 46,-650 Q54,${f(bot - 22)} 0,${f(bot)} Q-54,${f(bot - 22)} -46,-650 Z" fill="#5a0f12" ${OL}/><path d="M-40,-650 Q0,-660 40,-650 L37,-638 Q0,-648 -37,-638 Z" fill="#fff"/>`;
  } else if (m === 'grin' || m === 'smile') {
    o += `<path d="M-52,-646 Q0,${m === 'grin' ? -594 : -610} 52,-646 Q0,-632 -52,-646 Z" fill="#fff" ${OL}/>`;
  } else if (m === 'o') {
    o += `<ellipse cx="0" cy="-628" rx="14" ry="18" fill="#5a0f12" ${OL}/>`;
  } else if (m === 'frown') {
    o += `<path d="M-28,-626 Q0,-644 28,-626" fill="none" stroke="${INK}" stroke-width="7" stroke-linecap="round"/>`;
  } else {
    o += `<path d="M-26,-636 L26,-636" stroke="${INK}" stroke-width="6" stroke-linecap="round"/>`;
  }
  // THE moustache
  o += `<path d="M-64,-650 Q-34,-688 0,-670 Q34,-688 64,-650 Q70,-630 58,-622 Q34,-652 0,-648 Q-34,-652 -58,-622 Q-70,-630 -64,-650 Z" fill="${mixHex(hc, '#5a2a10', .35)}" ${OL}/>`;
  // nose
  o += `<path d="M-4,-746 L-14,-696 Q-10,-682 2,-684 Q14,-682 16,-694" fill="${skin}" stroke="${INK}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>`;
  // eyes + brows (light ginger)
  const bc = mixHex(hc, '#5a2a10', .2);
  [-1, 1].forEach(side => {
    const ex = side * 38, lk = clamp(s.look || 0, -1, 1) * 6;
    if (e === 'calm' || e === 'happy') {
      o += `<path d="M${ex - 18},-734 Q${ex},-750 ${ex + 18},-734" fill="none" stroke="${INK}" stroke-width="7" stroke-linecap="round"/>`;
    } else if (e === 'shocked') {
      o += `<ellipse cx="${ex}" cy="-740" rx="22" ry="26" fill="#fff" ${OL}/><circle cx="${ex}" cy="-740" r="7" fill="#3d7fd6"/><circle cx="${ex}" cy="-740" r="3.5" fill="${INK}"/>`;
      o += `<path d="M${ex - side * 24},-790 Q${ex},-806 ${ex + side * 24},-792" fill="none" stroke="${bc}" stroke-width="9" stroke-linecap="round"/>`;
      return;
    } else if (e === 'sad') {
      o += `<path d="M${ex - 20},-738 Q${ex},-752 ${ex + 20},-738 Q${ex},-728 ${ex - 20},-738 Z" fill="#fff" ${OL}/><circle cx="${ex}" cy="-738" r="7" fill="#3d7fd6"/>`;
      o += `<path d="M${ex + side * 26},-764 L${ex - side * 20},-782" stroke="${bc}" stroke-width="9" stroke-linecap="round"/>`;
      return;
    } else {   // smug: narrow cheeky eyes, one brow cocked
      o += `<path d="M${ex - 20},-738 Q${ex},-752 ${ex + 20},-738 Q${ex},-730 ${ex - 20},-738 Z" fill="#fff" ${OL}/><circle cx="${ex + lk}" cy="-739" r="6.5" fill="#3d7fd6"/><circle cx="${ex + lk}" cy="-739" r="3" fill="${INK}"/>`;
    }
    const cock = e === 'smug' && side > 0 ? -12 : 0;
    o += `<path d="M${ex - side * 24},${-768 + cock} Q${ex},${-778 + cock} ${ex + side * 24},${-770 + cock}" fill="none" stroke="${bc}" stroke-width="9" stroke-linecap="round"/>`;
  });
  // front hair: short textured top, brushed up and back
  o += `<path d="M-100,-786 Q-110,-892 -18,-908 Q72,-918 102,-862 Q110,-830 100,-786 Q90,-832 52,-846 Q12,-838 -28,-852 Q-72,-838 -100,-786 Z" fill="${hc}" ${OL}/>`;
  o += `<path d="M-60,-880 Q-20,-904 30,-900 M-30,-860 Q10,-884 70,-874" fill="none" stroke="#f0c48a" stroke-width="5" stroke-linecap="round"/>`;
  return o;
}


/* ---------- Chris Gayle caricature ----------
   tall, shaved head, neat goatee + thin moustache, dark shades,
   big laid-back grin, gold chain. */
function gayleLocs(p, s) {             // long twisted locks hanging behind the head
  const hc = p.hairColor, sw = Math.sin((s.t || 0) * 2.4) * 5;
  let o = '';
  for (let i = 0; i < 13; i++) {
    const x0 = -100 + i * 16.6, len = 300 + (i % 3) * 30 - Math.abs(i - 6) * 6, x1 = x0 * 1.35 + sw * (i % 2 ? 1 : -1);
    const d = `M${f(x0)},-860 Q${f(x0 * 1.25)},${f(-860 + len * .5)} ${f(x1)},${f(-860 + len)}`;
    o += `<path d="${d}" fill="none" stroke="${INK}" stroke-width="30" stroke-linecap="round"/><path d="${d}" fill="none" stroke="${hc}" stroke-width="20" stroke-linecap="round"/>`;
    o += `<path d="${d}" fill="none" stroke="#4a3426" stroke-width="20" stroke-linecap="round" stroke-dasharray="6 12"/>`;
  }
  return o;
}
function gayleHead(p, s, skin) {
  const hc = p.hairColor, m = s.mouth || 'grin', e = s.expr || 'shades';
  const open = m === 'roar' ? (s.open == null ? 1 : s.open) : 0, ch = open * 50;
  let o = '';
  o += `<ellipse cx="-100" cy="-724" rx="17" ry="28" fill="${skin}" ${OL}/><ellipse cx="100" cy="-724" rx="17" ry="28" fill="${skin}" ${OL}/>`;
  o += `<path d="M-96,-780 Q-102,-690 -84,-636 Q-56,${-584 + ch} 0,${-572 + ch} Q56,${-584 + ch} 84,-636 Q102,-690 96,-780 Q92,-900 0,-908 Q-92,-900 -96,-780 Z" fill="${skin}" ${OL}/>`;
  if (p.locs) {                          // hair gathered on top with lock roots, two locks falling in front of the ears
    o += `<path d="M-100,-770 Q-108,-912 0,-922 Q108,-912 100,-770 Q92,-830 50,-846 Q0,-836 -50,-846 Q-92,-830 -100,-770 Z" fill="${hc}" ${OL}/>`;
    for (let i = 0; i < 7; i++) { const x = -78 + i * 26; o += `<path d="M${x},-850 q8,-24 0,-52" fill="none" stroke="#4a3426" stroke-width="6" stroke-linecap="round" stroke-dasharray="5 7"/>`; }
    [-1, 1].forEach(sd => { const d = `M${sd * 96},-800 Q${sd * 116},-700 ${sd * 108},-600`;
      o += `<path d="${d}" fill="none" stroke="${INK}" stroke-width="28" stroke-linecap="round"/><path d="${d}" fill="none" stroke="${hc}" stroke-width="18" stroke-linecap="round"/><path d="${d}" fill="none" stroke="#4a3426" stroke-width="18" stroke-dasharray="6 12"/>`; });
  } else {
    o += `<ellipse cx="-30" cy="-872" rx="34" ry="14" fill="#ffffff" opacity=".22" transform="rotate(-16 -30 -872)"/>`;
    o += `<path d="M-94,-812 Q0,-846 94,-812" fill="none" stroke="${hc}" stroke-width="6" opacity=".35"/>`;
  }
  // goatee + thin moustache
  o += `<path d="M-30,${-616 + ch} Q0,${-590 + ch} 30,${-616 + ch} L24,${-572 + ch} Q0,${-556 + ch} -24,${-572 + ch} Z" fill="${hc}" ${OL}/>`;
  if (open > 0) {
    const bot = -640 + 90 * open;
    o += `<path d="M-48,-650 Q0,-662 48,-650 Q56,${f(bot - 22)} 0,${f(bot)} Q-56,${f(bot - 22)} -48,-650 Z" fill="#5a0f12" ${OL}/><path d="M-42,-650 Q0,-660 42,-650 L39,-638 Q0,-648 -39,-638 Z" fill="#fff"/>`;
  } else if (m === 'o') {
    o += `<ellipse cx="0" cy="-632" rx="22" ry="26" fill="#5a0f12" ${OL}/>`;
  } else if (m === 'flat') {
    o += `<path d="M-28,-640 L28,-640" stroke="${INK}" stroke-width="7" stroke-linecap="round"/>`;
  } else {
    o += `<path d="M-56,-652 Q0,-596 56,-652 Q0,-636 -56,-652 Z" fill="#fff" ${OL}/>`;
    o += `<path d="M-30,-640 L-30,-626 M0,-636 L0,-620 M30,-640 L30,-626" stroke="#ccc" stroke-width="3"/>`;
  }
  o += `<path d="M-40,-664 Q-18,-676 0,-668 Q18,-676 40,-664" fill="none" stroke="${hc}" stroke-width="8" stroke-linecap="round"/>`;
  o += `<path d="M-6,-740 Q-22,-690 -18,-680 Q0,-670 18,-680 Q22,-690 6,-740" fill="${skin}" stroke="${INK}" stroke-width="6" stroke-linejoin="round"/>`;
  // the shades
  if (e === 'shades' || e === 'normal') {
    o += `<path d="M-100,-762 L100,-762" stroke="${INK}" stroke-width="10"/>`;
    [-1, 1].forEach(sd => o += `<path d="M${sd * 8},-764 L${sd * 92},-764 Q${sd * 92},-712 ${sd * 54},-712 Q${sd * 10},-712 ${sd * 8},-764 Z" fill="#141420" stroke="${INK}" stroke-width="6"/><path d="M${sd * 26},-752 L${sd * 44},-736" stroke="#8fd8ff" stroke-width="6" stroke-linecap="round" opacity=".7"/>`);
  } else {   // shades pushed up, eyes visible (e.g. 'yawn')
    [-1, 1].forEach(sd => o += `<path d="M${sd * 22 - 18},-736 Q${sd * 22},-746 ${sd * 22 + 18},-736" fill="none" stroke="${INK}" stroke-width="7" stroke-linecap="round" transform="translate(${sd * 18},0)"/>`);
    o += `<path d="M-100,-830 L100,-830" stroke="${INK}" stroke-width="8"/>`;
    [-1, 1].forEach(sd => o += `<path d="M${sd * 8},-832 L${sd * 86},-832 Q${sd * 86},-796 ${sd * 52},-796 Q${sd * 10},-796 ${sd * 8},-832 Z" fill="#141420" stroke="${INK}" stroke-width="5"/>`);
  }
  return o;
}
/* ---------- AB de Villiers caricature ----------
   short neat light-brown hair with a small brushed-up fringe, light stubble,
   friendly wide smile, bright eyes, strong jaw. */
function abdHead(p, s, skin) {
  const hc = p.hairColor, e = s.expr || 'normal', m = s.mouth || 'grin';
  const open = m === 'roar' ? (s.open == null ? 1 : s.open) : 0, ch = open * 50;
  let o = '';
  o += `<ellipse cx="-100" cy="-718" rx="17" ry="28" fill="${skin}" ${OL}/><ellipse cx="100" cy="-718" rx="17" ry="28" fill="${skin}" ${OL}/>`;
  o += `<path d="M-96,-776 Q-102,-680 -86,-628 Q-62,${-588 + ch} 0,${-578 + ch} Q62,${-588 + ch} 86,-628 Q102,-680 96,-776 Q92,-878 0,-884 Q-92,-878 -96,-776 Z" fill="${skin}" ${OL}/>`;
  o += `<path d="M-90,-700 Q-84,-626 -50,${-598 + ch} Q0,${-582 + ch} 50,${-598 + ch} Q84,-626 90,-700 L80,-690 Q72,-648 40,-640 Q0,-648 -40,-640 Q-72,-648 -80,-690 Z" fill="${hc}" opacity=".5"/>`;
  if (open > 0) {
    const bot = -640 + 90 * open;
    o += `<path d="M-46,-650 Q0,-662 46,-650 Q54,${f(bot - 22)} 0,${f(bot)} Q-54,${f(bot - 22)} -46,-650 Z" fill="#5a0f12" ${OL}/><path d="M-40,-650 Q0,-660 40,-650 L37,-638 Q0,-648 -37,-638 Z" fill="#fff"/>`;
  } else if (m === 'o') o += `<ellipse cx="0" cy="-632" rx="13" ry="16" fill="#5a0f12" ${OL}/>`;
  else if (m === 'flat') o += `<path d="M-26,-640 L26,-640" stroke="${INK}" stroke-width="6" stroke-linecap="round"/>`;
  else o += `<path d="M-50,-652 Q0,-600 50,-652 Q0,-638 -50,-652 Z" fill="#fff" ${OL}/><path d="M-58,-660 Q-64,-648 -58,-638 M58,-660 Q64,-648 58,-638" stroke="${INK}" stroke-width="4" fill="none" stroke-linecap="round"/>`;
  o += `<path d="M-4,-744 L-14,-694 Q-8,-680 4,-682 Q14,-680 16,-692" fill="${skin}" stroke="${INK}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>`;
  [-1, 1].forEach(side => {
    const ex = side * 38, lk = clamp(s.look || 0, -1, 1) * 6;
    if (e === 'happy' || e === 'calm') o += `<path d="M${ex - 18},-736 Q${ex},-754 ${ex + 18},-736" fill="none" stroke="${INK}" stroke-width="7" stroke-linecap="round"/>`;
    else if (e === 'angry') o += `<ellipse cx="${ex}" cy="-738" rx="18" ry="13" fill="#fff" ${OL}/><circle cx="${ex - side * 3}" cy="-738" r="6.5" fill="#2e6b3a"/>`;
    else o += `<ellipse cx="${ex}" cy="-738" rx="19" ry="18" fill="#fff" ${OL}/><circle cx="${ex + lk}" cy="-737" r="8" fill="#2e6b3a"/><circle cx="${ex + lk}" cy="-737" r="4" fill="${INK}"/><circle cx="${ex + lk + 3}" cy="-741" r="2.5" fill="#fff"/>`;
    const tilt = e === 'angry' ? `M${ex + side * 26},-784 L${ex - side * 20},-756` : `M${ex - side * 26},-770 Q${ex},-782 ${ex + side * 24},-774`;
    o += `<path d="${tilt}" fill="none" stroke="${hc}" stroke-width="10" stroke-linecap="round"/>`;
  });
  // short neat hair: tight sides, small brushed-up fringe
  o += `<path d="M-98,-776 Q-106,-872 -20,-896 Q60,-910 98,-866 Q106,-830 98,-776 Q90,-826 54,-840 Q30,-850 10,-868 Q-6,-850 -40,-850 Q-84,-830 -98,-776 Z" fill="${hc}" ${OL}/>`;
  o += `<path d="M-20,-880 Q10,-902 50,-892 M-60,-856 Q-30,-876 6,-872" fill="none" stroke="${mixHex(hc, '#ffffff', .35)}" stroke-width="5" stroke-linecap="round"/>`;
  return o;
}


/* ---------- Jasprit Bumrah caricature ----------
   slim oval face, short neat hair brushed up and to the side, clean-shaven with
   faint stubble, big bright eyes, thin brows, wide boyish toothy grin. */
function bumrahHead(p, s, skin) {
  const hc = p.hairColor, e = s.expr || 'normal', m = s.mouth || 'grin';
  const open = m === 'roar' ? (s.open == null ? 1 : s.open) : 0, ch = open * 55;
  let o = '';
  o += `<ellipse cx="-94" cy="-720" rx="16" ry="28" fill="${skin}" ${OL}/><ellipse cx="94" cy="-720" rx="16" ry="28" fill="${skin}" ${OL}/>`;
  o += `<path d="M-88,-780 Q-96,-690 -78,-636 Q-50,${-584 + ch} 0,${-574 + ch} Q50,${-584 + ch} 78,-636 Q96,-690 88,-780 Q84,-884 0,-890 Q-84,-884 -88,-780 Z" fill="${skin}" ${OL}/>`;
  o += `<path d="M-80,-690 Q-74,-628 -44,${-596 + ch} Q0,${-580 + ch} 44,${-596 + ch} Q74,-628 80,-690 L72,-682 Q66,-646 36,-638 Q0,-646 -36,-638 Q-66,-646 -72,-682 Z" fill="${hc}" opacity=".18"/>`;
  if (open > 0) {
    const bot = -642 + 92 * open;
    o += `<path d="M-46,-652 Q0,-664 46,-652 Q54,${f(bot - 22)} 0,${f(bot)} Q-54,${f(bot - 22)} -46,-652 Z" fill="#5a0f12" ${OL}/><path d="M-40,-652 Q0,-662 40,-652 L37,-640 Q0,-650 -37,-640 Z" fill="#fff"/>`;
  } else if (m === 'wobble') {
    let d = 'M-40,-636'; for (let i = 1; i <= 8; i++) d += ` L${-40 + i * 10},${f(-636 + (i % 2 ? -8 : 6) + Math.sin((s.t || 0) * 40 + i) * 2)}`;
    o += `<path d="${d}" fill="none" stroke="${INK}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>`;
  } else if (m === 'o') o += `<ellipse cx="0" cy="-632" rx="14" ry="18" fill="#5a0f12" ${OL}/>`;
  else if (m === 'flat' || m === 'tight') o += `<path d="M-26,-638 Q0,-634 26,-638" fill="none" stroke="${INK}" stroke-width="6" stroke-linecap="round"/>`;
  else { o += `<path d="M-54,-652 Q0,-592 54,-652 Q0,-636 -54,-652 Z" fill="#fff" ${OL}/>`; o += `<path d="M-30,-646 L-30,-630 M-10,-643 L-10,-624 M10,-643 L10,-624 M30,-646 L30,-630" stroke="#ccc" stroke-width="3"/>`; }
  o += `<path d="M-4,-742 L-14,-694 Q-8,-680 4,-682 Q14,-680 16,-692" fill="${skin}" stroke="${INK}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>`;
  [-1, 1].forEach(side => {
    const ex = side * 36, lk = clamp(s.look || 0, -1, 1) * 6;
    if (e === 'scared') {
      const jit = Math.sin((s.t || 0) * 70 + side) * 3;
      o += `<ellipse cx="${ex}" cy="-738" rx="26" ry="32" fill="#fff" ${OL}/><circle cx="${f(ex + jit)}" cy="-736" r="5" fill="${INK}"/>`;
      o += `<path d="M${ex - side * 26},-786 Q${ex},-804 ${ex + side * 26},-798" fill="none" stroke="${hc}" stroke-width="8" stroke-linecap="round"/>`;
      return;
    }
    if (e === 'happy' || e === 'calm') o += `<path d="M${ex - 18},-736 Q${ex},-754 ${ex + 18},-736" fill="none" stroke="${INK}" stroke-width="7" stroke-linecap="round"/>`;
    else if (e === 'angry' || e === 'focus') o += `<ellipse cx="${ex}" cy="-738" rx="19" ry="14" fill="#fff" ${OL}/><circle cx="${ex - side * 2}" cy="-738" r="7.5" fill="#2a170c"/>`;
    else o += `<ellipse cx="${ex}" cy="-738" rx="21" ry="22" fill="#fff" ${OL}/><circle cx="${ex + lk}" cy="-736" r="9" fill="#2a170c"/><circle cx="${ex + lk + 3}" cy="-740" r="3" fill="#fff"/>`;
    const br = (e === 'angry' || e === 'focus') ? `M${ex + side * 24},-778 L${ex - side * 18},-758` : `M${ex - side * 24},-772 Q${ex},-784 ${ex + side * 22},-776`;
    o += `<path d="${br}" fill="none" stroke="${hc}" stroke-width="8" stroke-linecap="round"/>`;
  });
  // short neat hair, brushed up and to the side
  o += `<path d="M-90,-776 Q-98,-880 -10,-902 Q74,-914 94,-854 Q98,-820 90,-776 Q84,-824 50,-838 Q16,-844 -14,-862 Q-40,-842 -66,-838 Q-86,-820 -90,-776 Z" fill="${hc}" ${OL}/>`;
  o += `<path d="M-30,-884 Q20,-904 70,-880 M-60,-852 Q-20,-876 30,-870" fill="none" stroke="#3a3430" stroke-width="5" stroke-linecap="round"/>`;
  return o;
}

/* ---------- hands (palm + fingers + thumb) and shoes ---------- */
// type: relax | open | fist | grip.  Drawn with the palm centre at (x,y), fingers along angle `ang` (deg, 0 = pointing down).
function handSvg(x, y, ang, type, fill, k, glove, keeper, accent, thumbSide) {
  const ts = thumbSide || 1;
  const fw = glove ? 12 : 10, sw = 5;
  const ol = `stroke="${INK}" stroke-width="${sw}" stroke-linejoin="round"`;
  let o = '';
  if (keeper) k *= 1.3;
  if (type === 'fist' || type === 'grip') {
    o += `<rect x="-24" y="-22" width="48" height="46" rx="17" fill="${fill}" ${ol}/>`;
    o += `<path d="M-20,20 Q-14,30 -8,20 Q-2,30 4,20 Q10,30 16,20 Q22,28 24,14" fill="${fill}" ${ol}/>`;
    o += `<path d="M-10,4 L-10,20 M2,4 L2,20 M14,4 L14,20" stroke="${INK}" stroke-width="3.5" stroke-linecap="round"/>`;
    o += type === 'grip'
      ? `<rect x="${ts > 0 ? -30 : 6}" y="-14" width="24" height="14" rx="7" fill="${fill}" ${ol} transform="rotate(${ts * 25} ${ts > 0 ? -18 : 18} -7)"/>`
      : `<rect x="-22" y="-2" width="30" height="13" rx="6.5" fill="${fill}" ${ol} transform="${ts < 0 ? 'scale(-1,1)' : ''}"/>`;
  } else {
    const open = type === 'open';
    const len = open ? 40 : 26;
    [-16, -6, 4, 14].forEach((fx, i) => {
      const rot = open ? (i - 1.5) * 9 : 0, l = len - (i === 3 ? 8 : i === 0 ? 4 : 0);
      o += `<rect x="${fx - fw / 2}" y="8" width="${fw}" height="${l}" rx="${fw / 2}" fill="${fill}" ${ol} transform="rotate(${rot} ${fx} 10)"/>`;
      if (glove) o += `<path d="M${fx - fw / 2 + 2},${18 + l / 3} L${fx + fw / 2 - 2},${18 + l / 3}" stroke="#c9c9c9" stroke-width="3" transform="rotate(${rot} ${fx} 10)"/>`;
    });
    o += `<rect x="-24" y="-22" width="48" height="40" rx="16" fill="${fill}" ${ol}/>`;
    o += `<rect x="${ts > 0 ? -34 : 22}" y="-10" width="12" height="${open ? 34 : 26}" rx="6" fill="${fill}" ${ol} transform="rotate(${ts * (open ? -48 : -28)} ${ts > 0 ? -26 : 26} -8)"/>`;
    if (keeper) o += `<path d="M${ts > 0 ? -28 : 28},4 Q${ts > 0 ? -20 : 20},12 -16,10" fill="none" stroke="#c0392b" stroke-width="6"/>`;
  }
  if (glove) o += `<rect x="-26" y="-30" width="52" height="14" rx="6" fill="${accent || '#c0392b'}" ${ol}/>`;
  return `<g transform="translate(${f(x)},${f(y)}) rotate(${f(ang)}) scale(${f(k * 100) / 100})">${o}</g>`;
}
function shoeSvg(cx, side, accent) {   // side: -1 = toe points left, 1 = right
  return `<g transform="translate(${cx},-12) scale(${side * 1.12},1.12)">
    <path d="M-38,0 L62,0 Q68,8 58,13 L-34,13 Q-42,6 -38,0 Z" fill="#d4d4d8" ${OL}/>
    <path d="M-36,-2 Q-42,-38 -16,-44 L12,-42 Q40,-38 58,-20 Q68,-10 62,0 L-36,0 Z" fill="#f7f7f7" ${OL}/>
    <path d="M38,-34 Q58,-24 62,-4" fill="none" stroke="#e2e2e6" stroke-width="10" stroke-linecap="round"/>
    <path d="M-28,-14 L44,-14" stroke="${accent}" stroke-width="8" stroke-linecap="round"/>
    <path d="M-10,-40 L0,-30 M2,-41 L12,-31 M14,-39 L22,-30" stroke="${INK}" stroke-width="4" stroke-linecap="round"/></g>`;
}

/* ---------- character rig ---------- */
function headPath(w, chin) {
  const x = v => f(v * w);
  return `M${x(-100)},-760 Q${x(-110)},-650 ${x(-62)},${-602 + chin} Q0,${-568 + chin} ${x(62)},${-602 + chin}
          Q${x(110)},-650 ${x(100)},-760 Q${x(96)},-866 0,-868 Q${x(-96)},-866 ${x(-100)},-760 Z`;
}
function hair(p) {
  const w = p.headW, c = p.hairColor, x = v => f(v * w);
  if (p.hairStyle === 'undercut') {   // short faded sides + tall swept quiff
    return `<path d="M${x(-104)},-735 Q${x(-110)},-850 0,-866 Q${x(110)},-850 ${x(104)},-735 Q${x(96)},-800 ${x(60)},-815 L${x(-60)},-815 Q${x(-96)},-800 ${x(-104)},-735 Z" fill="${c}" opacity=".5"/>
      <path d="M${x(-78)},-812 Q${x(-90)},-900 ${x(-30)},-930 Q${x(30)},-972 ${x(102)},-934 Q${x(70)},-924 ${x(84)},-892 Q${x(92)},-840 ${x(76)},-812 Q${x(10)},-826 ${x(-78)},-812 Z" fill="${c}" ${OL}/>
      <path d="M${x(-30)},-912 Q${x(30)},-952 ${x(84)},-930" fill="none" stroke="#ffffff55" stroke-width="7" stroke-linecap="round"/>`;
  }
  if (p.hairStyle === 'shaggy') {     // medium messy hair with side locks
    return `<path d="M${x(-112)},-690 L${x(-120)},-770 Q${x(-124)},-890 0,-900 Q${x(124)},-890 ${x(120)},-770 L${x(112)},-690 L${x(98)},-740 L${x(92)},-700 Q${x(92)},-790 ${x(40)},-812 Q${x(0)},-790 ${x(-50)},-818 Q${x(-92)},-790 ${x(-92)},-700 L${x(-98)},-740 Z" fill="${c}" ${OL}/>
      <path d="M${x(-40)},-880 Q${x(0)},-900 ${x(50)},-878" fill="none" stroke="#ffffff40" stroke-width="7" stroke-linecap="round"/>`;
  }
  if (p.hairStyle === 'bun') {          // middle-parted hair pulled back into a bun
    return `<circle cx="0" cy="-930" r="52" fill="${c}" ${OL}/>
      <path d="M${x(-104)},-700 Q${x(-114)},-880 0,-892 Q${x(114)},-880 ${x(104)},-700 Q${x(96)},-800 ${x(40)},-836 Q8,-840 0,-866 Q-8,-840 ${x(-40)},-836 Q${x(-96)},-800 ${x(-104)},-700 Z" fill="${c}" ${OL}/>
      <path d="M0,-866 L0,-888" stroke="#5a4636" stroke-width="4"/>`;
  }
  if (p.hairStyle === 'baldsides') {   // auctioneer: shiny top, grey side tufts
    return `<path d="M${x(-108)},-700 Q${x(-122)},-770 ${x(-96)},-806 Q${x(-84)},-760 ${x(-94)},-700 Z" fill="${c}" ${OL}/><path d="M${x(108)},-700 Q${x(122)},-770 ${x(96)},-806 Q${x(84)},-760 ${x(94)},-700 Z" fill="${c}" ${OL}/>
      <ellipse cx="${x(-36)}" cy="-842" rx="30" ry="12" fill="#ffffff" opacity=".55" transform="rotate(-18 ${x(-36)} -842)"/>`;
  }
  if (p.hairStyle === 'umphat') {
    return `<path d="M${x(-96)},-800 Q${x(-100)},-900 0,-904 Q${x(100)},-900 ${x(96)},-800 Z" fill="#f4f4f4" ${OL}/>
      <ellipse cx="0" cy="-800" rx="${x(158)}" ry="28" fill="#f4f4f4" ${OL}/><path d="M${x(-96)},-818 Q0,-834 ${x(96)},-818" stroke="#222" stroke-width="10" fill="none"/>`;
  }
  if (p.hairStyle === 'helmet') {
    return `<path d="M${x(-112)},-720 Q${x(-118)},-900 0,-906 Q${x(118)},-900 ${x(112)},-720 Z" fill="${c}" ${OL}/>
      <path d="M${x(-114)},-740 Q0,-770 ${x(114)},-740" fill="none" stroke="${INK}" stroke-width="10"/>
      <path d="M${x(-90)},-700 L${x(90)},-700 M${x(-90)},-660 L${x(90)},-660 M${x(-90)},-620 L${x(90)},-620 M${x(-50)},-740 L${x(-50)},-600 M0,-740 L0,-596 M${x(50)},-740 L${x(50)},-600" stroke="#9aa3ad" stroke-width="7" stroke-linecap="round"/>`;
  }
  return '';
}
function eyes(p, s) {
  const w = p.headW, e = s.expr || 'normal', lk = clamp(s.look || 0, -1, 1) * 10;
  let o = '';
  [-1, 1].forEach(side => {
    const ex = side * 40 * w;
    if (e === 'scared') {      // huge eyes, tiny shaking pupils
      const jit = Math.sin((s.t || 0) * 70 + side) * 3;
      o += `<ellipse cx="${f(ex)}" cy="-738" rx="30" ry="36" fill="#fff" ${OL}/><circle cx="${f(ex + jit)}" cy="-736" r="5" fill="${INK}"/>`;
      o += `<path d="M${f(ex - side * 30)},-786 Q${f(ex)},-806 ${f(ex + side * 30)},-800" fill="none" stroke="${p.hairColor}" stroke-width="10" stroke-linecap="round"/>`;
    } else if (e === 'calm') {        // closed, blissful
      o += `<path d="M${f(ex - 24)},-730 Q${f(ex)},-752 ${f(ex + 24)},-730" fill="none" stroke="${INK}" stroke-width="8" stroke-linecap="round"/>`;
      o += `<path d="M${f(ex - side * 26)},-782 Q${f(ex)},-798 ${f(ex + side * 26)},-786" fill="none" stroke="${p.hairColor}" stroke-width="10" stroke-linecap="round"/>`;
    } else if (e === 'sleepy') { // half-lidded, unbothered
      o += `<ellipse cx="${f(ex)}" cy="-732" rx="25" ry="22" fill="#fff" ${OL}/><circle cx="${f(ex + lk)}" cy="-726" r="9" fill="${INK}"/>`;
      o += `<path d="M${f(ex - 28)},-734 Q${f(ex)},-760 ${f(ex + 28)},-734 L${f(ex + 28)},-756 L${f(ex - 28)},-756 Z" fill="${s.skin}"/>`;
      o += `<path d="M${f(ex - 27)},-734 Q${f(ex)},-740 ${f(ex + 27)},-734" fill="none" stroke="${INK}" stroke-width="7" stroke-linecap="round"/>`;
      o += `<path d="M${f(ex - side * 28)},-776 L${f(ex + side * 28)},-776" stroke="${p.hairColor}" stroke-width="10" stroke-linecap="round"/>`;
    } else if (e === 'angry') {
      o += `<ellipse cx="${f(ex)}" cy="-732" rx="24" ry="19" fill="#fff" ${OL}/><circle cx="${f(ex - side * 4)}" cy="-730" r="7" fill="${INK}"/>`;
      o += `<path d="M${f(ex - side * 36)},-800 L${f(ex + side * 22)},-752" stroke="${p.hairColor}" stroke-width="15" stroke-linecap="round"/>`;
    } else if (e === 'twitch') {
      const big = side > 0;
      o += `<ellipse cx="${f(ex)}" cy="-734" rx="${big ? 30 : 22}" ry="${big ? 34 : 9}" fill="#fff" ${OL}/><circle cx="${f(ex)}" cy="-734" r="${big ? 6 : 4}" fill="${INK}"/>`;
      o += `<path d="M${f(ex - side * 30)},${big ? -800 : -770} L${f(ex + side * 26)},${big ? -790 : -758}" stroke="${p.hairColor}" stroke-width="12" stroke-linecap="round"/>`;
    } else {
      o += `<ellipse cx="${f(ex)}" cy="-736" rx="25" ry="29" fill="#fff" ${OL}/><circle cx="${f(ex + lk)}" cy="-732" r="10" fill="${INK}"/><circle cx="${f(ex + lk + 4)}" cy="-737" r="3" fill="#fff"/>`;
      o += `<path d="M${f(ex - side * 30)},-782 Q${f(ex)},-798 ${f(ex + side * 30)},-784" fill="none" stroke="${p.hairColor}" stroke-width="11" stroke-linecap="round"/>`;
    }
  });
  return o;
}
function mouth(p, s, chin) {
  const m = s.mouth || 'smile';
  if (m === 'wobble') {
    let d = 'M-40,-636'; for (let i = 1; i <= 8; i++) d += ` L${-40 + i * 10},${f(-636 + (i % 2 ? -8 : 6) + Math.sin((s.t || 0) * 40 + i) * 2)}`;
    return `<path d="${d}" fill="none" stroke="${INK}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>`;
  }
  if (m === 'roar') {
    const open = s.open == null ? 1 : s.open;
    const bot = -630 + 110 * open;
    return `<path d="M-62,-662 Q0,-684 62,-662 Q76,${f(bot - 30)} 0,${f(bot)} Q-76,${f(bot - 30)} -62,-662 Z" fill="#5a0f12" ${OL}/>
      <path d="M-54,-664 Q0,-682 54,-664 L50,-646 Q0,-660 -50,-646 Z" fill="#fff"/>
      <ellipse cx="0" cy="${f(bot - 22)}" rx="34" ry="${f(14 * open + 4)}" fill="#ff6b7a"/>`;
  }
  if (m === 'grin') return `<path d="M-52,-650 Q0,-596 52,-650 Q0,-636 -52,-650 Z" fill="#fff" ${OL}/>`;
  if (m === 'flat') return `<path d="M-28,-640 L28,-640" stroke="${INK}" stroke-width="7" stroke-linecap="round"/>`;
  if (m === 'tight') return `<path d="M-34,-636 Q-10,-646 0,-638 Q10,-648 34,-636" fill="none" stroke="${INK}" stroke-width="7" stroke-linecap="round"/>`;
  if (m === 'o') return `<ellipse cx="0" cy="-630" rx="14" ry="18" fill="#5a0f12" ${OL}/>`;
  return `<path d="M-32,-642 Q0,-618 32,-642" fill="none" stroke="${INK}" stroke-width="7" stroke-linecap="round"/>`;
}
function face(p, s, skin) {
  const w = p.headW, chin = (p.chin || 0) + (s.mouth === 'roar' ? 55 * (s.open == null ? 1 : s.open) : 0);
  let o = eyes(p, { ...s, skin });
  o += `<path d="M-4,-724 Q-24,-678 -10,-668 Q6,-660 22,-670" fill="${skin}" stroke="${INK}" stroke-width="6" stroke-linecap="round"/>`;
  o += `<ellipse cx="${f(-64 * w)}" cy="-680" rx="18" ry="10" fill="#ff4b4b" opacity="${f(.3 + (s.rage || 0) * .5)}"/><ellipse cx="${f(64 * w)}" cy="-680" rx="18" ry="10" fill="#ff4b4b" opacity="${f(.3 + (s.rage || 0) * .5)}"/>`;
  if (p.beard) {
    const op = p.beard === 'stubble' ? .5 : 1;
    o += `<path d="M${f(-100*w)},-722 Q${f(-104*w)},-616 ${f(-54*w)},${-594 + chin} Q0,${-560 + chin} ${f(54*w)},${-594 + chin} Q${f(104*w)},-616 ${f(100*w)},-722 L${f(84*w)},-708 Q${f(76*w)},-660 ${f(46*w)},-652 Q0,-664 ${f(-46*w)},-652 Q${f(-76*w)},-660 ${f(-84*w)},-708 Z" fill="${p.hairColor}" opacity="${op}" ${OL}/>`;
  }
  o += mouth(p, s, chin);
  if (p.moustache) o += `<path d="M-52,${s.mouth === 'roar' ? -672 : -652} Q-22,-676 0,-660 Q22,-676 52,${s.mouth === 'roar' ? -672 : -652} Q22,-654 0,-648 Q-22,-654 -52,${s.mouth === 'roar' ? -672 : -652} Z" fill="${p.hairColor}" ${OL}/>`;
  return o;
}
function player(p, s) {
  s = { ...s };
  if (FX.blink && !s.noBlink) {           // natural blinking (v2 style)
    const ph = ((s.t || 0) + (p.num || 0) * .37) % 3.4;
    const open = ['normal', 'sleepy', 'focus', undefined].includes(s.expr);
    if (open && ph < .11) s.expr = p.dhoni ? 'happy' : 'calm';
  }
  if (s.talk) s.mouth = Math.floor((s.t || 0) * 9) % 2 ? 'o' : (s.mouth || 'smile');
  const pose = s.pose || 'rest';
  const rage = s.rage || 0;
  const skin = mixHex(p.skin, '#e2402c', rage * .55);
  const j = p.jersey, j2 = p.jersey2;
  const bob = Math.sin((s.t || 0) * 4) * 4 + (rage ? Math.sin((s.t || 0) * 60) * 5 * rage : 0);
  let o = `<ellipse cx="0" cy="-4" rx="120" ry="18" fill="#000" opacity=".18"/>`;
  if (s.stance) {                        // side-on batting stance: knees bent, wide base, pads on
    const pad = p.pads !== false, sc = s.scoopKneel || 0, M = p.lefty ? 1 : -1;
    const legs = sc > 0
      ? [[[-40, lerp(-300, -170, sc)], [lerp(-110, -150, sc), lerp(-175, -150, sc)], [lerp(-130, -170, sc), -14]],
         [[40, lerp(-300, -170, sc)], [lerp(80, 60, sc), lerp(-165, -28, sc)], [lerp(100, 210, sc), -14]]]
      : (s.step ? (k => [[[-40, -300], [lerp(-112, -200, k), lerp(-172, -150, k)], [lerp(-132, -262, k), -14]],
                          [[40, -300], [lerp(84, 120, k), lerp(-166, -112, k)], [lerp(102, 196, k), lerp(-14, -6, k)]]])(easeOut(s.step))
                  : [[[-40, -300], [-122, -158], [-152, -14]], [[40, -300], [100, -150], [126, -14]]]);
    legs.forEach(L => L.forEach(pt => pt[0] *= M));
    legs.forEach(([hip, knee, foot], i) => {
      o += limb([hip, knee], 60, p.trousers);
      o += limb([[lerp(hip[0], knee[0], .82), lerp(hip[1], knee[1], .82)], knee, [foot[0], foot[1] - 26]], pad ? 58 : 46, pad ? '#fbfbfb' : p.trousers);
      if (pad) o += `<path d="M${f(knee[0] - 16)},${f(knee[1] + 10)} L${f(foot[0] - 16)},${f(foot[1] - 40)} M${f(knee[0] + 4)},${f(knee[1] + 12)} L${f(foot[0] + 4)},${f(foot[1] - 40)}" stroke="#d6d6d6" stroke-width="4"/>`;
      o += `<g transform="translate(${f(foot[0])},${f(foot[1] + 2)}) scale(.95)">${shoeSvg(0, (i ? 1 : -1) * M, j2).replace('translate(0,-12)', 'translate(0,0)')}</g>`;
    });
  } else if (s.kneel) {
    o += `<path d="M-84,-140 L84,-140 L96,-16 Q60,0 4,-16 Q-60,0 -96,-16 Z" fill="${p.trousers}" ${OL}/><ellipse cx="-50" cy="-16" rx="46" ry="18" fill="${p.trousers}" ${OL}/><ellipse cx="50" cy="-16" rx="46" ry="18" fill="${p.trousers}" ${OL}/>`;
  } else if (s.stride != null) {
    const ph = s.stride;
    [[-1, Math.max(0, Math.sin(ph))], [1, Math.max(0, -Math.sin(ph))]].forEach(([sd, lift]) => {
      const hip = [sd * 40, -300], foot = [sd * 52, -14 - lift * 120], knee = [sd * 52 + sd * 12 * lift, -160 - lift * 60];
      o += limb([hip, knee, [foot[0], foot[1] - 20]], 56, p.trousers);
      o += `<g transform="translate(${f(foot[0])},${f(foot[1] + 2)}) scale(.95)">${shoeSvg(0, sd, j2).replace('translate(0,-12)', 'translate(0,0)')}</g>`;
    });
  } else {
  if (p.pads) {
    [-68, 12].forEach(px => {
      o += `<rect x="${px}" y="-252" width="56" height="232" rx="22" fill="#fbfbfb" ${OL}/>`;
      for (let k = 1; k <= 3; k++) o += `<line x1="${px + k * 14}" y1="-238" x2="${px + k * 14}" y2="-34" stroke="#d6d6d6" stroke-width="4"/>`;
    });
  } else {
    o += `<path d="M-72,-300 L-6,-300 L-10,-28 L-70,-28 Z" fill="${p.trousers}" ${OL}/><path d="M72,-300 L6,-300 L10,-28 L70,-28 Z" fill="${p.trousers}" ${OL}/>`;
  }
  o += shoeSvg(-40, -1, j2) + shoeSvg(40, 1, j2);
  }
  const MH = p.lefty ? 1 : -1;
  o += `<g transform="translate(${f(-70 * MH * easeOut(s.step || 0))},${f(bob + (s.kneel ? 250 : 0) + (s.stance ? 64 + 130 * (s.scoopKneel || 0) + 80 * easeOut(s.step || 0) : 0))}) rotate(${f(-9 * MH * easeOut(s.step || 0))} 0 -300)">`;
  o += `<path d="M-74,-386 L74,-386 L72,${p.pads ? -240 : -280} L6,${p.pads ? -240 : -280} L0,-330 L-6,${p.pads ? -240 : -280} L-72,${p.pads ? -240 : -280} Z" fill="${p.trousers}" ${OL}/>`;
  const sh = { l: [-90, -548], r: [90, -548] };
  const POSE_HAND = { pin: 'grip', sit: 'relax', reach: 'open', shrug: 'open', open: 'open', bumrah: 'open', bat: 'grip', bowl: 'open', lean: 'grip', clap: 'open', touch: 'open', stickchai: 'grip', flex: 'fist', finger: 'fist', celebrate: 'grip', trophy: 'grip', trophy2: 'grip', hug: 'grip', heli: 'grip', swing: 'grip',
                      wave: 'open', face: 'open', scratch: 'open', keeper: 'open', stump: 'open', rest: 'relax', chai: 'relax', thumb: 'relax', paddle: 'relax', hammer: 'relax' };
  let lastArm = null;
  const hand = (x, y, r = 28, type) => {
    let ang = 0;
    if (lastArm) { const [b, c] = lastArm; if (Math.hypot(x - c[0], y - c[1]) < 70) ang = Math.atan2(c[1] - b[1], c[0] - b[0]) * 180 / Math.PI - 90; }
    const ty = type || (pose === 'rest' && s.bat && x > 0 ? 'grip' : POSE_HAND[pose] || 'relax');
    const glove = !!(p.pads || p.keeper);
    return handSvg(x, y, ang, ty, glove ? '#fbfbfb' : skin, r / 28 * 1.3, glove, p.keeper, j2, x < 0 ? 1 : -1);
  };
  const tattoo = (b, c) => { const at = k => [lerp(b[0], c[0], k), lerp(b[1], c[1], k)], ang = Math.atan2(c[1] - b[1], c[0] - b[0]) * 180 / Math.PI;
    let tt = `<path d="M${f(at(.08)[0])},${f(at(.08)[1])} L${f(at(.9)[0])},${f(at(.9)[1])}" stroke="#2c2a3a" stroke-width="3" opacity=".55"/>`;
    [[.2, 'c'], [.42, 'w'], [.62, 'c'], [.8, 'l']].forEach(([k, m]) => { const [x, y] = at(k);
      tt += `<g transform="translate(${f(x)},${f(y)}) rotate(${f(ang)})" opacity=".72">` + (m === 'c' ? `<circle r="7" fill="none" stroke="#2c2a3a" stroke-width="2.6"/><circle r="2" fill="#2c2a3a"/>`
        : m === 'w' ? `<path d="M-10,-4 L-5,4 L0,-4 L5,4 L10,-4" fill="none" stroke="#2c2a3a" stroke-width="2.6"/>` : `<path d="M-9,0 L9,0 M0,-8 L0,8" stroke="#2c2a3a" stroke-width="2.6"/>`) + `</g>`; });
    return tt; };
  const hSleeve = (b, c) => { const at = k => [lerp(b[0], c[0], k), lerp(b[1], c[1], k)], r = rng(Math.round(b[0] * 7 + c[1]));
    let o2 = `<path d="M${f(at(.05)[0])},${f(at(.05)[1])} L${f(at(.82)[0])},${f(at(.82)[1])}" stroke="#2a2232" stroke-width="22" stroke-linecap="round" opacity=".22"/>`;
    for (let i = 0; i < 9; i++) { const [x, y] = at(.1 + i * .08); o2 += `<path d="M${f(x - 9 + r() * 4)},${f(y - 4)} q${f(6 + r() * 6)},${f(-6 + r() * 12)} ${f(14 + r() * 4)},${f(r() * 8 - 4)}" fill="none" stroke="#2a2232" stroke-width="2.4" opacity=".55"/>`; }
    return o2; };
  const watch = (b, c) => { const k = .9, x = lerp(b[0], c[0], k), y = lerp(b[1], c[1], k), ang = Math.atan2(c[1] - b[1], c[0] - b[0]) * 180 / Math.PI;
    return `<g transform="translate(${f(x)},${f(y)}) rotate(${f(ang)})"><rect x="-9" y="-22" width="18" height="44" rx="4" fill="#2b2b30" ${OL}/><rect x="-13" y="-14" width="26" height="28" rx="6" fill="#3a3a42" stroke="${INK}" stroke-width="4"/><rect x="-8" y="-9" width="16" height="18" rx="3" fill="#121216"/><circle r="2.5" fill="#ff3b30"/></g>`; };
  const arm = (a, b, c) => (lastArm = [b, c], '') + limb([a, b], p.kohli || p.dhoni || p.rohit ? 52 : 46, j) + limb([b, c], p.kohli ? 36 : p.dhoni ? 38 : 32, skin) + (p.hardik ? hSleeve(b, c) + tattoo(b, c) + (a === sh.l ? watch(b, c) : '') : p.kohli && !p.siraj && !p.shreyas && !p.gambhir && !p.young && a === sh.r ? tattoo(b, c) : '');
  let front = '', props = '', under = '', over = '';
  if (pose === 'rest') {
    front += arm(sh.l, [-122, -452], [-124, -350]) + hand(-124, -332) + arm(sh.r, [122, -452], [124, -350]) + hand(124, -332);
    if (s.bat) front = bat(124, -322, -12) + front;
  } else if (pose === 'pray') {
    front += arm(sh.l, [-120, -440], [-18, -520]) + arm(sh.r, [120, -440], [18, -520]);
    front += `<path d="M-24,-500 Q-26,-580 0,-600 Q26,-580 24,-500 Z" fill="${skin}" ${OL}/><line x1="0" y1="-596" x2="0" y2="-504" stroke="${INK}" stroke-width="4"/>`;
  } else if (pose === 'flex') {
    const k = Math.sin((s.t || 0) * 22) * 10 * rage;
    front += arm(sh.l, [-188, -520 + k], [-176, -690 + k]) + hand(-176, -712 + k, 36);
    front += arm(sh.r, [188, -520 - k], [176, -690 - k]) + hand(176, -712 - k, 36);
  } else if (pose === 'kiss') {          // right hand to the lips: kissing the ring on his chain (s.ring), or taking a bite (s.food)
    front += arm(sh.l, [-122, -452], [-124, -350]) + hand(-124, -332);
    if (s.ring) {   // the chain pulled out of the collar, the ring pressed to his lips: drawn over the face so it reads
      front += arm(sh.r, [150, -470], [70, -600]);
      over += `<path d="M-40,-574 Q-10,-500 30,-560 L44,-624" fill="none" stroke="#e8c04a" stroke-width="6" stroke-linecap="round" stroke-dasharray="9 3"/>` + hand(58, -612, 28, 'fist') + `<g transform="translate(30,-664)"><circle r="20" fill="none" stroke="#8a6410" stroke-width="13"/><circle r="20" fill="none" stroke="#ffd84a" stroke-width="8"/><path d="M-12,-10 A16,16 0 0 1 6,-17" fill="none" stroke="#fff6c8" stroke-width="4" stroke-linecap="round"/><path d="M0,-52 l5,13 l13,5 l-13,5 l-5,13 l-5,-13 l-13,-5 l13,-5 Z" fill="#fff8d0" transform="translate(26,-6) scale(${f(.6 + .4 * Math.abs(Math.sin((s.t || 0) * 5)))})"/></g>`;
    } else if (s.food || s.grass) front += arm(sh.r, [150, -470], [56, -590]);
    else front += arm(sh.r, [150, -470], [46, -596]) + hand(36, -628, 28, 'fist');
    if (s.grass) over += [-18, -6, 6, 18].map((d, i) => `<path d="M${50 + d},-640 Q${44 + d * 1.6},-690 ${36 + d * 2.4},-${716 + (i % 2) * 14}" fill="none" stroke="#3f9a3a" stroke-width="7" stroke-linecap="round"/>`).join('') + hand(62, -620, 28, 'fist');
    if (s.food) over += `<ellipse cx="46" cy="-660" rx="46" ry="30" fill="#e8b45a" ${OL}/><path d="M14,-668 Q46,-690 78,-668" fill="none" stroke="#c9862a" stroke-width="5"/>` + hand(62, -620, 28, 'fist');
  } else if (pose === 'chai') {
    front += arm(sh.l, [-122, -452], [-124, -350]) + hand(-124, -332);
    front += arm(sh.r, [140, -440], [70, -500]);
    const cx = 62, cy = -540;
    front += `<path d="M${cx - 30},${cy - 34} L${cx + 30},${cy - 34} L${cx + 22},${cy + 30} L${cx - 22},${cy + 30} Z" fill="#fff" ${OL}/>
      <path d="M${cx - 28},${cy - 26} L${cx + 28},${cy - 26}" stroke="#c98a4b" stroke-width="8"/>
      <path d="M${cx + 28},${cy - 16} Q${cx + 50},${cy} ${cx + 24},${cy + 14}" fill="none" stroke="${INK}" stroke-width="6"/>` + hand(70, -506, 26, 'grip');
    const st = (s.t || 0);
    for (let i = 0; i < 3; i++) { const ph = (st * .8 + i / 3) % 1;
      props += `<path d="M${f(cx - 14 + i * 14 + Math.sin(ph * 9 + i) * 8)},${f(cy - 44 - ph * 90)} q8,-14 0,-28" fill="none" stroke="#ffffff" stroke-width="6" stroke-linecap="round" opacity="${f((1 - ph) * 80) / 100}"/>`; }
  } else if (pose === 'swing') {
    const u = s.swing || 0;
    const hx = 110 - 220 * u, hy = -540 + 120 * Math.sin(Math.PI * u);
    const ang = -160 + 290 * u;
    const eL = [lerp(-150, -60, u), -470], eR = [lerp(60, 150, u), -470];
    front += limb([sh.l, eL], 46, j) + limb([eL, [hx, hy]], 32, skin) + limb([sh.r, eR], 46, j) + limb([eR, [hx, hy]], 32, skin);
    const b = bat(hx, hy + 10, ang);
    if (Math.cos(ang * Math.PI / 180) < -0.2) o += ''; 
    front = (Math.cos(ang * Math.PI / 180) < -0.2 ? b : '') + front + (Math.cos(ang * Math.PI / 180) >= -0.2 ? b : '') + hand(hx, hy, 30);
  } else if (pose === 'celebrate') {
    const w = Math.sin((s.t || 0) * 14) * 12;
    if (!s.noBat) front += bat(184 + w, -800, 172 + w * .3);
    front += arm(sh.r, [176, -650], [182 + w, -780]) + hand(182 + w, -800, 32, s.noBat ? 'fist' : undefined);
    front += arm(sh.l, [-176, -650], [-182 - w, -780]) + (s.noBat ? hand(-182 - w, -800, 32, 'fist') : '');
    const hx = -182 - w, hy = -850;
    if (!s.noBat) front += `<path d="M${f(hx - 70)},${hy + 30} Q${f(hx - 74)},${hy - 80} ${f(hx)},${hy - 86} Q${f(hx + 74)},${hy - 80} ${f(hx + 70)},${hy + 30} Z" fill="${p.helmet || '#14336e'}" ${OL}/>
      <path d="M${f(hx - 64)},${hy + 30} L${f(hx + 64)},${hy + 30} M${f(hx - 56)},${hy + 54} L${f(hx + 56)},${hy + 54} M${f(hx - 30)},${hy + 30} L${f(hx - 30)},${hy + 70} M${f(hx + 30)},${hy + 30} L${f(hx + 30)},${hy + 70}" stroke="#9aa3ad" stroke-width="7" stroke-linecap="round"/>` + hand(hx, -800, 32);
  } else if (pose === 'keeper') {
    front += arm(sh.l, [-140, -450], [-44, -392]) + arm(sh.r, [140, -450], [44, -392]) + hand(-40, -384) + hand(40, -384);
  } else if (pose === 'tsign') {
    front += arm(sh.l, [-170, -470], [-96, -540]) + arm(sh.r, [160, -400], [20, -410]);
    const c = p.keeper ? '#f4f4f4' : skin;
    front += `<rect x="-20" y="-540" width="44" height="150" rx="18" fill="${c}" ${OL}/><rect x="-118" y="-582" width="200" height="48" rx="20" fill="${c}" ${OL}/>`;
    front += `<path d="M-100,-558 L60,-558 M2,-520 L2,-410" stroke="#c0392b" stroke-width="7" opacity="${p.keeper ? 1 : 0}"/>`;
  } else if (pose === 'finger') {
    front += arm(sh.l, [-122, -452], [-124, -350]) + hand(-124, -332);
    // index finger up: it rises from the inner (thumb) edge of the fist, the other three curl over the palm, thumb tucked across
    const fc = p.pads || p.keeper ? '#fbfbfb' : skin;
    front += arm(sh.r, [150, -650], [152, -770]) + `<rect x="122" y="-884" width="24" height="96" rx="12" fill="${fc}" ${OL} transform="rotate(-4 134 -800)"/>` + hand(152, -780, 30)
      + [0, 1, 2].map(i => `<rect x="${144 + i * 11}" y="${-812 + i * 3}" width="13" height="22" rx="6.5" fill="${fc}" stroke="${INK}" stroke-width="4"/>`).join('')
      + `<path d="M124,-768 Q146,-776 166,-792" fill="none" stroke="${INK}" stroke-width="4" stroke-linecap="round"/>`;
    if (s.ring) front += `<path d="M140,-770 Q132,-730 140,-702" fill="none" stroke="#e8c04a" stroke-width="6" stroke-dasharray="9 3"/>` + `<g transform="translate(140,-682)"><circle r="20" fill="none" stroke="#8a6410" stroke-width="13"/><circle r="20" fill="none" stroke="#ffd84a" stroke-width="8"/><path d="M-12,-10 A16,16 0 0 1 6,-17" fill="none" stroke="#fff6c8" stroke-width="4" stroke-linecap="round"/><path d="M0,-52 l5,13 l13,5 l-13,5 l-5,13 l-5,-13 l-13,-5 l13,-5 Z" fill="#fff8d0" transform="translate(26,-6) scale(${f(.6 + .4 * Math.abs(Math.sin((s.t || 0) * 5)))})"/></g>`;
  } else if (pose === 'heli') {
    const hx = s.hx == null ? 40 : s.hx, hy = s.hy == null ? -940 : s.hy, ang = s.batAng || 0;
    if (s.blur) props += `<circle cx="${hx}" cy="${hy}" r="250" fill="none" stroke="#fff" stroke-width="40" opacity=".28"/><circle cx="${hx}" cy="${hy}" r="190" fill="none" stroke="#fff" stroke-width="14" opacity=".35" stroke-dasharray="60 40"/>`;
    front += arm(sh.l, [-150, -700], [hx - 14, hy]) + arm(sh.r, [170, -720], [hx + 14, hy]);
    props += bat(hx, hy, ang) + hand(hx, hy, 30);
  } else if (pose === 'stump') {
    front += arm(sh.l, [-190, -470], [-250, -380]) + arm(sh.r, [40, -460], [-200, -390]) + hand(-250, -370) + hand(-206, -380);
  } else if (pose === 'trophy') {        // lifting a trophy overhead
    const w = Math.sin((s.t || 0) * 10) * 8;
    front += arm(sh.l, [-170, -680], [-70, -830 + w]) + arm(sh.r, [170, -680], [70, -830 + w]);
    props += (s.noCup ? '' : cup(0, -840 + w, 1.0)) + hand(-70, -830 + w, 30) + hand(70, -830 + w, 30);
  } else if (pose === 'paddle') {        // raising a bid paddle
    const lift = s.lift == null ? 1 : s.lift, k = Math.sin((s.t || 0) * 30) * 4 * (s.rage || 0);
    const hx = lerp(150, 170, lift) + k, hy = lerp(-420, -800, lift);
    front += arm(sh.l, [-122, -452], [-124, -350]) + hand(-124, -332);
    props += paddle(hx, hy + 30, lerp(30, 8, lift), s.paddleColor || '#c8102e', s.paddleNum == null ? p.num : s.paddleNum, s.paddleGlow || 0);
    props += arm(sh.r, [lerp(170, 200, lift), lerp(-460, -650, lift)], [hx, hy]) + hand(hx, hy, 30, 'grip');
  } else if (pose === 'hammer') {        // auctioneer with gavel (s.hit: 0 raised -> 1 struck)
    const u = s.hit || 0, hx = 170, hy = lerp(-820, -560, u);
    front += arm(sh.l, [-122, -452], [-124, -350]) + hand(-124, -332);
    props += `<g transform="translate(${hx},${f(hy)}) rotate(${f(lerp(-30, 10, u))})"><rect x="-8" y="-10" width="16" height="120" rx="6" fill="#7a4a24" ${OL}/><rect x="-60" y="-50" width="120" height="50" rx="14" fill="#9b5f2e" ${OL}/></g>`;
    props += arm(sh.r, [200, -640], [hx, hy]) + hand(hx, hy, 30, 'grip');
  } else if (pose === 'bowl') {          // s.bowl: 0 arm back -> .5 over the top -> 1 follow-through
    const u = s.bowl || 0, a = Math.PI * (.65 - 1.45 * u);           // angle of the bowling arm (right)
    const hx = 90 + Math.cos(a) * 250, hy = -548 - Math.sin(a) * 250;
    const ex = 90 + Math.cos(a) * 125, ey = -548 - Math.sin(a) * 125;
    front += arm(sh.l, [-170, -560 + 80 * u], [-150 + 120 * u, -650 + 260 * u]) + hand(-150 + 120 * u, -660 + 260 * u, 28, 'open');
    props += limb([sh.r, [ex, ey]], 52, j) + limb([[ex, ey], [hx, hy]], 32, skin) + hand(hx, hy, 28, u < .55 ? 'grip' : 'open');
    if (u < .55) props += ball(hx + 8, hy - 18, 15, 0);
  } else if (pose === 'bumrah') {
    const u = s.bu || 0;
    const g = easeOut(clamp(u / .35)), w = clamp((u - .35) / .27), ft = easeOut(clamp((u - .62) / .38));
    // left arm: thrust straight up at the target, then pulled down hard
    const lh = [lerp(lerp(-120, -150, g), -170, ft), lerp(lerp(-380, -900, g), -430, ft)];
    front += limb([sh.l, [lerp(sh.l[0], lh[0], .5) - 6, lerp(sh.l[1], lh[1], .5)], lh], 46, j) + hand(lh[0], lh[1], 28, 'open');
    // right arm: stiff & straight down-back, then the hyper-extended whip over the top
    let rh, bow = 0;
    if (u < .35) rh = [lerp(130, 150, g), lerp(-380, -330, g)];
    else if (u < .62) { const a = Math.PI / 2 - Math.PI * 1.04 * easeIn2(w); rh = [150 + Math.cos(a) * 70, -548 + Math.sin(a) * 250 + (1 - Math.sin(a)) * -40]; bow = 26 * Math.sin(Math.PI * w); }
    else rh = [lerp(140, -70, ft), lerp(-860, -420, ft)];
    const mid = [lerp(sh.r[0], rh[0], .5) + bow, lerp(sh.r[1], rh[1], .5)];
    const armSvg = limb([sh.r, mid, rh], 44, skin) + limb([sh.r, [lerp(sh.r[0], mid[0], .55), lerp(sh.r[1], mid[1], .55)]], 52, j) + hand(rh[0], rh[1], 28, u > .62 ? 'open' : 'grip');
    if (u > .7) under += armSvg; else props += armSvg;
    if (u < .6) props += ball(rh[0] + 6, rh[1] + (u < .35 ? 22 : -16), 15, 0);
  } else if (pose === 'bat') {           // s.lift 0..1, then s.swing 0..1 (drive arc) or s.scoop 0..1
    let hx, hy, ang;
    if (s.drive != null) {
      ({ hx, hy, ang } = drivePath(s.drive));
    } else if (s.scoop != null) {
      const u = s.scoop; hx = lerp(-40, -20, u); hy = lerp(-470, -540, u); ang = lerp(-70, -150, easeInOut(u));
    } else if (s.swing > 0) {
      const u = s.swing; hx = 110 - 220 * u; hy = -540 + 120 * Math.sin(Math.PI * u); ang = -160 + 290 * u;
    } else {
      const u = easeInOut(s.lift || 0); hx = lerp(60, 120, u); hy = lerp(-420, -610, u); ang = lerp(-24, -152, u);
    }
    if (!p.lefty) { hx = -hx; ang = -ang; }            // right-hander: mirror the whole bat path
    const dx = -Math.sin(ang * Math.PI / 180), dy = Math.cos(ang * Math.PI / 180);
    const h2x = hx + dx * 34, h2y = hy + dy * 34;
    const behind = s.scoop == null && Math.cos(ang * Math.PI / 180) < -0.2;
    const b = bat(hx, hy, ang);
    const topSh = p.lefty ? sh.l : sh.r, botSh = p.lefty ? sh.r : sh.l;   // top hand = front-shoulder arm
    const elb = (shp, h) => [lerp(shp[0], h[0], .5) + (shp[0] < 0 ? -30 : 30), lerp(shp[1], h[1], .5) + 30];
    const arms = limb([topSh, elb(topSh, [hx, hy])], 52, j) + limb([elb(topSh, [hx, hy]), [hx, hy]], 34, skin)
               + limb([botSh, elb(botSh, [h2x, h2y])], 52, j) + limb([elb(botSh, [h2x, h2y]), [h2x, h2y]], 34, skin);
    front = (behind ? b : '') + arms + (behind ? '' : b) + hand(hx, hy, 28, 'grip') + hand(h2x, h2y, 28, 'grip');
    s._contact = [hx + dx * 210, hy + dy * 210];
  } else if (pose === 'lean') {          // leaning on the bat, both hands on the handle
    front = bat(0, -470, 0) + front;
    front += arm(sh.l, [-110, -470], [-22, -470]) + arm(sh.r, [110, -470], [22, -470]) + hand(-20, -476, 28, 'grip') + hand(20, -476, 28, 'grip');
  } else if (pose === 'clap') {          // applauding
    const g = 14 + 16 * Math.abs(Math.sin((s.t || 0) * 9 + (p.num || 0)));
    front += arm(sh.l, [-150, -430], [-g, -480]) + hand(-g, -480, 26, 'open') + arm(sh.r, [150, -430], [g, -480]) + hand(g, -480, 26, 'open');
  } else if (pose === 'touch') {         // kneeling: hand on heart, other hand touching the pitch
    front += arm(sh.l, [-130, -470], [-40, -500]) + hand(-36, -500, 28, 'open');
    front += arm(sh.r, [170, -420], [150, -290]) + hand(150, -270, 28, 'open');
  } else if (pose === 'stickchai') {     // walking stick + chai
    front += `<path d="M-150,-380 L-160,-4" stroke="#6b4a2e" stroke-width="16" stroke-linecap="round"/><path d="M-150,-380 Q-150,-420 -120,-420" fill="none" stroke="#6b4a2e" stroke-width="16" stroke-linecap="round"/>`;
    front += arm(sh.l, [-150, -460], [-150, -370]) + hand(-150, -360, 28, 'grip');
    front += arm(sh.r, [140, -440], [70, -500]);
    const cx = 62, cy = -540;
    front += `<path d="M${cx - 30},${cy - 34} L${cx + 30},${cy - 34} L${cx + 22},${cy + 30} L${cx - 22},${cy + 30} Z" fill="#fff" ${OL}/><path d="M${cx - 28},${cy - 26} L${cx + 28},${cy - 26}" stroke="#c98a4b" stroke-width="8"/>` + hand(70, -506, 26, 'grip');
    for (let i = 0; i < 3; i++) { const ph = ((s.t || 0) * .8 + i / 3) % 1;
      props += `<path d="M${f(cx - 14 + i * 14 + Math.sin(ph * 9 + i) * 8)},${f(cy - 44 - ph * 90)} q8,-14 0,-28" fill="none" stroke="#ffffff" stroke-width="6" stroke-linecap="round" opacity="${f((1 - ph) * 80) / 100}"/>`; }
  } else if (pose === 'reach') {          // one arm reaching out sideways (s.dir +1 right / -1 left), s.hand: open | fist
    const d = s.dir || 1, ext = s.ext == null ? 1 : s.ext, shp = d > 0 ? sh.r : sh.l, oth = d > 0 ? sh.l : sh.r;
    const hx = d * lerp(130, 290, ext), hy = lerp(-350, -520, ext);
    front += arm(oth, [-d * 122, -452], [-d * 124, -350]) + hand(-d * 124, -332);
    props += arm(shp, [d * lerp(122, 200, ext), lerp(-452, -530, ext)], [hx, hy]) + hand(hx, hy, 30, s.hand || 'open');
  } else if (pose === 'pin') {           // waving a rolling pin overhead
    const k = Math.sin((s.t || 0) * 16) * 22;
    front += arm(sh.l, [-122, -452], [-90, -380]) + hand(-90, -370, 28, 'fist');
    props += arm(sh.r, [190, -660], [150 + k, -820]) + `<g transform="translate(${f(150 + k)},-840) rotate(${f(-30 + k)})"><rect x="-16" y="-150" width="32" height="300" rx="16" fill="#c9965a" ${OL}/><rect x="-10" y="-190" width="20" height="44" rx="8" fill="#a06a36" ${OL}/><rect x="-10" y="146" width="20" height="44" rx="8" fill="#a06a36" ${OL}/></g>` + hand(150 + k, -830, 30, 'grip');
  } else if (pose === 'sit') {           // seated (auto-rickshaw), hands on the knees
    front += arm(sh.l, [-122, -460], [-80, -380]) + hand(-80, -372, 26) + arm(sh.r, [122, -460], [80, -380]) + hand(80, -372, 26);
  } else if (pose === 'shrug') {
    front += arm(sh.l, [-170, -470], [-210, -600]) + hand(-214, -620, 28, 'open') + arm(sh.r, [170, -470], [210, -600]) + hand(214, -620, 28, 'open');
  } else if (pose === 'open') {          // arms wide open (about to hug)
    const k = Math.sin((s.t || 0) * 3) * 8;
    front += arm(sh.l, [-200, -560], [-300, -660 + k]) + hand(-300, -680 + k, 30, 'open');
    front += arm(sh.r, [200, -560], [300, -660 - k]) + hand(300, -680 - k, 30, 'open');
  } else if (pose === 'scratch') {       // scratching head, confused
    const k = Math.sin((s.t || 0) * 18) * 6;
    front += arm(sh.l, [-122, -452], [-124, -350]) + hand(-124, -332);
    props += arm(sh.r, [190, -620], [118 + k, -830]) + hand(118 + k, -840, 28);
  } else if (pose === 'wave') {
    const k = Math.sin((s.t || 0) * 9) * 18;
    front += arm(sh.l, [-122, -452], [-124, -350]) + hand(-124, -332);
    front += arm(sh.r, [190, -620], [200 + k, -780]) + hand(200 + k, -800, 30);
  } else if (pose === 'trophy2') {       // a trophy in each hand
    const w = Math.sin((s.t || 0) * 10) * 10;
    front += arm(sh.l, [-200, -640], [-200, -790 + w]) + arm(sh.r, [200, -640], [200, -790 - w]);
    props += cup(-200, -800 + w, .7) + cup(200, -800 - w, .7) + hand(-200, -790 + w, 30) + hand(200, -790 - w, 30);
  } else if (pose === 'hug') {           // clutching the trophy to the chest
    props += cup(0, -300, .82);
    props += arm(sh.l, [-150, -450], [-60, -470]) + arm(sh.r, [150, -450], [60, -470]) + hand(-58, -470, 28) + hand(58, -470, 28);
  } else if (pose === 'face') {           // hands on head in disbelief / nerves
    front += arm(sh.l, [-180, -640], [-100, -820]) + hand(-96, -830, 30) + arm(sh.r, [180, -640], [100, -820]) + hand(96, -830, 30);
  } else if (pose === 'thumb') {
    front += arm(sh.l, [-122, -452], [-124, -350]) + hand(-124, -332);
    front += arm(sh.r, [176, -500], [150, -600]) + hand(150, -610, 30) + `<rect x="138" y="-680" width="24" height="56" rx="12" fill="${skin}" ${OL}/>`;
  }
  o += under;
  // torso
  if (p.dhoni) o += `<g transform="translate(${f(s.headX || 0)},0) translate(0,-590) scale(.86) translate(0,590)">${dhoniBackHair(p, s)}</g>`;
  if (p.trav) o += `<g transform="translate(${f(s.headX || 0)},0)">${travBackHair(p, s)}</g>`;
  if (p.locs && !s.back) o += `<g transform="translate(${f(s.headX || 0)},0)">${gayleLocs(p, s)}</g>`;
  o += `<rect x="-26" y="-616" width="52" height="60" fill="${skin}" ${OL}/>`;
  if (p.kohli) {
    o += `<path d="M-108,-560 Q-110,-470 -72,-372 L72,-372 Q110,-470 108,-560 Q0,-596 -108,-560 Z" fill="${j}" ${OL}/>`;
    o += `<path d="M-50,-500 Q-20,-488 -6,-500 M50,-500 Q20,-488 6,-500" stroke="${mixHex(j, '#000000', .35)}" stroke-width="5" fill="none"/>`;
  } else if (p.rohit) {
    o += `<path d="M-116,-560 Q-130,-450 -96,-372 L96,-372 Q130,-450 116,-560 Q0,-596 -116,-560 Z" fill="${j}" ${OL}/>`;
  } else if (p.dhoni) {
    o += `<path d="M-108,-560 Q-118,-460 -86,-372 L86,-372 Q118,-460 108,-560 Q0,-594 -108,-560 Z" fill="${j}" ${OL}/>`;
  } else
  o += `<path d="M-94,-562 Q-112,-450 -78,-372 L78,-372 Q112,-450 94,-562 Q0,-592 -94,-562 Z" fill="${j}" ${OL}/>`;
  o += `<path d="M-100,-520 Q-108,-450 -84,-388" fill="none" stroke="${j2}" stroke-width="12"/><path d="M100,-520 Q108,-450 84,-388" fill="none" stroke="${j2}" stroke-width="12"/>`;
  if (!p.noStripes) o += `<path d="M-100,-520 Q-106,-470 -96,-440" fill="none" stroke="#ffffff" stroke-width="8"/><path d="M100,-520 Q106,-470 96,-440" fill="none" stroke="#21a038" stroke-width="8"/>`;
  if (s.back) o += `<path d="M-40,-574 Q0,-556 40,-574" fill="none" stroke="${j2}" stroke-width="12" stroke-linecap="round"/><text x="0" y="-488" font-family="Inter" font-weight="900" font-size="34" text-anchor="middle" fill="${j2}" stroke="${INK}" stroke-width="4" paint-order="stroke">${p.name || ''}</text>`;
  else o += `<path d="M-38,-574 L0,-528 L38,-574 Z" fill="${j2}" ${OL}/>`;
  if (!p.thug) o += `<text x="0" y="-418" font-family="Inter" font-weight="900" font-size="66" text-anchor="middle" fill="${j2}" stroke="${INK}" stroke-width="5" paint-order="stroke">${p.num}</text>`;
  if (p.stetho) o += `<path d="M-44,-572 Q-70,-470 -20,-440 M44,-572 Q70,-470 20,-440" fill="none" stroke="#3a3f4a" stroke-width="9" stroke-linecap="round"/><path d="M-20,-440 Q0,-420 20,-440" fill="none" stroke="#3a3f4a" stroke-width="9"/><circle cx="0" cy="-410" r="20" fill="#c9ced6" ${OL}/>`;
  if (p.thug) {                          // open-world street look: white vest under an open palm-print shirt, heavy gold
    o += `<path d="M-46,-572 Q-58,-470 -50,-376 L50,-376 Q58,-470 46,-572 Q0,-540 -46,-572 Z" fill="#f4f1ea" ${OL}/>`;
    o += `<path d="M-46,-572 L-26,-512 L-58,-500 Z M46,-572 L26,-512 L58,-500 Z" fill="${mixHex(j, '#000000', .25)}" ${OL}/>`;
    const fl = [[-84, -520], [-70, -450], [-92, -410], [80, -530], [72, -460], [90, -405], [-60, -390], [64, -392]];
    fl.forEach(([x, y], i) => { const c = i % 2 ? '#ffd84a' : '#ff5fa2';
      o += `<g transform="translate(${x},${y}) rotate(${i * 37})">${[0, 72, 144, 216, 288].map(a => `<ellipse cx="0" cy="-9" rx="6" ry="10" fill="${c}" transform="rotate(${a})"/>`).join('')}<circle r="4" fill="#fff6c8"/></g>`; });
    o += `<path d="M-74,-548 Q-96,-500 -84,-470 M78,-470 Q96,-500 74,-548" fill="none" stroke="#1d6b4a" stroke-width="7" stroke-linecap="round"/>`;
    o += `<path d="M-48,-574 Q0,-430 48,-574" fill="none" stroke="#e6b422" stroke-width="12" stroke-dasharray="12 4"/><path d="M-44,-574 Q0,-480 44,-574" fill="none" stroke="#ffd84a" stroke-width="8" stroke-dasharray="9 3"/>`;
    o += `<circle cx="0" cy="-446" r="22" fill="#ffd84a" ${OL}/><text x="0" y="-438" font-family="Inter" font-weight="900" font-size="22" text-anchor="middle" fill="${INK}">$</text>`;
  }
  if (p.chain) o += `<path d="M-40,-574 Q0,-470 40,-574" fill="none" stroke="#e6b422" stroke-width="9" stroke-dasharray="10 4"/><circle cx="0" cy="-512" r="14" fill="#ffd84a" ${OL}/>`;
  if (p.hardik && !s.back) {
    const paw = (x, y, sc) => `<g transform="translate(${x},${y}) scale(${sc})" fill="#2a2232" opacity=".7"><ellipse cx="0" cy="3" rx="5" ry="4"/><circle cx="-5" cy="-4" r="2"/><circle cx="-1.5" cy="-6.5" r="2"/><circle cx="2.5" cy="-6.5" r="2"/><circle cx="6" cy="-4" r="2"/></g>`;
    o += `<path d="M-40,-640 Q-42,-600 -46,-568 L46,-568 Q42,-600 40,-640 Z" fill="${skin}" ${OL}/>`;
    o += paw(30, -590, .95) + paw(36, -576, .8) + `<path d="M26,-606 l2,4 l4,0 l-3,3 l1,4 l-4,-2 l-4,2 l1,-4 l-3,-3 l4,0 Z" fill="#2a2232" opacity=".65"/>`;
  }
  o += front;
  // head
  const w = p.headW || 1, chin = (p.chin || 0) + (s.mouth === 'roar' ? 55 * (s.open == null ? 1 : s.open) : 0);
  if (s.up) o += `<path d="M-36,-560 L-34,${f(-640 - 30 * s.up)} L34,${f(-640 - 30 * s.up)} L36,-560 Z" fill="${skin}" ${OL}/><path d="M-20,${f(-596 - 20 * s.up)} Q0,${f(-584 - 20 * s.up)} 20,${f(-596 - 20 * s.up)}" fill="none" stroke="${INK}" stroke-width="4" opacity=".5"/>`;
  o += `<g transform="translate(${f(s.headX || 0)},0)${s.up ? ` translate(0,${f(-34 * s.up)}) rotate(${f(-9 * s.up)} 0 -640) translate(0,-640) scale(1,${f(100 - 10 * s.up) / 100}) translate(0,640)` : ''}">`;
  if (s.back && p.hardik) {             // back of Hardik's head: skin fade up from the nape, bleached crop on top, ears, neck crease
    const hp_ = headPath(w, 0), sk = skin, dk = mixHex(skin, '#3a1a10', .35);
    o += `<ellipse cx="${f(-102 * w)}" cy="-716" rx="18" ry="30" fill="${sk}" ${OL}/><ellipse cx="${f(102 * w)}" cy="-716" rx="18" ry="30" fill="${sk}" ${OL}/>`;
    o += `<path d="M-40,-640 Q-42,-600 -46,-568 L46,-568 Q42,-600 40,-640 Z" fill="${sk}" ${OL}/><path d="M-24,-596 Q0,-586 24,-596" fill="none" stroke="${dk}" stroke-width="4" opacity=".6"/>`;
    o += `<linearGradient id="hFadeBack" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1e1814" stop-opacity=".95"/><stop offset=".45" stop-color="#2a2018" stop-opacity=".75"/><stop offset=".8" stop-color="#2a2018" stop-opacity=".18"/><stop offset="1" stop-color="#2a2018" stop-opacity="0"/></linearGradient>`;
    o += `<path d="${hp_}" fill="${sk}" ${OL}/><path d="${hp_}" fill="url(#hFadeBack)"/>`;
    o += `<path d="M-62,-618 Q0,-596 62,-618" fill="none" stroke="#2a2018" stroke-width="3" opacity=".45"/>`;      // nape line-up
    o += `<path d="M-84,-700 Q-70,-660 -50,-640 M84,-700 Q70,-660 50,-640" fill="none" stroke="${dk}" stroke-width="4" opacity=".35"/>`;
    // textured fade: short dark stubble dots thinning out towards the nape
    const rr = rng(41);
    for (let i = 0; i < 260; i++) { const x = (rr() * 2 - 1) * 96 * w, y = -820 + rr() * 200, edge = Math.abs(x) / (96 * w);
      if (y > -640 - 30 * (1 - edge) || rr() > 1 - (y + 820) / 230) continue;
      o += `<path d="M${f(x)},${f(y)} l${f((rr() - .5) * 4)},-7" stroke="#141010" stroke-width="2.4" stroke-linecap="round" opacity="${f(.35 + .4 * (1 - (y + 820) / 200))}"/>`; }
    o += `<path d="M${f(-96 * w)},-770 Q${f(-60 * w)},-786 0,-788 Q${f(60 * w)},-786 ${f(96 * w)},-770" fill="none" stroke="#1a1412" stroke-width="10" opacity=".55" stroke-linecap="round"/>`;   // fade line
    // bleached textured crop: the same spiky tufts as the front, seen from behind, with dark roots at the base
    const tc = p.topColor || '#ddd';
    let top = 'M-96,-800 Q-100,-836 -92,-858';
    [[-78, -890, -98, -884], [-60, -902, -68, -916], [-40, -914, -50, -932], [-18, -922, -26, -942], [4, -924, -4, -946], [26, -920, 20, -944], [48, -912, 46, -936], [66, -900, 70, -922], [82, -882, 90, -900], [94, -852, 102, -868]]
      .forEach(([x, y, qx, qy]) => top += ` Q${qx},${qy} ${x},${y}`);
    top += ' Q100,-826 96,-800 L84,-790 L76,-806 L62,-792 L50,-808 L34,-794 L18,-810 L0,-796 L-18,-810 L-34,-794 L-50,-808 L-62,-792 L-76,-806 L-84,-790 Z';
    o += `<path d="${top}" transform="translate(0,10)" fill="#2a2018" ${OL}/>`;                                // dark roots peeking under the crop
    o += `<path d="${top}" fill="${tc}" ${OL}/>`;
    o += `<path d="M-74,-880 Q-50,-904 -20,-900 M-30,-906 Q4,-924 36,-906 M20,-880 Q52,-892 76,-872 M-84,-846 Q-60,-870 -30,-866 M-12,-862 Q20,-880 52,-860 M40,-840 Q66,-852 86,-834 M-66,-820 Q-40,-836 -14,-828 M8,-826 Q34,-842 60,-826" fill="none" stroke="#9c968c" stroke-width="4.5" stroke-linecap="round"/>`;
    o += `<path d="M-52,-898 Q-10,-922 34,-908" fill="none" stroke="#fff" stroke-width="7" opacity=".55" stroke-linecap="round"/>`;
    o += `<path d="M-60,-830 Q0,-848 60,-830" fill="none" stroke="#6e685e" stroke-width="5" opacity=".5" stroke-linecap="round"/>`;
  } else if (s.back && p.abd) {         // back of ABD's head: ears, neck, short light-brown crop with a soft fade at the sides and nape
    const hp_ = headPath(w, 0), sk = skin, dk = mixHex(skin, '#3a1a10', .35), hc = p.hairColor || '#8a6038', hl = mixHex(hc, '#ffffff', .35), hd = mixHex(hc, '#000000', .35);
    o += `<ellipse cx="${f(-102 * w)}" cy="-716" rx="18" ry="30" fill="${sk}" ${OL}/><ellipse cx="${f(102 * w)}" cy="-716" rx="18" ry="30" fill="${sk}" ${OL}/>`;
    o += `<path d="M-40,-640 Q-42,-600 -46,-568 L46,-568 Q42,-600 40,-640 Z" fill="${sk}" ${OL}/><path d="M-24,-596 Q0,-586 24,-596" fill="none" stroke="${dk}" stroke-width="4" opacity=".6"/>`;
    o += `<linearGradient id="abdFadeBack" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${hc}"/><stop offset=".62" stop-color="${hc}"/><stop offset=".86" stop-color="${hc}" stop-opacity=".35"/><stop offset="1" stop-color="${hc}" stop-opacity="0"/></linearGradient>`;
    o += `<path d="${hp_}" fill="${sk}" ${OL}/><path d="${hp_}" fill="url(#abdFadeBack)"/>`;
    const rr = rng(57);                  // short textured strands, sweeping down towards the nape (clipped to the skull)
    o += `<clipPath id="abdBackClip"><path d="${hp_}"/></clipPath><g clip-path="url(#abdBackClip)">`;
    for (let i = 0; i < 260; i++) { const x = (rr() * 2 - 1) * 90 * w, y = -900 + rr() * 210, edge = Math.abs(x) / (92 * w);
      if (y > -700 - 40 * (1 - edge * edge) || y < -905 + 60 * edge * edge) continue;
      o += `<path d="M${f(x)},${f(y)} q${f(x * .03)},6 ${f(x * .05)},12" stroke="${rr() < .5 ? hd : hl}" stroke-width="3" stroke-linecap="round" fill="none" opacity="${f(.35 + .35 * rr())}"/>`; }
    o += `<path d="M-60,-830 Q0,-856 60,-830" fill="none" stroke="${hl}" stroke-width="10" opacity=".5" stroke-linecap="round"/></g>`;   // crown highlight
    o += `<path d="M-58,-640 Q0,-626 58,-640" fill="none" stroke="${hd}" stroke-width="3" opacity=".4"/>`;                           // nape line
    o += `<path d="M-84,-700 Q-70,-664 -50,-644 M84,-700 Q70,-664 50,-644" fill="none" stroke="${dk}" stroke-width="4" opacity=".3"/>`;
  } else
  if (s.back) o += `<ellipse cx="${f(-102 * w)}" cy="-716" rx="18" ry="30" fill="${skin}" ${OL}/><ellipse cx="${f(102 * w)}" cy="-716" rx="18" ry="30" fill="${skin}" ${OL}/><path d="${headPath(w, 0)}" fill="${p.backHair || p.hairColor}" ${OL}/><path d="M-60,-880 Q0,-900 60,-880" fill="none" stroke="#ffffff30" stroke-width="8" stroke-linecap="round"/>`;
  else if (p.hardik) o += `<g transform="translate(0,-590) scale(1.04,.95) translate(0,590)">${kohliHead(p, s, skin) + headGlow(s, 38, -741)}</g>`;
  else if (p.siraj) o += sirajHead(p, s, skin);
  else if (p.shreyas) o += shreyasHead(p, s, skin);
  else if (p.gambhir) o += gambhirHead(p, s, skin);
  else if (p.kohli) o += kohliHead(p, s, skin) + headGlow(s, 38, -741);
  else if (p.dhoni) o += `<g transform="translate(0,-590) scale(.86) translate(0,590)">${dhoniHead(p, s, skin)}</g>`;   // smaller head: keeps the body in proportion
  else if (p.rohit) o += rohitHead(p, s, skin);
  else if (p.sachin) o += sachinHead(p, s, skin);
  else if (p.trav) o += travHead(p, s, skin);
  else if (p.gayle) o += gayleHead(p, s, skin);
  else if (p.abd) o += abdHead(p, s, skin);
  else if (p.bumrah) o += bumrahHead(p, s, skin);
  else {
  o += `<ellipse cx="${f(-104 * w)}" cy="-716" rx="18" ry="30" fill="${skin}" ${OL}/><ellipse cx="${f(104 * w)}" cy="-716" rx="18" ry="30" fill="${skin}" ${OL}/>`;
  o += `<path d="${headPath(w, chin)}" fill="${skin}" ${OL}/>`;
  o += face(p, s, skin) + hair(p);
  }
  o += `</g>` + over;
  if (rage > .3) {   // comic anger vein
    const v = .8 + .2 * Math.sin((s.t || 0) * 30);
    o += `<g transform="translate(58,-810) scale(${f(v * 100) / 100})" stroke="#d1001f" stroke-width="9" fill="none" stroke-linecap="round">
      <path d="M-26,-8 Q-8,-8 -8,-26"/><path d="M8,-26 Q8,-8 26,-8"/><path d="M26,8 Q8,8 8,26"/><path d="M-8,26 Q-8,8 -26,8"/></g>`;
  }
  if (s.steam) {
    for (let i = 0; i < 6; i++) { const ph = ((s.t || 0) * 2.4 + i / 6) % 1, side = i % 2 ? 1 : -1;
      o += `<circle cx="${f(side * (124 + ph * 90))}" cy="${f(-730 - ph * 160)}" r="${f(16 + ph * 34)}" fill="#fff" opacity="${f((1 - ph) * 85) / 100}"/>`; }
  }
  if (s.cap && s.capStyle === 'odi') {   // ODI / T20 cap: low six-panel crown hugging the head, a curved front peak
    const cc = s.cap === true ? '#1a3a8a' : s.cap, dk = mixHex(cc, '#000000', .3);
    o += `<g transform="translate(${f(s.headX || 0)},-14)"><path d="M-112,-796 Q-118,-908 0,-912 Q118,-908 112,-796 Z" fill="${cc}" ${OL}/>
      <path d="M0,-910 L0,-800 M-58,-900 Q-74,-850 -72,-800 M58,-900 Q74,-850 72,-800" fill="none" stroke="${dk}" stroke-width="5"/>
      <path d="M-50,-896 Q0,-912 50,-896" fill="none" stroke="#ffffff33" stroke-width="8" stroke-linecap="round"/>
      <circle cx="0" cy="-910" r="9" fill="${cc}" ${OL}/>
      <path d="M-113,-826 Q0,-850 113,-826" fill="none" stroke="#ff8c1a" stroke-width="8"/>
      <path d="M-132,-806 Q0,-842 132,-806 Q150,-786 120,-760 Q60,-742 0,-740 Q-60,-742 -120,-760 Q-150,-786 -132,-806 Z" fill="${cc}" ${OL}/>
      <path d="M-118,-772 Q0,-806 118,-772 Q70,-752 0,-750 Q-70,-752 -118,-772 Z" fill="${dk}"/>
      <path d="M-100,-812 Q0,-836 100,-812" fill="none" stroke="#ffffff40" stroke-width="6" stroke-linecap="round"/></g>`;
  } else if (s.cap) {                    // navy Test cap (optionally stitched with a cap number)
    const cc = s.cap === true ? '#16244a' : s.cap;
    o += `<g transform="translate(${f(s.headX || 0)},0)"><path d="M-114,-788 Q-122,-958 0,-966 Q122,-958 114,-788 Z" fill="${cc}" ${OL}/>
      <path d="M-40,-950 Q0,-960 40,-950" fill="none" stroke="#ffffff33" stroke-width="8" stroke-linecap="round"/>
      <path d="M-124,-792 Q0,-826 124,-792 Q136,-766 106,-760 Q0,-786 -106,-760 Q-136,-766 -124,-792 Z" fill="${mixHex(cc, '#000000', .25)}" ${OL}/>
      <circle cx="0" cy="-962" r="10" fill="${cc}" ${OL}/>
      ${s.capText ? `<text x="0" y="-848" font-family="Inter" font-weight="900" font-size="40" text-anchor="middle" fill="#e6c25a">${s.capText}</text>` : ''}</g>`;
  }
  if (p.glasses) o += `<g transform="translate(${f(s.headX || 0)},0)"><circle cx="${f(-40 * (p.headW || 1))}" cy="-736" r="34" fill="#cfe9ff" fill-opacity=".25" stroke="${INK}" stroke-width="7"/><circle cx="${f(40 * (p.headW || 1))}" cy="-736" r="34" fill="#cfe9ff" fill-opacity=".25" stroke="${INK}" stroke-width="7"/><path d="M-6,-740 L6,-740" stroke="${INK}" stroke-width="7"/></g>`;
  if (s.soot) {                            // after an explosion
    o += `<g opacity="${s.soot}"><ellipse cx="-50" cy="-690" rx="26" ry="16" fill="#2a2420" opacity=".7"/><ellipse cx="56" cy="-770" rx="22" ry="14" fill="#2a2420" opacity=".6"/><ellipse cx="20" cy="-620" rx="18" ry="10" fill="#2a2420" opacity=".55"/>
      <ellipse cx="-70" cy="-470" rx="34" ry="20" fill="#2a2420" opacity=".5"/><ellipse cx="60" cy="-420" rx="30" ry="16" fill="#2a2420" opacity=".45"/></g>`;
    for (let i = 0; i < 4; i++) { const ph = ((s.t || 0) * .9 + i / 4) % 1;
      o += `<circle cx="${f(-40 + i * 30 + Math.sin(ph * 8 + i) * 20)}" cy="${f(-930 - ph * 220)}" r="${f(18 + ph * 40)}" fill="#5a5a66" opacity="${f((1 - ph) * .7 * s.soot * 100) / 100}"/>`; }
  }
  if (s.shades) o += `<g transform="translate(${f(s.headX || 0)},0)"><path d="M-96,-760 L96,-760" stroke="${INK}" stroke-width="9"/>
    ${[-1, 1].map(sd => `<path d="M${sd * 6},-762 L${sd * 86},-762 Q${sd * 86},-714 ${sd * 50},-712 Q${sd * 10},-712 ${sd * 6},-762 Z" fill="#101018" stroke="${INK}" stroke-width="6"/><path d="M${sd * 22},-752 L${sd * 40},-734" stroke="#ff9ad8" stroke-width="6" stroke-linecap="round" opacity=".75"/><path d="M${sd * 50},-752 L${sd * 58},-744" stroke="#7fe0ff" stroke-width="4" stroke-linecap="round" opacity=".8"/>`).join('')}</g>`;
  if (p.bindi) o += `<circle cx="${f(s.headX || 0)}" cy="-782" r="9" fill="#d0102e" ${OL}/>`;
  if (s.helmetOn && p.proHelmet) {         // modern batting helmet: rounded shell, peak, ear guards, steel grille (no badges)
    const hc = p.helmet || '#14244a', hl = mixHex(hc, '#ffffff', .25), hd = mixHex(hc, '#000000', .35);
    let hm = `<g transform="translate(${f(s.headX || 0)},0)">`;
    if (s.back) hm += `<path d="M-126,-770 Q-140,-872 -96,-918 Q-56,-950 0,-950 Q56,-950 96,-918 Q140,-872 126,-770 L122,-680 Q0,-636 -122,-680 Z" fill="${hc}" ${OL}/><path d="M-100,-672 Q0,-640 100,-672 L96,-650 Q0,-620 -96,-650 Z" fill="#1a1a1e" ${OL}/>`;
    else hm += `<path d="M-126,-770 Q-140,-872 -96,-918 Q-56,-950 0,-950 Q56,-950 96,-918 Q140,-872 126,-770 L124,-700 Q122,-660 104,-648 L96,-712 Q60,-776 0,-780 Q-60,-776 -96,-712 L-104,-648 Q-122,-660 -124,-700 Z" fill="${hc}" ${OL}/>`;
    hm += `<path d="M-70,-930 Q0,-952 70,-930" fill="none" stroke="${hl}" stroke-width="12" stroke-linecap="round" opacity=".8"/><path d="M-100,-880 Q-108,-820 -110,-790" fill="none" stroke="${hl}" stroke-width="8" stroke-linecap="round" opacity=".5"/>`;
    if (!s.back) {
      hm += `<path d="M-140,-786 Q0,-838 140,-786 L146,-760 Q0,-812 -146,-760 Z" fill="${hc}" ${OL}/><path d="M-138,-764 Q0,-812 138,-764 Q0,-792 -138,-764 Z" fill="${hd}"/>`;
      [-1, 1].forEach(sd => hm += `<path d="M${sd * 98},-744 Q${sd * 132},-740 ${sd * 128},-690 Q${sd * 124},-650 ${sd * 100},-640 Q${sd * 88},-690 ${sd * 98},-744 Z" fill="#1a1a1e" ${OL}/><circle cx="${sd * 113}" cy="-700" r="7" fill="#55585e"/>`);
      const bar = d => `<path d="${d}" fill="none" stroke="#2a2e34" stroke-width="11" stroke-linecap="round"/><path d="${d}" fill="none" stroke="#d4dae2" stroke-width="5.5" stroke-linecap="round"/>`;
      hm += bar('M-112,-706 Q0,-736 112,-706') + bar('M-104,-664 Q0,-690 104,-664') + bar('M-84,-620 Q0,-640 84,-620');
      hm += bar('M-46,-718 L-40,-606') + bar('M46,-718 L40,-606') + bar('M-112,-706 Q-104,-640 -84,-620') + bar('M112,-706 Q104,-640 84,-620') + bar('M-40,-606 Q0,-590 40,-606');
    }
    o += hm + `</g>`;
  } else if (s.helmetOn) o += `<g transform="translate(${f(s.headX || 0)},0)">
    <path d="M-118,-724 Q-126,-940 0,-950 Q126,-940 118,-724 Q60,-760 0,-760 Q-60,-760 -118,-724 Z" fill="${p.helmet || '#1c1c1c'}" ${OL}/>
    <path d="M-126,-728 Q0,-770 126,-728 L120,-706 Q0,-744 -120,-706 Z" fill="${mixHex(p.helmet || '#1c1c1c', '#ffffff', .2)}" ${OL}/>
    <path d="M-96,-700 Q0,-728 96,-700 M-92,-660 Q0,-686 92,-660 M-80,-620 Q0,-640 80,-620 M-40,-712 L-36,-600 M0,-720 L0,-596 M40,-712 L36,-600" fill="none" stroke="#9aa3ad" stroke-width="8" stroke-linecap="round"/>
    <path d="M-60,-930 Q0,-944 60,-930" fill="none" stroke="#ffffff40" stroke-width="10" stroke-linecap="round"/></g>`;
  if (s.halo) o += `<ellipse cx="0" cy="${f(-990 + Math.sin((s.t || 0) * 3) * 8)}" rx="86" ry="22" fill="none" stroke="#ffe066" stroke-width="16" opacity="${s.halo}"/>`;
  o += props + `</g>`;
  if (FX.shade) {                          // per-shape light-to-shadow gradients
    const tg = new Set([skin, p.skin, p.jersey, p.trousers, p.hairColor, '#fbfbfb', '#f6f6f6'].map(c => (c || '').toLowerCase()));
    o = o.replace(/fill="(#[0-9a-fA-F]{6})"/g, (m, c) => tg.has(c.toLowerCase()) ? `fill="${shadeFill(c)}"` : m);
  }
  const fx = FX.rim && !s.ghost ? ' filter="url(#charFx)"' : '';
  const sq = s.squash || 0;
  return `<g transform="translate(${f(s.x)},${f(s.y)}) scale(${f((s.scale || 1) * (1 + sq) * 1000) / 1000},${f((s.scale || 1) * (1 - sq) * 1000) / 1000})"${fx}>${o}</g>`;
}

/* ---------- cast ---------- */
const KOHLI = { kohli: true, skin: '#dba57c', hairStyle: 'undercut', hairColor: '#1a1210', jersey: '#1a56c4', jersey2: '#ff8c1a', trousers: '#163f8f', num: 18, headW: 1.02, chin: 10, beard: true, moustache: true };
const HARDIK = { kohli: true, hardik: true, skin: '#ae7650', hairStyle: 'undercut', hairColor: '#141010', topColor: '#dcd4c4', jersey: '#1a56c4', jersey2: '#ff8c1a', trousers: '#163f8f', num: 33, headW: 1.06, chin: 4, beard: true, moustache: true };
const DHONI = { dhoni: true, skin: '#c48a5c', hairStyle: 'shaggy', hairColor: '#4a2f1c', jersey: '#1a56c4', jersey2: '#ff8c1a', trousers: '#163f8f', num: 7, headW: 1.06, chin: 6, beard: 'stubble', moustache: true };
const DHONI_KEEPER = { ...DHONI, keeper: true, pads: true };
const DHONI_BAT = { ...DHONI, pads: true };
const UMPIRE = { skin: '#e8b88a', hairStyle: 'umphat', hairColor: '#555555', jersey: '#f7f7f7', jersey2: '#d9d9d9', trousers: '#2b2b2b', num: '', headW: 1.0, chin: 8, moustache: true, noStripes: true };
const ROHIT = { rohit: true, skin: '#d29a6c', hairStyle: 'short', hairColor: '#1a1210', jersey: '#004ba0', jersey2: '#d1ab3e', trousers: '#0b2e63', num: 45, headW: 1.08, chin: 6, noStripes: true };
const AUCTIONEER = { skin: '#e9b98f', hairStyle: 'baldsides', hairColor: '#b9b9c2', jersey: '#2b2b3a', jersey2: '#c9a227', trousers: '#1d1d28', num: '', headW: 1.06, chin: 8, moustache: true, glasses: true, noStripes: true };
const TRAV = { helmet: '#0f5132', trav: true, skin: '#f2c8a2', hairStyle: 'none', hairColor: '#c98a4a', jersey: '#ffcd00', jersey2: '#00843d', trousers: '#e3b500', num: '', headW: 1.0, chin: 6, noStripes: true };
const TRAV_TEST = { ...TRAV, jersey: '#f6f6f2', jersey2: '#00843d', trousers: '#f0f0ea', pads: true };
const SACHIN = { sachin: true, skin: '#c48a5e', hairStyle: 'none', hairColor: '#1a1210', jersey: '#1a56c4', jersey2: '#ff8c1a', trousers: '#163f8f', num: 10, headW: 1.1 };
const ROHIT_IND = { ...ROHIT, jersey: '#1a56c4', jersey2: '#ff8c1a', trousers: '#163f8f' };
const DOCTOR = { ...AUCTIONEER, jersey: '#f4f6f8', jersey2: '#7fc8e8', trousers: '#3a4a6a', stetho: true };
const GAYLE = { lefty: true, locs: true, gayle: true, chain: true, skin: '#6b4226', hairStyle: 'none', hairColor: '#1a1210', jersey: '#d1121b', jersey2: '#ffcc33', trousers: '#1c1c1c', num: 333, headW: 1.0, chin: 10, noStripes: true, helmet: '#1c1c1c' };
const GAMBHIR = { kohli: true, gambhir: true, name: 'GAMBHIR', skin: '#d8a47e', hairColor: '#0e0c0c', jersey: '#1a56c4', jersey2: '#ff8c1a', trousers: '#163f8f', num: '', headW: .98, chin: 6, noStripes: true };
const ABD = { abd: true, skin: '#efc49c', hairStyle: 'none', hairColor: '#8a6038', jersey: '#d1121b', jersey2: '#ffcc33', trousers: '#1c1c1c', num: 17, headW: 1.0, chin: 6, noStripes: true, helmet: '#1c1c1c' };
const SHREYAS = { kohli: true, shreyas: true, name: 'IYER', skin: '#b8774e', hairStyle: 'none', hairColor: '#15100c', jersey: '#d71920', jersey2: '#d9d9de', trousers: '#9e1016', num: '', headW: 1.0, chin: 6, beard: true, moustache: true, noStripes: true };
const SIRAJ = { kohli: true, siraj: true, name: 'SIRAJ', skin: '#8e5a38', hairStyle: 'none', hairColor: '#120d0b', jersey: '#1a56c4', jersey2: '#ff8c1a', trousers: '#163f8f', num: 73, headW: 1.0, chin: 8, beard: true, moustache: true };
const BUMRAH = { bumrah: true, name: 'BUMRAH', skin: '#b07a52', hairStyle: 'none', hairColor: '#141010', jersey: '#004ba0', jersey2: '#d1ab3e', trousers: '#0b2e63', num: 93, headW: .96, chin: 4, noStripes: true };
const BUNTY = { name: 'BUNTY', skin: '#e8b48a', hairStyle: 'shaggy', hairColor: '#2a1a10', jersey: '#6a3ab8', jersey2: '#3ee0b0', trousers: '#3a1f6e', num: 99, headW: .9, chin: 0, noStripes: true };
const AUNTY = { skin: '#d9a072', hairStyle: 'bun', hairColor: '#2a1a12', jersey: '#d6337a', jersey2: '#ffd84a', trousers: '#b0205e', num: '', headW: 1.0, chin: 10, noStripes: true, bindi: true };
const KID1 = { skin: '#c68642', hairStyle: 'shaggy', hairColor: '#1b1b1b', jersey: '#2f9be0', jersey2: '#fff', trousers: '#1f4e8a', num: 7, headW: .95, chin: 0, noStripes: true };
const KID2 = { skin: '#e0ac69', hairStyle: 'flat', hairColor: '#2a1a10', jersey: '#3ec46d', jersey2: '#fff', trousers: '#2b6a3a', num: 10, headW: .95, chin: 0, noStripes: true };
const FIELDER = { skin: '#e8b48a', hairStyle: 'undercut', hairColor: '#3a2418', jersey: '#2b2b6e', jersey2: '#7fd6ff', trousers: '#f4f4f4', num: 9, headW: 1.0, chin: 8, beard: 'stubble', noStripes: true };
const BATTER = { skin: '#f0c08c', hairStyle: 'helmet', hairColor: '#2e7d32', jersey: '#2e7d32', jersey2: '#ffd400', trousers: '#f4f4f4', num: 11, headW: 1.0, chin: 4, pads: true };

/* ---------- backgrounds ---------- */
function peaceful(t) {
  let o = `<rect width="1080" height="1920" fill="url(#skyCalm)"/>`;
  o += `<g opacity=".55">${[0, 1, 2, 3, 4, 5].map(i => `<path d="M-200,${1260 - i * 0} A740,740 0 0,1 1280,1260" transform="translate(0,${i * 34})" fill="none" stroke="${['#ff7b7b', '#ffb36b', '#ffe36b', '#8fe07b', '#6bbcff', '#b88cff'][i]}" stroke-width="34"/>`).join('')}</g>`;
  [[180, 380], [860, 520], [520, 220]].forEach(([x, y], i) => {
    const cx = x + Math.sin(t * .5 + i) * 20;
    o += `<g transform="translate(${f(cx)},${y})" opacity=".95"><ellipse rx="110" ry="40" fill="#fff"/><ellipse cx="-55" cy="12" rx="70" ry="30" fill="#fff"/><ellipse cx="60" cy="10" rx="80" ry="32" fill="#fff"/><ellipse cx="5" cy="-26" rx="60" ry="40" fill="#fff"/></g>`;
  });
  o += `<rect x="0" y="1380" width="1080" height="540" fill="url(#grassCalm)"/>`;
  const r = rng(5);
  for (let i = 0; i < 18; i++) {
    const x = r() * 1080, y = 1420 + r() * 460, c = ['#ff7bac', '#fff36b', '#ffffff', '#b88cff'][i % 4];
    o += `<g transform="translate(${f(x)},${f(y)}) rotate(${f(t * 20 + i * 30)})">${[0, 1, 2, 3, 4].map(k => `<circle cx="${f(Math.cos(k * 1.257) * 14)}" cy="${f(Math.sin(k * 1.257) * 14)}" r="11" fill="${c}" stroke="${INK}" stroke-width="3"/>`).join('')}<circle r="8" fill="#ffb300"/></g>`;
  }
  return o;
}
function rageBg(t, level) {
  let o = rays(540, 900, t * (0.8 + level * .5), '#b3001b', '#ff3b1f', 18);
  // speed lines
  const r = rng(Math.floor(t * 15));
  for (let i = 0; i < 26; i++) {
    const a = r() * Math.PI * 2, r0 = 520 + r() * 200, r1 = r0 + 260 + r() * 400;
    o += `<line x1="${f(540 + Math.cos(a) * r0)}" y1="${f(900 + Math.sin(a) * r0 * 1.5)}" x2="${f(540 + Math.cos(a) * r1)}" y2="${f(900 + Math.sin(a) * r1 * 1.5)}" stroke="#fff" stroke-width="${f(4 + r() * 8)}" opacity=".55" stroke-linecap="round"/>`;
  }
  o += flames(t, 1920, 1, 1);
  return o;
}
function flames(t, baseY, scale, op) {
  let d = `M-20,${baseY} `;
  for (let x = -20; x <= 1100; x += 60) {
    const h = (180 + 120 * Math.sin(x * .05 + t * 9) + 80 * Math.sin(x * .13 - t * 13)) * scale;
    d += `L${x + 30},${f(baseY - h)} L${x + 60},${f(baseY - h * .35)} `;
  }
  d += `L1100,${baseY} Z`;
  let d2 = `M-20,${baseY} `;
  for (let x = -20; x <= 1100; x += 50) {
    const h = (100 + 70 * Math.sin(x * .07 - t * 11)) * scale;
    d2 += `L${x + 25},${f(baseY - h)} L${x + 50},${f(baseY - h * .3)} `;
  }
  d2 += `L1100,${baseY} Z`;
  return `<g opacity="${op}"><path d="${d}" fill="#ff7a00" ${OL}/><path d="${d2}" fill="#ffd21f" stroke="${INK}" stroke-width="4"/></g>`;
}
function pitchBg(t) {
  let o = `<rect width="1080" height="1920" fill="url(#skyDay)"/>`;
  const r = rng(9);
  o += `<rect x="0" y="820" width="1080" height="330" fill="#4a5a78"/>`;
  for (let i = 0; i < 420; i++) o += `<circle cx="${f(r() * 1080)}" cy="${f(840 + r() * 290 + Math.sin(t * 6 + i) * 2)}" r="9" fill="${['#ff5a5a', '#ffd21f', '#4da3ff', '#fff', '#ff8c1a'][i % 5]}" opacity=".8"/>`;
  o += `<rect x="0" y="1150" width="1080" height="770" fill="url(#grassDay)"/>`;
  o += `<path d="M380,1150 L700,1150 L900,1920 L180,1920 Z" fill="#d9b779" stroke="#b8955a" stroke-width="4"/>`;
  return o;
}
function crack(cx, cy, amt) {
  if (amt <= 0) return '';
  const r = rng(42);
  let o = '';
  for (let i = 0; i < 11; i++) {
    let a = i / 11 * Math.PI * 2 + r() * .3, x = cx, y = cy, d = `M${cx},${cy}`;
    const len = (300 + r() * 600) * amt;
    for (let k = 0; k < 5; k++) { x += Math.cos(a) * len / 5; y += Math.sin(a) * len / 5; a += (r() - .5) * .7; d += ` L${f(x)},${f(y)}`; }
    o += `<path d="${d}" fill="none" stroke="#fff" stroke-width="7" stroke-linejoin="round"/><path d="${d}" fill="none" stroke="#9fd7ff" stroke-width="2"/>`;
  }
  for (let ring = 1; ring <= 2; ring++) {
    let d = '';
    for (let i = 0; i <= 11; i++) { const a = i / 11 * Math.PI * 2, rr = ring * 110 * amt * (0.8 + r() * .4); d += (i ? 'L' : 'M') + f(cx + Math.cos(a) * rr) + ',' + f(cy + Math.sin(a) * rr); }
    o += `<path d="${d}" fill="none" stroke="#fff" stroke-width="5"/>`;
  }
  return `<g opacity=".9">${o}</g>`;
}
function fly(x, y, t) {
  const wing = Math.sin(t * 90) * 0.6;
  return `<g transform="translate(${f(x)},${f(y)})">
    <ellipse cx="-12" cy="-16" rx="18" ry="9" fill="#cfe9ff" opacity=".85" transform="rotate(${f(-30 + wing * 40)} -4 -6)" ${OL}/>
    <ellipse cx="12" cy="-16" rx="18" ry="9" fill="#cfe9ff" opacity=".85" transform="rotate(${f(30 - wing * 40)} 4 -6)" ${OL}/>
    <ellipse rx="20" ry="15" fill="#222"/><circle cx="14" cy="-4" r="8" fill="#b3001b"/></g>`;
}
function wobbleText(s, x, y, size, t, amp, color = '#ffd21f') {
  const r = rng(Math.floor(t * 20) * 97 + 1);
  const dys = [], rots = [];
  let prev = 0;
  for (let i = 0; i < s.length; i++) { const d = (r() - .5) * amp; dys.push(f(d - prev)); prev = d; rots.push(f((r() - .5) * amp * .8)); }
  const jx = (r() - .5) * amp * .6;
  return `<text x="${f(x + jx)}" y="${f(y)}" font-family="Inter" font-weight="900" font-size="${size}" text-anchor="middle" letter-spacing="-2"
    fill="${color}" stroke="${INK}" stroke-width="${f(size * .18)}" stroke-linejoin="round" paint-order="stroke" dy="${dys.join(' ')}" rotate="${rots.join(' ')}">${s}</text>`;
}

function firework(x, y, age, color) {
  if (age < 0 || age > 1.2) return '';
  const r = easeOut(clamp(age / .8)) * 180, op = 1 - clamp((age - .5) / .7);
  let o = '';
  for (let i = 0; i < 14; i++) { const a = i / 14 * Math.PI * 2;
    o += `<line x1="${f(x + Math.cos(a) * r * .55)}" y1="${f(y + Math.sin(a) * r * .55)}" x2="${f(x + Math.cos(a) * r)}" y2="${f(y + Math.sin(a) * r + age * 30)}" stroke="${color}" stroke-width="9" stroke-linecap="round" opacity="${f(op * 100) / 100}"/>`; }
  return o;
}


function nightBg(t, flash = 0) {
  let o = `<rect width="1080" height="1920" fill="url(#skyNight)"/>`;
  const r = rng(3);
  for (let i = 0; i < 70; i++) o += `<circle cx="${f(r() * 1080)}" cy="${f(r() * 760)}" r="${f(1 + r() * 2.5)}" fill="#fff" opacity="${f(.3 + .5 * Math.abs(Math.sin(t * 2 + i)))}"/>`;
  [[90], [990]].forEach(([x]) => {
    o += `<path d="M${x - 14},1160 L${x - 6},520 L${x + 6},520 L${x + 14},1160 Z" fill="#2b3350" ${OL}/><rect x="${x - 80}" y="440" width="160" height="90" rx="8" fill="#38425f" ${OL}/>`;
    for (let a = 0; a < 3; a++) for (let b = 0; b < 2; b++) o += `<circle cx="${x - 50 + a * 50}" cy="${465 + b * 40}" r="16" fill="#fffbe0"/>`;
    o += `<ellipse cx="${x}" cy="485" rx="260" ry="190" fill="url(#lightGlow)"/>`;
  });
  o += `<rect x="0" y="840" width="1080" height="320" fill="#141d33"/>`;
  const r2 = rng(9);
  for (let i = 0; i < 420; i++) o += `<circle cx="${f(r2() * 1080)}" cy="${f(860 + r2() * 280 + Math.sin(t * 6 + i) * (flash ? 6 : 2))}" r="9" fill="${['#ff5a5a', '#ffd21f', '#4da3ff', '#fff', '#ff8c1a'][i % 5]}" opacity=".55"/>`;
  if (flash) for (let i = 0; i < 26; i++) { const rr = rng(Math.floor(t * 12) * 31 + i); if (rr() < .5) o += `<circle cx="${f(rr() * 1080)}" cy="${f(860 + rr() * 280)}" r="${f(6 + rr() * 8)}" fill="#fff"/>`; }
  o += `<rect x="0" y="1160" width="1080" height="760" fill="url(#grassNight)"/>`;
  o += `<path d="M380,1160 L700,1160 L900,1920 L180,1920 Z" fill="#d9b779" stroke="#b8955a" stroke-width="4"/>`;
  return o;
}
function stumpsSvg(cx, base, s, bailsOff = 0, lean = 0) {
  let o = '';
  [-1, 0, 1].forEach(k => o += `<g transform="rotate(${f(k * lean)} ${f(cx + k * 26 * s)} ${base})"><rect x="${f(cx + k * 26 * s - 7 * s)}" y="${f(base - 210 * s)}" width="${f(14 * s)}" height="${f(210 * s)}" rx="4" fill="#f4e3c0" ${OL}/></g>`);
  if (!bailsOff) o += `<rect x="${f(cx - 36 * s)}" y="${f(base - 220 * s)}" width="${f(72 * s)}" height="${f(10 * s)}" rx="4" fill="#f4e3c0" ${OL}/>`;
  else [-1, 1].forEach(k => o += `<g transform="translate(${f(cx + k * (20 + bailsOff * 260) * s)},${f(base - 220 * s - bailsOff * 300 * s + bailsOff * bailsOff * 380 * s)}) rotate(${f(bailsOff * 700 * k)})"><rect x="${f(-18 * s)}" y="${f(-5 * s)}" width="${f(36 * s)}" height="${f(10 * s)}" rx="4" fill="#f4e3c0" ${OL}/></g>`);
  return o;
}

function cup(x, y, sc) {      // generic gold trophy; origin at base
  return `<g transform="translate(${f(x)},${f(y)}) scale(${sc})">
    <rect x="-70" y="-50" width="140" height="50" rx="8" fill="#5a3418" ${OL}/>
    <path d="M-40,-50 L40,-50 L26,-110 L-26,-110 Z" fill="url(#goldDark)" ${OL}/>
    <rect x="-12" y="-170" width="24" height="64" fill="url(#goldDark)" ${OL}/>
    <path d="M-110,-330 Q-150,-330 -146,-280 Q-140,-226 -76,-216 M110,-330 Q150,-330 146,-280 Q140,-226 76,-216" fill="none" stroke="${INK}" stroke-width="24" stroke-linecap="round"/>
    <path d="M-110,-330 Q-150,-330 -146,-280 Q-140,-226 -76,-216 M110,-330 Q150,-330 146,-280 Q140,-226 76,-216" fill="none" stroke="#ffc21a" stroke-width="12" stroke-linecap="round"/>
    <path d="M-110,-350 L110,-350 Q106,-200 0,-166 Q-106,-200 -110,-350 Z" fill="url(#gold)" ${OL}/>
    <ellipse cx="0" cy="-350" rx="110" ry="20" fill="#ffe27a" ${OL}/>
    <path d="M-70,-320 Q-66,-240 -30,-210" fill="none" stroke="#fff6c0" stroke-width="12" stroke-linecap="round" opacity=".8"/>
    <path d="M0,-300 l12,26 28,3 -21,19 6,28 -25,-14 -25,14 6,-28 -21,-19 28,-3 Z" fill="#fff6c0" opacity=".8"/></g>`;
}

/* =====================================================================
   v2 VISUAL STYLE: shading, rim light, depth of field, anime FX
   Episodes opt in with FX.shade / FX.rim / FX.blink = true and add
   fxDefs() to their <defs>.  Older episodes are unaffected.
   ===================================================================== */
const FX = { shade: false, rim: false, blink: false };
const SHADE_IDS = new Map();
function shadeFill(hex) {
  hex = hex.toLowerCase();
  if (!SHADE_IDS.has(hex)) SHADE_IDS.set(hex, 'sh' + hex.slice(1));
  return `url(#${SHADE_IDS.get(hex)})`;
}
function fxDefs(rimColor = '#fff1c4', coreColor = '#1a0b2e') {
  let d = '';
  SHADE_IDS.forEach((id, hex) => {
    d += `<linearGradient id="${id}" x1="0" y1="0" x2=".85" y2="1"><stop offset="0" stop-color="${mixHex(hex, '#ffffff', .3)}"/><stop offset=".45" stop-color="${hex}"/><stop offset="1" stop-color="${mixHex(hex, '#10061f', .42)}"/></linearGradient>`;
  });
  d += `<filter id="charFx" x="-15%" y="-8%" width="130%" height="116%" color-interpolation-filters="sRGB">
    <feOffset in="SourceAlpha" dx="8" dy="8" result="o1"/><feComposite in="SourceAlpha" in2="o1" operator="out" result="b1"/>
    <feGaussianBlur in="b1" stdDeviation="2.5" result="b1b"/><feFlood flood-color="${rimColor}" flood-opacity=".95"/><feComposite in2="b1b" operator="in" result="rim"/>
    <feOffset in="SourceAlpha" dx="-12" dy="-10" result="o2"/><feComposite in="SourceAlpha" in2="o2" operator="out" result="b2"/>
    <feGaussianBlur in="b2" stdDeviation="7" result="b2b"/><feFlood flood-color="${coreColor}" flood-opacity=".5"/><feComposite in2="b2b" operator="in" result="core"/>
    <feComposite in="core" in2="SourceAlpha" operator="in" result="coreIn"/><feComposite in="rim" in2="SourceAlpha" operator="in" result="rimIn"/>
    <feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="coreIn"/><feMergeNode in="rimIn"/></feMerge></filter>
  <linearGradient id="kBeard" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a1d16"/><stop offset=".6" stop-color="#150e0b"/><stop offset="1" stop-color="#080505"/></linearGradient>
  <linearGradient id="kHair" x1="0" y1="0" x2=".6" y2="1"><stop offset="0" stop-color="#3a2a20"/><stop offset=".5" stop-color="#1a1210"/><stop offset="1" stop-color="#0b0807"/></linearGradient>
  <radialGradient id="kIris" cx=".4" cy=".35" r=".7"><stop offset="0" stop-color="#9a6a42"/><stop offset=".6" stop-color="#5a3420"/><stop offset="1" stop-color="#2a170c"/></radialGradient>
  <filter id="dof" x="0" y="0" width="100%" height="100%"><feGaussianBlur stdDeviation="3.2"/></filter>
  <filter id="dofStrong" x="0" y="0" width="100%" height="100%"><feGaussianBlur stdDeviation="7"/></filter>
  <filter id="glowFx" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="10" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <filter id="invert"><feColorMatrix type="matrix" values="-1 0 0 0 1  0 -1 0 0 1  0 0 -1 0 1  0 0 0 1 0"/></filter>
  <radialGradient id="vignette" cx=".5" cy=".45" r=".75"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#05010d" stop-opacity=".62"/></radialGradient>
  <radialGradient id="bloom"><stop offset="0" stop-color="#fff4d6" stop-opacity=".55"/><stop offset="1" stop-color="#fff4d6" stop-opacity="0"/></radialGradient>
  <linearGradient id="beamGrad" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff6d8" stop-opacity=".55"/><stop offset="1" stop-color="#fff6d8" stop-opacity="0"/></linearGradient>`;
  return d;
}
const bgLayer = (svg, strong) => `<g filter="url(#${strong ? 'dofStrong' : 'dof'})">${svg}</g>`;
function vignette() { return `<rect width="1080" height="1920" fill="url(#vignette)"/>`; }
function lightBeams(t, beams) {   // beams: [[x, angleDeg, width]]
  return beams.map(([x, a, w], i) => `<path d="M${x - 30},-40 L${x + 30},-40 L${f(x + Math.tan(a * Math.PI / 180) * 1900 + w)},1900 L${f(x + Math.tan(a * Math.PI / 180) * 1900 - w)},1900 Z" fill="url(#beamGrad)" opacity="${f((.3 + .12 * Math.sin(t * 1.3 + i)) * 100) / 100}" filter="url(#dofStrong)" style="mix-blend-mode:screen"/>`).join('');
}
function dust(t, n = 40, seed = 5) {     // floating light motes
  const r = rng(seed); let o = '';
  for (let i = 0; i < n; i++) { const x = (r() * 1080 + t * (10 + r() * 30)) % 1080, y = (r() * 1920 - t * (20 + r() * 40) + 1920 * 4) % 1920;
    o += `<circle cx="${f(x)}" cy="${f(y)}" r="${f(2 + r() * 5)}" fill="#fff6d8" opacity="${f((.25 + .35 * Math.abs(Math.sin(t * 2 + i))) * 100) / 100}"/>`; }
  return o;
}
function aura(x, y, sc, t, c1 = '#ff3b1f', c2 = '#ffd21f') {   // anime power-up flame aura behind a character
  let o = '';
  [[1.0, c1, .85], [.8, c2, .9]].forEach(([k, c, op], layer) => {
    let d = '';
    const N = 26;
    for (let i = 0; i <= N; i++) {
      const a = Math.PI * (i / N) + Math.PI;        // upper half
      const flick = 1 + .18 * Math.sin(t * 22 + i * 2.1 + layer) + .1 * Math.sin(t * 13 + i * 5);
      const rx = 330 * k * (i % 2 ? .82 : flick), ry = 620 * k * (i % 2 ? .86 : flick * 1.08);
      d += (i ? 'L' : 'M') + f(Math.cos(a) * rx) + ',' + f(-560 + Math.sin(a) * ry * .75);
    }
    d += ` Q${f(260 * k)},-300 0,-260 Q${f(-260 * k)},-300 ${f(-330 * k)},-560 Z`;
    o += `<path d="${d}" fill="${c}" opacity="${op}"/>`;
  });
  return `<g transform="translate(${f(x)},${f(y)}) scale(${sc})" filter="url(#glowFx)">${o}</g>`;
}
function petals(t, n = 26, seed = 8) {
  const r = rng(seed); let o = '';
  for (let i = 0; i < n; i++) { const x = (r() * 1300 - 100 + t * 90 + Math.sin(t + i) * 40) % 1180 - 50, y = (r() * 1920 + t * (120 + r() * 80)) % 1980 - 40;
    o += `<ellipse cx="${f(x)}" cy="${f(y)}" rx="16" ry="9" fill="#ffb7d5" stroke="#e0709e" stroke-width="2" transform="rotate(${f(t * 120 + i * 50)} ${f(x)} ${f(y)})"/>`; }
  return o;
}
function sweatDrop(x, y, s = 1) {
  return `<path transform="translate(${f(x)},${f(y)}) scale(${s})" d="M0,-40 Q26,0 0,22 Q-26,0 0,-40 Z" fill="#8fd8ff" stroke="${INK}" stroke-width="5"/>`;
}

/* ---- auction hall (episode 5) ---- */
function auctionBg(t, screenText = 'AUCTION 2027', sub = 'LOT 1') {
  let o = `<rect width="1080" height="1920" fill="url(#hallGrad)"/>`;
  // LED wall
  o += `<rect x="90" y="260" width="900" height="520" rx="18" fill="#0a0f2e" stroke="#2b3a8a" stroke-width="10"/>`;
  for (let i = 0; i < 18; i++) o += `<line x1="${110 + i * 48}" y1="275" x2="${110 + i * 48}" y2="765" stroke="#16205a" stroke-width="3"/>`;
  o += `<text x="540" y="470" font-family="Inter" font-weight="900" font-size="104" text-anchor="middle" fill="#ffd84a" opacity="${f((.85 + .15 * Math.sin(t * 3)) * 100) / 100}">${screenText}</text>`;
  o += `<text x="540" y="580" font-family="Inter" font-weight="900" font-size="58" text-anchor="middle" fill="#7fd6ff" letter-spacing="8">${sub}</text>`;
  // stage spotlights rig
  o += `<rect x="0" y="120" width="1080" height="34" fill="#141833"/>`;
  [140, 380, 700, 940].forEach((x, i) => o += `<path d="M${x - 30},150 L${x + 30},150 L${x + 22},200 L${x - 22},200 Z" fill="#2b3150" stroke="${INK}" stroke-width="5"/><ellipse cx="${x}" cy="202" rx="20" ry="7" fill="#fff6d8"/>`);
  // stage floor with reflection
  o += `<path d="M0,1060 L1080,1060 L1080,1920 L0,1920 Z" fill="url(#floorGrad)"/>`;
  o += `<path d="M0,1060 L1080,1060" stroke="#6a4cc9" stroke-width="6"/>`;
  for (let i = 1; i < 9; i++) o += `<line x1="${540 + (i - 4.5) * 90}" y1="1060" x2="${540 + (i - 4.5) * 400}" y2="1920" stroke="#ffffff" stroke-opacity=".05" stroke-width="4"/>`;
  // crowd of bidders silhouettes in the back
  const r = rng(4);
  for (let i = 0; i < 14; i++) { const x = 40 + i * 78 + r() * 20, y = 1000 + r() * 20;
    o += `<ellipse cx="${f(x)}" cy="${f(y - 70)}" rx="26" ry="30" fill="#1c1640"/><path d="M${f(x - 46)},${f(y + 60)} Q${f(x - 44)},${f(y - 40)} ${f(x)},${f(y - 40)} Q${f(x + 44)},${f(y - 40)} ${f(x + 46)},${f(y + 60)} Z" fill="#1c1640"/>`; }
  return o;
}
function bidTable(x, y, w, cloth, label) {
  return `<g transform="translate(${x},${y})">
    <rect x="${-w / 2}" y="0" width="${w}" height="40" rx="8" fill="${mixHex(cloth, '#ffffff', .25)}" stroke="${INK}" stroke-width="6"/>
    <path d="M${-w / 2 + 6},40 L${w / 2 - 6},40 L${w / 2 - 20},300 L${-w / 2 + 20},300 Z" fill="${cloth}" stroke="${INK}" stroke-width="6"/>
    <path d="M${-w / 2 + 30},60 L${-w / 2 + 44},290 M${w / 2 - 30},60 L${w / 2 - 44},290" stroke="${mixHex(cloth, '#000000', .3)}" stroke-width="8" opacity=".6"/>
    <text x="0" y="170" font-family="Inter" font-weight="900" font-size="40" text-anchor="middle" fill="#fff" stroke="${INK}" stroke-width="6" paint-order="stroke">${label}</text></g>`;
}
function paddle(x, y, rot, color, num, glow = 0) {
  return `<g transform="translate(${f(x)},${f(y)}) rotate(${f(rot)})">
    ${glow ? `<circle cx="0" cy="-120" r="${f(110 + glow * 30)}" fill="${color}" opacity=".35" filter="url(#glowFx)"/>` : ''}
    <rect x="-9" y="-40" width="18" height="120" rx="6" fill="#6b4a2e" stroke="${INK}" stroke-width="5"/>
    <circle cx="0" cy="-110" r="78" fill="#fff" stroke="${INK}" stroke-width="7"/>
    <circle cx="0" cy="-110" r="62" fill="${color}"/>
    <text x="0" y="-88" font-family="Inter" font-weight="900" font-size="58" text-anchor="middle" fill="#fff">${num}</text></g>`;
}
const AUCTION_DEFS = `<linearGradient id="hallGrad" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b0820"/><stop offset=".55" stop-color="#2a1458"/><stop offset="1" stop-color="#3a1a6e"/></linearGradient>
  <linearGradient id="floorGrad" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3b2580"/><stop offset="1" stop-color="#140b33"/></linearGradient>`;

function scanner(x, y, w, h, lt, label, value, color = '#3dff8a') {   // anime power-scanner HUD
  let o = `<g transform="translate(${x},${y})" font-family="JetBrains Mono, monospace" font-weight="800">`;
  o += `<rect x="${-w / 2}" y="${-h / 2}" width="${w}" height="${h}" fill="${color}" fill-opacity=".1" stroke="${color}" stroke-width="4"/>`;
  [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(([a, b]) => o += `<path d="M${a * w / 2},${b * (h / 2 - 40)} L${a * w / 2},${b * h / 2} L${a * (w / 2 - 40)},${b * h / 2}" fill="none" stroke="${color}" stroke-width="12"/>`);
  const sy = -h / 2 + ((lt * 400) % h);
  o += `<line x1="${-w / 2}" y1="${f(sy)}" x2="${w / 2}" y2="${f(sy)}" stroke="${color}" stroke-width="5" opacity=".7"/>`;
  o += `<text x="${-w / 2 + 24}" y="${-h / 2 + 52}" font-size="38" fill="${color}">${label}</text>`;
  o += `<text x="0" y="${h / 2 - 40}" font-size="${value.length > 14 ? 70 : 80}" text-anchor="middle" fill="${color}" stroke="#03120a" stroke-width="8" paint-order="stroke">${value}</text>`;
  return o + `</g>`;
}
function shockwave(x, y, u, color = '#fff') {
  if (u <= 0 || u >= 1) return '';
  return `<circle cx="${x}" cy="${y}" r="${f(60 + u * 900)}" fill="none" stroke="${color}" stroke-width="${f(40 * (1 - u))}" opacity="${f((1 - u) * 90) / 100}"/>`;
}
function letterbox(u) { const h = 150 * u; return u > 0 ? `<rect width="1080" height="${f(h)}" fill="#000"/><rect y="${f(1920 - h)}" width="1080" height="${f(h)}" fill="#000"/>` : ''; }

/* ---- golden-hour Test ground (episode 8) ---- */
function goldenBg(t, sunY = 900) {
  let o = `<rect width="1080" height="1920" fill="url(#goldSky)"/>`;
  o += `<circle cx="540" cy="${sunY}" r="420" fill="url(#sunHalo)"/><circle cx="540" cy="${sunY}" r="120" fill="#fff4d0"/>`;
  for (let i = 0; i < 9; i++) { const a = -Math.PI / 2 + (i - 4) * .22 + Math.sin(t * .3 + i) * .02;
    o += `<path d="M540,${sunY} L${f(540 + Math.cos(a - .04) * 1600)},${f(sunY + Math.sin(a - .04) * 1600)} L${f(540 + Math.cos(a + .04) * 1600)},${f(sunY + Math.sin(a + .04) * 1600)} Z" fill="#fff1c8" opacity=".09"/>`; }
  // stadium silhouette
  o += `<path d="M0,1010 L0,930 Q160,880 300,900 L300,860 L340,860 L340,900 Q540,870 740,900 L740,860 L780,860 L780,900 Q920,880 1080,930 L1080,1010 Z" fill="#3a1d3e"/>`;
  [[110, 640], [970, 640]].forEach(([x, y]) => o += `<path d="M${x - 8},1000 L${x - 4},${y} L${x + 4},${y} L${x + 8},1000 Z" fill="#2e1630"/><rect x="${x - 50}" y="${y - 50}" width="100" height="54" rx="6" fill="#2e1630"/>`);
  o += `<rect x="0" y="1000" width="1080" height="920" fill="url(#goldGrass)"/>`;
  for (let i = 0; i < 7; i++) { const y0 = 1000 + Math.pow(i / 7, 1.6) * 920, y1 = 1000 + Math.pow((i + .5) / 7, 1.6) * 920;
    o += `<rect x="0" y="${f(y0)}" width="1080" height="${f(y1 - y0)}" fill="#fff" opacity=".05"/>`; }
  o += `<path d="M470,1000 L610,1000 L800,1920 L280,1920 Z" fill="#d8b27a" opacity=".9"/>`;
  return o;
}
const GOLD_DEFS = `<linearGradient id="goldSky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3b2a6a"/><stop offset=".35" stop-color="#c2577a"/><stop offset=".55" stop-color="#f59a5a"/><stop offset=".7" stop-color="#ffd38a"/></linearGradient>
  <radialGradient id="sunHalo"><stop offset="0" stop-color="#fff2c4" stop-opacity=".9"/><stop offset=".4" stop-color="#ffc878" stop-opacity=".35"/><stop offset="1" stop-color="#ff9a5a" stop-opacity="0"/></radialGradient>
  <linearGradient id="goldGrass" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8fa84a"/><stop offset=".4" stop-color="#5e8a3a"/><stop offset="1" stop-color="#2e5226"/></linearGradient>`;

function easeIn2(u) { return u * u * u; }

/* Kohli's cover drive: high backlift -> straight bat down past the front pad (contact at .45)
   -> high, held follow-through over the front shoulder. Local hand position + bat angle. */
function drivePath(u) {
  const K = [[0, 120, -610, -152], [.25, 70, -560, -110], [.45, -30, -400, 6], [.7, -110, -560, 120], [1, -120, -720, 172]];
  let i = 0; while (i < K.length - 2 && u > K[i + 1][0]) i++;
  const [u0, x0, y0, a0] = K[i], [u1, x1, y1, a1] = K[i + 1], q = clamp((u - u0) / (u1 - u0)), e = q * q * (3 - 2 * q);
  return { hx: lerp(x0, x1, e), hy: lerp(y0, y1, e), ang: lerp(a0, a1, e) };
}
function driveBatTip(u, sc, ox, oy, step, lefty) {   // screen position of the bat tip (for smear trails)
  const { hx, hy, ang } = drivePath(u), r = ang * Math.PI / 180, k = easeOut(step || 0);
  const lx = hx - Math.sin(r) * 324, ly = hy + Math.cos(r) * 324;
  const rot = -9 * k * Math.PI / 180, py = ly + 300, rx = lx * Math.cos(rot) - py * Math.sin(rot), ry = lx * Math.sin(rot) + py * Math.cos(rot) - 300;
  return [ox + (rx - 70 * k) * sc * (lefty ? 1 : -1), oy + (ry + 64 + 80 * k) * sc];
}
function driveContact(sc, ox, oy, step, lefty) {
  const { hx, hy, ang } = drivePath(.45), r = ang * Math.PI / 180, k = easeOut(step || 0);
  const lx = hx - Math.sin(r) * 210, ly = hy + Math.cos(r) * 210;
  const rot = -9 * k * Math.PI / 180, py = ly + 300, rx = lx * Math.cos(rot) - py * Math.sin(rot), ry = lx * Math.sin(rot) + py * Math.cos(rot) - 300;
  return [ox + (rx - 70 * k) * sc * (lefty ? 1 : -1), oy + (ry + 64 + 80 * k) * sc];
}
