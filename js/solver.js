/* Решатель линии 27 для браузера. Та же таблица кода и те же операции, что в solver/bio.py.
   Поздравления здесь нет: однобуквенная запись приходит из данных только после проверки. */
(function (root) {
  "use strict";

  var BASES = "UCAG";
  var ORDER = "FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG";
  var CODE = {};
  var i = 0;
  var a, b, c;
  for (a = 0; a < 4; a++) for (b = 0; b < 4; b++) for (c = 0; c < 4; c++) {
    CODE[BASES[a] + BASES[b] + BASES[c]] = ORDER[i++];
  }

  var AA = {
    A: ["ала", "Ала", "Ala", "аланин"], C: ["цис", "Цис", "Cys", "цистеин"],
    D: ["асп", "Асп", "Asp", "аспарагиновая кислота"], E: ["глу", "Глу", "Glu", "глутаминовая кислота"],
    F: ["фен", "Фен", "Phe", "фенилаланин"], G: ["гли", "Гли", "Gly", "глицин"],
    H: ["гис", "Гис", "His", "гистидин"], I: ["иле", "Иле", "Ile", "изолейцин"],
    K: ["лиз", "Лиз", "Lys", "лизин"], L: ["лей", "Лей", "Leu", "лейцин"],
    M: ["мет", "Мет", "Met", "метионин"], N: ["асн", "Асн", "Asn", "аспарагин"],
    P: ["про", "Про", "Pro", "пролин"], Q: ["глн", "Глн", "Gln", "глутамин"],
    R: ["арг", "Арг", "Arg", "аргинин"], S: ["сер", "Сер", "Ser", "серин"],
    T: ["тре", "Тре", "Thr", "треонин"], V: ["вал", "Вал", "Val", "валин"],
    W: ["трп", "Трп", "Trp", "триптофан"], Y: ["тир", "Тир", "Tyr", "тирозин"],
    "*": ["стоп", "—", "Stop", "стоп-кодон"]
  };
  var BY3 = {};
  Object.keys(AA).forEach(function (k) {
    BY3[AA[k][0]] = k;
    BY3[AA[k][2].toLowerCase()] = k;
  });
  var STOPS = { UAA: 1, UAG: 1, UGA: 1 };
  var DNA_PAIR = { A: "T", T: "A", G: "C", C: "G" };
  var RNA_PAIR = { A: "U", U: "A", G: "C", C: "G" };
  var TPL = { A: "U", T: "A", G: "C", C: "G" };
  var CYR = { "А": "A", "Т": "T", "Г": "G", "Ц": "C", "У": "U",
    "а": "A", "т": "T", "г": "G", "ц": "C", "у": "U" };

  function cyr(s) {
    return s.replace(/[ATGCU]/g, function (ch) { return "АТГЦУ"["ATGCU".indexOf(ch)]; });
  }
  function latNuc(s) {
    return s.replace(/[АТГЦУатгцу]/g, function (ch) { return CYR[ch] || ch; });
  }
  function compDna(s) { return s.split("").map(function (x) { return DNA_PAIR[x]; }).join(""); }
  function anticodon(codon) {
    return codon.split("").reverse().map(function (x) { return RNA_PAIR[x]; }).join("");
  }
  function codonFromAc(ac) {
    return ac.split("").reverse().map(function (x) { return RNA_PAIR[x]; }).join("");
  }
  function codons(s) {
    var out = [];
    for (var i = 0; i + 3 <= s.length; i += 3) out.push(s.slice(i, i + 3));
    return out;
  }
  function translate(s) {
    return codons(s).map(function (cd) { return CODE[cd]; }).join("");
  }
  function transcribe3to5(tpl) { return tpl.split("").map(function (x) { return TPL[x]; }).join(""); }
  function transcribe5to3(tpl) { return transcribe3to5(tpl.split("").reverse().join("")); }
  function firstOrf(m) {
    var start = m.indexOf("AUG");
    if (start < 0) return null;
    for (var j = start; j + 3 <= m.length; j += 3) {
      if (STOPS[m.slice(j, j + 3)]) {
        return { start: start, coding: m.slice(start, j), stop: m.slice(j, j + 3),
          utr5: m.slice(0, start), utr3: m.slice(j + 3) };
      }
    }
    return null;
  }

  /* Разбор цепи с обязательными концами. Возвращает {seq5to3, endsOk, why} */
  function parseChain(raw) {
    var s = String(raw || "").replace(/[−–—]/g, "-").replace(/['′´`]/g, "ʹ");
    var bases = latNuc(s).replace(/[^ATGCU]/g, "");
    var marks = [];
    var re = /([35])\s*ʹ/g, m;
    while ((m = re.exec(s))) marks.push({ end: m[1], at: m.index });
    if (marks.length < 2) return { endsOk: false, why: "не указаны оба конца 5ʹ и 3ʹ", seq5to3: bases };
    var left = marks[0].end, right = marks[marks.length - 1].end;
    if (left === right) return { endsOk: false, why: "концы перепутаны или совпадают", seq5to3: bases };
    if (!bases) return { endsOk: false, why: "нет нуклеотидов", seq5to3: "" };
    var seq = left === "5" ? bases : bases.split("").reverse().join("");
    return { endsOk: true, why: "", seq5to3: seq, left: left, right: right };
  }

  function normPep(raw) {
    return String(raw || "").toLowerCase().replace(/ё/g, "е")
      .split(/[^a-zа-я]+/).filter(Boolean)
      .map(function (w) { return BY3[w] ? AA[BY3[w]][0] : w; });
  }

  function parseAnticodons(raw) {
    var parts = String(raw || "").split(/[,;]+/);
    var out = [], endsBad = false;
    parts.forEach(function (p) {
      if (!/[ААТГЦУATGCU]/i.test(p)) return;
      var hasEnd = /[35]\s*['′ʹ´`]/.test(p);
      var parsed = parseChain(hasEnd ? p : ("5ʹ-" + p + "-3ʹ"));
      if (hasEnd && !parsed.endsOk) endsBad = true;
      if (parsed.seq5to3) out.push(parsed.seq5to3);
    });
    return { list: out, endsBad: endsBad };
  }

  function sameList(a, b) {
    return a.length === b.length && a.every(function (x, i) { return x === b[i]; });
  }

  /* grade(task, values) → {elements: [{n, ok, note}], correct, total, score} */
  function grade(task, values) {
    var ans = task.answers;
    var results = task.elements.map(function (el) {
      var ok = false, note = "";
      if (el.key === "mrna" || el.key === "orf") {
        var fields = el.key === "mrna" ? ["mrna"] : ["orf"];
        var raw = values[fields[0]] || "";
        var p = parseChain(raw);
        if (!p.endsOk) note = "Цепь не засчитана: " + p.why + ".";
        else if (el.key === "mrna") {
          ok = p.seq5to3 === ans.mrna;
          note = ok ? "иРНК совпадает с эталоном, концы указаны верно." : "Последовательность иРНК не совпадает с эталоном (проверьте матричную цепь и замену Т→У).";
        } else {
          ok = p.seq5to3 === ans.orf || p.seq5to3 === ans.orf_nostop;
          note = ok ? "Рамка считывания совпадает с эталоном." : "Рамка не совпадает: она должна начинаться с первого АУГ и доходить до стоп-кодона.";
        }
      } else if (el.key === "anticodons") {
        var got = parseAnticodons(values.anticodons || "");
        if (got.endsBad) note = "У части антикодонов перепутаны концы 5ʹ и 3ʹ.";
        else {
          ok = sameList(got.list, ans.anticodons);
          note = ok ? "Антикодоны совпадают, порядок и направление 5ʹ→3ʹ верные."
            : "Антикодоны не совпадают: каждый антипараллельно комплементарен своему кодону и записан 5ʹ→3ʹ.";
        }
      } else if (el.key === "peptide" || el.key === "orig") {
        if (el.key === "peptide") {
          ok = sameList(normPep(values.peptide), ans.peptide);
          note = ok ? "Полипептид совпадает с эталоном." : "Последовательность аминокислот не совпадает (трёхбуквенные обозначения через дефис).";
        } else {
          var p1 = parseChain(values.orig_mrna || "");
          var pepOk = sameList(normPep(values.orig_peptide), ans.orig_peptide);
          var rnaOk = p1.endsOk && p1.seq5to3 === ans.orig_mrna;
          ok = pepOk && rnaOk;
          note = ok ? "иРНК и полипептид до мутации верные."
            : (!p1.endsOk ? "иРНК до мутации: " + p1.why + "."
              : "До мутации не совпадает " + (!rnaOk ? "иРНК" : "полипептид") + ".");
        }
      } else if (el.key === "dna") {
        var lines = String(values.dna || "").split(/\n/).map(function (l) { return l.trim(); }).filter(Boolean);
        if (lines.length < 2) note = "Нужны две цепи, каждая со своими концами 5ʹ и 3ʹ.";
        else {
          var p0 = parseChain(lines[0]), p1 = parseChain(lines[1]);
          if (!p0.endsOk || !p1.endsOk) note = "Цепь не засчитана: " + (p0.endsOk ? p1.why : p0.why) + ".";
          else if (p0.seq5to3.length !== p1.seq5to3.length || compDna(p0.seq5to3) !== p1.seq5to3.split("").reverse().join("")) {
            note = "Цепи не комплементарны или не антипараллельны.";
          } else {
            var sense = ans.dna_sense;
            ok = p0.seq5to3 === sense || p1.seq5to3 === sense;
            note = ok ? "Двуцепочечный фрагмент совпадает с эталоном." : "Последовательность ДНК не совпадает с эталоном.";
          }
        }
      } else if (el.key === "tpl") {
        var pick = values.tpl;
        var dlines = String(values.dna || "").split(/\n/).map(function (l) { return l.trim(); }).filter(Boolean);
        if (pick !== "top" && pick !== "bottom") note = "Укажите, какая из ваших цепей матричная.";
        else if (dlines.length < 2) note = "Сначала запишите обе цепи ДНК.";
        else {
          var top = parseChain(dlines[0]), bot = parseChain(dlines[1]);
          var chosen = pick === "top" ? top : bot;
          if (!chosen.endsOk) note = "У выбранной цепи неверные концы.";
          else {
            var tpl5 = ans.dna_template;
            var as5 = chosen.seq5to3;
            ok = as5 === tpl5;
            note = ok ? "Матричная цепь указана верно." : "Это не матричная цепь (матричная комплементарна иРНК).";
          }
        }
      } else if (el.key === "side") {
        ok = values.side === ans.template_side;
        note = ok ? "Матричная цепь выбрана верно." : "Матричная цепь выбрана неверно: проверьте первую аминокислоту для каждой цепи.";
      } else if (el.key === "mtype") {
        ok = values.mtype === "missense";
        note = ok ? "Тип мутации назван верно." : "Тип мутации другой: смотрите, изменилась ли аминокислота и не сдвинулась ли рамка.";
      }
      return { n: el.n, key: el.key, ok: ok, note: note };
    });
    var correct = results.filter(function (r) { return r.ok; }).length;
    var total = results.length;
    var row = task.scale.filter(function (r) { return r.count <= correct; })[0];
    return { elements: results, correct: correct, total: total, score: row ? row.score : 0 };
  }

  function solve(inp) {
    var ans = {}, pep, mrna, side;
    if (inp.type === "orf_dna" || inp.type === "frag_dna" || inp.type === "mutation" || inp.type === "which_strand") {
      if (compDna(inp.top) !== inp.bottom) throw new Error("цепи не комплементарны");
      if (inp.type === "which_strand") {
        var topM = transcribe5to3(inp.top), botM = transcribe3to5(inp.bottom);
        var fa = function (m) { var k = CODE[m.slice(0, 3)]; return k === "*" ? "стоп" : AA[k][0]; };
        var ok = [];
        if (fa(topM) === inp.first_aa) ok.push("top");
        if (fa(botM) === inp.first_aa) ok.push("bottom");
        if (ok.length !== 1) throw new Error("матричная цепь не однозначна");
        side = ok[0];
        mrna = side === "top" ? topM : botM;
        ans.template_side = side;
      } else {
        side = inp.template;
        mrna = side === "top" ? transcribe5to3(inp.top) : transcribe3to5(inp.bottom);
      }
      ans.mrna = mrna;
      if (inp.type === "orf_dna") {
        var orf = firstOrf(mrna);
        ans.orf = orf.coding + orf.stop;
        ans.orf_nostop = orf.coding;
        pep = translate(orf.coding);
      } else pep = translate(mrna);
      ans.anticodons = codons(inp.type === "orf_dna" ? ans.orf_nostop : mrna).map(anticodon);
      if (inp.type === "mutation") {
        var pos = inp.pos - 1;
        var origSense = inp.top.slice(0, pos) + inp.orig_nt + inp.top.slice(pos + 1);
        ans.orig_mrna = origSense.replace(/T/g, "U");
        ans.orig_peptide = translate(ans.orig_mrna).split("").map(function (k) { return AA[k][0]; });
      }
    } else if (inp.type === "anticodons_to_dna") {
      mrna = inp.anticodons.map(codonFromAc).join("");
      ans.mrna = mrna;
      ans.dna_sense = mrna.replace(/U/g, "T");
      ans.dna_template = compDna(ans.dna_sense).split("").reverse().join("");
      pep = translate(mrna);
    } else if (inp.type === "viral") {
      var minus35 = inp.plus_rna.split("").map(function (x) { return { A: "T", U: "A", G: "C", C: "G" }[x]; }).join("");
      ans.dna_sense = compDna(minus35);
      ans.dna_template = minus35.split("").reverse().join("");
      ans.mrna = transcribe3to5(minus35);
      ans.anticodons = codons(ans.mrna).map(anticodon);
      pep = translate(ans.mrna);
    } else if (inp.type === "template_only") {
      mrna = inp.written === "3to5" ? transcribe3to5(inp.template) : transcribe5to3(inp.template);
      ans.mrna = mrna;
      ans.anticodons = codons(mrna).map(anticodon);
      pep = translate(mrna);
    } else throw new Error(inp.type);
    if (pep.indexOf("*") >= 0) throw new Error("стоп внутри рамки");
    ans.peptide = pep.split("").map(function (k) { return AA[k][0]; });
    ans.letters = pep;
    return ans;
  }

  function openSecret(b64) {
    var bin = atob(b64);
    var bytes = [];
    for (var i = 0; i < bin.length; i++) bytes.push(bin.charCodeAt(i) ^ 42);
    var json = new TextDecoder().decode(new Uint8Array(bytes));
    return JSON.parse(json);
  }

  root.Bio = {
    CODE: CODE, AA: AA, STOPS: STOPS, ORDER: ORDER,
    cyr: cyr, compDna: compDna, anticodon: anticodon, codons: codons, translate: translate,
    transcribe3to5: transcribe3to5, transcribe5to3: transcribe5to3, firstOrf: firstOrf,
    parseChain: parseChain, grade: grade, solve: solve, openSecret: openSecret
  };
})(typeof globalThis !== "undefined" ? globalThis : this);
