/* =====================================================================
   3D JOINT-BASED BATTING RIG (CricAnimeBuzz)
   Why: the old 2D rig faced the camera with a rigid upright torso, and its swing pose
   was authored left-handed. This rig poses a real skeleton (feet, knees, pelvis, spine,
   shoulders, elbows, hands, bat) in 3D with fixed limb lengths, solves knees/elbows with
   2-bone IK, then projects it into the shot's camera and draws it with the existing
   cartoon character designs (heads, kits, pads, gloves, shoes).

   World frame for a RIGHT-handed batter (left-handers are mirrored: z -> -z):
     x -> towards the bowler, y -> up, z -> the off side (where his chest faces in his stance).
   Views:  'point'  = square-on camera on the off side (screen x = x, bowler to the right)
           'bowler' = TV camera behind the bowler  (screen x = -z, off side on the left)
   Units match the cartoon rig (a standing player ~ 900 tall at scale 1).
   ===================================================================== */
const V = {
  add: (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]], sub: (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]],
  mul: (a, k) => [a[0] * k, a[1] * k, a[2] * k], dot: (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2],
  len: a => Math.hypot(a[0], a[1], a[2]), norm: a => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; },
  cross: (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]],
  lerp: (a, b, u) => [lerp(a[0], b[0], u), lerp(a[1], b[1], u), lerp(a[2], b[2], u)],
};
const THIGH = 150, SHIN = 150, UPPER = 125, FORE = 120, BAT_LEN = 324;

function ik(root, target, l1, l2, pole) {     // 2-bone IK: joint position bending towards `pole`
  const d = V.sub(target, root), dist = clamp(V.len(d), 1, l1 + l2 - .5), dir = V.norm(d);
  const a = (l1 * l1 + dist * dist - l2 * l2) / (2 * dist), h = Math.sqrt(Math.max(0, l1 * l1 - a * a));
  const pv = V.sub(pole, root); let perp = V.sub(pv, V.mul(dir, V.dot(pv, dir)));
  perp = V.len(perp) < 1e-3 ? [0, 0, 1] : V.norm(perp);
  return V.add(root, V.add(V.mul(dir, a), V.mul(perp, h)));
}

/* ---------- shot keyframes (right-handed frame) ----------
   fF/fB front & back ankle, tF/tB toe directions, heel = back-heel lift (0 flat .. 1 on toe),
   hip pelvis centre, chest base of neck, sAx shoulder axis (back -> front shoulder),
   hand top-hand grip, bat unit direction from the grip to the toe of the bat, look = eye direction. */
