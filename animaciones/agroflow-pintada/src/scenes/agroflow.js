// agroflow.js: "Presupuestos al viento", ~20 s vertical (1080×1920). See STORYBOARD.md.
//   A (0–6):     dusk, cortijo + olive grove; a gust flings the quotes out of the window.
//   B (6–11.2):  night in the grove; the quotes land, grey out; the client's pickup drives away.
//   C (11.2–16.6): dawn; the quotes lift, fold into planes and fly to the farmhouses, which light up.
//   D (16.6–20.2): morning; the sun rises over the cortijo, the last quote returns home. Fade to AGROFLOW green.
(() => {
  const C = {
    paper: '#FBF4E4', paperDim: '#8E8B84', ink: '#2E2924', inkSoft: '#5B5148',
    olive: '#707F4F', oliveLt: '#A9B383', oliveDk: '#3D4A2D', trunk: '#5C4B3D',
    earth: '#B08A60', earthDk: '#86653F', wall: '#F1E8D8', wallSh: '#C9BBA6', roof: '#B8623F', roofDk: '#86432B',
    warm: '#FFC56B', brand: '#3E4E2C'
  };
  // time-of-day palettes: sky stops (y, colour), haze (far colour), light (how lit the land is), sun
  const TOD = {
    dusk: { sky: [[-300, '#2E2A58'], [250, '#5B4A82'], [560, '#C27493'], [760, '#F0A66A'], [900, '#F7C98A']], haze: '#B58BA0', sierra: '#6A5A8C', land: .55, tint: '#E59A6C' },
    night: { sky: [[-300, '#0E1430'], [400, '#1A2450'], [700, '#2E3A6A']], haze: '#2B3660', sierra: '#222B52', land: .18, tint: '#33427A' },
    dawn: { sky: [[-300, '#5A6AA8'], [350, '#9C93C0'], [650, '#E7A3A0'], [880, '#F6CF8C']], haze: '#C8A9B2', sierra: '#7D7AA6', land: .62, tint: '#F1B38A' },
    day: { sky: [[-300, '#5E9ACB'], [400, '#8FC0E2'], [800, '#D6E6E4']], haze: '#B9CBCF', sierra: '#8FA2B8', land: 1, tint: '#FFF1D2' }
  };
  const mixTOD = (a, b, k) => ({
    sky: a.sky.map((s, i) => [s[0], mixCol(s[1], (b.sky[i] || b.sky[b.sky.length - 1])[1], k)]),
    haze: mixCol(a.haze, b.haze, k), sierra: mixCol(a.sierra, b.sierra, k), land: lerp(a.land, b.land, k), tint: mixCol(a.tint, b.tint, k)
  });
  // light a local colour for the time of day: darken toward night blue, warm toward the tint
  const lit = (col, P, extraDark = 0) => mixCol(mixCol(col, P.tint, .18), '#1A2140', clamp((1 - P.land) * .75 + extraDark));

  const rot2 = (x, y, a) => [x * Math.cos(a) - y * Math.sin(a), x * Math.sin(a) + y * Math.cos(a)];
  const bz = (p0, p1, p2, p3, k) => { const u = 1 - k; return [0, 1].map(d => u * u * u * p0[d] + 3 * u * u * k * p1[d] + 3 * u * k * k * p2[d] + k * k * k * p3[d]); };

  // ---------- landscape ----------
  function colAt(stops, y) {
    if (y <= stops[0][0]) return stops[0][1];
    for (let i = 1; i < stops.length; i++) if (y < stops[i][0]) return mixCol(stops[i - 1][1], stops[i][1], (y - stops[i - 1][0]) / (stops[i][0] - stops[i - 1][0]));
    return stops[stops.length - 1][1];
  }
  function sky(P, yH) {
    boilSeed('sky');
    for (let y = -320; y < yH + 60; y += 22) paint(rectPts(-400, y, W + 800, 30, 2), { wash: colAt(P.sky, y + 15), ink: null });
  }
  function clouds(P, t, list, dark = 0) {
    list.forEach(([x, y, w, h], i) => {
      boilSeed('cloud' + i);
      const dx = t * 6 * (1 + i * .3), col = mixCol(colAt(P.sky, y), P.tint, .45 - dark);
      paint(ellPts(x + dx, y, w, h, 22, 4), { wash: col, washOp: 170, ink: null });
      paint(ellPts(x + dx - w * .25, y - h * .45, w * .55, h * .7, 18, 4), { wash: mixCol(col, '#FFFFFF', .2 - dark * .3), washOp: 150, ink: null });
    });
  }
  function sierra(P, yH, seed, amp, col) {
    boilSeed('sierra' + seed);
    const pts = [];
    for (let x = -460; x <= W + 460; x += 40) {
      const u = x / 300 + seed;
      pts.push([x, yH - amp * (.55 + .3 * Math.sin(u * 1.3) + .2 * Math.sin(u * 3.1 + 1) + .08 * Math.sin(u * 7.7))]);
    }
    pts.push([W + 460, yH + 30], [-460, yH + 30]);
    paint(pts, { wash: col, ink: null });
  }
  // olive tree, base at (x, y), scale s; P = time-of-day; haze 0..1 (distance)
  function olive(x, y, s, P, haze, id, t) {
    boilSeed('olive' + id);
    const far = haze, sway = wob(t, .35, hash(id)) * 3 * s;
    const canopy = mixCol(lit(C.olive, P), P.haze, far), dark = mixCol(lit(C.oliveDk, P), P.haze, far), light = mixCol(lit(C.oliveLt, P), P.haze, far);
    const trunkC = mixCol(lit(C.trunk, P), P.haze, far);
    paint(ellPts(x + 26 * s, y + 4 * s, 110 * s, 20 * s, 16, 2 * s), { wash: mixCol(lit(C.earthDk, P, .1), P.haze, far), washOp: 150, ink: null });
    const tw = hash(id + 7) - .5;
    paint(ribbon([[x - 6 * s, y + 4 * s], [x + (tw * 30 - 6) * s, y - 45 * s], [x + (tw * -20 + 4) * s, y - 95 * s], [x + sway * .3, y - 135 * s]], 34 * s, 14 * s),
      { wash: trunkC, ink: s > .5 ? mixCol(trunkC, C.ink, .5) : null, sw: .4 });
    const blobs = [[-70, -165, 82, 58], [55, -175, 88, 62], [-5, -222, 84, 56], [-20, -145, 110, 46], [90, -140, 52, 38], [-100, -140, 48, 36]];
    blobs.forEach(([bx, by, rx, ry], i) => paint(ellPts(x + bx * s + sway, y + by * s, rx * s, ry * s, 18, 6 * s), { wash: dark, ink: null }));
    blobs.forEach(([bx, by, rx, ry], i) => paint(ellPts(x + (bx - 10) * s + sway, y + (by - 14) * s, rx * .78 * s, ry * .65 * s, 16, 6 * s), { wash: canopy, washOp: 235, ink: null }));
    if (s > .25) for (let i = 0; i < 7; i++) {
      const a = hash(id * 3 + i) * TAU, r = .6 * hash(id + i * 5);
      paint(ellPts(x + (Math.cos(a) * 90 * r - 25) * s + sway, y + (-195 + Math.sin(a) * 40 * r) * s, 26 * s, 13 * s, 10, 3 * s), { wash: light, washOp: 200, ink: null });
    }
  }
  function groundTex(P, y0) {
    for (let i = 0; i < 46; i++) {
      boilSeed('clod' + i);
      const y = y0 + hash(i + 3) * (H + 200 - y0), x = hash(i + 7) * (W + 200) - 100, k = (y - y0) / (H - y0 + 1), L = 60 + 140 * k;
      inkLine([[x, y], [x + L * .5, y - 4], [x + L, y + 2]], .6 + k * .8, mixCol(mixCol(lit(i % 3 ? C.earthDk : '#D9BC90', P), lit(C.earth, P), .45), P.haze, .15), 'dry', .5);
      if (i % 4 === 0) for (let g = -2; g <= 2; g++) inkLine([[x + g * 8, y], [x + g * 12 + 6, y - 26 - 20 * k]], .5, lit('#7E8A4E', P), 'inkfine', .4);
    }
  }
  // perspective olive grove: rows far → near. gapX: world x kept clear (a road), or null
  function grove(P, yH, t, opt = {}) {
    const ZS = opt.rows || [10, 7.6, 5.8, 4.5, 3.5, 2.7, 2.05, 1.55, 1.15], vx = opt.vx ?? W / 2;
    boilSeed('ground');
    paint(rectPts(-400, yH - 4, W + 800, H - yH + 400), { wash: mixCol(lit(C.earth, P), P.haze, .35), ink: null });
    ZS.forEach((Z, r) => {
      const y = yH + 880 / Z, s = 1.05 / Z, haze = clamp(1 - s * 1.4) * .85;
      // furrow band in front of the row
      boilSeed('furrow' + r);
      paint(rectPts(-400, y + 10 * s, W + 800, 46 * s + 6, 2), { wash: mixCol(lit(C.earthDk, P), P.haze, haze * .8), washOp: 120, ink: null });
      for (let X = -9; X <= 9; X += 2.6) {
        const Xw = X + (r % 2) * 1.3;
        if (opt.gap != null && Math.abs(Xw - opt.gap) < 1.2) continue;
        const x = vx + Xw * 330 / Z;
        if (x < -260 * s - 100 || x > W + 260 * s + 100) continue;
        olive(x, y, s, P, haze, r * 31 + Math.round(Xw * 10), t);
      }
      if (opt.after) opt.after(r, y, s);
    });
    groundTex(P, yH + 880 / ZS[ZS.length - 1] + 40);
  }
  // cortijo: base-left (x, y), scale s. light 0..1 window lamp, shutter 0 closed → 1 slammed open
  function cortijo(x, y, s, P, light = 0, shutter = 0) {
    boilSeed('cortijo' + x);
    const wallC = lit(C.wall, P), shC = lit(C.wallSh, P), roofC = lit(C.roof, P), roofD = lit(C.roofDk, P), inkC = mixCol(C.ink, P.tint, .15);
    // annex (left, lower)
    paint(rectPts(x - 170 * s, y - 130 * s, 190 * s, 130 * s, 2), { wash: shC, ink: inkC, sw: .45 });
    paint([[x - 185 * s, y - 128 * s], [x - 160 * s, y - 175 * s], [x + 30 * s, y - 175 * s], [x + 30 * s, y - 128 * s]], { wash: roofD, ink: inkC, sw: .45 });
    // main house
    paint(rectPts(x, y - 240 * s, 400 * s, 240 * s, 2), { wash: wallC, ink: inkC, sw: .5 });
    paint(rectPts(x + 300 * s, y - 240 * s, 100 * s, 240 * s, 1), { wash: shC, washOp: 140, ink: null });   // side in shade
    paint(rectPts(x - 4 * s, y - 30 * s, 408 * s, 30 * s, 1), { wash: mixCol(shC, C.earthDk, .3), washOp: 150, ink: null }); // plinth
    paint([[x - 22 * s, y - 236 * s], [x + 30 * s, y - 320 * s], [x + 370 * s, y - 320 * s], [x + 422 * s, y - 236 * s]], { wash: roofC, ink: inkC, sw: .5 });
    for (let i = 1; i < 12; i++) { const k = i / 12; inkLine([[lerp(x - 22 * s, x + 422 * s, k), y - 238 * s], [lerp(x + 30 * s, x + 370 * s, k), y - 318 * s]], .3, roofD, 'inkfine', 0); }
    paint(rectPts(x + 290 * s, y - 360 * s, 40 * s, 60 * s, 1), { wash: wallC, ink: inkC, sw: .4 });  // chimney
    // door (arched)
    const dx = x + 70 * s, dy = y - 30 * s;
    paint([[dx, dy], [dx, dy - 100 * s], [dx + 15 * s, dy - 122 * s], [dx + 45 * s, dy - 130 * s], [dx + 75 * s, dy - 122 * s], [dx + 90 * s, dy - 100 * s], [dx + 90 * s, dy]], { wash: lit('#6B4A33', P), ink: inkC, sw: .45 });
    // window (upper right): the one the quotes come from
    const wx = x + 200 * s, wy = y - 190 * s, ww = 70 * s, wh = 84 * s;
    paint(rectPts(wx, wy, ww, wh, 1), { wash: mixCol(lit('#3A3030', P), C.warm, light * .9), ink: inkC, sw: .45 });
    if (light > 0) glow(wx + ww / 2, wy + wh / 2, 170 * s * (.6 + .4 * light), '#FFC97A', light * clamp(1.25 - P.land));
    inkLine([[wx + ww / 2, wy], [wx + ww / 2, wy + wh]], .3, inkC, 'inkfine', 0);
    // shutter: hinged on the left edge of the window, swings out (drawn as foreshortened width)
    const ang = shutter * Math.PI * .95, sw = Math.cos(ang) * ww * .5;
    const shutC = lit('#4F7A6A', P);
    paint([[wx, wy - 2 * s], [wx + sw, wy - 2 * s - Math.sin(ang) * 6 * s], [wx + sw, wy + wh + 2 * s + Math.sin(ang) * 6 * s], [wx, wy + wh + 2 * s]], { wash: shutC, ink: inkC, sw: .4 });
    // right leaf stays half open
    paint([[wx + ww, wy - 2 * s], [wx + ww + ww * .42, wy - 6 * s], [wx + ww + ww * .42, wy + wh + 6 * s], [wx + ww, wy + wh + 2 * s]], { wash: shutC, ink: inkC, sw: .4 });
    // pot of geraniums under the window
    paint(rectPts(wx + 5 * s, wy + wh + 4 * s, ww - 10 * s, 14 * s, 1), { wash: lit('#A2583A', P), ink: null });
    for (let i = 0; i < 5; i++) paint(ellPts(wx + (12 + i * 12) * s, wy + wh, 8 * s, 7 * s, 8, 1.5 * s), { wash: lit(i % 2 ? '#C9384A' : '#5E7D3E', P), ink: null });
    return [wx + ww / 2, wy + wh / 2];
  }
  // small farmhouse (the clients'), base centre (x, y), scale s, window light 0..1
  function finca(x, y, s, P, light, id) {
    boilSeed('finca' + id);
    const inkC = mixCol(C.ink, P.haze, .3);
    paint(rectPts(x - 110 * s, y - 120 * s, 220 * s, 120 * s, 1.5), { wash: lit(C.wall, P), ink: inkC, sw: .4 });
    paint(rectPts(x + 40 * s, y - 120 * s, 70 * s, 120 * s, 1), { wash: lit(C.wallSh, P), washOp: 130, ink: null });
    paint([[x - 125 * s, y - 116 * s], [x - 80 * s, y - 170 * s], [x + 80 * s, y - 170 * s], [x + 125 * s, y - 116 * s]], { wash: lit(C.roof, P), ink: inkC, sw: .4 });
    const wx = x - 30 * s, wy = y - 90 * s;
    paint(rectPts(wx, wy, 44 * s, 50 * s, 1), { wash: mixCol(lit('#3A3030', P), C.warm, light), ink: inkC, sw: .35 });
    if (light > 0) glow(wx + 22 * s, wy + 25 * s, 150 * s * (.5 + .5 * light), '#FFC97A', light);
    return [wx + 22 * s, wy + 25 * s];
  }
  // a quote: a sheet of paper. flip = rotation about its own vertical axis (flutter), col = paper colour
  function sheet(x, y, sz, rot, flip, col, id, crumple = 0, flat = 0) {
    boilSeed('sheet' + id);
    const w = sz * .76 * Math.max(.1, Math.abs(Math.cos(flip))), h = sz, j = crumple * sz * .12;
    const loc = [[-w / 2, -h / 2], [w / 2, -h / 2], [w / 2, h / 2], [-w / 2, h / 2]];
    const fy = 1 - .62 * flat, R2 = (a, b) => { const [u, v] = rot2(a, b, rot); return [u, v * fy]; };
    const pts = loc.map(([a, b]) => { const [u, v] = R2(a + jit(j), b + jit(j)); return [x + u, y + v]; });
    paint(pts, { wash: col, ink: mixCol(col, C.ink, .55), sw: clamp(sz / 120, .25, .6) });
    if (sz > 24 && Math.abs(Math.cos(flip)) > .45) for (let i = 0; i < 4; i++) {
      const yy = -h * .3 + i * h * .16, xx = w * .32 * (i === 0 ? .6 : 1);
      const a = R2(-w * .32, yy), b = R2(xx, yy);
      inkLine([[x + a[0], y + a[1]], [x + b[0], y + b[1]]], clamp(sz / 200, .18, .35), mixCol(col, '#5A6A8A', .5), 'inkfine', 0);
    }
  }
  // sheet → paper plane morph (k 0..1), heading ang
  function planeAt(x, y, sz, ang, k, col, id, flat = 0) {
    if (k <= 0) return sheet(x, y, sz, ang + Math.PI / 2, 0, col, id, 0, flat);
    boilSeed('plane' + id);
    const w = sz * .76, h = sz;
    const A = [[-h / 2, -w / 2], [-h / 2, w / 2], [h / 2, w / 2], [h / 2, -w / 2]];
    const B = [[-sz * .55, -sz * .42], [-sz * .38, 0], [-sz * .55, sz * .3], [sz * .62, 0]];
    const pts = A.map((a, i) => { const p = [lerp(a[0], B[i][0], ease(k)), lerp(a[1], B[i][1], ease(k))]; const [u, v] = rot2(p[0], p[1], ang); return [x + u, y + v]; });
    paint(pts, { wash: col, ink: mixCol(col, C.ink, .55), sw: clamp(sz / 120, .25, .55) });
    if (k > .6) { const a = rot2(-sz * .38, 0, ang), b = rot2(sz * .62, 0, ang); inkLine([[x + a[0], y + a[1]], [x + b[0], y + b[1]]], .3, mixCol(col, C.ink, .4), 'inkfine', 0); }
  }

  // ---------- shot A: dusk, the gust ----------
  const A_COR = [560, 1120, 1.05];   // cortijo base-left x, y, scale
  const A_WIN = [A_COR[0] + 235 * A_COR[2], A_COR[1] - 148 * A_COR[2]];
  const N = 8, tLaunch = i => 2.45 + i * .24, FLY = 2.7;
  const landA = i => [120 + hash(i + 40) * 520, 1040 + hash(i + 60) * 140];
  function quotesA(t) {
    for (let i = 0; i < N; i++) {
      const k = (t - tLaunch(i)) / FLY; if (k <= 0) continue;
      const [lx, ly] = landA(i), q = Math.min(1, k);
      const p = bz(A_WIN, [A_WIN[0] - 120 - 90 * hash(i), A_WIN[1] - 380 - 200 * hash(i + 3)], [lx + 140, ly - 520], [lx, ly], easeOut(q * .9) / easeOut(.9));
      const fl = (t - tLaunch(i)) * (5 + 3 * hash(i + 9)), sz = 58 + 22 * hash(i + 2);
      sheet(p[0] + Math.sin(fl * .7) * 30 * (1 - q), p[1], sz, Math.sin(fl * .5) * 1.1 + i, fl, C.paper, 'a' + i);
    }
  }
  function shotA(t, lt, dur) {
    const P = TOD.dusk, yH = 880;
    const shake = shakeXY(t, 4 * Math.exp(-Math.max(0, t - 2.2) * 6) * (t > 2.2 ? 1 : 0));
    camBegin(kf(t, [[0, 600], [2.2, 590], [6, 470]]) + shake[0], kf(t, [[0, 960], [6, 990]]) + shake[1], kf(t, [[0, 1.0], [6, 1.08]]));
    sky(P, yH);
    glow(250, yH - 40, 520, '#FFB070', .9);
    boilSeed('sun'); paint(ellPts(250, yH - 30, 70, 70, 26, 1), { wash: '#FFD9A0', ink: null });
    clouds(P, t, [[160, 330, 220, 40], [760, 230, 260, 46], [520, 520, 180, 30]]);
    sierra(P, yH, 2.1, 150, P.sierra);
    sierra(P, yH + 12, 5.3, 80, mixCol(P.sierra, P.haze, .5));
    grove(P, yH, t, { rows: [10, 7.6, 5.8, 4.5, 3.6, 2.7, 2.05], after: (r, y) => {
      if (r === 3) cortijo(A_COR[0], A_COR[1], A_COR[2], P, kf(t, [[0, .15], [1.6, .15], [2.0, 1]]), t < 2.15 ? wob(t, 6) * .04 * seg(t, 1.6, 2.15) : backOut(seg(t, 2.15, 2.4)));
    } });
    // near trees framing the left edge
    olive(-40, 1640, 1.6, P, 0, 901, t);
    olive(1140, 1760, 1.8, P, 0, 902, t);
    quotesA(t);
    // gust: dry-brush streaks of wind across the window at the slam
    const gk = seg(t, 2.0, 3.0);
    if (gk > 0 && gk < 1) for (let i = 0; i < 4; i++) { boilSeed('gust' + i); const x0 = lerp(1150, 200, ease(gk)) + i * 60, y0 = A_WIN[1] - 120 + i * 50; inkLine([[x0, y0], [x0 - 160, y0 - 30], [x0 - 300, y0 + 10]], .6, mixCol(P.tint, '#FFFFFF', .5), 'dry', .6); }
    camEnd();
    if (lt < .6) flash(1 - lt / .6, PAL.paper);
    if (lt > dur - .3) brushWipe((lt - (dur - .3)) / .6, ['#2B3462', '#4A3E72']);
  }

  // ---------- shot B: night, the quotes are lost ----------
  const landB = i => [[150, 1060], [330, 1150], [780, 1050], [930, 1160], [210, 1240], [860, 1270], [560, 1300], [460, 1110]][i];
  function shotB(t, lt, dur) {
    const P = TOD.night, yH = 700;
    camBegin(W / 2, kf(lt, [[0, 1000], [dur, 960]]), kf(lt, [[0, 1.04], [dur, 1.0]]));
    sky(P, yH);
    boilSeed('stars');
    for (let i = 0; i < 40; i++) { const x = hash(i) * W, y = hash(i + 50) * 560 - 60, tw = .6 + .4 * Math.sin(t * 3 + i); paint(starPts(x, y, (2 + 3 * hash(i + 9)) * tw, .35, 4), { wash: '#F3E9C8', washOp: 200, ink: null }); }
    glow(860, 180, 260, '#CFD8FF', .8); boilSeed('moon'); paint(ellPts(860, 180, 46, 46, 22, 1), { wash: '#EEE9D6', ink: null });
    sierra(P, yH, 4.2, 120, P.sierra);
    // the road down the middle of the grove, toward the horizon
    const road = Z => [W / 2 + .4 * 330 / Z, yH + 880 / Z];
    grove(P, yH, t, { gap: .4, rows: [10, 7.6, 5.8, 4.5, 3.5, 2.7, 2.05], after: (r) => {
      if (r === 0) {
        boilSeed('road');
        const L = [], R = []; for (const Z of [14, 10, 7, 5, 3.6, 2.6, 1.9, 1.3, .9]) { const [cx, cy] = road(Z); L.push([cx - 260 / Z, cy]); R.push([cx + 260 / Z, cy]); }
        paint(L.concat(R.reverse()), { wash: lit('#B79B78', P, -.05), washOp: 230, ink: null });
        // the pickup: drives away up the road; dust and taillights
        const k = ease(seg(lt, 2.4, dur - .2)), Z = lerp(1.4, 13, k), [px, py] = road(Z), s = 1 / Z;
        if (Z < 12.8) {
          for (let d = 0; d < 5; d++) { boilSeed('dust' + d); const dz = Z * (.75 - d * .08); if (dz > 1) { const [ex, ey] = road(dz); paint(ellPts(ex + jit(20) * (1 / dz), ey - 60 / dz, 260 / dz, 90 / dz, 14, 8 / dz), { wash: lit('#C9B79A', P, -.1), washOp: 70 * (1 - d / 5) * clamp(k * 6), ink: null }); } }
          boilSeed('truck');
          paint(rectPts(px - 120 * s, py - 150 * s, 240 * s, 110 * s, 1), { wash: '#272A36', ink: null });
          paint(rectPts(px - 95 * s, py - 230 * s, 190 * s, 85 * s, 1), { wash: '#2E3242', ink: null });
          for (const sx of [-1, 1]) { paint(rectPts(px + sx * 100 * s - 14 * s, py - 120 * s, 28 * s, 24 * s), { wash: '#FF5A4A', ink: null }); glow(px + sx * 100 * s, py - 108 * s, 120 * s + 14, '#FF4A3A', .9); }
          paint(rectPts(px - 120 * s, py - 42 * s, 240 * s, 40 * s), { wash: '#15161E', ink: null });
        }
      }
    } });
    // the quotes land and go grey
    for (let i = 0; i < N; i++) {
      const [lx, ly] = landB(i), tl = 6.3 + i * .14, land = seg(t, tl - .9, tl);
      const y = lerp(-80, ly, easeOut(land)), fl = (1 - land) * 9 + i;
      const g = seg(t, 7.5 + i * .17, 8.4 + i * .17);
      const col = mixCol(mixCol(C.paper, '#AFB8D8', .35), C.paperDim, g);
      sheet(lx + Math.sin(fl) * 40 * (1 - land), y, 92 + 20 * hash(i), land < 1 ? Math.sin(fl * .6) : 1.2 * (hash(i) - .5), land < 1 ? fl : 0, mixCol(col, '#1A2140', g * .45), 'b' + i, g, ease(seg(land, .8, 1)));
    }
    olive(-90, 1900, 2.1, P, 0, 911, t);
    camEnd();
    if (lt < .3) brushWipe(.5 + lt / .6, ['#2B3462', '#4A3E72']);
    if (lt > dur - .3) brushWipe((lt - (dur - .3)) / .6, ['#E7A3A0', '#F6CF8C']);
  }

  // ---------- shot C: dawn, the follow-up ----------
  const HOUSES = [[190, 1090, 1.0], [575, 1010, .72], [910, 1120, 1.08]];
  const arriveC = i => 14.0 + i * .34;          // 6 planes, house i % 3
  const startC = i => [140 + i * 150, 1270 + (i % 2) * 70];
  function shotC(t, lt, dur) {
    const P = TOD.dawn, yH = 900;
    camBegin(W / 2, kf(lt, [[0, 1010], [dur, 960]]), kf(lt, [[0, 1.0], [dur, 1.04]]));
    sky(P, yH);
    glow(820, yH - 10, 420 + 120 * seg(lt, 0, dur), '#FFD29A', .9);
    clouds(P, t, [[260, 360, 240, 40], [820, 520, 200, 30]]);
    sierra(P, yH, 1.4, 140, P.sierra);
    sierra(P, yH + 10, 3.7, 70, mixCol(P.sierra, P.haze, .5));
    const wins = [];
    grove(P, yH, t, { rows: [10, 7.6, 5.8, 4.5, 3.5, 2.7], after: (r) => {
      if (r === 3) HOUSES.forEach(([hx, hy, hs], i) => {
        const L = .7 * seg(t, arriveC(i) - .05, arriveC(i) + .35) + .3 * seg(t, arriveC(i + 3) - .05, arriveC(i + 3) + .35);
        wins[i] = finca(hx, hy, hs, P, L, 'c' + i);
      });
    } });
    // the quotes: lift (11.4–12.6), fold (12.6–13.1), fly in line to the windows
    for (let i = 0; i < 6; i++) {
      const [sx, sy] = startC(i), h = i % 3, ta = arriveC(i);
      const lift = ease(seg(t, 11.5 + i * .08, 12.6 + i * .08)), fold = seg(t, 12.6 + i * .08, 13.1 + i * .08);
      const t0 = 13.1 + i * .08, fk = seg(t, t0, ta);
      if (fk >= 1) continue;   // delivered
      const col = mixCol(C.paperDim, C.paper, ease(seg(t, 11.3, 12.2)));
      const hover = [sx, sy - 220 * lift + wob(t, .8, i * .3) * 8];
      const wx = wins[h] ? wins[h][0] : HOUSES[h][0], wy = wins[h] ? wins[h][1] : HOUSES[h][1] - 60;
      const p = bz(hover, [hover[0], hover[1] - 260], [wx + (i % 2 ? -1 : 1) * 160, wy - 300], [wx, wy], ease(fk));
      const p2 = bz(hover, [hover[0], hover[1] - 260], [wx + (i % 2 ? -1 : 1) * 160, wy - 300], [wx, wy], ease(Math.min(1, fk + .02)));
      const ang = fk > 0 ? Math.atan2(p2[1] - p[1], p2[0] - p[0]) : -Math.PI / 2 + (hash(i + 4) - .5) * (1 - lift) * 2 + Math.sin(t * 2 + i) * .15 * lift;
      const sz = lerp(100, 34 * HOUSES[h][2], ease(fk));
      planeAt(p[0], p[1], sz, ang, fold, col, 'c' + i, 1 - lift);
    }
    olive(1180, 1950, 2.2, P, 0, 921, t);
    camEnd();
    if (lt < .3) brushWipe(.5 + lt / .6, ['#E7A3A0', '#F6CF8C']);
    if (lt > dur - .35) flash(seg(lt, dur - .35, dur), '#FFF3D6');
  }

  // ---------- shot D: morning, home ----------
  function shotD(t, lt, dur) {
    const k = ease(seg(lt, 0, 1.6)), P = mixTOD(TOD.dawn, TOD.day, k), yH = 880;
    camBegin(kf(lt, [[0, 600], [dur, 560]]), kf(lt, [[0, 1000], [dur, 960]]), kf(lt, [[0, 1.06], [dur, 1.0]]));
    sky(P, yH);
    const sunY = lerp(yH + 40, 600, easeOut(seg(lt, 0, 2.0)));
    glow(300, sunY, 560, '#FFE2A8', 1);
    boilSeed('sunD'); paint(ellPts(300, sunY, 66, 66, 26, 1), { wash: '#FFF0C8', ink: null });
    clouds(P, t, [[700, 300, 240, 40], [240, 420, 200, 34]]);
    sierra(P, yH, 2.1, 150, P.sierra);
    sierra(P, yH + 12, 5.3, 80, mixCol(P.sierra, P.haze, .5));
    let win = null;
    grove(P, yH, t, { rows: [10, 7.6, 5.8, 4.5, 3.6, 2.7, 2.05], after: (r) => { if (r === 3) win = cortijo(A_COR[0], A_COR[1], A_COR[2], P, .25 + .75 * seg(lt, 2.75, 3.1), 1); } });
    olive(-40, 1640, 1.6, P, 0, 901, t);
    olive(1140, 1760, 1.8, P, 0, 902, t);
    // the last quote comes home (18.2–19.4)
    const fk = seg(lt, 1.4, 2.8);
    if (fk < 1 && win) {
      const p = bz([-80, 520], [260, 300], [win[0] - 200, win[1] - 260], win, ease(fk)), p2 = bz([-80, 520], [260, 300], [win[0] - 200, win[1] - 260], win, ease(Math.min(1, fk + .02)));
      planeAt(p[0], p[1], lerp(80, 30, ease(fk)), Math.atan2(p2[1] - p[1], p2[0] - p[0]), 1, C.paper, 'd');
    }
    camEnd();
    if (lt < .4) flash(1 - lt / .4, '#FFF3D6');
    if (lt > dur - .6) paint(rectPts(-60, -60, W + 120, H + 120), { wash: C.brand, washOp: 255 * ease(seg(lt, dur - .6, dur - .05)), ink: null });
  }

  shots([[0, shotA], [6, shotB], [11.2, shotC], [16.6, shotD]]);
})();
