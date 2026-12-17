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
  // A checked shirt: base wash plus a few crossing stripes, clipped by drawing them only inside the torso box.
  function torso(x, y, w, h, base, stripe, id) {
    boilSeed('torso' + id);
    paint(rrPts(x - w / 2, y, w, h, w * .22, 1), { wash: base, ink: PAL.ink, sw: .9 });
    for (let i = 1; i < 4; i++) {
      inkLine([[x - w / 2 + w * i / 4, y + 8], [x - w / 2 + w * i / 4, y + h - 8]], .9, stripe, 'inkfine', 0);
      inkLine([[x - w / 2 + 8, y + h * i / 4], [x + w / 2 - 8, y + h * i / 4]], .9, stripe, 'inkfine', 0);
    }
  }
  // Antonio, ~55, cap, checked shirt, grey moustache. (x, y) = feet. s = scale (1 → about 720 px tall).
  // o.mood: -1 downcast … 1 smiling. o.look: 0 ahead, 1 head down at phone. o.phone: 'hand' | 'ear' | null.
  // o.arm: 0..1 right arm reaching forward (handshake). o.face: -1 faces left, 1 faces right (slight turn).
  function antonio(x, y, s, o = {}) {
    const mood = o.mood ?? 0, look = o.look ?? 0, face = o.face ?? 0, breathe = Math.sin(T * 2.2) * 3 * s;
    push(); translate(x, y); scale(s);
    boilSeed('ant-legs');
    paint(rrPts(-70, -330, 60, 330, 22, 1), { wash: C.trousers, ink: PAL.ink, sw: .9 });
    paint(rrPts(10, -330, 60, 330, 22, 1), { wash: C.trousers, ink: PAL.ink, sw: .9 });
    paint(rrPts(-82, -24, 82, 30, 12), { wash: C.soilDk, ink: PAL.ink, sw: .8 });
    paint(rrPts(4, -24, 82, 30, 12), { wash: C.soilDk, ink: PAL.ink, sw: .8 });
    torso(0, -620 + breathe, 200, 310, C.shirtA, C.shirtB, 'ant');
    // left arm (his right, screen left) holds the phone
    boilSeed('ant-arm-l');
    const lHand = o.phone === 'ear' ? [-88, -772] : o.phone === 'hand' ? [-30, -545 - 40 * look] : [-115, -330];
    paint(ribbon(o.phone === 'ear' ? [[-92, -590 + breathe], [-175, -650], lHand] : [[-92, -590 + breathe], [-130, -470], lHand], 52, 40), { wash: C.shirtA, ink: PAL.ink, sw: .8 });
    paint(ellPts(lHand[0], lHand[1], 26, 26, 12), { wash: C.skin, ink: PAL.ink, sw: .7 });
    if (o.phone) {
      boilSeed('ant-phone');
      const pr = o.phone === 'ear' ? [lHand[0] - 16, lHand[1] - 34, 34, 64] : [lHand[0] - 26, lHand[1] - 62, 52, 84];
      paint(rrPts(...pr, 8), { wash: '#26292c', ink: PAL.ink, sw: .7 });
      if (o.phone === 'hand') paint(rrPts(pr[0] + 5, pr[1] + 6, pr[2] - 10, pr[3] - 12, 4), { wash: o.screen || '#9fb4c0', ink: null });
    }
    // right arm: hangs, or reaches forward for the handshake
    boilSeed('ant-arm-r');
    const arm = o.arm ?? 0, rHand = [lerp(118, 250, arm), lerp(-330, -470, arm)];
    paint(ribbon([[92, -590 + breathe], [lerp(130, 190, arm), lerp(-460, -520, arm)], rHand], 52, 40), { wash: C.shirtA, ink: PAL.ink, sw: .8 });
    paint(ellPts(rHand[0], rHand[1], 26, 26, 12), { wash: C.skin, ink: PAL.ink, sw: .7 });
    // head
    push(); translate(face * 10, -700 + breathe + look * 22); rotate(look * .18 * (face || 1) * 0 + look * .12);
    boilSeed('ant-head');
    paint(rrPts(-26, 0, 52, 40, 10), { wash: C.skinDk, ink: null });
    paint(ellPts(0, -78, 78, 92, 26, 1), { wash: C.skin, ink: PAL.ink, sw: .9 });
    paint(ellPts(-76, -70, 14, 22, 10), { wash: C.skinDk, ink: PAL.ink, sw: .6 });
    paint(ellPts(76, -70, 14, 22, 10), { wash: C.skinDk, ink: PAL.ink, sw: .6 });
    // cap with peak
    paint([[-82, -118], [-70, -168], [0, -186], [70, -168], [82, -118]], { wash: C.cap, ink: PAL.ink, sw: .9 });
    paint([[-82 + face * 30, -122], [110 + face * 40, -128], [104 + face * 40, -108], [-80 + face * 30, -110]], { wash: mixCol(C.cap, PAL.ink, .3), ink: PAL.ink, sw: .8 });
    // face
    const ex = 30, ey = -78 + look * 10, fx = face * 12;
    boilSeed('ant-face');
    for (const sgn of [-1, 1]) {
      paint(ellPts(fx + sgn * ex, ey, 7, look > .5 ? 4 : 8, 10), { wash: PAL.ink, ink: null });
      // brows: sad brows tilt up at the inner end
      inkLine([[fx + sgn * (ex + 16), ey - 20 + mood * 2], [fx + sgn * (ex - 14), ey - 22 - (mood < 0 ? -mood * 9 : 0) + mood * 3]], 1.1, PAL.ink, 'ink', 0);
    }
    paint(ellPts(fx, -48, 9, 14, 10), { wash: C.skinDk, ink: null });
    paint([[fx - 34, -28], [fx, -36], [fx + 34, -28], [fx + 26, -18], [fx, -24], [fx - 26, -18]], { wash: C.grey, ink: PAL.ink, sw: .6 });
    inkLine([[fx - 20, -6 + mood * -2], [fx, -6 + mood * 7], [fx + 20, -6 + mood * -2]], 1, PAL.ink, 'ink', .6);
    pop();
    pop();
  }
  // the other salesman: younger, dark green jacket, ochre folder under the arm. (x, y) = feet, faces left.
  function salesman(x, y, s, o = {}) {
    const step = o.walk ? Math.sin(o.walk * 9) : 0, arm = o.arm ?? 0;
    push(); translate(x, y); scale(s);
    boilSeed('sm-legs');
    paint(rrPts(-66 + step * 12, -330, 58, 330, 22, 1), { wash: '#3b3f46', ink: PAL.ink, sw: .9 });
    paint(rrPts(8 - step * 12, -330, 58, 330, 22, 1), { wash: '#3b3f46', ink: PAL.ink, sw: .9 });
    boilSeed('sm-body');
    paint(rrPts(-98, -630, 196, 320, 40, 1), { wash: C.jacket, ink: PAL.ink, sw: .9 });
    paint([[-22, -630], [0, -560], [22, -630]], { wash: '#f1ece2', ink: PAL.ink, sw: .6 });
    // folder arm (right side of screen)
    paint(rrPts(60, -560, 90, 120, 6), { wash: C.folder, ink: PAL.ink, sw: .8 });
    paint(ribbon([[90, -600], [120, -500], [100, -430]], 50, 40), { wash: C.jacket, ink: PAL.ink, sw: .8 });
    // reaching arm (screen left)
    const hand = [lerp(-112, -240, arm), lerp(-330, -470, arm)];
    paint(ribbon([[-90, -600], [lerp(-125, -180, arm), lerp(-460, -520, arm)], hand], 50, 40), { wash: C.jacket, ink: PAL.ink, sw: .8 });
    paint(ellPts(hand[0], hand[1], 25, 25, 12), { wash: '#c98d68', ink: PAL.ink, sw: .7 });
    boilSeed('sm-head');
    push(); translate(-6, -705);
    paint(ellPts(0, -70, 72, 86, 24, 1), { wash: '#c98d68', ink: PAL.ink, sw: .9 });
    paint([[-74, -92], [-60, -150], [10, -166], [70, -140], [74, -96], [40, -120], [-20, -118]], { wash: '#3a2a20', ink: PAL.ink, sw: .8 });
    for (const sgn of [-1, 1]) paint(ellPts(-12 + sgn * 26, -72, 6, 8, 10), { wash: PAL.ink, ink: null });
    inkLine([[-34, -24], [-14, -12], [6, -24]], 1, PAL.ink, 'ink', .6);
    pop();
    pop();
  }
  // a big hand-to-hand clasp, for the handshake close-up beat
  function clasp(x, y, k) {
    boilSeed('clasp');
    glow(x, y, 220 * k, '#ffd08a', .6 * k);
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
    antonio(W / 2 - 40, 1700, 1.05, { phone: 'hand', look: 1, mood: -.4, screen: '#a7bcc8' });
    camEnd();
    wipeOut(lt, dur);
  }
  function pipe(t) {
    boilSeed('pipe');
    paint(ribbon([[-200, 1560], [400, 1530], [720, 1545], [1300, 1520]], 46, 46), { wash: C.pipe, ink: PAL.ink, sw: .9 });
    for (const px of [180, 560, 900]) paint(rrPts(px - 26, 1500, 52, 70, 10), { wash: C.pipeDk, ink: PAL.ink, sw: .7 });
    // a slow leak drip from the old pipe
    const d = frac(t * .7);
    paint(ellPts(560, 1580 + d * 120, 7, 10, 8), { wash: '#7fb0d0', washOp: 255 * (1 - d), ink: null });
  }
  function shotB(t, lt, dur) {
    camBegin(W / 2 + 40, 980, kf(lt, [[0, 1.06], [dur, 1.0]]));
    sky(.42, HZ); sun(220, 380, 55, '#ffe2a0', .8);
    land(HZ); orchard(t, HZ); pipe(t);
    const smile = kf(lt, [[0, .1], [1.2, .8], [6, 1]]);
    antonio(640, 1740, 1.0, { phone: 'ear', mood: smile, face: -1 });
    // little call waves near the phone while he talks
    for (let i = 0; i < 3; i++) {
      const k = frac(lt * .9 + i / 3); boilSeed('wave' + i);
      inkLine(Array.from({ length: 7 }, (_, j) => { const a = -1 + j / 6 * 2; return [520 - 60 - k * 90 + Math.cos(a + Math.PI) * (40 + k * 60) * .3, 960 + Math.sin(a) * (40 + k * 60)]; }), 1.1 * (1 - k), PAL.cream, 'ink', .5);
    }
    camEnd();
    wipeIn(lt); wipeOut(lt, dur);
  }
  // days pass: the sky cycles three times; the sun arcs; leaves fall; he checks the phone at each dawn, lower each time
  function shotC(t, lt, dur) {
    const cyc = lt / dur * 3, k = .25 + frac(cyc);   // starts at dawn each cycle
    camBegin(W / 2, 980, 1);
    sky(k % 1, HZ);
    const sa = (frac(cyc)) * Math.PI;   // sun arc over each day
    if (Math.sin(sa) > .05) sun(W / 2 - Math.cos(sa) * 520, HZ - Math.sin(sa) * 640, 52, '#ffd38a', clamp(Math.sin(sa) * 2));
    else { boilSeed('moon'); paint(ellPts(W / 2 + 300, 420, 40, 40, 18), { wash: '#efe6cf', ink: null }); }
    const dusk = clamp(1 - Math.abs(frac(cyc) - .9) * 6) * .3;
    land(HZ, dusk); orchard(t, HZ, clamp(lt / dur) * .6); pipe(t);
    // falling leaves
    for (let i = 0; i < 14; i++) {
      boilSeed('leaf' + i);
      const p = frac(lt * (.18 + hash(i) * .1) + hash(i + 40)), lx = hash(i + 9) * W + Math.sin(p * 9 + i) * 40, ly = 300 + p * 1300;
      paint(ellPts(lx, ly, 14, 7, 8, 0, p * 8 + i), { wash: i % 2 ? '#c9a14a' : '#a8743a', ink: null });
    }
    const day = Math.floor(cyc), hope = [-.2, -.6, -1][Math.min(2, day)];
    antonio(560, 1740, 1.0, { phone: 'hand', look: .6 + day * .2, mood: hope, screen: '#8fa2ac' });
    // night darkens the whole frame a little
    const night = clamp(1 - Math.sin(frac(cyc) * Math.PI) * 3) * .45;
    if (night > .02) paint(rectPts(-400, -400, W + 800, H + 800), { wash: '#16203a', washOp: 255 * night, ink: null });
    camEnd();
    wipeIn(lt); wipeOut(lt, dur);
  }
  function shotD(t, lt, dur) {
    const warm = seg(lt, 2, 4.5);
    camBegin(W / 2, 1000, kf(lt, [[0, 1], [3, 1], [5.2, 1.08]]));
    sky(lerp(.45, .62, warm), HZ);
    sun(860, 520, 58, '#ffc070', .8 + warm * .4);
    land(HZ, warm * .5); orchard(t, HZ, warm * .2);
    // salesman walks in from the right, stops at x 820
    const sx = kf(lt, [[0, 1350], [2.2, 820]], easeOut), walking = lt < 2.2 ? lt : 0;
    const shake = clamp(seg(lt, 2.4, 3.0)) * (1 - seg(lt, 4.6, 5.2)), bob = Math.sin(lt * 14) * 6 * (lt > 3 && lt < 4.4 ? 1 : 0);
    antonio(300, 1740, .95, { phone: null, mood: lerp(-.5, .4, seg(lt, 2.6, 3.6)), face: 1, arm: shake });
    salesman(sx, 1740, .95, { walk: walking, arm: shake });
    if (shake > .5) { push(); translate(0, bob); clasp(560, 1740 - 470 * .95, shake); pop(); }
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
  function shotF(t, lt, dur) {
    camBegin(W / 2, kf(lt, [[0, 1050], [dur, 1000]]), kf(lt, [[0, 1.08], [dur, 1.0]]));
    sky(.74, HZ + 260);
    sun(W / 2 + 120, HZ + 210 + lt * 8, 80, '#ffb060', 1);
    land(HZ + 260, .55); orchard(t, HZ + 260, .3);
    antonio(300, 1720, .55, { phone: null, mood: 0, face: 1 });
    camEnd();
    if (lt < .6) flash((1 - seg(lt, 0, .6)) * .9, '#f2c38a');
  }

  shots([[0, shotA], [4.6, shotB], [13.0, shotC], [18.0, shotD], [23.7, shotE], [28.2, shotF]]);
})();