const KF = {};
const P = o => Object.assign({ tF: [0, 0, 1], tB: [0, 0, 1], heel: 0, look: 1 }, o);
// Virat Kohli: slightly crouched, still-headed stance; late small back-foot trigger, high backlift with an open face;
// front foot to the pitch of the ball, head over the front knee, straight bat beside the pad; compact, balanced high finish.
KF.kohliStance = P({ fF: [78, 0, 0], fB: [-78, 0, 0], hip: [0, 270, -16], chest: [8, 546, 26], sAx: [1, -.02, -.12], hand: [-6, 330, 92], bat: [-.28, -.93, .22] });
KF.kohliDrive = [
  [0.00, KF.kohliStance],
  [0.28, P({ fF: [70, 0, 0], fB: [-96, 0, 12], hip: [-8, 268, -12], chest: [0, 538, 24], sAx: [1, -.02, -.12], hand: [-58, 565, 66], bat: [-.38, .83, .4] })],
  [0.52, P({ fF: [238, 0, 46], tF: [.85, 0, .5], fB: [-96, 0, 12], tB: [.3, 0, 1], heel: .5, hip: [96, 246, 8], chest: [200, 502, 46], sAx: [.97, -.15, -.1], hand: [64, 600, 70], bat: [-.33, .86, .38] })],
  [0.70, P({ fF: [240, 0, 46], tF: [.85, 0, .5], fB: [-92, 0, 12], tB: [.3, 0, 1], heel: .8, hip: [118, 232, 14], chest: [230, 482, 56], sAx: [.95, -.25, -.1], hand: [252, 300, 118], bat: [.12, -.97, .2] })],
  [1.00, P({ fF: [240, 0, 46], tF: [.85, 0, .5], fB: [-80, 0, 16], tB: [.3, 0, 1], heel: 1, hip: [122, 240, 16], chest: [214, 506, 46], sAx: [.86, -.05, -.5], hand: [440, 690, 30], bat: [-.22, .9, -.38] })],
];
KF.kohliDriveContact = .70;
// Chris Gayle (left-handed, mirrored): very wide, still base; minimal front-foot movement that opens to the leg side;
// big, timed swing through the line and a full finish over the front shoulder.
// Rohit Sharma pull: rocks back and across onto the back foot, front leg comes up, pivots, bat horizontal at chest
// height through a short ball, then wraps right round the front shoulder; front leg still in the air.
KF.rohitStance = P({ fF: [80, 0, 0], fB: [-80, 0, 0], hip: [0, 270, -14], chest: [6, 546, 24], sAx: [1, -.02, -.12], hand: [-6, 330, 92], bat: [-.28, -.93, .22] });
KF.rohitPull = [
  [0.00, KF.rohitStance],
  [0.32, P({ fF: [74, 0, 0], fB: [-118, 0, 30], tB: [.2, 0, 1], hip: [-34, 272, 2], chest: [-34, 548, 22], sAx: [1, -.02, -.12], hand: [-76, 604, 56], bat: [-.36, .84, .4] })],
  [0.62, P({ fF: [70, 46, -24], tF: [.7, 0, -.7], fB: [-124, 0, 34], tB: [.5, 0, .86], hip: [-52, 264, 4], chest: [-44, 524, 8], sAx: [.62, -.04, -.78], hand: [96, 506, 40], bat: [.78, .12, .6] })],
  [0.78, P({ fF: [64, 64, -40], tF: [.5, 0, -.86], fB: [-124, 0, 34], tB: [.35, 0, -.4], heel: .3, hip: [-48, 265, 2], chest: [-46, 528, -4], sAx: [.35, -.02, -.94], hand: [50, 560, -50], bat: [.35, .2, -.91] })],
  [1.00, P({ fF: [58, 74, -54], tF: [.3, 0, -.95], fB: [-124, 0, 34], tB: [.2, 0, -.98], heel: .5, hip: [-44, 266, 0], chest: [-46, 532, -12], sAx: [.1, 0, -.99], hand: [14, 650, -64], bat: [-.82, .46, -.34] })],
];
KF.rohitPullContact = .62;
KF.gayleStance = P({ fF: [105, 0, 0], fB: [-105, 0, 0], hip: [0, 274, -10], chest: [0, 540, 20], sAx: [1, 0, -.08], hand: [-10, 330, 90], bat: [-.3, -.92, .2] });
KF.gayleSlog = [
  [0.00, KF.gayleStance],
  [0.40, P({ fF: [105, 0, 0], fB: [-105, 0, 0], hip: [-6, 272, -10], chest: [-4, 540, 20], sAx: [1, 0, -.08], hand: [-70, 592, 60], bat: [-.5, .78, .36] })],
  [0.70, P({ fF: [140, 0, -30], tF: [.6, 0, -.8], fB: [-105, 0, 0], heel: .5, hip: [40, 262, -8], chest: [72, 520, 10], sAx: [.98, -.12, -.15], hand: [110, 360, 118], bat: [.3, -.92, .25] })],
  [1.00, P({ fF: [140, 0, -30], tF: [.6, 0, -.8], fB: [-100, 0, 0], heel: 1, hip: [50, 268, -14], chest: [80, 536, -6], sAx: [.35, 0, -.94], hand: [150, 760, -20], bat: [-.5, .5, -.7] })],
];
KF.gayleSlogContact = .70;
// AB de Villiers scoop: low hands, front foot forward and across, drops onto the back knee, bat face up
// in front of the body, then paddles the ball up over the keeper with a lift of the hands.
KF.abdStance = P({ fF: [70, 0, 0], fB: [-70, 0, 0], hip: [0, 285, -10], chest: [6, 548, 24], sAx: [1, -.02, -.1], hand: [-5, 335, 90], bat: [-.25, -.94, .22] });
KF.abdScoop = [
  [0.00, KF.abdStance],
  [0.25, P({ fF: [70, 0, 0], fB: [-70, 0, 0], hip: [-4, 283, -8], chest: [2, 548, 24], sAx: [1, -.02, -.1], hand: [-42, 500, 72], bat: [-.35, .86, .35] })],
  [0.60, P({ fF: [150, 0, 72], tF: [.7, 0, .7], fB: [-70, 0, 34], tB: [.2, 0, 1], heel: 1, hip: [40, 150, 26], chest: [92, 400, 64], sAx: [.95, -.2, -.12], hand: [150, 268, 150], bat: [.1, .2, .97] })],
  [0.72, P({ fF: [150, 0, 72], tF: [.7, 0, .7], fB: [-70, 0, 34], tB: [.2, 0, 1], heel: 1, hip: [40, 152, 26], chest: [90, 404, 62], sAx: [.95, -.2, -.12], hand: [142, 330, 142], bat: [-.2, .75, .62] })],
  [1.00, P({ fF: [150, 0, 72], tF: [.7, 0, .7], fB: [-70, 0, 34], tB: [.2, 0, 1], heel: 1, hip: [40, 158, 24], chest: [84, 414, 56], sAx: [.95, -.18, -.12], hand: [120, 420, 120], bat: [-.4, .85, .3], look: -1 })],
];
KF.abdScoopContact = .72;
// MS Dhoni helicopter shot (from reference footage): open, slightly crouched stance with a high backlift;
// a short stride, then a fast downswing that meets a yorker right at the front toe with the bottom hand dominant;
// the wrists whip the bat up towards the bowler and it loops over the head once, finishing over the leg-side shoulder,
// then the bat comes straight back down as he moves off.
KF.dhoniStance = P({ fF: [82, 0, 0], fB: [-82, 0, 0], hip: [0, 262, -14], chest: [8, 536, 24], sAx: [1, -.02, -.12], hand: [-10, 340, 90], bat: [-.3, -.92, .22] });
KF.dhoniHeli = [
  [0.00, KF.dhoniStance],
  [0.26, P({ fF: [104, 0, 6], fB: [-86, 0, 0], hip: [-6, 262, -12], chest: [-4, 538, 22], sAx: [1, -.02, -.12], hand: [-80, 610, 56], bat: [-.5, .76, .42] })],
  [0.48, P({ fF: [140, 0, 22], tF: [.8, 0, .6], fB: [-86, 0, 6], heel: .3, hip: [28, 248, -2], chest: [70, 516, 30], sAx: [.98, -.12, -.12], hand: [128, 262, 118], bat: [.22, -.95, .18] })],
  [0.56, P({ fF: [140, 0, 22], tF: [.8, 0, .6], fB: [-86, 0, 6], heel: .5, hip: [30, 254, -4], chest: [62, 526, 24], sAx: [.96, -.05, -.25], hand: [190, 400, 96], bat: [.62, .74, .2] })],
  [0.64, P({ fF: [140, 0, 22], tF: [.8, 0, .6], fB: [-86, 0, 6], heel: .7, hip: [28, 258, -8], chest: [50, 534, 14], sAx: [.85, 0, -.5], hand: [150, 600, 190], bat: [.3, .88, -.36] })],
  [0.73, P({ fF: [140, 0, 22], tF: [.8, 0, .6], fB: [-86, 0, 6], heel: .9, hip: [24, 262, -10], chest: [36, 538, 4], sAx: [.7, 0, -.72], hand: [90, 560, 70], bat: [-.55, .6, -.55] })],
  [0.82, P({ fF: [140, 0, 22], tF: [.8, 0, .6], fB: [-86, 0, 6], heel: 1, hip: [22, 262, -10], chest: [30, 538, 0], sAx: [.6, 0, -.8], hand: [80, 500, 90], bat: [-.75, .3, -.6] })],
  // ...and straight away the bat drops back down as he sets off for the run
  [1.00, P({ fF: [140, 0, 22], tF: [.8, 0, .6], fB: [-86, 0, 6], heel: 1, hip: [26, 262, -8], chest: [40, 538, 10], sAx: [.85, 0, -.5], hand: [70, 370, 70], bat: [.3, -.93, .2] })],
];
KF.dhoniHeliFinish = .82;
KF.dhoniHeliContact = .48;

