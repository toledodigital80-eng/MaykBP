// antonio.js: "Antonio esperó tres semanas una llamada" (AGROFLOW, vídeo 2). Vertical 1080x1920, 36 s.
// Timed to the Voz AGROFLOW narration. Flat washes only (no watercolour fill: no GPU). No text in the drawing:
// subtitles and the closing call to action are laid over it in HyperFrames.
//   A  0.0–4.6   dawn on the almond farm; Antonio looks at his phone, serious. Push-in.
//   B  4.6–13.0  by an old irrigation pipe, phone at his ear, hopeful smile.
//   C 13.0–18.0  same shot, days and nights pass, leaves fall; he checks the phone, more downcast each time.
//   D 18.0–23.7  another salesman walks in with a folder; handshake; colours warm up.
//   E 23.7–28.2  the first distributor's office: a still phone and a forgotten quote gathering dust.
//   F 28.2–36.0  the farm at sunset, rhyming with the opening (room left at the top for the closing text).
(() => {
  const C = {
    soil: '#8a5a34', soilDk: '#6b4226', soilLt: '#b07a4a', grass: '#7f9d4a', grassDk: '#4f6e2e', leaf: '#5d8a3a',
    leafLt: '#9cbf5e', trunk: '#5a3b24', blossom: '#f4e3d6', shirtA: '#b5483a', shirtB: '#e4c48f', trousers: '#4a4f3a',
    cap: '#3d6b35', skin: '#d39a72', skinDk: '#b27a55', grey: '#d9d2c4', jacket: '#2f4a3a', folder: '#e2b04a',
    pipe: '#8b8d88', pipeDk: '#5f615c', wall: '#d8cbb3', desk: '#7a5230', dust: '#bfb6a5'
  };
  const WIPE = [C.grassDk, C.soil];

  // ---------- sky and land ----------
  // k: 0 night, .25 dawn, .5 day, .75 dusk. Bands of flat wash, top to bottom.
  function skyCols(k) {
    const keys = [
      [0, ['#1d2a3f', '#2b3c55', '#3d4d63']],
      [.25, ['#6d8fb0', '#e8b98a', '#f6d7a6']],
      [.5, ['#7fb2d6', '#a9d0e6', '#d9ecf2']],
      [.75, ['#5a6a9a', '#e59a6a', '#f5c27a']],
      [1, ['#1d2a3f', '#2b3c55', '#3d4d63']]
    ];
    let i = 0; while (i + 1 < keys.length && k > keys[i + 1][0]) i++;
    const [a, A] = keys[i], [b, B] = keys[Math.min(i + 1, keys.length - 1)], u = b > a ? clamp((k - a) / (b - a)) : 0;
    return A.map((c, j) => mixCol(c, B[j], u));
  }
  function sky(k, horizon = 1000) {
    boilSeed('sky');
    const cols = skyCols(k), n = 10, h = (horizon + 400) / n;
    for (let i = 0; i < n; i++) {
      const u = i / (n - 1) * 2, c = u < 1 ? mixCol(cols[0], cols[1], u) : mixCol(cols[1], cols[2], u - 1);
      paint(rectPts(-400, -400 + i * h, W + 800, h + 4), { wash: c, ink: null });
    }
  }
  function sun(x, y, r, col, a = 1) {
    boilSeed('sun');
    glow(x, y, r * 3, col, a);
    paint(ellPts(x, y, r, r, 24, 1), { wash: mixCol(col, '#fff8e8', .5), washOp: 255 * a, ink: null });
  }
  function land(horizon, tint = 0) {
    boilSeed('land');
    paint([[-400, horizon + 40], [W * .3, horizon - 30], [W * .7, horizon + 10], [W + 400, horizon - 20], [W + 400, H + 400], [-400, H + 400]],
      { wash: mixCol(C.grass, '#e39a5a', tint), ink: null });
    paint([[-400, horizon + 140], [W + 400, horizon + 90], [W + 400, H + 400], [-400, H + 400]], { wash: mixCol(C.soilLt, '#d98a50', tint * .6), ink: null });
    // furrows converging to the horizon
    for (let i = -6; i <= 6; i++) inkLine([[W / 2 + i * 40, horizon + 110], [W / 2 + i * 260, H + 200]], .6, mixCol(C.soil, C.soilDk, .5), 'inkfine', 0);
  }
  // an almond tree; pink-white blossom dots, trunk with two branches
  function tree(x, y, s, t, id, blossom = 1) {
    boilSeed('tree' + id);
    const sw = wob(t, .25, id) * 4 * s;
    paint(ribbon([[x, y], [x - 6 * s, y - 70 * s], [x + 4 * s, y - 130 * s]], 26 * s, 12 * s), { wash: C.trunk, ink: PAL.ink, sw: .6 });
    paint(ellPts(x + sw, y - 175 * s, 105 * s, 72 * s, 22, 3), { wash: C.leaf, ink: PAL.ink, sw: .6 });
    paint(ellPts(x - 40 * s + sw, y - 205 * s, 60 * s, 45 * s, 16, 2), { wash: C.leafLt, ink: null });
    if (blossom > 0) for (let i = 0; i < 9; i++) {
      const a = hash(id * 13 + i) * TAU, d = Math.sqrt(hash(id * 7 + i)) * 80 * s;
      paint(ellPts(x + sw + Math.cos(a) * d, y - 180 * s + Math.sin(a) * d * .65, 7 * s, 7 * s, 8), { wash: C.blossom, washOp: 255 * blossom, ink: null });
    }
  }
  function orchard(t, horizon, tint = 0) {
    const rows = [[horizon + 10, .45], [horizon + 70, .62]];
    rows.forEach(([y, s], r) => { for (let i = 0; i < 6; i++) tree(-40 + i * 230 + (r ? 115 : 0), y, s, t, r * 10 + i, 1 - tint); });
  }

  // ---------- characters ----------
  // A checked shirt: base wash plus a few crossing stripes.
  function torso(x, y, w, h, base, stripe, id) {
    boilSeed('torso' + id);
    paint(rrPts(x - w / 2, y, w, h, w * .22, 1), { wash: base, ink: PAL.ink, sw: .9 });
    for (let i = 1; i < 4; i++) {
      inkLine([[x - w / 2 + w * i / 4, y + 8], [x - w / 2 + w * i / 4, y + h - 8]], .9, stripe, 'inkfine', 0);
      inkLine([[x - w / 2 + 8, y + h * i / 4], [x + w / 2 - 8, y + h * i / 4]], .9, stripe, 'inkfine', 0);
    }
  }
  // A limb: a tapered ribbon through shoulder/hip, joint and end, with an optional hand or shoe at the end.
  function limb(pts, w0, w1, col) { paint(ribbon(pts, w0, w1), { wash: col, ink: PAL.ink, sw: .8 }); }
  // two-segment arm/leg by angles (radians, 0 = straight down, + swings toward screen right)
  function joint(x, y, a1, l1, a2, l2) {
    const kx = x + Math.sin(a1) * l1, ky = y + Math.cos(a1) * l1;
    return [[x, y], [kx, ky], [kx + Math.sin(a1 + a2) * l2, ky + Math.cos(a1 + a2) * l2]];
  }
  const blinkAt = (t, ph = 0) => { const p = frac(t / 3.3 + ph); return p > .955 ? 1 : 0; };

  // Antonio's face, drawn in head space (head centre at 0,-78). e = { smile -1..1, surprise 0..1, lids 0..1, talk 0..1, gx, gy, fx }
  function antonioFace(e) {
    const fx = e.fx || 0, ey = -86, ex = 30, gx = (e.gx || 0) * 6, gy = (e.gy || 0) * 6;
    const lids = Math.max(e.lids || 0, blinkAt(T));
    boilSeed('ant-eyes');
    for (const sgn of [-1, 1]) {
      const cx = fx + sgn * ex, h = 16 + (e.surprise || 0) * 5;
      paint(ellPts(cx, ey, 14, h, 14), { wash: '#fbf7ee', ink: PAL.ink, sw: .7 });
      paint(ellPts(cx + gx, ey + gy + 2, 7.5, 8.5, 10), { wash: PAL.ink, ink: null });
      paint(ellPts(cx + gx + 2.5, ey + gy - 1, 2.2, 2.2, 6), { wash: '#ffffff', ink: null });
      // upper lid comes down over the eye (tired, sad, blinking)
      // the lid droops more at the outer corner (sad, tired), never slants in (that reads as angry)
      const lb = ey - h + lids * h * 2, inn = lb - 4 * lids, out = lb + 5 * lids, ix = cx - sgn * 15, ox = cx + sgn * 15;
      if (lids > .02) paint([[ix, ey - h - 2], [ox, ey - h - 2], [ox, out], [cx, lb + 2], [ix, inn]], { wash: C.skin, ink: null });
      if (lids > .02) inkLine([[ix, inn], [cx, lb + 2], [ox, out]], .6, PAL.ink, 'ink', .5);
      // brows: thick strokes; sad lifts the inner end, surprise lifts both, a smile relaxes them
      const lift = (e.surprise || 0) * 14, sad = Math.max(0, -(e.smile || 0));
      const inner = [fx + sgn * (ex - 16), ey - h - 10 - lift - sad * 12], outer = [fx + sgn * (ex + 18), ey - h - 6 - lift + sad * 6];
      paint(ribbon([inner, [(inner[0] + outer[0]) / 2, Math.min(inner[1], outer[1]) - 4], outer], 12, 8), { wash: '#4b443d', ink: null });
    }
    boilSeed('ant-mouth');
    paint(ellPts(fx, -52, 10, 15, 10), { wash: C.skinDk, ink: null });
    // mouth under the moustache: corners up for a smile, down when sad; opens when talking or surprised
    const sm = e.smile || 0, open = Math.max((e.talk || 0) * (.45 + .55 * Math.abs(Math.sin(T * 15))), (e.surprise || 0) * .9);
    const my = -10, cw = 26 - (e.surprise || 0) * 10, cy = my - sm * 9, mid = my + sm * 9;
    if (open > .08) {
      const top = [[fx - cw * .8, cy], [fx, mid - 2], [fx + cw * .8, cy]], bot = [[fx + cw * .8, cy], [fx, mid + 4 + open * 15], [fx - cw * .8, cy]];
      paint(through(top.concat(bot.slice(1)), 4), { wash: '#5a2a24', ink: PAL.ink, sw: .7 });
    } else inkLine([[fx - cw, cy], [fx, mid], [fx + cw, cy]], 1.2, PAL.ink, 'ink', .6);
    if (sm > .35) for (const sgn of [-1, 1]) paint(ellPts(fx + sgn * 50, -40, 16, 9, 10), { wash: '#e08a73', washOp: 170 * sm, ink: null });
    // grey moustache, a soft brush shape sitting over the top lip
    paint(ribbon([[fx - 36, -24 - sm * 3], [fx - 14, -36], [fx, -34], [fx + 14, -36], [fx + 36, -24 - sm * 3]], 10, 10), { wash: C.grey, ink: null });
    paint(ribbon([[fx - 30, -26], [fx, -31], [fx + 30, -26]], 16, 16), { wash: C.grey, ink: null });
  }

  // Antonio, ~55, cap, checked shirt, grey moustache. (x, y) = feet. s = scale (1 → about 900 px tall).
  // o: { smile, surprise, lids, talk, gx, gy,   look 0..1 head down,   turn -1..1 head turn,
  //      lift 0..1 phone from hip to chest, ear 0..1 phone from chest to ear, phone true/false, screen,
  //      reach 0..1 right hand forward (handshake), shakeY, gest 0..1 right hand gesturing, walk phase or null, bob }
  function antonio(x, y, s, o = {}) {
    const look = o.look ?? 0, turn = o.turn ?? 0, breathe = Math.sin(T * 2.2) * 3 + (o.sigh || 0) * 10;
    push(); translate(x, y + (o.bob || 0)); scale(s);
    // legs (walk swings them from the hip)
    boilSeed('ant-legs');
    const sw = o.walk != null ? Math.sin(o.walk) * .32 : 0;
    for (const [hx, a] of [[-38, sw], [38, -sw]]) {
      const L = joint(hx, -330, a, 165, Math.max(0, -a) * .5, 165);
      limb(L, 64, 56, C.trousers);
      const f = L[2]; paint(rrPts(f[0] - 42, f[1] - 22, 84, 30, 12), { wash: C.soilDk, ink: PAL.ink, sw: .8 });
    }
    torso(0, -620 + breathe, 200, 310, C.shirtA, C.shirtB, 'ant');
    // his right arm (screen left) holds the phone: hip → chest (lift) → ear (ear)
    boilSeed('ant-arm-l');
    const lift = clamp(o.lift ?? 0), ear = clamp(o.ear ?? 0);
    const hip = [-112, -335], chest = [-34, -560 - 30 * look], earP = [-86, -770];
    const lHand = ear > 0 ? [lerp(chest[0], earP[0], ear), lerp(chest[1], earP[1], ear)] : [lerp(hip[0], chest[0], lift), lerp(hip[1], chest[1], lift)];
    const lElbow = [lerp(-138, -182, ear), lerp(lerp(-460, -470, lift), -640, ear)];
    limb([[-92, -590 + breathe], lElbow, lHand], 52, 40, C.shirtA);
    if (o.phone !== false) {
      boilSeed('ant-phone');
      const big = ear < .5 && lift > .3;
      const pr = big ? [lHand[0] - 26, lHand[1] - 64, 52, 86] : [lHand[0] - 15, lHand[1] - 34, 30, 58];
      paint(rrPts(...pr, 8), { wash: '#26292c', ink: PAL.ink, sw: .7 });
      if (big) paint(rrPts(pr[0] + 5, pr[1] + 6, pr[2] - 10, pr[3] - 12, 4), { wash: o.screen || '#9fb4c0', ink: null });
    }
    paint(ellPts(lHand[0], lHand[1], 26, 26, 12), { wash: C.skin, ink: PAL.ink, sw: .7 });
    // his left arm (screen right): hangs, gestures while he talks, or reaches out for the handshake
    boilSeed('ant-arm-r');
    const reach = clamp(o.reach ?? 0), gest = clamp(o.gest ?? 0);
    let rHand = [lerp(118, 250, reach), lerp(-335, -470, reach) + (o.shakeY || 0)];
    if (gest > 0) rHand = [lerp(rHand[0], 150 + Math.sin(T * 5) * 22, gest), lerp(rHand[1], -520 + Math.sin(T * 7) * 26, gest)];
    const rElbow = [lerp(lerp(138, 196, reach), 175, gest), lerp(lerp(-460, -520, reach), -430, gest)];
    limb([[92, -590 + breathe], rElbow, rHand], 52, 40, C.shirtA);
    if (!o.clasped) paint(ellPts(rHand[0], rHand[1], 26, 26, 12), { wash: C.skin, ink: PAL.ink, sw: .7 });
    // head: turns (shifts features and the cap peak), tips down to look at the phone, nods
    push(); translate(turn * 14, -700 + breathe + look * 24 + (o.nod || 0) * 10); rotate(look * .1 + (o.tilt || 0));
    boilSeed('ant-head');
    paint(rrPts(-26, 0, 52, 40, 10), { wash: C.skinDk, ink: null });
    paint(ellPts(0, -78, 80, 94, 26, 1), { wash: C.skin, ink: PAL.ink, sw: .9 });
    paint(ellPts(-78 + turn * 8, -76, 14, 22, 10), { wash: C.skinDk, ink: PAL.ink, sw: .6 });
    paint(ellPts(78 + turn * 8, -76, 14, 22, 10), { wash: C.skinDk, ink: PAL.ink, sw: .6 });
    paint([[-84, -128], [-72, -176], [0, -194], [72, -176], [84, -128]], { wash: C.cap, ink: PAL.ink, sw: .9 });
    paint([[-84 + turn * 36, -132], [112 + turn * 46, -138], [106 + turn * 46, -116], [-82 + turn * 36, -120]], { wash: mixCol(C.cap, PAL.ink, .3), ink: PAL.ink, sw: .8 });
    antonioFace({ ...o, fx: turn * 16, gy: (o.gy ?? 0) + look * .8 });
    pop();
    pop();
  }
  // Antonio from behind, for the closing shot: cap back, ears, shirt, hands on his hips, looking at the sunset.
  function antonioBack(x, y, s) {
    const breathe = Math.sin(T * 1.6) * 4;
    push(); translate(x, y); scale(s);
    boilSeed('ab-legs');
    for (const hx of [-38, 38]) { limb([[hx, -330], [hx, -170], [hx, 0]], 64, 56, C.trousers); paint(rrPts(hx - 40, -22, 80, 28, 12), { wash: C.soilDk, ink: PAL.ink, sw: .8 }); }
    torso(0, -620 + breathe, 200, 310, C.shirtA, C.shirtB, 'ab');
    boilSeed('ab-arms');
    for (const sgn of [-1, 1]) {   // elbows out, hands resting on the hips
      limb([[sgn * 92, -590 + breathe], [sgn * 170, -470], [sgn * 104, -360]], 52, 42, C.shirtA);
      paint(ellPts(sgn * 100, -362, 24, 24, 12), { wash: C.skin, ink: PAL.ink, sw: .7 });
    }
    push(); translate(0, -700 + breathe);
    boilSeed('ab-head');
    paint(rrPts(-28, 0, 56, 40, 10), { wash: C.skinDk, ink: null });
    paint(ellPts(0, -78, 80, 94, 26, 1), { wash: '#c98c64', ink: PAL.ink, sw: .9 });
    paint(ellPts(-80, -74, 14, 22, 10), { wash: C.skinDk, ink: PAL.ink, sw: .6 });
    paint(ellPts(80, -74, 14, 22, 10), { wash: C.skinDk, ink: PAL.ink, sw: .6 });
    paint(through([[-74, -118], [0, -108], [74, -118], [70, -60], [44, -14], [0, -2], [-44, -14], [-70, -60]], 4), { wash: '#a59c8e', ink: PAL.ink, sw: .6 });   // short grey hair covering the back of the head
    for (let i = -3; i <= 3; i++) inkLine([[i * 16, -104], [i * 14, -30]], .5, '#7d7468', 'inkfine', 0);
    paint([[-86, -110], [-76, -176], [0, -196], [76, -176], [86, -110], [0, -96]], { wash: C.cap, ink: PAL.ink, sw: .9 });
    paint(rrPts(-24, -124, 48, 18, 6), { wash: mixCol(C.cap, PAL.ink, .35), ink: null });   // cap strap
    pop();
    pop();
  }
  // the other salesman: younger, dark green jacket, ochre folder under his arm. (x, y) = feet, faces left.
  // o: { walk phase or null, reach 0..1, shakeY, smile, talk, clasped }
  function salesman(x, y, s, o = {}) {
    const reach = clamp(o.reach ?? 0), bob = o.walk != null ? -Math.abs(Math.sin(o.walk)) * 10 : 0;
    push(); translate(x, y + bob); scale(s);
    boilSeed('sm-legs');
    const sw = o.walk != null ? Math.sin(o.walk) * .34 : 0;
    for (const [hx, a] of [[-34, sw], [34, -sw]]) {
      const L = joint(hx, -330, a, 165, Math.max(0, a) * -.5, 165);
      limb(L, 60, 52, '#3b3f46');
      const f = L[2]; paint(rrPts(f[0] - 44, f[1] - 20, 80, 28, 12), { wash: '#222428', ink: PAL.ink, sw: .8 });
    }
    boilSeed('sm-body');
    paint(rrPts(-98, -630, 196, 320, 40, 1), { wash: C.jacket, ink: PAL.ink, sw: .9 });
    paint([[-22, -630], [0, -556], [22, -630]], { wash: '#f1ece2', ink: PAL.ink, sw: .6 });
    paint([[-6, -600], [6, -600], [8, -540], [0, -528], [-8, -540]], { wash: C.soil, ink: null });   // tie
    paint(rrPts(62, -566, 92, 124, 6), { wash: C.folder, ink: PAL.ink, sw: .8 });
    limb([[90, -600], [122, -500], [100, -430]], 50, 40, C.jacket);
    paint(ellPts(100, -430, 22, 22, 10), { wash: '#c98d68', ink: PAL.ink, sw: .7 });
    const armSw = o.walk != null ? Math.sin(o.walk + Math.PI) * 30 : 0;
    const hand = [lerp(-112 + armSw * .4, -242, reach), lerp(-335, -470, reach) + (o.shakeY || 0)];
    limb([[-90, -600], [lerp(-126 + armSw * .2, -180, reach), lerp(-462, -520, reach)], hand], 50, 40, C.jacket);
    if (!o.clasped) paint(ellPts(hand[0], hand[1], 25, 25, 12), { wash: '#c98d68', ink: PAL.ink, sw: .7 });
    boilSeed('sm-head');
    push(); translate(-6, -705);
    paint(ellPts(0, -70, 74, 88, 24, 1), { wash: '#c98d68', ink: PAL.ink, sw: .9 });
    paint([[-76, -92], [-62, -152], [10, -170], [72, -142], [76, -96], [40, -124], [-20, -120]], { wash: '#3a2a20', ink: PAL.ink, sw: .8 });
    for (const sgn of [-1, 1]) {
      paint(ellPts(-14 + sgn * 26, -76, 11, 13, 12), { wash: '#fbf7ee', ink: PAL.ink, sw: .6 });
      paint(ellPts(-18 + sgn * 26, -74, 6, 7, 8), { wash: PAL.ink, ink: null });
      paint(ribbon([[-28 + sgn * 26, -98], [-14 + sgn * 26, -103], [0 + sgn * 26, -98]], 7, 5), { wash: '#3a2a20', ink: null });
    }
    const sm = o.smile ?? .6, open = (o.talk || 0) * (.4 + .6 * Math.abs(Math.sin(T * 14)));
    if (open > .1) paint(through([[-36, -26], [-16, -18 + sm * 4], [4, -26], [-16, -8 + open * 18]], 4), { wash: '#5a2a24', ink: PAL.ink, sw: .6 });
    else inkLine([[-38, -28 - sm * 6], [-16, -20 + sm * 6], [6, -28 - sm * 6]], 1.1, PAL.ink, 'ink', .6);
    pop();
    pop();
  }
  // the handshake: two hands joined in one shape (his thumb over the other's knuckles), drawn on top of both arms
  function clasp(x, y, k) {
    boilSeed('clasp');
    glow(x, y, 200 * k, '#ffd08a', .5 * k);
    paint(rrPts(x - 46, y - 26, 92, 52, 22), { wash: C.skin, ink: PAL.ink, sw: .8 });
    paint(rrPts(x - 6, y - 30, 50, 56, 20), { wash: '#c98d68', ink: PAL.ink, sw: .7 });
    paint(ribbon([[x - 30, y - 18], [x - 4, y - 30], [x + 16, y - 26]], 16, 12), { wash: C.skin, ink: PAL.ink, sw: .6 });
  }

  // ---------- shots ----------
  const HZ = 980;   // horizon in the farm shots
  function wipeIn(lt) { if (lt < .3) brushWipe(.5 + lt / .6, WIPE); }
  function wipeOut(lt, dur) { if (lt > dur - .3) brushWipe((lt - (dur - .3)) / .6, WIPE); }

  function shotA(t, lt, dur) {
    camBegin(W / 2, kf(lt, [[0, 960], [dur, 900]]), kf(lt, [[0, 1], [dur, 1.12]]));
    sky(.25 + lt * .01, HZ);
    sun(860, HZ - 40 - lt * 14, 60, '#ffd38a', .9);
    land(HZ); orchard(t, HZ);
    // reads the phone, then lowers it and looks off to the horizon with a sigh
    const down = seg(lt, 2.4, 3.1);
    antonio(W / 2 - 40, 1700, 1.05, {
      lift: 1 - ease(down), look: 1 - ease(down), turn: .5 * ease(down), gx: .9 * ease(down), gy: .8 * (1 - down),
      smile: lerp(-.25, -.55, down), lids: lerp(.25, .45, down), sigh: Math.sin(seg(lt, 3.0, 4.2) * Math.PI), screen: '#a7bcc8'
    });
    camEnd();
    wipeOut(lt, dur);
  }
  function pipe(t) {
    boilSeed('pipe');
    paint(ribbon([[-200, 1560], [400, 1530], [720, 1545], [1300, 1520]], 46, 46), { wash: C.pipe, ink: PAL.ink, sw: .9 });
    for (const px of [180, 560, 900]) paint(rrPts(px - 26, 1500, 52, 70, 10), { wash: C.pipeDk, ink: PAL.ink, sw: .7 });
    const d = frac(t * .7);   // a slow leak drip from the old pipe
    paint(ellPts(560, 1580 + d * 120, 7, 10, 8), { wash: '#7fb0d0', washOp: 255 * (1 - d), ink: null });
  }
  // the call: phone to the ear, he talks and gestures, listens, beams at «te lo mando esta semana», hangs up pleased
  function shotB(t, lt, dur) {
    camBegin(W / 2 + 40, 980, kf(lt, [[0, 1.06], [dur, 1.0]]));
    sky(.42, HZ); sun(220, 380, 55, '#ffe2a0', .8);
    land(HZ); orchard(t, HZ); pipe(t);
    const up = ease(seg(lt, .15, .7)), hang = ease(seg(lt, 7.5, 8.2));
    const talking = seg(lt, .8, 1.0) * (1 - seg(lt, 5.4, 5.6)), promise = seg(lt, 6.0, 6.5);
    antonio(640, 1740, 1.0, {
      lift: 1, ear: up * (1 - hang), turn: -.35, gx: -.6,
      talk: talking, gest: talking * .9,
      smile: lerp(lerp(.15, .45, seg(lt, 1, 3)), 1, promise), lids: 0,
      nod: promise * (1 - hang) * Math.sin((lt - 6) * 10) * (lt < 7.4 ? 1 : 0),
      surprise: 0
    });
    camEnd();
    wipeIn(lt); wipeOut(lt, dur);
  }
  // days pass: the sky cycles three times; each morning he lifts the phone, looks, lowers it, a little sadder each time
  function shotC(t, lt, dur) {
    const cyc = lt / dur * 3, u = frac(cyc), day = Math.min(2, Math.floor(cyc));
    camBegin(W / 2, 980, 1);
    sky((.25 + u) % 1, HZ);
    const sa = u * Math.PI;
    if (Math.sin(sa) > .05) sun(W / 2 - Math.cos(sa) * 520, HZ - Math.sin(sa) * 640, 52, '#ffd38a', clamp(Math.sin(sa) * 2));
    else { boilSeed('moon'); paint(ellPts(W / 2 + 300, 420, 40, 40, 18), { wash: '#efe6cf', ink: null }); }
    const dusk = clamp(1 - Math.abs(u - .9) * 6) * .3;
    land(HZ, dusk); orchard(t, HZ, clamp(lt / dur) * .6); pipe(t);
    for (let i = 0; i < 14; i++) {   // falling leaves
      boilSeed('leaf' + i);
      const p = frac(lt * (.18 + hash(i) * .1) + hash(i + 40)), lx = hash(i + 9) * W + Math.sin(p * 9 + i) * 40, ly = 300 + p * 1300;
      paint(ellPts(lx, ly, 14, 7, 8, 0, p * 8 + i), { wash: i % 2 ? '#c9a14a' : '#a8743a', ink: null });
    }
    const lift = kf(u, [[0, 0], [.22, 1], [.7, 1], [.92, 0]]);
    antonio(560, 1740, 1.0, {
      lift, look: lift * (.7 + day * .15) + (1 - lift) * day * .25, gy: .6,
      smile: -.25 - day * .35, lids: .2 + day * .22, sigh: Math.sin(seg(u, .7, 1) * Math.PI) * .8,
      screen: '#8fa2ac', turn: (1 - lift) * .3 * (day % 2 ? -1 : 1)
    });
    const night = clamp(1 - Math.sin(u * Math.PI) * 3) * .45;
    if (night > .02) paint(rectPts(-400, -400, W + 800, H + 800), { wash: '#16203a', washOp: 255 * night, ink: null });
    camEnd();
    wipeIn(lt); wipeOut(lt, dur);
  }
  // the other salesman walks in; Antonio looks up, surprised, then smiles; they shake hands
  function shotD(t, lt, dur) {
    const warm = seg(lt, 2, 4.5);
    camBegin(W / 2, 1000, kf(lt, [[0, 1], [3, 1], [5.2, 1.08]]));
    sky(lerp(.45, .62, warm), HZ);
    sun(860, 520, 58, '#ffc070', .8 + warm * .4);
    land(HZ, warm * .5); orchard(t, HZ, warm * .2);
    const ax = 330, sx = kf(lt, [[0, 1380], [2.2, 790]], x => x), walking = lt < 2.2;
    const notice = ease(seg(lt, .9, 1.4)), reach = ease(seg(lt, 2.4, 3.0)) * (1 - ease(seg(lt, 4.8, 5.4)));
    const clasped = lt > 2.95 && lt < 4.85, shakeY = clasped ? Math.sin((lt - 3) * 14) * 16 * (1 - seg(lt, 4.2, 4.6)) : 0;
    antonio(ax, 1740, .95, {
      phone: true, lift: 0, look: .5 * (1 - notice), turn: .7 * notice, gx: notice, gy: .5 * (1 - notice),
      smile: lerp(-.7, .85, ease(seg(lt, 1.7, 2.5))), lids: .45 * (1 - notice),
      surprise: Math.sin(seg(lt, 1.0, 2.1) * Math.PI), reach, shakeY, clasped
    });
    salesman(sx, 1740, .95, { walk: walking ? lt * 9 : null, reach, shakeY, clasped, smile: .8, talk: seg(lt, 2.2, 2.4) * (1 - seg(lt, 3.0, 3.2)) });
    if (clasped) clasp(564, 1740 - 470 * .95 + shakeY * .95, 1);
    camEnd();
    wipeIn(lt); wipeOut(lt, dur);
  }
  // the first distributor's office: still phone, forgotten quote, dust settling
  function shotE(t, lt, dur) {
    const dust = seg(lt, .3, dur - .4);
    camBegin(W / 2, kf(lt, [[0, 1000], [dur, 1060]]), kf(lt, [[0, 1.0], [dur, 1.1]]));
    boilSeed('office');
    paint(rectPts(-400, -400, W + 800, 1500), { wash: C.wall, ink: null });
    paint(rectPts(140, 380, 360, 300, 2), { wash: '#a9bfc9', ink: PAL.ink, sw: .8 });   // window
    inkLine([[320, 380], [320, 680]], .8); inkLine([[140, 530], [500, 530]], .8);
    paint(rrPts(640, 420, 250, 300, 8), { wash: '#e8dfcc', ink: PAL.ink, sw: .7 });   // wall calendar
    for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) paint(rectPts(665 + i * 55, 500 + j * 52, 40, 36), { wash: '#d3c6ab', ink: null });
    paint(rectPts(-400, 1080, W + 800, 1200), { wash: C.desk, ink: PAL.ink, sw: .9 });
    // the quote: a sheet with ruled lines (no words) and a corner curling
    boilSeed('quote');
    paint([[180, 1180], [560, 1150], [590, 1520], [210, 1550]], { wash: '#f6f0e2', ink: PAL.ink, sw: .8 });
    for (let i = 0; i < 6; i++) inkLine([[220, 1230 + i * 46], [540 - (i === 5 ? 120 : 0), 1205 + i * 46]], .7, '#8c8270', 'inkfine', 0);
    // the old desk phone, perfectly still
    boilSeed('phone');
    paint(rrPts(650, 1220, 300, 200, 30), { wash: '#3a3d40', ink: PAL.ink, sw: .9 });
    paint(ribbon([[660, 1210], [700, 1160], [900, 1160], [940, 1210]], 60, 60), { wash: '#2c2f32', ink: PAL.ink, sw: .9 });
    for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) paint(ellPts(735 + i * 65, 1290 + j * 40, 14, 10, 10), { wash: '#6a6e72', ink: null });
    // dust: a grey veil thickening over the desk, motes drifting down
    for (let i = 0; i < 5; i++) { boilSeed('veil' + i); paint(ellPts(380 + i * 110, 1360 + (i % 2) * 40, 260, 170, 24, 6), { wash: C.dust, washOp: 45 * dust, ink: null }); }
    for (let i = 0; i < 26; i++) {
      boilSeed('mote' + i);
      const p = frac(lt * (.08 + hash(i) * .06) + hash(i + 3)), mx = 100 + hash(i + 50) * 900, my = 300 + p * 1200;
      paint(ellPts(mx, my, 4, 4, 6), { wash: '#f3ead7', washOp: 200 * Math.sin(p * Math.PI), ink: null });
    }
    // a light shaft from the window
    glow(420, 760, 520, '#fff1cf', .35);
    camEnd();
    wipeIn(lt);
    // ends on a soft fade to the sunset, so the wipe doesn't land on the closing text
    if (lt > dur - .5) flash(seg(lt, dur - .5, dur) * .9, '#f2c38a');
  }
  // closing: Antonio seen from behind, big in the foreground, watching the sun go down; the text sits in the sky above him
  function shotF(t, lt, dur) {
    camBegin(W / 2, kf(lt, [[0, 1050], [dur, 1000]]), kf(lt, [[0, 1.08], [dur, 1.0]]));
    sky(.74, HZ + 260);
    sun(W / 2 + 40, HZ + 200 + lt * 8, 90, '#ffb060', 1);
    land(HZ + 260, .55); orchard(t, HZ + 260, .3);
    antonioBack(W / 2 - 30, 2060, .8);
    camEnd();
    if (lt < .6) flash((1 - seg(lt, 0, .6)) * .9, '#f2c38a');
  }

  shots([[0, shotA], [4.6, shotB], [13.0, shotC], [18.0, shotD], [23.7, shotE], [28.2, shotF]]);
})();
