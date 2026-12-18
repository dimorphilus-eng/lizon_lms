/* Анимация биосинтеза и тренажёр задач №27. Данные — window.BIO_DATA, решатель — window.Bio. */
(function () {
  "use strict";
  var DATA = window.BIO_DATA;
  var Bio = window.Bio;
  var NT = { A: "#e23b3b", T: "#3d7cf0", U: "#3d7cf0", G: "#e3b341", C: "#2f9e62" };

  function $(id) { return document.getElementById(id); }
  function el(tag, attrs, html) {
    var n = document.createElement(tag);
    if (attrs) Object.keys(attrs).forEach(function (k) {
      if (k === "class") n.className = attrs[k];
      else n.setAttribute(k, attrs[k]);
    });
    if (html != null) n.innerHTML = html;
    return n;
  }

  /* ---------- таблица кода ---------- */
  var tableMode = "fipi"; /* fipi | decoder */
  var activeCodon = "";

  function cellLabel(codon) {
    var aa = Bio.CODE[codon];
    var info = Bio.AA[aa];
    if (tableMode === "fipi") return info[1] === "—" ? "—" : info[1];
    return (info[1] === "—" ? "стоп (–)" : info[1]) + " / " + (aa === "*" ? "–" : aa) + " (" + info[2] + ")";
  }

  function buildTable(host, interactive) {
    var bases = "UCAG";
    var html = "<table class='gc'><caption>Генетический код (иРНК от 5ʹ к 3ʹ концу)</caption>";
    html += "<tr><th rowspan='2'>1-е</th><th colspan='4'>2-е основание</th><th rowspan='2'>3-е</th></tr><tr>";
    for (var s = 0; s < 4; s++) html += "<th data-col='" + bases[s] + "'>" + Bio.cyr(bases[s]) + "</th>";
    html += "</tr>";
    for (var f = 0; f < 4; f++) {
      html += "<tr><th data-row='" + bases[f] + "'>" + Bio.cyr(bases[f]) + "</th>";
      for (var s2 = 0; s2 < 4; s2++) {
        html += "<td data-f='" + bases[f] + "' data-s='" + bases[s2] + "'>";
        for (var t = 0; t < 4; t++) {
          var cd = bases[f] + bases[s2] + bases[t];
          html += "<div class='aa-line' data-codon='" + cd + "'>" + Bio.cyr(bases[t]) + " " + cellLabel(cd) + "</div>";
        }
        html += "</td>";
      }
      html += "<td>" + "УЦАГ".split("").join("<br>") + "</td></tr>";
    }
    html += "</table>";
    host.innerHTML = html;
    if (!interactive) return;
    host.querySelectorAll("[data-codon]").forEach(function (node) {
      node.addEventListener("mouseenter", function () { paintHover(node.dataset.codon); });
      node.addEventListener("mouseleave", clearHover);
      node.addEventListener("click", function () { setActive(node.dataset.codon); });
    });
    paintActive();
  }

  function paintHover(codon) {
    clearHover();
    var td = document.querySelector("#codebox [data-codon='" + codon + "']");
    if (!td) return;
    td.classList.add("cellhot");
    var cell = td.parentNode;
    cell.classList.add("hit");
    document.querySelectorAll("#codebox [data-row='" + codon[0] + "'], #codebox [data-col='" + codon[1] + "']")
      .forEach(function (n) { n.classList.add("hot"); });
  }
  function clearHover() {
    document.querySelectorAll("#codebox .cellhot, #codebox .hit, #codebox .hot").forEach(function (n) {
      n.classList.remove("cellhot", "hit", "hot");
    });
  }
  function setActive(codon) { activeCodon = codon || ""; paintActive(); }
  function paintActive() {
    document.querySelectorAll("#codebox td.on, #codebox [data-codon]").forEach(function (n) { n.classList.remove("on"); });
    var node = document.querySelector("#codebox [data-codon='" + activeCodon + "']");
    if (!node) return;
    node.classList.add("on");
    node.parentNode.classList.add("on");
  }
  function refreshTables() {
    buildTable($("codebox"), true);
    var exam = $("examtable");
    if (exam) buildTable(exam, false);
  }

  /* ---------- анимация ---------- */
  var seq = DATA.sequences[0];
  var steps = [];
  var cursor = 0;
  var timer = null;
  var revealed = false;
  var study = true;

  function displayName(s, indexInGroup) {
    if (s.id.indexOf("bonus-") === 0) return "Бонусное слово " + indexInGroup;
    if (s.id === "m3mut") return "Модель 3, мутантный ген";
    return s.code;
  }

  function fillSelect() {
    var sel = $("seq");
    var groups = {};
    var bonusN = 0;
    DATA.sequences.forEach(function (s) {
      if (!groups[s.group]) groups[s.group] = [];
      var label = s.id.indexOf("bonus-") === 0 ? displayName(s, ++bonusN) : displayName(s);
      groups[s.group].push({ id: s.id, label: label });
    });
    Object.keys(groups).forEach(function (g) {
      var og = el("optgroup", { label: g });
      groups[g].forEach(function (it) { og.appendChild(el("option", { value: it.id }, it.label)); });
      sel.appendChild(og);
    });
    sel.value = "m1";
  }

  function buildSteps(s) {
    var out = [{ kind: "dna", at: 0 }];
    for (var i = 0; i < s.mrna.length; i++) out.push({ kind: "tx", at: i });
    out.push({ kind: "mrna", at: s.mrna.length - 1 });
    var start = s.kind === "orf" ? s.utr5 : 0;
    var nCodon = s.coding_len / 3;
    out.push({ kind: "init", codon: 0, pos: start });
    for (var k = 0; k < nCodon; k++) out.push({ kind: "elong", codon: k, pos: start + k * 3 });
    out.push({ kind: "term", codon: nCodon - 1, pos: start + (nCodon - 1) * 3 });
    out.push({ kind: "chain", codon: nCodon - 1, pos: start + (nCodon - 1) * 3 });
    return out;
  }

  function codingCodons() {
    return Bio.codons(seq.mrna.slice(seq.utr5, seq.utr5 + seq.coding_len));
  }

  function caption(st) {
    var tpl = "Нижняя цепь — матричная (3ʹ слева, 5ʹ справа). РНК-полимераза читает её 3ʹ→5ʹ, иРНК растёт 5ʹ→3ʹ.";
    if (st.kind === "dna") return "<b>ДНК.</b> Сверху смысловая цепь 5ʹ→3ʹ, снизу матричная 3ʹ→5ʹ: цепи антипараллельны и комплементарны. " + seq.note;
    if (st.kind === "tx") {
      var dna = seq.template_3to5[st.at], rna = seq.mrna[st.at];
      var sub = dna === "T" ? " Т матрицы даёт А иРНК." : (dna === "A" ? " А матрицы даёт У иРНК — тимин заменяется урацилом." : "");
      return "<b>Транскрипция, нуклеотид " + (st.at + 1) + ".</b> " + tpl + " Сейчас " + Bio.cyr(dna) + " → " + Bio.cyr(rna) + "." + sub;
    }
    if (st.kind === "mrna") {
      if (seq.kind === "orf") return "<b>иРНК готова.</b> Отмечены 5ʹ-НТО, первый АУГ, кодирующая часть, стоп-кодон и 3ʹ-НТО. Рибосома пойдёт от 5ʹ к 3ʹ.";
      return "<b>иРНК готова.</b> Это модельный фрагмент без старт- и стоп-кодона: рибосома читает его целиком от 5ʹ к 3ʹ.";
    }
    if (st.kind === "init") return "<b>Инициация.</b> Субъединицы рибосомы собираются на первом кодоне" + (seq.kind === "orf" ? " АУГ" : "") + ". тРНК с антикодоном 5ʹ-" + Bio.cyr(Bio.anticodon(seq.mrna.slice(st.pos, st.pos + 3))) + "-3ʹ приносит первую аминокислоту.";
    if (st.kind === "elong") {
      var cd = seq.mrna.slice(st.pos, st.pos + 3);
      var ac = Bio.anticodon(cd);
      return "<b>Элонгация, кодон " + (st.codon + 1) + ".</b> Рибосома движется 5ʹ→3ʹ. Кодон 5ʹ-" + Bio.cyr(cd) + "-3ʹ, под ним антикодон в направлении 3ʹ→5ʹ (" + Bio.cyr(ac.split("").reverse().join("")) + "), рядом он же записан 5ʹ→3ʹ: " + Bio.cyr(ac) + ". Аминокислота переносится на растущую цепь, образуется пептидная связь.";
    }
    if (st.kind === "term") {
      if (seq.stop) return "<b>Терминация.</b> На стоп-кодоне " + Bio.cyr(seq.stop) + " белковый фактор освобождает полипептид. Стоп-кодон аминокислоту не кодирует.";
      return "<b>Конец фрагмента.</b> У этого модельного фрагмента нет стоп-кодона: цепь обрывается на последней аминокислоте участка.";
    }
    return "<b>Полипептид.</b> Цепь записана трёхбуквенными обозначениями ФИПИ. Кнопка «Расшифровать» переводит её в однобуквенный код.";
  }

  function stageName(kind) {
    return { dna: "ДНК", tx: "Транскрипция", mrna: "иРНК", init: "Инициация", elong: "Элонгация", term: seq.stop ? "Терминация" : "Конец фрагмента", chain: "Полипептид" }[kind];
  }

  function windowOf(len, focus) {
    var win = 21, start = Math.max(0, focus - 8);
    if (start + win > len) start = Math.max(0, len - win);
    return [start, Math.min(len, start + win)];
  }

  function svgText(x, y, text, fill, size, anchor) {
    return "<text x='" + x + "' y='" + y + "' fill='" + fill + "' font-size='" + (size || 13) + "' text-anchor='" + (anchor || "middle") + "' font-family='DejaVu Sans Mono, Consolas, monospace'>" + text + "</text>";
  }

  function drawNt(x, y, base, hot) {
    var col = NT[base] || "#ddd";
    return "<rect x='" + (x - 15) + "' y='" + y + "' width='30' height='26' rx='5' fill='" + (hot ? "#fff4d2" : "#0c1b33") + "' stroke='" + col + "' stroke-width='" + (hot ? 2.5 : 1.4) + "'/>" +
      svgText(x, y + 18, Bio.cyr(base), col, 15);
  }

  function render() {
    var st = steps[cursor];
    var W = 1000, H = 500;
    var focus = st.at != null ? st.at : (st.pos || 0);
    if (st.kind === "elong" || st.kind === "init" || st.kind === "term" || st.kind === "chain") focus = st.pos;
    var range = windowOf(seq.mrna.length, focus);
    var x0 = 70, dx = 36;
    var showEnds = $("ends").checked;
    var parts = ["<svg class='stage-svg' viewBox='0 0 " + W + " " + H + "' role='img' aria-label='Схема биосинтеза белка'>"];
    if (showEnds) {
      parts.push(svgText(16, 28, "5ʹ", "#e3b341", 14, "start"));
      parts.push(svgText(W - 16, 28, "3ʹ", "#e3b341", 14, "end"));
      parts.push(svgText(16, 118, "3ʹ", "#9ec1ff", 14, "start"));
      parts.push(svgText(W - 16, 118, "5ʹ", "#9ec1ff", 14, "end"));
    }
    parts.push(svgText(120, 16, "смысловая ДНК", "#c5d2e4", 12, "start"));
    parts.push(svgText(120, 148, "матричная ДНК", "#c5d2e4", 12, "start"));

    var grown = (st.kind === "dna") ? -1 : (st.kind === "tx" ? st.at : seq.mrna.length - 1);
    for (var i = range[0]; i < range[1]; i++) {
      var x = x0 + (i - range[0]) * dx;
      var hot = (st.kind === "tx" && i === st.at) || ((st.kind === "elong" || st.kind === "init") && i >= st.pos && i < st.pos + 3);
      parts.push(drawNt(x, 36, seq.sense[i], false));
      parts.push(drawNt(x, 78, seq.template_3to5[i], st.kind === "tx" && i === st.at));
      if (i <= grown) {
        var region = "";
        if (seq.kind === "orf" && st.kind !== "tx" && st.kind !== "dna") {
          if (i < seq.utr5) region = "#7f8ea3";
          else if (i < seq.utr5 + seq.coding_len) region = "#d7e6ff";
          else if (i < seq.utr5 + seq.coding_len + seq.stop.length) region = "#e7b3b3";
          else region = "#7f8ea3";
        }
        parts.push(drawNt(x, 176, seq.mrna[i], hot));
        if (region && st.kind === "mrna") parts.push("<rect x='" + (x - 15) + "' y='206' width='30' height='4' fill='" + region + "'/>");
      }
    }
    if (st.kind !== "dna") {
      if (showEnds) {
        parts.push(svgText(16, 168, "5ʹ", "#e3b341", 14, "start"));
        parts.push(svgText(W - 16, 168, "3ʹ", "#e3b341", 14, "end"));
      }
      parts.push(svgText(120, 166, "иРНК", "#c5d2e4", 12, "start"));
    }
    if (st.kind === "tx") {
      var px = x0 + (st.at - range[0]) * dx;
      parts.push("<rect x='" + (px - 22) + "' y='70' width='44' height='42' rx='8' fill='#1f4d86' stroke='#e3b341'/>");
      parts.push(svgText(px, 96, "РНК", "#fff", 11));
    }
    if (st.kind === "init" || st.kind === "elong" || st.kind === "term") {
      var cx = x0 + (st.pos - range[0]) * dx + dx;
      if (st.pos >= range[0] && st.pos < range[1]) {
        parts.push("<ellipse cx='" + cx + "' cy='250' rx='70' ry='22' fill='#163a66' stroke='#9ec1ff'/>");
        parts.push("<ellipse cx='" + cx + "' cy='292' rx='92' ry='34' fill='#1c4c86' stroke='#e3b341'/>");
        parts.push(svgText(cx, 254, "малая", "#d7e6ff", 11));
        parts.push(svgText(cx, 286, "большая субъединица", "#fff", 12));
        if (st.kind !== "term" || seq.stop === "") {
          var cd = seq.mrna.slice(st.pos, st.pos + 3);
          var ac = Bio.anticodon(cd);
          var acRev = ac.split("").reverse().join("");
          var ax = cx - 28;
          for (var t = 0; t < 3; t++) parts.push(drawNt(ax + t * 28, 338, acRev[t], true));
          parts.push(svgText(cx + 86, 356, "антикодон 5ʹ-" + Bio.cyr(ac) + "-3ʹ", "#e3b341", 12, "start"));
          parts.push(svgText(cx, 392, "кодон 5ʹ→3ʹ, антикодон под ним 3ʹ→5ʹ", "#c5d2e4", 11));
          var aa = Bio.AA[Bio.CODE[cd]];
          parts.push(svgText(cx - 110, 250, aa[1], "#e3b341", 13, "end"));
        } else {
          parts.push(svgText(cx, 340, "фактор освобождения", "#ffd0d0", 13));
        }
      }
    }
    var made = 0;
    if (st.kind === "elong") made = st.codon + 1;
    if (st.kind === "term" || st.kind === "chain") made = seq.coding_len / 3;
    if (st.kind === "init") made = 0;
    if (made > 0 && (st.kind === "elong" || st.kind === "term" || st.kind === "chain")) {
      var cds = codingCodons();
      var show = Math.min(made, 12);
      var startC = Math.max(0, made - show);
      parts.push(svgText(16, 470, showEnds ? "N" : "", "#e3b341", 12, "start"));
      parts.push(svgText(36, 452, "полипептид", "#c5d2e4", 11, "start"));
      for (var k = startC; k < made && k < startC + show; k++) {
        var name = $("aa3").checked ? Bio.AA[Bio.CODE[cds[k]]][1].toLowerCase() : (revealed ? Bio.CODE[cds[k]] : "•");
        var bx = 40 + (k - startC) * 74;
        parts.push("<rect x='" + bx + "' y='456' width='68' height='24' rx='12' fill='#10243f' stroke='#e3b341'/>");
        parts.push(svgText(bx + 34, 473, name, "#fff", 12));
        if (k > startC) parts.push("<line x1='" + (bx - 6) + "' y1='468' x2='" + bx + "' y2='468' stroke='#e3b341'/>");
      }
    }
    parts.push("</svg>");
    $("stage").innerHTML = parts.join("");
    $("cap").innerHTML = caption(st);
    $("stageLabel").textContent = stageName(st.kind) + " · шаг " + (cursor + 1) + " из " + steps.length +
      " · " + (range[0] + 1) + "–" + range[1] + " из " + seq.mrna.length + " нт";
    $("scrub").max = String(steps.length - 1);
    $("scrub").value = String(cursor);
    if (st.kind === "elong" || st.kind === "init") setActive(seq.mrna.slice(st.pos, st.pos + 3));
    else if (st.kind === "term" && seq.stop) setActive(seq.stop);
    else setActive("");
    renderChain();
  }

  function renderChain() {
    var st = steps[cursor];
    var box = $("chain");
    var ready = st.kind === "chain";
    $("decode").disabled = !ready;
    if (!ready) { revealed = false; box.className = "reveal-box"; box.innerHTML = "<p class='small'>Полипептид появится в конце элонгации. Расшифровка — только на последнем шаге.</p>"; return; }
    var cds = codingCodons();
    var html = "<div class='letters'>";
    cds.forEach(function (cd) {
      var aa = Bio.CODE[cd];
      var top = Bio.AA[aa][0];
      var bot = revealed ? aa : "";
      html += "<span>" + top + (bot ? "<br><b>" + bot + "</b>" : "") + "</span>";
    });
    html += "</div>";
    if (revealed) {
      var secret = Bio.openSecret(seq.secret);
      html = "<div class='garland' aria-hidden='true'></div>" + html +
        "<p class='phrase'>" + secret.phrase + (secret.ru ? " — " + secret.ru : "") + "</p>" +
        "<svg class='tree' viewBox='0 0 70 90' aria-hidden='true'><polygon points='35,4 6,48 64,48' fill='#1f8a4c'/><polygon points='35,24 4,70 66,70' fill='#176b3b'/><rect x='30' y='70' width='10' height='14' fill='#8a5a2a'/><circle cx='35' cy='36' r='3' fill='#e3b341'/><circle cx='24' cy='58' r='3' fill='#e23b3b'/><circle cx='48' cy='54' r='3' fill='#e3b341'/></svg>";
      box.className = "reveal-box festive";
    }
    box.innerHTML = html;
  }

  function loadSeq(id) {
    seq = DATA.sequences.filter(function (s) { return s.id === id; })[0];
    steps = buildSteps(seq);
    cursor = 0;
    revealed = false;
    stop();
    $("seqnote").textContent = seq.model + ". " + (seq.note || "");
    render();
  }
  function stop() { if (timer) { clearInterval(timer); timer = null; } $("play").textContent = "Воспроизвести"; $("play").setAttribute("aria-pressed", "false"); }
  function play() {
    if (timer) { stop(); return; }
    $("play").textContent = "Пауза";
    $("play").setAttribute("aria-pressed", "true");
    var ms = [1100, 650, 320, 140][+$("speed").value] || 650;
    timer = setInterval(function () {
      if (cursor >= steps.length - 1) { stop(); return; }
      cursor++; render();
    }, ms);
  }
  function go(n) { cursor = Math.max(0, Math.min(steps.length - 1, n)); revealed = false; render(); }

  /* ---------- задачи ---------- */
  var hintAt = {};

  function taskById(id) { return DATA.tasks.filter(function (t) { return t.id === id; })[0]; }

  function renderTask(t) {
    hintAt[t.id] = hintAt[t.id] || 0;
    var host = $("taskhost");
    var cond = t.condition.map(function (b) {
      if (b.p) return "<p>" + b.p + "</p>";
      return "<pre class='seq'>" + b.seq.join("\n") + "</pre>";
    }).join("");
    var fields = t.fields.map(function (f) {
      if (f.kind === "choice" || f.kind === "strandpick") {
        var opts = f.options.map(function (o) { return "<option value='" + o[0] + "'>" + o[1] + "</option>"; }).join("");
        return "<div class='field'><label for='f-" + f.key + "'>" + f.label + "</label><select id='f-" + f.key + "'>" + opts + "</select></div>";
      }
      var tag = f.kind === "dna2" ? "textarea" : "textarea";
      return "<div class='field'><label for='f-" + f.key + "'>" + f.label + "</label><" + tag + " id='f-" + f.key + "'></" + tag + "></div>";
    }).join("");
    host.innerHTML = "<h2>Задача " + t.num + ". " + t.title + "</h2><p class='small'>" + t.model + " · максимум 3 балла · " + t.seq_code + "</p>" +
      cond + "<div id='examtable'></div><p class='small'>В условии таблица как на экзамене: без однобуквенных обозначений.</p>" +
      fields +
      "<div class='row'><button type='button' id='hint'>Подсказка</button><button type='button' class='primary' id='check'>Проверить</button><button type='button' class='warn' id='solve'>Показать решение</button></div>" +
      "<div id='hintbox' class='small'></div><div id='gradebox'></div><div id='festive' class='reveal-box'></div>";
    var saved = tableMode;
    tableMode = "fipi";
    buildTable($("examtable"), false);
    tableMode = saved;
    $("hint").onclick = function () {
      var i = hintAt[t.id];
      if (i >= t.hints.length) { $("hintbox").textContent = "Подсказки закончились. Конечный ответ в них не входит."; return; }
      hintAt[t.id] = i + 1;
      $("hintbox").innerHTML = "<p><b>Подсказка " + (i + 1) + " из " + t.hints.length + ".</b> " + t.hints[i] + "</p>";
    };
    $("check").onclick = function () { showGrade(t, readValues(t), false); };
    $("solve").onclick = function () { fillSolution(t); showGrade(t, readValues(t), true); };
  }

  function readValues(t) {
    var v = {};
    t.fields.forEach(function (f) { v[f.key] = $("f-" + f.key).value; });
    return v;
  }
  function chain(seq, fiveFirst) {
    return fiveFirst !== false ? "5ʹ-" + Bio.cyr(seq) + "-3ʹ" : "3ʹ-" + Bio.cyr(seq) + "-5ʹ";
  }
  function fillSolution(t) {
    var a = t.answers;
    function set(k, val) { var n = $("f-" + k); if (n && val != null) n.value = val; }
    if (a.mrna) set("mrna", chain(a.mrna));
    if (a.orf) set("orf", chain(a.orf));
    if (a.anticodons) set("anticodons", a.anticodons.map(Bio.cyr).join(", "));
    if (a.peptide) set("peptide", a.peptide.join("-"));
    if (a.dna_sense) set("dna", chain(a.dna_sense) + "\n" + chain(Bio.compDna(a.dna_sense), false));
    if ($("f-tpl")) set("tpl", "bottom");
    if (a.template_side) set("side", a.template_side);
    if (a.orig_mrna) set("orig_mrna", chain(a.orig_mrna));
    if (a.orig_peptide) set("orig_peptide", a.orig_peptide.join("-"));
    if ($("f-mtype")) set("mtype", "missense");
  }
  function showGrade(t, values, forceReveal) {
    var g = Bio.grade(t, values);
    var items = g.elements.map(function (r) {
      return "<li class='" + (r.ok ? "ok" : "bad") + "'>Элемент " + r.n + ": " + (r.ok ? "засчитан" : "не засчитан") + ". " + r.note + "</li>";
    }).join("");
    var scale = t.scale.map(function (r) { return r.count + " → " + r.score; }).join(", ");
    $("gradebox").innerHTML = "<p class='score'>Балл: " + g.score + " из 3</p><ul class='grade'>" + items + "</ul><p class='small'>Шкала для " + g.total + " элементов: " + scale + ".</p>";
    var box = $("festive");
    if (g.score === 3 || forceReveal) {
      var secret = Bio.openSecret(t.secret);
      var letters = secret.letters.split("");
      var phrase = secret.phrase;
      var html = "<div class='garland'></div><div class='letters'>";
      var li = 0;
      for (var i = 0; i < phrase.length; i++) {
        if (phrase[i] === " ") html += "<span class='gap'></span>";
        else html += "<span>" + letters[li++] + "</span>";
      }
      html += "</div><p class='phrase'>" + phrase + (secret.ru ? " — " + secret.ru : "") + "</p>";
      if (secret.mutant_letters) html += "<p class='small'>Мутантный фрагмент читается как " + secret.mutant_letters + ".</p>";
      box.className = "reveal-box festive";
      box.innerHTML = html;
    } else {
      box.className = "reveal-box";
      box.innerHTML = "<p class='small'>Праздничная расшифровка откроется при 3 баллах или по кнопке «Показать решение».</p>";
    }
  }

  function initTasks() {
    var bar = $("taskbar");
    DATA.tasks.forEach(function (t) {
      var b = el("button", { type: "button" }, String(t.num));
      b.title = t.title;
      b.onclick = function () {
        bar.querySelectorAll("button").forEach(function (x) { x.setAttribute("aria-pressed", "false"); });
        b.setAttribute("aria-pressed", "true");
        renderTask(t);
      };
      bar.appendChild(b);
    });
    bar.firstChild.click();
  }

  function init() {
    document.querySelectorAll("nav.tabs button").forEach(function (btn) {
      btn.onclick = function () {
        document.querySelectorAll("nav.tabs button").forEach(function (b) { b.setAttribute("aria-selected", "false"); });
        btn.setAttribute("aria-selected", "true");
        document.querySelectorAll(".panel").forEach(function (p) { p.classList.remove("active"); });
        $(btn.dataset.tab).classList.add("active");
      };
    });
    fillSelect();
    $("seq").onchange = function () { loadSeq($("seq").value); };
    $("play").onclick = play;
    $("next").onclick = function () { stop(); go(cursor + 1); };
    $("prev").onclick = function () { stop(); go(cursor - 1); };
    $("reset").onclick = function () { stop(); go(0); };
    $("scrub").oninput = function () { stop(); go(+$("scrub").value); };
    $("speed").onchange = function () { if (timer) { stop(); play(); } };
    $("aa3").onchange = render;
    $("ends").onchange = render;
    $("study").onchange = function () {
      study = $("study").checked;
      if (study) { $("ends").checked = true; $("ends").disabled = true; }
      else $("ends").disabled = false;
      render();
    };
    $("study").checked = true;
    $("ends").checked = true;
    $("ends").disabled = true;
    $("decode").onclick = function () { revealed = true; renderChain(); };
    $("tablemode").onchange = function () {
      var allow = $("freestudy").checked || revealed;
      if ($("tablemode").value === "decoder" && !allow) {
        $("tablemode").value = "fipi";
        $("tablehint").textContent = "Однобуквенные обозначения откроются после расшифровки полипептида или в режиме свободного изучения.";
        return;
      }
      tableMode = $("tablemode").value;
      $("tablehint").textContent = tableMode === "decoder" ? "Режим декодера: в клетке «3 буквы ФИПИ / 1 буква (3 буквы лат.)»." : "Режим экзамена: таблица как в КИМ, без однобуквенных обозначений.";
      refreshTables();
    };
    $("freestudy").onchange = function () {
      if (!$("freestudy").checked && !revealed) { $("tablemode").value = "fipi"; tableMode = "fipi"; refreshTables(); }
    };
    $("aa3").checked = true;
    refreshTables();
    loadSeq("m1");
    initTasks();
    document.addEventListener("keydown", function (e) {
      var tag = (e.target.tagName || "").toLowerCase();
      if (tag === "input" || tag === "textarea" || tag === "select") return;
      if (!$("anim").classList.contains("active")) return;
      if (e.code === "Space") { e.preventDefault(); play(); }
      if (e.code === "ArrowRight") { e.preventDefault(); stop(); go(cursor + 1); }
      if (e.code === "ArrowLeft") { e.preventDefault(); stop(); go(cursor - 1); }
      if (e.code === "Home") { e.preventDefault(); stop(); go(0); }
    });
  }
  document.addEventListener("DOMContentLoaded", init);
})();