function poseAt(keys, u) {
  u = clamp(u);
  let i = 0; while (i < keys.length - 2 && u > keys[i + 1][0]) i++;
  const [u0, A] = keys[i], [u1, B] = keys[i + 1], q = clamp((u - u0) / (u1 - u0)), e = q * q * (3 - 2 * q);
  const out = {};
  for (const k of Object.keys(A)) {
    const a = A[k], b = B[k] === undefined ? a : B[k];
    out[k] = Array.isArray(a) ? V.lerp(a, b, e) : lerp(a, b, e);
  }
  out.sAx = V.norm(out.sAx); out.bat = V.norm(out.bat); out.tF = V.norm(out.tF); out.tB = V.norm(out.tB);
  return out;
}
function skeleton(pose) {                  // full joint set from a pose (right-handed frame)
  const s = pose, hAx = V.norm([s.sAx[0], 0, s.sAx[2] * .6]), up = V.norm(V.sub(s.chest, s.hip));
  const shC = V.sub(s.chest, V.mul(up, 30)), shF = V.add(shC, V.mul(s.sAx, 104)), shB = V.sub(shC, V.mul(s.sAx, 104));
  const hipF = V.add(s.hip, V.mul(hAx, 46)), hipB = V.sub(s.hip, V.mul(hAx, 46));
  const kneeF = ik(hipF, s.fF, THIGH, SHIN, V.add(s.fF, V.add(V.mul(s.tF, 240), [0, 120, 0])));
  const kneeB = ik(hipB, s.fB, THIGH, SHIN, V.add(s.fB, V.add(V.mul(s.tB, 240), [0, 120, 0])));
  const handT = s.hand, handB = V.add(s.hand, V.mul(s.bat, 40));
  const elbT = ik(shF, handT, UPPER, FORE, V.add(shF, [90, -60, 120]));    // front (top-hand) elbow: up and out towards the ball
  const elbB = ik(shB, handB, UPPER, FORE, V.add(shB, [-40, -180, 60]));   // bottom-hand elbow: down, tucked
  const neck = V.add(s.chest, V.mul(up, 72));
  const tip = V.add(handT, V.mul(s.bat, BAT_LEN));
  return { ...s, up, shF, shB, hipF, hipB, kneeF, kneeB, handT, handB, elbT, elbB, neck, tip };
}


