(function () {
  "use strict";

  const C = window.GASTRO_CONTENT;
  const E = window.GASTRO_EMBRYO;
  const canvas = document.getElementById("scene");
  const viewport = document.getElementById("viewport");
  const view = window.GASTRO_VIEW.createView(canvas, viewport);

  const ui = {
    play: document.getElementById("btn-play"),
    theme: document.getElementById("btn-theme"),
    slider: document.getElementById("stage-slider"),
    track: document.getElementById("stage-track"),
    stageButtons: document.getElementById("stage-buttons"),
    structureButtons: document.getElementById("structure-buttons"),
    stageReadout: document.getElementById("stage-readout"),
    viewName: document.getElementById("view-name"),
    structureName: document.getElementById("structure-name"),
    structureStatus: document.getElementById("structure-status"),
    stageText: document.getElementById("stage-text"),
    plane: document.getElementById("clip-plane"),
    planeHint: document.getElementById("plane-hint"),
    depth: document.getElementById("clip-depth"),
    depthReadout: document.getElementById("depth-readout"),
    lock: document.getElementById("btn-lock-clip"),
    labels: document.getElementById("btn-labels"),
    colorMode: document.getElementById("btn-color-mode"),
    gravity: document.getElementById("btn-gravity"),
    legend: document.getElementById("legend"),
    labelsLayer: document.getElementById("labels-layer"),
    modal: document.getElementById("help-modal"),
    helpTitle: document.getElementById("help-title"),
    helpBody: document.getElementById("help-body")
  };

  const state = {
    t: 0,
    playing: false,
    speed: 1,
    plane: "none",
    depth: 0,
    dir: "surface",
    locked: false,
    lockedPlane: null,
    labels: false,
    colorMode: "natural",
    gravity: true,
    structure: null,
    lastTs: 0
  };

  function currentStage() {
    return C.STAGES[C.stageIndex(state.t)];
  }

  function setPaused(paused) {
    state.playing = !paused;
    ui.play.textContent = state.playing ? "❚❚" : "▶";
    ui.play.title = state.playing ? "Пауза (P)" : "Воспроизведение (P)";
  }

  function renderStageButtons() {
    ui.stageButtons.innerHTML = "";
    C.STAGES.forEach((st) => {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "stage-chip";
      b.textContent = st.code + " · " + st.short;
      b.addEventListener("click", () => {
        state.t = st.t;
        ui.slider.value = String(st.t);
        setPaused(true);
        syncUi();
      });
      ui.stageButtons.appendChild(b);
    });
  }

  function renderStructureButtons() {
    ui.structureButtons.innerHTML = "";
    C.STRUCTURES.forEach((st) => {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "structure-btn";
      b.dataset.id = st.id;
      b.textContent = st.name;
      b.addEventListener("click", () => selectStructure(st.id));
      ui.structureButtons.appendChild(b);
    });
  }

  function selectStructure(id) {
    const spec = C.STRUCTURES.find((s) => s.id === id);
    const info = C.structureInfo(id, state.t);
    state.structure = id;
    state.labels = true;
    ui.labels.classList.add("active");
    if (info.visible) {
      state.plane = spec.clip === "none" ? state.plane : spec.clip;
      if (spec.clip !== "none") {
        state.depth = spec.depth;
        ui.plane.value = spec.clip;
        ui.depth.value = String(spec.depth);
      }
      ui.lock.hidden = false;
      const snap = E.snapshot(state.t, state.colorMode, state.gravity);
      const key = id === "dorsalLip" ? "dorsalLip" : id === "lateralLips" ? "lateralLip" : id === "yolkPlug" ? "yolkPlug" : id;
      const focus = snap.landmarks[key] || spec.focus;
      if (spec.clip === "sagittal" || spec.clip === "structure") view.lookSagittal();
      view.focusPoint(focus, 2.2);
    }
    syncUi();
  }

  function unlockClip() {
    state.locked = false;
    state.lockedPlane = null;
    ui.lock.classList.remove("active");
    ui.lock.textContent = "Зафиксировать срез";
  }

  function clearStructure() {
    state.structure = null;
    ui.lock.hidden = state.plane === "none";
    view.resetView();
    syncUi();
  }

  function planeHint() {
    if (state.plane === "camera") return "Срез поперёк взгляда: плоскость поворачивается вместе с камерой.";
    if (state.plane === "sagittal") return "Сагиттальный срез проходит через анимально-вегетативную и дорсо-вентральную оси и через середину дорсальной и вентральной губ.";
    if (state.plane === "frontal") return "Фронтальный срез отделяет дорсальную сторону от вентральной.";
    if (state.plane === "transverse") return "Поперечный срез проходит поперёк анимально-вегетативной оси.";
    if (state.plane === "structure") return "Плоскость поставлена по выбранной структуре.";
    return "Срез выключен. Для учебной морфологии удобнее сагиттальная плоскость.";
  }

  function updateLegend() {
    const schematic = "Число клеток и толщина слоёв на модели схематические.";
    if (state.colorMode === "layers") {
      const rows = [
        ["#6eb6d9", "поверхностная эктодерма"],
        ["#1f4e89", "нейроэктодерма"],
        ["#8f1d2c", "хордомезодерма"],
        ["#d4654f", "сомитная, боковая и вентральная мезодерма"],
        ["#d3542a", "головная мезодерма"],
        ["#e2c56a", "энтодерма"],
        ["#8a6232", "бутылковидные клетки"]
      ];
      ui.legend.innerHTML = rows.map((r) => `<div class="row"><span class="swatch" style="background:${r[0]}"></span>${r[1]}</div>`).join("") +
        `<div class="note">Цвета листков условные. ${schematic}</div>`;
    } else {
      ui.legend.innerHTML = `<div class="row"><span class="swatch" style="background:#543d33"></span>анимальное полушарие, тёмная пигментация</div>
        <div class="row"><span class="swatch" style="background:#e6d18c"></span>вегетативное полушарие, светлые желточные клетки</div>
        <div class="note">${schematic}</div>`;
    }
  }

  function syncUi() {
    const st = currentStage();
    ui.slider.value = String(state.t);
    ui.stageReadout.textContent = st.code + " · " + st.short;
    ui.depthReadout.textContent = Math.round(state.depth) + " %";
    ui.planeHint.textContent = planeHint();
    ui.lock.hidden = !(state.plane !== "none" && state.depth > 0);
    if (!state.locked) {
      ui.lock.classList.remove("active");
      ui.lock.textContent = "Зафиксировать срез";
    }
    ui.colorMode.textContent = state.colorMode === "layers" ? "Естественная пигментация" : "Условные цвета листков";
    ui.colorMode.classList.toggle("active", state.colorMode === "layers");
    ui.labels.classList.toggle("active", state.labels);
    ui.gravity.classList.toggle("active", state.gravity);

    Array.from(ui.stageButtons.children).forEach((btn, i) => {
      btn.classList.toggle("active", C.stageIndex(state.t) === i);
    });
    Array.from(ui.structureButtons.children).forEach((btn) => {
      const info = C.structureInfo(btn.dataset.id, state.t);
      btn.classList.toggle("active", state.structure === btn.dataset.id);
      btn.classList.toggle("absent", !info.visible);
    });

    if (state.structure) {
      const spec = C.STRUCTURES.find((s) => s.id === state.structure);
      const info = C.structureInfo(state.structure, state.t);
      ui.viewName.textContent = state.plane === "none" ? spec.name : (state.plane === "sagittal" ? "Сагиттальный срез" : "Срез");
      ui.structureName.textContent = spec.name;
      ui.structureStatus.textContent = info.status;
      ui.stageText.textContent = info.text;
    } else {
      ui.viewName.textContent = state.plane === "none" || state.depth <= 0 ? "Зародыш целиком" : (state.plane === "sagittal" ? "Сагиттальный срез" : "Срез зародыша");
      ui.structureName.textContent = st.title;
      ui.structureStatus.textContent = st.code;
      ui.stageText.textContent = st.text;
    }
    updateLegend();
  }

  function labelItems(snap) {
    const items = [];
    const L = snap.landmarks;
    const axes = [
      ["animal", "анимальный полюс"],
      ["vegetal", "вегетативный полюс"],
      ["dorsal", "дорсальная сторона"],
      ["ventral", "вентральная сторона"]
    ];
    if (L.anterior) {
      axes.push(["anterior", "передний конец"]);
      axes.push(["posterior", "задний конец"]);
    }
    axes.forEach(([k, name]) => items.push({ p: L[k], name }));

    const show = state.structure
      ? [state.structure]
      : ["blastocoel", "roof", "yolk", "dorsalLip", "brachet", "archenteron", "yolkPlug"];
    const names = {
      blastocoel: "бластоцель",
      roof: "крыша бластоцеля",
      yolk: "вегетативная желточная масса",
      mz: "маргинальная зона",
      dorsalLip: "дорсальная губа",
      bottle: "бутылковидные клетки",
      lateralLips: "боковые / вентральная губы",
      brachet: "щель Браше",
      archenteron: "архентерон",
      yolkPlug: "желточная пробка",
      ecto: "поверхностная эктодерма",
      neuro: "нейроэктодерма",
      chorda: "хордомезодерма",
      endo: "энтодерма"
    };
    show.forEach((id) => {
      const info = C.structureInfo(id, state.t);
      if (!info || !info.visible) return;
      const key = id === "lateralLips" ? "lateralLip" : id;
      if (L[key]) items.push({ p: L[key], name: names[id] });
    });
    return items;
  }

  function drawLabels(snap) {
    ui.labelsLayer.innerHTML = "";
    if (!state.labels) return;
    const placed = [];
    const w = viewport.clientWidth;
    const h = viewport.clientHeight;
    labelItems(snap).forEach((item) => {
      const pr = view.project(item.p);
      if (!pr.visible) return;
      const cx = w * 0.5;
      const cy = h * 0.5;
      const tw = Math.max(72, item.name.length * 7.2 + 16);
      const th = 20;
      let ox = pr.x + (pr.x >= cx ? 58 : -58);
      let oy = pr.y + (pr.y >= cy ? 24 : -28);
      if (ox < 330 && oy < 280) {
        ox = Math.min(w - 90, Math.max(pr.x + 80, 350));
        oy = Math.max(oy, 42);
      }
      const candidates = [];
      for (let n = 0; n < 10; n++) {
        candidates.push([ox, oy + (n % 2 === 0 ? 1 : -1) * Math.ceil(n / 2) * 22]);
        candidates.push([ox + (pr.x >= cx ? 28 : -28), oy + n * 18]);
      }
      let chosen = null;
      for (const [cx0, cy0] of candidates) {
        const x = Math.max(tw * 0.5 + 8, Math.min(w - tw * 0.5 - 8, cx0));
        const y = Math.max(22, Math.min(h - 28, cy0));
        const hit = placed.some((q) => Math.abs(q.x - x) < (q.w + tw) * 0.5 + 6 && Math.abs(q.y - y) < 20);
        const plaque = x < 340 && y < 250;
        if (!hit && !plaque) {
          chosen = { x, y };
          break;
        }
      }
      if (!chosen) {
        chosen = {
          x: Math.max(tw * 0.5 + 8, Math.min(w - tw * 0.5 - 8, ox)),
          y: Math.max(22, Math.min(h - 28, oy + placed.length * 4))
        };
      }
      ox = chosen.x;
      oy = chosen.y;
      placed.push({ x: ox, y: oy, w: tw, h: th });
      const tag = document.createElement("div");
      tag.className = "label-tag";
      tag.textContent = item.name;
      tag.style.left = ox + "px";
      tag.style.top = oy + "px";
      const line = document.createElement("div");
      line.className = "label-line";
      const dx = ox - pr.x;
      const dy = oy - pr.y;
      const len = Math.hypot(dx, dy);
      line.style.left = pr.x + "px";
      line.style.top = pr.y + "px";
      line.style.width = len + "px";
      line.style.transform = "rotate(" + Math.atan2(dy, dx) + "rad)";
      ui.labelsLayer.appendChild(line);
      ui.labelsLayer.appendChild(tag);
    });
  }

  function frame(ts) {
    if (!state.lastTs) state.lastTs = ts;
    const dt = Math.min(0.05, (ts - state.lastTs) / 1000);
    state.lastTs = ts;
    if (state.playing) {
      state.t += dt * state.speed * 0.18;
      if (state.t >= 6) {
        state.t = 6;
        setPaused(true);
      }
    }
    const snap = E.snapshot(state.t, state.colorMode, state.gravity);
    if ((state.plane === "sagittal" || state.plane === "structure") && state.depth > 0 && !view.state.userMoved && !state.structure) {
      view.lookSagittal();
    }
    view.applyCamera();
    let plane = view.planeFromMode(state.plane, state.depth, state.dir, null, null);
    if (state.plane === "none" || state.depth <= 0) {
      state.locked = false;
      state.lockedPlane = null;
      plane = null;
    } else if (state.locked && state.lockedPlane) plane = state.lockedPlane;
    else if (plane) state.lockedPlane = plane.clone();
    view.setClipping(plane);
    const highlight = state.structure && C.structureInfo(state.structure, state.t).visible ? state.structure : null;
    view.updateInstances(snap, plane, highlight, state.t);
    view.renderer.render(view.scene, view.camera);
    drawLabels(snap);
    ui.slider.value = String(state.t);
    const st = currentStage();
    ui.stageReadout.textContent = st.code + " · " + st.short;
    if (!state.structure) {
      ui.structureName.textContent = st.title;
      ui.structureStatus.textContent = st.code;
      ui.stageText.textContent = st.text;
    } else {
      const info = C.structureInfo(state.structure, state.t);
      ui.structureStatus.textContent = info.status;
      ui.stageText.textContent = info.text;
    }
    Array.from(ui.stageButtons.children).forEach((btn, i) => {
      btn.classList.toggle("active", C.stageIndex(state.t) === i);
    });
    requestAnimationFrame(frame);
  }

  function openHelp(kind) {
    const h = C.HELP[kind];
    ui.helpTitle.textContent = h.title;
    ui.helpBody.innerHTML = h.html;
    ui.modal.hidden = false;
  }

  renderStageButtons();
  renderStructureButtons();
  syncUi();
  setPaused(true);

  ui.play.addEventListener("click", () => setPaused(state.playing));
  document.addEventListener("keydown", (e) => {
    if (e.key === "p" || e.key === "P" || e.key === "з" || e.key === "З") setPaused(state.playing);
  });
  document.querySelectorAll(".speed-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.speed = Number(btn.dataset.speed);
      document.querySelectorAll(".speed-btn").forEach((b) => b.classList.toggle("active", b === btn));
    });
  });
  ui.theme.addEventListener("click", () => {
    const dark = document.documentElement.getAttribute("data-theme") === "dark";
    document.documentElement.setAttribute("data-theme", dark ? "light" : "dark");
  });
  ui.slider.addEventListener("input", () => {
    state.t = Number(ui.slider.value);
    setPaused(true);
    syncUi();
  });
  document.getElementById("btn-prev-stage").addEventListener("click", () => {
    const i = Math.max(0, C.stageIndex(state.t) - 1);
    state.t = C.STAGES[i].t;
    setPaused(true);
    syncUi();
  });
  document.getElementById("btn-next-stage").addEventListener("click", () => {
    const i = Math.min(C.STAGES.length - 1, C.stageIndex(state.t) + 1);
    state.t = C.STAGES[i].t;
    setPaused(true);
    syncUi();
  });
  ui.plane.addEventListener("change", () => {
    state.plane = ui.plane.value;
    if (state.plane === "none") unlockClip();
    if (state.plane !== "none" && state.depth === 0) {
      state.depth = 50;
      ui.depth.value = "50";
    }
    if (state.plane === "sagittal" || state.plane === "structure") view.lookSagittal();
    syncUi();
  });
  ui.depth.addEventListener("input", () => {
    state.depth = Number(ui.depth.value);
    if (state.depth > 0 && state.plane === "none") {
      state.plane = "sagittal";
      ui.plane.value = "sagittal";
      view.lookSagittal();
    }
    syncUi();
  });
  document.getElementById("dir-surface").addEventListener("click", () => {
    state.dir = "surface";
    document.getElementById("dir-surface").classList.add("active");
    document.getElementById("dir-deep").classList.remove("active");
  });
  document.getElementById("dir-deep").addEventListener("click", () => {
    state.dir = "deep";
    document.getElementById("dir-deep").classList.add("active");
    document.getElementById("dir-surface").classList.remove("active");
  });
  ui.lock.addEventListener("click", () => {
    state.locked = !state.locked;
    if (state.locked) {
      const plane = view.planeFromMode(state.plane, state.depth, state.dir, null, null);
      state.lockedPlane = plane ? plane.clone() : null;
    }
    ui.lock.classList.toggle("active", state.locked);
    ui.lock.textContent = state.locked ? "Срез зафиксирован" : "Зафиксировать срез";
  });
  ui.labels.addEventListener("click", () => {
    state.labels = !state.labels;
    syncUi();
  });
  ui.colorMode.addEventListener("click", () => {
    state.colorMode = state.colorMode === "layers" ? "natural" : "layers";
    syncUi();
  });
  ui.gravity.addEventListener("click", () => {
    state.gravity = !state.gravity;
    syncUi();
  });
  document.getElementById("btn-help-urodele").addEventListener("click", () => openHelp("urodele"));
  document.getElementById("btn-help-urchin").addEventListener("click", () => openHelp("urchin"));
  document.getElementById("help-close").addEventListener("click", () => { ui.modal.hidden = true; });
  ui.modal.addEventListener("click", (e) => { if (e.target === ui.modal) ui.modal.hidden = true; });
  document.getElementById("btn-whole").addEventListener("click", () => {
    state.plane = "none";
    state.depth = 0;
    ui.plane.value = "none";
    ui.depth.value = "0";
    unlockClip();
    clearStructure();
  });
  document.getElementById("btn-zoom-in").addEventListener("click", () => view.zoom(-0.35));
  document.getElementById("btn-zoom-out").addEventListener("click", () => view.zoom(0.35));
  document.getElementById("btn-reset-view").addEventListener("click", () => view.resetView());

  requestAnimationFrame(frame);
})();
