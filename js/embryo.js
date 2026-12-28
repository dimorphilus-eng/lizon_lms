(function (global) {
  "use strict";

  const TAU = Math.PI * 2;

  function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
  function lerp(a, b, t) { return a + (b - a) * t; }
  function smooth(t) { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); }
  function ramp(t, a, b) { return a === b ? (t >= b ? 1 : 0) : smooth((t - a) / (b - a)); }
  function len3(p) { return Math.hypot(p[0], p[1], p[2]); }
  function norm3(p) {
    const l = len3(p) || 1;
    return [p[0] / l, p[1] / l, p[2] / l];
  }
  function mul3(a, s) { return [a[0] * s, a[1] * s, a[2] * s]; }
  function add3(a, b) { return [a[0] + b[0], a[1] + b[1], a[2] + b[2]]; }
  function sub3(a, b) { return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]; }
  function dot3(a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }

  // +Y animal pole, -Y vegetal pole, +Z dorsal, -Z ventral. Sagittal plane is x = 0.
  function sph(theta, phi, r) {
    const st = Math.sin(theta);
    return [r * st * Math.sin(phi), r * Math.cos(theta), r * st * Math.cos(phi)];
  }

  function rotateX(p, ang) {
    const c = Math.cos(ang), s = Math.sin(ang);
    return [p[0], p[1] * c - p[2] * s, p[1] * s + p[2] * c];
  }

  function lipTheta(t) {
    if (t < 0.85) return 1.90;
    if (t < 1.35) return lerp(1.90, 1.78, ramp(t, 0.85, 1.35));
    if (t < 2.2) return lerp(1.78, 1.92, ramp(t, 1.35, 2.2));
    if (t < 3.2) return lerp(1.92, 2.04, ramp(t, 2.2, 3.2));
    if (t < 4.2) return lerp(2.04, 2.14, ramp(t, 3.2, 4.2));
    if (t < 5.0) return lerp(2.14, 2.24, ramp(t, 4.2, 5.0));
    if (t < 5.6) return lerp(2.24, 2.56, ramp(t, 5.0, 5.6));
    return lerp(2.56, 2.96, ramp(t, 5.6, 6));
  }

  function lipSpan(t) {
    if (t < 0.9) return 0;
    if (t < 1.4) return lerp(0.28, 0.55, ramp(t, 0.9, 1.4));
    if (t < 2.2) return lerp(0.55, 1.15, ramp(t, 1.4, 2.2));
    if (t < 3.2) return lerp(1.15, 1.95, ramp(t, 2.2, 3.2));
    if (t < 3.9) return lerp(1.95, Math.PI, ramp(t, 3.2, 3.9));
    return Math.PI;
  }

  function ectoEdge(t) {
    const lip = lipTheta(t);
    return lerp(1.42, Math.min(2.92, lip - 0.02), ramp(t, 1.15, 4.85));
  }

  function sliceFate(y, z, t) {
    const r = Math.hypot(y, z);
    if (r > 0.99) return null;
    const p = [0, y, z];
    const blast = blastocoelAt(t);
    const arch = archenteronAt(t);
    const brachet = brachetAt(t);
    const lip = lipTheta(t);
    const span = lipSpan(t);
    const edge = ectoEdge(t);
    const theta = Math.acos(clamp(y / r, -1, 1));
    const dorsal = z > 0.12;
    const ventral = z < -0.12;
    const lipOpen = t >= 1.05 && t < 5.92;
    const onLipArc = Math.abs(theta - lip) < 0.07 && r > 0.86;
    const lipReached = dorsal || (span > 1.2 && Math.abs(z) > 0.18) || (span > 2.7 && ventral);

    if (blast.alive && insideEllipsoid(p, blast) < 1.08) return null;
    if (arch.alive && capsuleDist(p, arch) < 1.08) return null;
    if (brachet.alive && insideEllipsoid(p, brachet) < 1.12) return null;
    if (lipOpen && onLipArc && lipReached) return null;
    if (arch.alive && dorsal && r > 0.62 && Math.abs(theta - lip) < 0.09 && t < 5.7) return null;
    if (t >= 3.7 && t < 5.85 && theta > lip + 0.04 && r > 0.78) return "yolk";

    if (t >= 0.95 && t < 2.55 && dorsal && z > 0.42 && r > 0.78 && Math.abs(theta - lip) < 0.16) {
      return "bottle";
    }

    if (arch.alive && capsuleDist(p, arch) < 1.28) {
      const q = closestOnSegment(p, arch.mouth, arch.tip);
      return y >= q[1] - 0.02 ? "endo" : "yolk";
    }

    if (t >= 1.65 && t < 3.35 && dorsal && z > 0.30) {
      const lipP = sph(lip, 0, 0.90);
      const lead = [0, lerp(0.02, 0.28, ramp(t, 1.65, 3.2)), lerp(0.62, 0.28, ramp(t, 1.65, 3.2))];
      const q = closestOnSegment(p, lipP, lead);
      const along = len3(sub3(p, q));
      if (along < 0.16 && r < 0.90 && r > 0.48) {
        return y > q[1] + 0.01 ? "chord" : "endo";
      }
    }

    if (r > 0.90) {
      if (theta <= edge + 0.03) {
        if (t >= 4.7 && z > 0.08 && theta < 1.28) return "neuro";
        return "ecto";
      }
      if (t >= 3.65 && t < 5.88 && theta >= lip - 0.02) return "yolk";
      if (t >= 5.88) return theta > 2.55 ? "endo" : (z > 0.08 && theta < 1.3 ? "neuro" : "ecto");
      if (theta <= lip + 0.08) return dorsal && t >= 0.95 && t < 2.5 ? "bottle" : "endo";
      return "yolk";
    }

    if (blast.alive && insideEllipsoid(p, blast) < 1.55 && y > blast.c[1] - blast.r[1] * 0.35) {
      return r > 0.84 ? "ecto" : "deepEcto";
    }

    if (arch.alive && z > -0.02 && y > closestOnSegment(p, arch.mouth, arch.tip)[1] + 0.04 && r < 0.90) {
      if (z > 0.16 && Math.abs(z) < 0.46) return "chord";
      if (z > 0.02) return "somite";
      if (z > -0.28) return "lateral";
    }

    if (!arch.alive && theta > 1.18 && theta < 1.95 && r > 0.56 && r < 0.90) {
      if (z > 0.40) return "chord";
      if (z > 0.10) return "somite";
      if (z > -0.22) return "lateral";
      return "ventralMeso";
    }

    if (r < 0.02) return arch.alive ? null : "yolk";
    if (y < 0.16 || (r < 0.88 && y < 0.28)) return "yolk";
    return "deepEcto";
  }

  function buildSlice(cells) {
    const step = 0.046;
    for (let y = -0.96; y <= 0.96; y += step) {
      for (let z = -0.96; z <= 0.96; z += step) {
        if (Math.hypot(y, z) > 0.975) continue;
        cells.push({
          id: cells.length,
          fate: "ecto",
          radius: 0.028,
          theta: Math.acos(clamp(y / (Math.hypot(y, z) || 1), -1, 1)),
          phi: z >= 0 ? 0 : Math.PI,
          rad: Math.hypot(y, z),
          p0: [0, y, z],
          region: "slice",
          layer: "slice",
          role: "slice",
          imz: false,
          nimz: false,
          bottle: false,
          deep: true,
          slice: true,
          sy: y,
          sz: z
        });
      }
    }
  }

  function blastocoelAt(t) {
    const k = ramp(t, 2.15, 5.35);
    return {
      c: [0, lerp(0.34, -0.10, k), lerp(0.02, -0.50, k)],
      r: [lerp(0.40, 0.07, k), lerp(0.28, 0.048, k), lerp(0.36, 0.055, k)],
      alive: t < 5.72
    };
  }

  function archenteronAt(t) {
    if (t < 2.05) {
      return { mouth: [0, -0.2, 0.7], tip: [0, -0.1, 0.55], radius: 0.04, alive: false };
    }
    const k = ramp(t, 2.05, 5.7);
    const lip = lipTheta(t);
    const mouth = sph(Math.min(lip, 2.88), 0, lerp(0.80, 0.58, k));
    const tip = [
      0,
      lerp(0.02, 0.16, k),
      lerp(0.38, 0.02, k)
    ];
    return {
      mouth,
      tip,
      radius: lerp(0.12, 0.27, k),
      alive: true
    };
  }

  function brachetAt(t) {
    const k = ramp(t, 1.7, 3.0);
    return {
      c: [0, lerp(0.04, 0.16, k), lerp(0.62, 0.34, k)],
      r: [0.16, lerp(0.045, 0.06, k), lerp(0.12, 0.18, k)],
      alive: t >= 1.7 && t < 3.25
    };
  }

  function insideEllipsoid(p, e) {
    if (!e || !e.alive) return 99;
    const x = (p[0] - e.c[0]) / e.r[0];
    const y = (p[1] - e.c[1]) / e.r[1];
    const z = (p[2] - e.c[2]) / e.r[2];
    return Math.sqrt(x * x + y * y + z * z);
  }

  function pushOutEllipsoid(p, e, margin, bias) {
    if (!e || !e.alive) return p;
    let dx = (p[0] - e.c[0]) / e.r[0];
    let dy = (p[1] - e.c[1]) / e.r[1];
    let dz = (p[2] - e.c[2]) / e.r[2];
    let d = Math.hypot(dx, dy, dz);
    if (d >= 1 + margin) return p;
    if (d < 1e-4) {
      dx = 0;
      dy = bias && bias[1] ? bias[1] : 1;
      dz = bias && bias[2] ? bias[2] : 0;
      d = Math.hypot(dx, dy, dz) || 1;
    }
    const s = (1 + margin) / d;
    return [e.c[0] + dx * s * e.r[0], e.c[1] + dy * s * e.r[1], e.c[2] + dz * s * e.r[2]];
  }

  function closestOnSegment(p, a, b) {
    const ab = sub3(b, a);
    const denom = dot3(ab, ab) || 1;
    const u = clamp(dot3(sub3(p, a), ab) / denom, 0, 1);
    return add3(a, mul3(ab, u));
  }

  function capsuleDist(p, cap) {
    if (!cap || !cap.alive) return 99;
    return len3(sub3(p, closestOnSegment(p, cap.mouth, cap.tip))) / cap.radius;
  }

  function pushOutCapsule(p, cap, margin, bias) {
    if (!cap || !cap.alive) return p;
    const q = closestOnSegment(p, cap.mouth, cap.tip);
    let d = sub3(p, q);
    let L = len3(d);
    const target = cap.radius * (1 + margin);
    if (L >= target) return p;
    if (L < 1e-4) {
      d = bias || [0, -1, 0];
      L = len3(d) || 1;
    }
    return add3(q, mul3(d, target / L));
  }

  function fateDeepMz(phi) {
    const a = Math.abs(phi);
    if (a < 0.28) return "chord";
    if (a < 0.72) return "somite";
    if (a < 1.15) return "head";
    if (a < 2.15) return "lateral";
    return "ventralMeso";
  }

  function buildCells() {
    const cells = [];

    function add(cell) {
      cell.id = cells.length;
      cells.push(cell);
    }

    function addSurfaceRing(theta, radius, cellR, spec) {
      const circ = TAU * Math.max(0.08, Math.sin(theta)) * radius;
      const n = Math.max(12, Math.round(circ / (cellR * 1.38)));
      const phase = theta * 2.4;
      for (let i = 0; i < n; i++) {
        const phi = (i / n) * TAU - Math.PI + phase;
        const bottle = !!spec.bottleTest && spec.bottleTest(theta, phi);
        add(Object.assign({
          theta, phi, rad: radius, p0: sph(theta, phi, radius),
          radius: bottle ? cellR * 0.95 : cellR,
          bottle, deep: false, sagittal: Math.abs(Math.sin(phi)) < 0.08
        }, spec, { fate: bottle ? "bottle" : spec.fate }));
      }
    }

    for (let theta = 0.08; theta <= 1.48; theta += 0.062) {
      addSurfaceRing(theta, 0.995, 0.046, {
        fate: "ecto", region: "animal", layer: "surface", role: "ecto",
        imz: false, nimz: true
      });
    }
    add({
      fate: "ecto", radius: 0.042, theta: 0.02, phi: 0, rad: 0.995, p0: sph(0.02, 0, 0.995),
      region: "animal", layer: "surface", role: "ecto", imz: false, nimz: true, bottle: false, deep: false
    });

    for (let theta = 1.40; theta <= 2.00; theta += 0.046) {
      const imz = theta >= 1.58;
      addSurfaceRing(theta, 0.998, 0.056, {
        fate: "endo", region: "mz", layer: "surface", role: "mzSurface",
        imz, nimz: !imz,
        bottleTest: (th, phi) => imz && Math.cos(phi) > 0.55 && th > 1.56 && th < 1.84
      });
    }

    for (let theta = 1.84; theta <= 3.06; theta += 0.052) {
      addSurfaceRing(theta, 0.996, 0.066, {
        fate: "yolk", region: "vegetal", layer: "surface", role: "yolkSurface",
        imz: false, nimz: false
      });
    }
    add({
      fate: "yolk", radius: 0.058, theta: 3.12, phi: 0, rad: 0.97, p0: sph(3.12, 0, 0.97),
      region: "vegetal", layer: "surface", role: "yolkSurface",
      imz: false, nimz: false, bottle: false, deep: false
    });

    for (let layer = 0; layer < 3; layer++) {
      const rad = 0.90 - layer * 0.058;
      const cellR = 0.034;
      for (let theta = 0.16; theta <= 1.22; theta += 0.10) {
        const circ = TAU * Math.max(0.08, Math.sin(theta)) * rad;
        const n = Math.max(8, Math.round(circ / (cellR * 2.05)));
        for (let i = 0; i < n; i++) {
          const phi = (i / n) * TAU - Math.PI + layer * 0.4;
          add({
            fate: "deepEcto", radius: cellR, theta, phi, rad, p0: sph(theta, phi, rad),
            region: "animal", layer: "deepRoof", role: "roof",
            imz: false, nimz: true, bottle: false, deep: true, roofLayer: layer
          });
        }
      }
    }

    for (let theta = 1.28; theta <= 1.78; theta += 0.09) {
      const rad = 0.80;
      const n = Math.max(12, Math.round(TAU * Math.sin(theta) * rad / 0.085));
      for (let i = 0; i < n; i++) {
        const phi = (i / n) * TAU - Math.PI;
        add({
          fate: fateDeepMz(phi), radius: 0.036, theta, phi, rad, p0: sph(theta, phi, rad),
          region: "mz", layer: "deepMz", role: "mzDeep",
          imz: true, nimz: false, bottle: false, deep: true
        });
      }
    }

    for (let y = -0.84; y <= -0.10; y += 0.108) {
      for (let z = -0.78; z <= 0.78; z += 0.112) {
        for (let x = -0.70; x <= 0.70; x += 0.118) {
          const p = [x, y, z];
          if (len3(p) > 0.86) continue;
          if (insideEllipsoid(p, blastocoelAt(0)) < 1.18) continue;
          add({
            fate: "yolk", radius: 0.050, theta: Math.acos(clamp(y / (len3(p) || 1), -1, 1)),
            phi: Math.atan2(x, z), rad: len3(p), p0: p,
            region: "vegetal", layer: "vegetal", role: "yolkDeep",
            imz: false, nimz: false, bottle: false, deep: true,
            sagittal: Math.abs(x) < 0.02
          });
        }
      }
    }

    for (let i = 0; i < 28; i++) {
      const theta = 0.08 + i * 0.046;
      for (const phi of [0, Math.PI]) {
        add({
          fate: "ecto", radius: 0.034, theta, phi, rad: 0.995, p0: sph(theta, phi, 0.995),
          region: "animal", layer: "surface", role: "ecto",
          imz: false, nimz: true, bottle: false, deep: false, sagittal: true
        });
        for (let layer = 0; layer < 3; layer++) {
          const rad = 0.90 - layer * 0.058;
          if (theta > 1.24) continue;
          add({
            fate: "deepEcto", radius: 0.030, theta, phi, rad, p0: sph(theta, phi, rad),
            region: "animal", layer: "deepRoof", role: "roof",
            imz: false, nimz: true, bottle: false, deep: true, sagittal: true, roofLayer: layer
          });
        }
      }
    }

    for (let i = 0; i < 12; i++) {
      const theta = 1.46 + i * 0.034;
      for (const phi of [0, Math.PI]) {
        const imz = theta >= 1.58;
        const bottle = imz && phi < 1 && theta > 1.56 && theta < 1.84;
        add({
          fate: bottle ? "bottle" : "endo", radius: 0.034, theta, phi, rad: 0.985,
          p0: sph(theta, phi, 0.985),
          region: "mz", layer: "surface", role: "mzSurface",
          imz, nimz: !imz, bottle, deep: false, sagittal: true
        });
        add({
          fate: fateDeepMz(phi), radius: 0.032, theta, phi, rad: 0.80,
          p0: sph(theta, phi, 0.80),
          region: "mz", layer: "deepMz", role: "mzDeep",
          imz: true, nimz: false, bottle: false, deep: true, sagittal: true
        });
      }
    }

    for (let i = 0; i < 18; i++) {
      const theta = 1.94 + i * 0.066;
      for (const phi of [0, Math.PI]) {
        add({
          fate: "yolk", radius: 0.048, theta, phi, rad: 0.97, p0: sph(theta, phi, 0.97),
          region: "vegetal", layer: "surface", role: "yolkSurface",
          imz: false, nimz: false, bottle: false, deep: false, sagittal: true
        });
      }
    }

    for (let i = 0; i < 48; i++) {
      add({
        fate: "deepEcto", radius: 0.028, theta: 0.5, phi: 0, rad: 0.7, p0: [0, 0.4, 0],
        region: "animal", layer: "deepRoof", role: "blastRoof",
        imz: false, nimz: true, bottle: false, deep: true, lining: true, u: (i + 0.5) / 48
      });
    }
    for (let i = 0; i < 36; i++) {
      add({
        fate: "yolk", radius: 0.036, theta: 1.8, phi: 0, rad: 0.5, p0: [0, -0.1, 0],
        region: "vegetal", layer: "vegetal", role: "blastFloor",
        imz: false, nimz: false, bottle: false, deep: true, lining: true, u: (i + 0.5) / 36
      });
    }
    for (let i = 0; i < 42; i++) {
      add({
        fate: "endo", radius: 0.030, theta: 1.3, phi: 0, rad: 0.6, p0: [0, 0, 0.4],
        region: "mz", layer: "surface", role: "archRoof",
        imz: true, nimz: false, bottle: false, deep: true, lining: true, u: (i + 0.5) / 42
      });
    }
    for (let i = 0; i < 32; i++) {
      add({
        fate: "yolk", radius: 0.038, theta: 2.2, phi: 0, rad: 0.5, p0: [0, -0.3, 0.2],
        region: "vegetal", layer: "vegetal", role: "archFloor",
        imz: false, nimz: false, bottle: false, deep: true, lining: true, u: (i + 0.5) / 32
      });
    }

    buildSlice(cells);
    return cells;
  }

  const CELLS = buildCells();

  function involution(cell, t) {
    if (!cell.imz) return 0;
    const span = lipSpan(t);
    if (span <= 0.04) return 0;
    if (Math.abs(cell.phi) > span + 0.08 && span < Math.PI - 0.02) return 0;
    const start = 1.48 + Math.abs(cell.phi) * 0.36;
    if (t < start) return 0;
    return ramp(t, start, start + 1.55);
  }

  function gravityAngle(t, enabled) {
    if (!enabled) return 0;
    return -lerp(0, Math.PI * 0.5, ramp(t, 5.05, 6));
  }

  function placeLining(cell, t) {
    const blast = blastocoelAt(t);
    const arch = archenteronAt(t);
    if (cell.role === "blastRoof" || cell.role === "blastFloor") {
      if (!blast.alive) return { p: [0, 0, 0], hidden: true };
      const a = cell.u * TAU;
      const side = cell.role === "blastRoof" ? 1 : -1;
      const rr = 0.92;
      const y = blast.c[1] + side * blast.r[1] * Math.sqrt(Math.max(0.08, 1 - 0.55));
      const p = [
        Math.cos(a) * blast.r[0] * 0.72 * rr,
        blast.c[1] + side * blast.r[1] * rr * (0.35 + 0.55 * Math.abs(Math.sin(a * 0.5))),
        blast.c[2] + Math.sin(a) * blast.r[2] * 0.72 * rr
      ];
      const onWall = pushOutEllipsoid(
        [p[0] * 0.2, blast.c[1] + side * 0.01, p[2] * 0.2],
        blast,
        0.02,
        [0, side, 0]
      );
      const wall = pushOutEllipsoid(p, {
        c: blast.c,
        r: [blast.r[0] * 0.98, blast.r[1] * 0.98, blast.r[2] * 0.98],
        alive: true
      }, 0.0, [0, side, 0]);
      return { p: insideEllipsoid(wall, blast) < 0.98 ? onWall : wall, hidden: false, y };
    }
    if (cell.role === "archRoof" || cell.role === "archFloor") {
      if (!arch.alive) return { p: [0, 0, 0], hidden: true };
      const u = cell.u;
      const axis = add3(arch.mouth, mul3(sub3(arch.tip, arch.mouth), u));
      const side = cell.role === "archRoof" ? 1 : -1;
      const ang = u * Math.PI;
      const p = [
        Math.cos(ang * 2) * arch.radius * 0.15,
        axis[1] + side * arch.radius * 0.92,
        axis[2]
      ];
      return { p: pushOutCapsule(p, arch, 0.04, [0, side, 0]), hidden: false };
    }
    return null;
  }

  function morphCell(cell, t) {
    if (cell.slice) {
      const fate = sliceFate(cell.sy, cell.sz, t);
      cell.fate = fate || "ecto";
      cell.bottle = fate === "bottle";
      cell.region = fate === "yolk" ? "vegetal" : fate === "ecto" || fate === "neuro" || fate === "deepEcto" ? "animal" : "mz";
      const hidden = !fate;
      const rad = cell.fate === "yolk" ? 0.040 : 0.030;
      const scale = hidden ? [0.0001, 0.0001, 0.0001] : [rad, rad, rad];
      return { p: [0, cell.sy, cell.sz], scale, inv: 0, hidden, axis: null };
    }

    if (cell.lining) {
      const placed = placeLining(cell, t);
      const scale = placed.hidden
        ? [0.0001, 0.0001, 0.0001]
        : [cell.radius, cell.radius, cell.radius];
      return { p: placed.p, scale, inv: 0, hidden: placed.hidden, axis: null };
    }

    const veg = ramp(t, 0.28, 1.55);
    const inv = involution(cell, t);
    const lip = lipTheta(t);
    const edge = ectoEdge(t);
    const epi = ramp(t, 1.25, 5.55);
    let p = cell.p0.slice();
    let hidden = false;
    let axis = null;

    let radiusScale = 1;
    if (cell.role === "ecto") {
      const theta = cell.theta <= 0.03 ? 0.02 : (cell.theta / 1.40) * edge;
      p = sph(Math.min(theta, edge), cell.phi, 0.995);
      radiusScale = Math.min(2.35, Math.max(1.12, (edge / 1.48) * 1.18));
    } else if (cell.role === "mzSurface" && cell.nimz) {
      const theta = lerp(cell.theta, Math.min(edge + 0.02, cell.theta + 0.08), epi * 0.35);
        p = sph(Math.min(theta, edge + 0.04), cell.phi, 0.995);
      radiusScale = Math.min(1.7, Math.max(1.06, 1 + 0.42 * Math.max(0, edge - 1.42)));
    } else if (cell.role === "yolkSurface") {
      radiusScale = 1.08;
      const plugOn = t >= 3.55;
      if (plugOn && cell.theta > lip + 0.01) {
        const sink = ramp(t, 5.45, 5.95);
        const shrink = ramp(t, 4.6, 5.7);
        const theta = clamp(lerp(cell.theta, Math.min(Math.PI - 0.04, lip + 0.18 + (cell.theta - lip) * (1 - 0.45 * shrink)), shrink), lip + 0.04, Math.PI - 0.02);
        p = sph(theta, cell.phi, lerp(0.97, 0.40, sink));
        radiusScale = lerp(1.14, 0.78, shrink);
        if (sink > 0.55) hidden = true;
      } else if (plugOn || (edge > cell.theta + 0.04 && t > 1.4)) {
        hidden = true;
      } else {
        p = sph(cell.theta, cell.phi, 0.992);
      }
    } else if (cell.role === "mzSurface") {
      if (inv < 0.05) {
        const form = cell.bottle ? ramp(t, 0.68, 1.22) : 0;
        const theta = lerp(cell.theta, lip, 0.28 * form);
        const rad = lerp(0.995, 0.80, form);
        p = sph(theta, cell.phi, rad);
        if (cell.bottle && form > 0.04) axis = norm3(mul3(p, -1));
      } else {
        const u = clamp((inv - 0.05) / 0.95, 0, 1);
        const arch = archenteronAt(t);
        const lead = cell.bottle || Math.abs(cell.phi) < 0.65;
        const reach = lead ? 0.55 : 1.05;
        const theta = lerp(Math.max(0.72, lip - 0.18), reach, u);
        p = sph(theta, cell.phi, lerp(0.74, 0.56, u));
        if (arch.alive) p = pushOutCapsule(p, arch, 0.08, [0, 1, 0.15]);
      }
    } else if (cell.role === "roof") {
      const theta = (Math.min(cell.theta, 1.22) / 1.22) * Math.min(edge - 0.06, 1.22 + 0.55 * epi);
      const rad = lerp(cell.rad, Math.min(0.94, cell.rad + 0.02), epi);
      p = sph(Math.max(0.04, theta), cell.phi, rad);
    } else if (cell.role === "mzDeep") {
      if (inv < 0.05) {
        const dorsal = clamp((Math.cos(cell.phi) + 0.15) / 1.15, 0, 1);
        p = cell.p0.slice();
        p[1] += veg * 0.11 * dorsal;
        p[2] += veg * 0.05 * dorsal;
        const rr = len3(p);
        if (rr > 0.001) p = mul3(norm3(p), lerp(rr, 0.78, veg * 0.25 * dorsal));
      } else {
        const u = clamp((inv - 0.05) / 0.95, 0, 1);
        const lead = cell.fate === "head" || cell.fate === "chord";
        const reach = lead ? 0.42 : 0.92;
        let phi = cell.phi;
        if (cell.fate === "chord" || cell.fate === "somite") phi *= lerp(1, 0.38, ramp(t, 2.6, 5.6));
        const theta = lerp(Math.max(0.62, lip - 0.22), reach, u);
        p = sph(theta, phi, lerp(0.78, 0.66, u));
        const arch = archenteronAt(t);
        if (arch.alive) p = pushOutCapsule(p, arch, 0.16, [0, 1, 0.1]);
      }
    } else if (cell.role === "yolkDeep") {
      const dorsal = clamp((cell.p0[2] + 0.05) / 0.9, 0, 1);
      p = cell.p0.slice();
      if (cell.p0[1] > -0.42) {
        p[1] += veg * (0.04 + 0.08 * dorsal);
        p[2] += veg * 0.06 * dorsal;
      }
      const archK = ramp(t, 2.3, 5.7);
      p[2] -= archK * 0.06 * clamp(cell.p0[2] + 0.15, 0, 1);
    }

    const blast = blastocoelAt(t);
    const arch = archenteronAt(t);
    const brachet = brachetAt(t);

    if (!hidden && blast.alive && insideEllipsoid(p, blast) < 1.04) {
      const bias = (cell.role === "yolkDeep" || cell.role === "yolkSurface" || cell.fate === "yolk")
        ? [0, -1, 0]
        : [0, 1, 0];
      p = pushOutEllipsoid(p, blast, 0.06, bias);
    }
    if (!hidden && brachet.alive && (cell.deep || inv > 0.12) && insideEllipsoid(p, brachet) < 1.02) {
      const side = p[1] >= brachet.c[1] ? 1 : -1;
      p = pushOutEllipsoid(p, brachet, 0.04, [0, side, 0]);
    }
    if (!hidden && arch.alive && capsuleDist(p, arch) < 1.04) {
      const bias = (cell.fate === "yolk" || cell.role === "yolkDeep" || cell.role === "yolkSurface")
        ? [0, -1, -0.15]
        : [0, 1, 0.1];
      p = pushOutCapsule(p, arch, 0.06, bias);
    }

    const groove = ramp(t, 0.95, 1.32) * (1 - ramp(t, 5.55, 6));
    if (!hidden && groove > 0 && cell.layer === "surface" && inv < 0.12) {
      const span = Math.max(0.22, lipSpan(t));
      const thetaNow = Math.acos(clamp(p[1] / (len3(p) || 1), -1, 1));
      if (Math.abs(thetaNow - lip) < 0.14 && Math.abs(cell.phi) <= span + 0.12) {
        p = mul3(norm3(p), Math.max(0.86, len3(p) - 0.09 * groove));
      }
    }

    const rr = len3(p);
    if (!hidden && rr > 1.03) p = mul3(p, 1.03 / rr);
    if (!hidden && cell.layer !== "surface" && rr < 0.08 && cell.role !== "yolkDeep") {
      p = mul3(norm3(p[1] || p[2] ? p : [0, 1, 0]), 0.12);
    }

    let scale = hidden
      ? [0.0001, 0.0001, 0.0001]
      : [cell.radius * radiusScale, cell.radius * radiusScale, cell.radius * radiusScale];

    if (!hidden && cell.bottle && axis && t >= 0.68 && t < 2.2 && inv < 0.18) {
      const form = ramp(t, 0.68, 1.22);
      scale = [
        cell.radius * lerp(1.0, 0.62, form),
        cell.radius * lerp(1.0, 1.48, form),
        cell.radius * lerp(1.0, 0.62, form)
      ];
    } else {
      axis = null;
    }

    return { p, scale, inv, hidden, axis };
  }

  function hexToRgb(hex) {
    const n = parseInt(hex.slice(1), 16);
    return [((n >> 16) & 255) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255];
  }

  function nearLip(cell, t) {
    if (t < 1.02 || t > 5.9 || cell.layer !== "surface") return false;
    const lip = lipTheta(t);
    const span = lipSpan(t);
    return Math.abs(cell.theta - lip) < 0.10 && Math.abs(cell.phi) <= span + 0.08;
  }

  function naturalColor(cell, t) {
    if (cell.bottle && t >= 0.68) return [0.28, 0.17, 0.11];
    if (nearLip(cell, t)) return [0.22, 0.14, 0.10];
    if (cell.fate === "yolk" || cell.region === "vegetal") return [0.91, 0.83, 0.56];
    if (cell.region === "mz") {
      const dorsal = clamp((Math.cos(cell.phi) + 1) * 0.5, 0, 1);
      return [lerp(0.55, 0.34, dorsal), lerp(0.46, 0.27, dorsal), lerp(0.34, 0.20, dorsal)];
    }
    return [0.31, 0.22, 0.18];
  }

  function layerColor(cell, t) {
    const C = global.GASTRO_CONTENT.COLORS;
    let hex = C.ecto;
    if (cell.fate === "deepEcto") hex = C.deepEcto;
    if (cell.fate === "neuro") hex = C.neuro;
    if (cell.fate === "endo") hex = C.endo;
    if (cell.fate === "yolk") hex = C.yolk;
    if (cell.fate === "bottle" || (cell.bottle && t >= 0.68)) hex = t >= 0.68 ? C.bottle : C.endo;
    if (cell.fate === "chord") hex = C.chord;
    if (cell.fate === "somite") hex = C.somite;
    if (cell.fate === "lateral") hex = C.lateral;
    if (cell.fate === "ventralMeso") hex = C.ventralMeso;
    if (cell.fate === "head") hex = C.head;
    if ((cell.fate === "ecto" || cell.fate === "deepEcto") && t >= 4.7 && cell.p0[2] > 0.08 && cell.theta < 1.22) {
      hex = C.neuro;
    }
    if (cell.role === "archRoof") hex = C.endo;
    if (cell.role === "blastRoof") hex = C.deepEcto;
    return hexToRgb(hex);
  }

  function cellMatches(cell, structureId, t) {
    if (!structureId) return false;
    switch (structureId) {
      case "roof": return cell.layer === "deepRoof" || cell.role === "blastRoof" || (cell.region === "animal" && cell.layer === "surface") || (cell.slice && (cell.fate === "deepEcto" || cell.fate === "ecto"));
      case "yolk": return cell.fate === "yolk";
      case "mz": return cell.region === "mz" || cell.layer === "deepMz" || (cell.slice && (cell.fate === "chord" || cell.fate === "somite" || cell.fate === "lateral" || cell.fate === "ventralMeso" || cell.fate === "bottle" || (cell.fate === "endo" && cell.theta > 1.2)));
      case "dorsalLip": return t >= 0.85 && ((cell.layer === "surface" && Math.abs(cell.phi) < 0.72 && cell.theta > 1.42 && cell.theta < 2.2) || (cell.slice && cell.sz > 0.35 && cell.theta > 1.45 && cell.theta < 2.25));
      case "bottle": return cell.bottle && t >= 0.68;
      case "lateralLips": return t >= 2.3 && ((cell.layer === "surface" && Math.abs(cell.phi) > 0.7 && cell.theta > 1.48) || (cell.slice && cell.sz < -0.2 && cell.theta > 1.7));
      case "ecto": return cell.fate === "ecto" || cell.fate === "deepEcto";
      case "neuro": return cell.fate === "neuro" || ((cell.fate === "ecto" || cell.fate === "deepEcto") && t >= 4.7 && cell.p0[2] > 0.08 && cell.theta < 1.22);
      case "chorda": return (cell.fate === "chord" || cell.fate === "somite") && t >= 1.45;
      case "endo": return cell.fate === "endo" || cell.fate === "yolk" || cell.fate === "bottle" || cell.role === "archRoof";
      case "yolkPlug": return t >= 3.7 && t < 5.9 && (cell.role === "yolkSurface" || (cell.slice && cell.fate === "yolk" && cell.sy < -0.35));
      default: return false;
    }
  }

  function landmarks(t, ang) {
    const lip = lipTheta(t);
    const span = lipSpan(t);
    const blast = blastocoelAt(t);
    const arch = archenteronAt(t);
    const archMid = arch.alive
      ? mul3(add3(arch.mouth, arch.tip), 0.5)
      : [0, -0.08, 0.28];
    const items = {
      animal: rotateX([0, 1.12, 0], ang),
      vegetal: rotateX([0, -1.12, 0], ang),
      dorsal: rotateX([0, 0.04, 1.12], ang),
      ventral: rotateX([0, 0.04, -1.12], ang),
      blastocoel: rotateX(blast.c, ang),
      archenteron: rotateX(archMid, ang),
      brachet: rotateX(brachetAt(t).c, ang),
      dorsalLip: rotateX(sph(lip, 0, 1.05), ang),
      bottle: rotateX(sph(Math.min(lip, 1.82), 0, 0.84), ang),
      yolkPlug: rotateX([0, lerp(-0.96, -0.58, ramp(t, 3.8, 5.9)), 0.02], ang),
      roof: rotateX([0, 0.84, 0.06], ang),
      yolk: rotateX([0, -0.50, -0.02], ang),
      mz: rotateX(sph(1.50, 0.10, 1.05), ang),
      lateralLip: rotateX(sph(lip, Math.min(Math.max(span, 0.95), 1.5), 1.05), ang),
      ecto: rotateX(sph(0.48, 0.32, 1.06), ang),
      neuro: rotateX(sph(0.70, 0.10, 1.06), ang),
      chorda: rotateX([0, 0.28, 0.40], ang),
      endo: rotateX([0, -0.12, 0.16], ang)
    };
    if (t >= 5.05) {
      items.anterior = rotateX([0.0, 1.12, 0.0], ang);
      items.posterior = rotateX([0.0, -1.08, 0.08], ang);
    }
    return items;
  }

  function snapshot(t, colorMode, gravityOn) {
    const ang = gravityAngle(t, gravityOn);
    const cells = CELLS.map((cell) => {
      const m = morphCell(cell, t);
      return {
        cell,
        p: rotateX(m.p, ang),
        scale: m.scale,
        axis: m.axis ? rotateX(m.axis, ang) : null,
        color: colorMode === "layers" ? layerColor(cell, t) : naturalColor(cell, t),
        inv: m.inv
      };
    });
    const blast = blastocoelAt(t);
    const arch = archenteronAt(t);
    const brachet = brachetAt(t);
    const rotBlast = blast.alive ? { c: rotateX(blast.c, ang), r: blast.r, alive: true } : { alive: false, c: blast.c, r: blast.r };
    const archMid = arch.alive ? mul3(add3(arch.mouth, arch.tip), 0.5) : [0, 0, 0];
    const rotArch = arch.alive
      ? { c: rotateX(archMid, ang), r: [arch.radius, arch.radius, len3(sub3(arch.tip, arch.mouth)) * 0.5 + arch.radius], alive: true }
      : { alive: false, c: archMid, r: [0.05, 0.05, 0.05] };
    const rotBrachet = brachet.alive ? { c: rotateX(brachet.c, ang), r: brachet.r, alive: true } : { alive: false, c: brachet.c, r: brachet.r };
    return {
      cells,
      cavities: { blast: rotBlast, arch: rotArch, brachet: rotBrachet },
      angle: ang,
      landmarks: landmarks(t, ang)
    };
  }

  global.GASTRO_EMBRYO = {
    CELLS, snapshot, gravityAngle, cellMatches, lipTheta, lipSpan,
    count: CELLS.length
  };
})(window);