/* Kohli in profile, facing +x (towards the bowler in the square-on 'point' view).
   Same local frame as the front heads: neck ~ y -600, crown ~ y -900. */
function kohliProfileHead(p, s, skin) {
  const hc = p.hairColor, e = s.expr || 'angry';
  let o = '';
  o += `<path d="M-40,-600 Q-96,-640 -100,-730 Q-102,-830 -40,-884 Q20,-902 62,-862 Q84,-830 86,-778 L90,-752 Q96,-736 118,-702 Q120,-690 96,-686 Q98,-672 94,-662 Q100,-640 88,-612 Q70,-586 20,-588 Z" fill="${skin}" ${OL}/>`;
  o += `<ellipse cx="-22" cy="-724" rx="15" ry="27" fill="${skin}" ${OL}/><path d="M-28,-738 Q-18,-726 -26,-712" fill="none" stroke="${INK}" stroke-width="4"/>`;
  // dense beard along the jaw, sharp cheek line
  if (!p.young) {   // the teenage Kohli is clean-shaven
    o += `<path d="M-6,-764 L4,-764 Q8,-706 46,-676 Q70,-688 86,-676 Q98,-664 94,-650 Q100,-636 88,-612 Q70,-586 20,-588 Q-30,-594 -44,-640 Q-30,-700 -6,-764 Z" fill="${hc}" ${OL}/>`;
    o += `<path d="M62,-684 Q82,-694 100,-682 Q92,-672 70,-674 Z" fill="${hc}" ${OL}/>`;
  }
  o += `<path d="M80,-660 L96,-662" stroke="#7a2a22" stroke-width="6" stroke-linecap="round"/>`;
  // eye on the ball + heavy straight brow
  if (e === 'calm') o += `<path d="M44,-742 Q58,-734 72,-742" fill="none" stroke="${INK}" stroke-width="6" stroke-linecap="round"/>`;
  else o += `<path d="M44,-744 Q60,-756 74,-744 Q60,-736 44,-744 Z" fill="#fff" stroke="${INK}" stroke-width="5"/><circle cx="66" cy="-745" r="5.5" fill="#2a170c"/>`;
  o += `<path d="M36,-770 L84,${e === 'angry' ? -758 : -768}" stroke="${hc}" stroke-width="12" stroke-linecap="round"/>`;
  o += `<path d="M90,-750 Q100,-724 112,-706" fill="none" stroke="#9a5a3e" stroke-width="3"/>`;
  // faded sides + quiff swept up and forward
  o += `<path d="M-96,-760 Q-100,-820 -60,-852 L-10,-846 Q-30,-800 -40,-764 Z" fill="${hc}" opacity=".45"/>`;
  o += `<path d="M-98,-790 Q-108,-880 -40,-918 Q30,-948 96,-904 Q78,-896 74,-866 Q40,-850 0,-858 Q-50,-846 -78,-790 Z" fill="${hc}" ${OL}/>`;
  o += `<path d="M-60,-890 Q0,-926 70,-906 M-50,-866 Q0,-896 52,-882" fill="none" stroke="#5a4636" stroke-width="5" stroke-linecap="round"/>`;
  return o;
}

/* Rohit in profile, facing +x: round face, full trimmed beard, short faded hair, optional ODI cap with the peak forward. */
function rohitProfileHead(p, s, skin) {
  const hc = p.hairColor, e = s.expr || 'angry';
  let o = '';
  o += `<path d="M-46,-600 Q-104,-640 -106,-736 Q-106,-842 -36,-890 Q30,-906 70,-866 Q94,-832 96,-782 L100,-756 Q108,-738 124,-708 Q126,-694 102,-690 Q106,-672 100,-660 Q106,-636 92,-610 Q72,-582 18,-584 Z" fill="${skin}" ${OL}/>`;
  o += `<ellipse cx="-24" cy="-726" rx="16" ry="28" fill="${skin}" ${OL}/><path d="M-30,-740 Q-20,-728 -28,-714" fill="none" stroke="${INK}" stroke-width="4"/>`;
  o += `<path d="M-8,-770 L4,-770 Q10,-712 52,-686 Q74,-694 92,-684 Q104,-670 100,-656 Q108,-632 92,-606 Q72,-578 18,-580 Q-34,-588 -50,-640 Q-34,-706 -8,-770 Z" fill="${hc}" opacity=".92" ${OL}/>`;
  o += `<path d="M66,-690 Q86,-700 104,-688 Q96,-678 74,-680 Z" fill="${hc}" ${OL}/>`;
  o += `<path d="M84,-664 L100,-666" stroke="#7a2a22" stroke-width="6" stroke-linecap="round"/>`;
  if (e === 'calm' || e === 'happy') o += `<path d="M48,-746 Q62,-738 76,-746" fill="none" stroke="${INK}" stroke-width="6" stroke-linecap="round"/>`;
  else o += `<path d="M48,-748 Q64,-760 78,-748 Q64,-740 48,-748 Z" fill="#fff" stroke="${INK}" stroke-width="5"/><circle cx="70" cy="-749" r="5.5" fill="#2a170c"/>`;
  o += `<path d="M40,-774 L88,${e === 'angry' ? -764 : -772}" stroke="${hc}" stroke-width="12" stroke-linecap="round"/>`;
  if (s.cap) {
    const cc = s.cap === true ? '#1a3a8a' : s.cap, dk = mixHex(cc, '#000000', .3);
    o += `<path d="M-104,-790 Q-112,-920 -10,-926 Q80,-922 96,-806 Z" fill="${cc}" ${OL}/>`;
    o += `<path d="M-30,-924 Q-40,-860 -36,-796" fill="none" stroke="${dk}" stroke-width="5"/><path d="M-100,-818 Q0,-830 94,-814" fill="none" stroke="#ff8c1a" stroke-width="8"/>`;
    o += `<path d="M70,-812 Q130,-818 176,-796 Q178,-784 160,-782 Q120,-792 66,-790 Z" fill="${cc}" ${OL}/><path d="M74,-794 Q120,-796 160,-786" fill="none" stroke="${dk}" stroke-width="5"/>`;
    o += `<circle cx="-10" cy="-926" r="8" fill="${cc}" ${OL}/>`;
  } else {
    o += `<path d="M-100,-766 Q-104,-820 -66,-852 L-14,-846 Q-34,-804 -44,-770 Z" fill="${hc}" opacity=".45"/>`;
    o += `<path d="M-102,-796 Q-110,-880 -40,-908 Q30,-930 92,-890 Q80,-870 70,-858 Q36,-850 0,-856 Q-52,-848 -80,-796 Z" fill="${hc}" ${OL}/>`;
  }
  return o;
}
/* ---------- drawing ---------- */
function headOnly(p, s, skin) {
  let o = '';
  if (p.locs) o += gayleLocs(p, s);
  if (p.shreyas) o += shreyasHead(p, s, skin);
  else if (p.gambhir) o += gambhirHead(p, s, skin);
  else if (p.kohli) o += kohliHead(p, s, skin) + headGlow(s, 38, -741);
  else if (p.sachin) o += sachinHead(p, s, skin);
  else if (p.abd) o += abdHead(p, s, skin);
  else if (p.gayle) o += gayleHead(p, s, skin);
  else if (p.rohit) o += rohitHead(p, s, skin);
  else if (p.bumrah) o += bumrahHead(p, s, skin);
  else if (p.dhoni) o += `<g transform="translate(0,-590) scale(.86) translate(0,590)">${dhoniBackHair(p, s) + dhoniHead(p, s, skin)}</g>`;
  return o;
}
function limbS(pts, w, color) {
  const d = 'M' + pts.map(q => f(q[0]) + ',' + f(q[1])).join(' L');
  return `<path d="${d}" fill="none" stroke="${INK}" stroke-width="${f(w + 10)}" stroke-linecap="round" stroke-linejoin="round"/><path d="${d}" fill="none" stroke="${color}" stroke-width="${f(w)}" stroke-linecap="round" stroke-linejoin="round"/>`;
}
/* draw the batter. opts: { view, x, y, scale, t, expr, mouth, keys / pose, u } */
function batRig(p, opts) {
  const view = opts.view || 'bowler', sc = opts.scale || 1, M = p.lefty ? -1 : 1;
  const pose = opts.pose || poseAt(opts.keys, opts.u || 0);
  const S = skeleton(pose);
  const W = q => [q[0], q[1], q[2] * M];                                   // world (mirrored for left-handers)
  const pr = q => { const w = W(q); return view === 'point' ? [opts.x + w[0] * sc, opts.y - w[1] * sc] : [opts.x - w[2] * sc, opts.y - w[1] * sc]; };
  const depth = q => { const w = W(q); return view === 'point' ? w[2] : w[0]; };
  const skin = p.skin, j = p.jersey, j2 = p.jersey2, OLs = `stroke="${INK}" stroke-width="${f(Math.max(3, 6 * sc))}" stroke-linejoin="round"`;
  const items = [];
  // legs
  [['F', S.hipF, S.kneeF, S.fF, S.tF, 0], ['B', S.hipB, S.kneeB, S.fB, S.tB, S.heel]].forEach(([k, hp, kn, ft, toe, heel]) => {
    const H = pr(hp), K = pr(kn), A = pr(ft), Ah = [A[0], A[1] - 20 * sc];
    let o = limbS([H, K], 58 * sc, p.trousers);
    o += limbS([[lerp(H[0], K[0], .8), lerp(H[1], K[1], .8)], K, Ah], 56 * sc, '#fbfbfb');
    o += `<path d="M${f(K[0])},${f(K[1])} L${f(Ah[0])},${f(Ah[1])}" stroke="#d6d6d6" stroke-width="${f(4 * sc)}"/>`;
    const tw = W(toe), tsx = view === 'point' ? tw[0] : -tw[2];
    if (Math.abs(tsx) > .45) o += `<g transform="translate(${f(A[0])},${f(A[1] + 2 * sc)}) rotate(${f(-heel * 22 * Math.sign(tsx))}) scale(${f(sc * .95 * 1000) / 1000})">${shoeSvg(0, tsx > 0 ? 1 : -1, j2).replace('translate(0,-12)', 'translate(0,0)')}</g>`;
    else o += `<ellipse cx="${f(A[0])}" cy="${f(A[1] - 12 * sc)}" rx="${f(34 * sc)}" ry="${f(20 * sc)}" fill="#f6f6f6" ${OLs}/><path d="M${f(A[0] - 26 * sc)},${f(A[1] - 6 * sc)} L${f(A[0] + 26 * sc)},${f(A[1] - 6 * sc)}" stroke="${j2}" stroke-width="${f(6 * sc)}"/>`;
    items.push([depth(kn), o]);
  });
  // torso + shorts
  const sF = pr(S.shF), sB = pr(S.shB), hF = pr(S.hipF), hB = pr(S.hipB), nk = pr(S.neck), ch = pr(S.chest);
  const widen = (a, b, minW) => { const dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy);
    if (l >= minW) return [a, b]; const mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2, ux = l > 1 ? dx / l : 1, uy = l > 1 ? dy / l : 0;
    return [[mx - ux * minW / 2, my - uy * minW / 2], [mx + ux * minW / 2, my + uy * minW / 2]]; };
  const [SB, SF] = widen(sB, sF, 150 * sc), [HB, HF] = widen(hB, hF, 128 * sc);
  const normal = V.norm(V.cross(S.sAx, S.up)), nw = W(normal), facing = view === 'point' ? nw[2] : nw[0];
  let tor = `<path d="M${f(HB[0])},${f(HB[1])} L${f(HF[0])},${f(HF[1])} L${f(HF[0] + (HF[0] - HB[0]) * .1)},${f(HF[1] + 95 * sc)} L${f(HB[0] - (HF[0] - HB[0]) * .1)},${f(HB[1] + 95 * sc)} Z" fill="${p.trousers}" ${OLs}/>`;
  tor += `<rect x="${f(nk[0] - 24 * sc)}" y="${f(nk[1] - 10 * sc)}" width="${f(48 * sc)}" height="${f(50 * sc)}" fill="${skin}" ${OLs}/>`;
  tor += `<path d="M${f(SB[0])},${f(SB[1])} Q${f((SB[0] + SF[0]) / 2)},${f(Math.min(SB[1], SF[1]) - 22 * sc)} ${f(SF[0])},${f(SF[1])} L${f(HF[0])},${f(HF[1])} L${f(HB[0])},${f(HB[1])} Z" fill="${j}" ${OLs}/>`;
  tor += `<circle cx="${f(SB[0])}" cy="${f(SB[1] + 10 * sc)}" r="${f(42 * sc)}" fill="${j}" ${OLs}/><circle cx="${f(SF[0])}" cy="${f(SF[1] + 10 * sc)}" r="${f(42 * sc)}" fill="${j}" ${OLs}/>`;
  if (facing > .35) tor += `<text x="0" y="0" font-family="Inter" font-weight="900" font-size="${f(62 * sc)}" text-anchor="middle" fill="${j2}" stroke="${INK}" stroke-width="${f(5 * sc)}" paint-order="stroke" transform="translate(${f(lerp(ch[0], (HB[0] + HF[0]) / 2, .55))},${f(lerp(ch[1], (HB[1] + HF[1]) / 2, .55) + 20 * sc)}) scale(${f(facing)},1)">${p.num}</text>`;
  if (p.chain && facing > .35) tor += `<circle cx="${f(nk[0])}" cy="${f(nk[1] + 70 * sc)}" r="${f(12 * sc)}" fill="#ffd84a" ${OLs}/>`;
  const td = depth(S.chest) - 25;
  items.push([td, tor]);
  // head (front-on cartoon head, eyes on the ball / bowler, tilted with the spine)
  const lean = Math.atan2(nk[0] - (HB[0] + HF[0]) / 2, (HB[1] + HF[1]) / 2 - nk[1]) * 180 / Math.PI;
  const lookScreen = view === 'point' ? S.look : 0;
  const hs = { expr: opts.expr || 'normal', mouth: opts.mouth || 'tight', look: lookScreen, t: opts.t, noBlink: true, cap: opts.cap, capStyle: opts.capStyle, glow: opts.glow, glowCol: opts.glowCol };
  items.push([td + 30, `<g transform="translate(${f(nk[0])},${f(nk[1] + 600 * sc)}) rotate(${f(lean * .55)} 0 ${f(-600 * sc)}) scale(${f(sc * .9 * 1000) / 1000})">${(view === 'point' && (p.kohli || p.rohit) ? `<g transform="scale(${M},1)">${p.rohit ? rohitProfileHead(p, hs, skin) : kohliProfileHead(p, hs, skin)}</g>` : headOnly(p, hs, skin))}</g>`]);
  // arms + hands + bat
  const arm = (sh, el, hd) => { const Sx = pr(sh), E = pr(el), H = pr(hd);
    return limbS([Sx, E, H], 34 * sc, skin) + limbS([Sx, [lerp(Sx[0], E[0], .45), lerp(Sx[1], E[1], .45)]], 52 * sc, j); };
  const hT = pr(S.handT), hBt = pr(S.handB), tp = pr(S.tip);
  const bAng = Math.atan2(tp[1] - hT[1], tp[0] - hT[0]) * 180 / Math.PI - 90, bLen = Math.hypot(tp[0] - hT[0], tp[1] - hT[1]) / BAT_LEN;
  const batSvg = `<g transform="translate(${f(hT[0])},${f(hT[1])}) rotate(${f(bAng)}) scale(${f(sc)},${f(Math.max(.12, bLen))})">${bat(0, 0, 0).replace(/<g transform="[^"]*">/, '<g>')}</g>`;
  const glove = (h, el, type) => { const E = pr(el), a = Math.atan2(h[1] - E[1], h[0] - E[0]) * 180 / Math.PI - 90; return handSvg(h[0], h[1], a, type, '#fbfbfb', 1.25 * sc, true, false, j2, h[0] < E[0] ? 1 : -1); };
  items.push([depth(V.lerp(S.handT, S.tip, .6)), batSvg]);
  items.push([depth(S.elbB), arm(S.shB, S.elbB, S.handB) + glove(hBt, S.elbB, 'grip')]);
  items.push([depth(S.elbT) + 1, arm(S.shF, S.elbT, S.handT) + glove(hT, S.elbT, 'grip')]);
  items.sort((a, b) => a[0] - b[0]);
  let o = `<ellipse cx="${f(opts.x + (view === 'point' ? (S.fF[0] + S.fB[0]) / 2 * sc : 0))}" cy="${f(opts.y)}" rx="${f(170 * sc)}" ry="${f(22 * sc)}" fill="#000" opacity=".2"/>`;
  o += items.map(i => i[1]).join('');
  if (FX.shade) {
    const tg = new Set([skin, p.jersey, p.trousers, p.hairColor, '#fbfbfb', '#f6f6f6'].map(c => (c || '').toLowerCase()));
    o = o.replace(/fill="(#[0-9a-fA-F]{6})"/g, (m, c) => tg.has(c.toLowerCase()) ? `fill="${shadeFill(c)}"` : m);
  }
  return `<g${FX.rim ? ' filter="url(#charFx)"' : ''}>${o}</g>`;
}
/* screen-space contact point (ball on the bat, ~70% down the blade) */
function rigContact(p, keys, u, view, x, y, sc) {
  const S = skeleton(poseAt(keys, u)), M = p.lefty ? -1 : 1, q = V.add(S.handT, V.mul(S.bat, BAT_LEN * .72)), w = [q[0], q[1], q[2] * M];
  return view === 'point' ? [x + w[0] * sc, y - w[1] * sc] : [x - w[2] * sc, y - w[1] * sc];
}
function rigTip(p, keys, u, view, x, y, sc) {
  const S = skeleton(poseAt(keys, u)), M = p.lefty ? -1 : 1, q = S.tip, w = [q[0], q[1], q[2] * M];
  return view === 'point' ? [x + w[0] * sc, y - w[1] * sc] : [x - w[2] * sc, y - w[1] * sc];
}
