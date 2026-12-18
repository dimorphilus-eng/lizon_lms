import fs from "fs";
import vm from "vm";

const ctx = { console, TextDecoder, atob: (s) => Buffer.from(s, "base64").toString("binary") };
ctx.globalThis = ctx;
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(new URL("../js/solver.js", import.meta.url), "utf8"), ctx);
const Bio = ctx.Bio;
const data = JSON.parse(fs.readFileSync(new URL("../data/sequences.json", import.meta.url), "utf8"));
const fail = [];
function eq(a, b) { return JSON.stringify(a) === JSON.stringify(b); }

if (Object.keys(Bio.CODE).length !== 64) fail.push("не 64 кодона");
const demoTpl = "GCTTCCACTGTTACA";
const demoRna = Bio.transcribe3to5(demoTpl);
if (demoRna !== "CGAAGGTGACAATGT".replace(/T/g, "U")) fail.push("демо-2027 тРНК: " + demoRna);
const ac = Bio.codons(demoRna)[2];
if (ac !== "UGA" || Bio.anticodon(ac) !== "UCA" || Bio.CODE["UCA"] !== "S") fail.push("демо антикодон");

for (const t of data.tasks) {
  let got;
  try { got = Bio.solve(t.input); }
  catch (e) { fail.push(t.id + " solve: " + e.message); continue; }
  for (const k of ["mrna", "peptide", "anticodons", "orf", "orf_nostop", "template_side", "orig_mrna", "orig_peptide", "dna_sense", "dna_template"]) {
    if (t.answers[k] == null) continue;
    if (!eq(got[k], t.answers[k])) fail.push(t.id + " " + k + " JS=" + JSON.stringify(got[k]) + " PY=" + JSON.stringify(t.answers[k]));
  }
  const values = {
    mrna: "5ʹ-" + Bio.cyr(t.answers.mrna) + "-3ʹ",
    orf: t.answers.orf ? "5ʹ-" + Bio.cyr(t.answers.orf) + "-3ʹ" : "",
    anticodons: (t.answers.anticodons || []).map(Bio.cyr).join(", "),
    peptide: (t.answers.peptide || []).join("-"),
    dna: t.answers.dna_sense ? ("5ʹ-" + Bio.cyr(t.answers.dna_sense) + "-3ʹ\n3ʹ-" + Bio.cyr(Bio.compDna(t.answers.dna_sense)) + "-5ʹ") : "",
    tpl: "bottom",
    side: t.answers.template_side || "",
    orig_mrna: t.answers.orig_mrna ? "5ʹ-" + Bio.cyr(t.answers.orig_mrna) + "-3ʹ" : "",
    orig_peptide: (t.answers.orig_peptide || []).join("-"),
    mtype: t.type === "mutation" ? "missense" : ""
  };
  const g = Bio.grade(t, values);
  if (g.score !== 3 || g.correct !== g.total) fail.push(t.id + " эталон не получает 3 балла: " + JSON.stringify(g));
  const bare = Object.assign({}, values, { mrna: Bio.cyr(t.answers.mrna) });
  const g2 = Bio.grade(t, bare);
  const mrnaEl = g2.elements.find((e) => e.key === "mrna");
  if (mrnaEl && mrnaEl.ok) fail.push(t.id + " цепь без концов засчитана");
  const swapped = Object.assign({}, values, { mrna: "3ʹ-" + Bio.cyr(t.answers.mrna) + "-5ʹ" });
  const g3 = Bio.grade(t, swapped);
  const mrnaSw = g3.elements.find((e) => e.key === "mrna");
  if (mrnaSw && mrnaSw.ok) fail.push(t.id + " перепутанные концы засчитаны");
  const secret = Bio.openSecret(t.secret);
  const expect = t.type === "mutation" ? got.orig_peptide : got.peptide;
  const letters = expect.map((ru) => Object.keys(Bio.AA).find((k) => Bio.AA[k][0] === ru)).join("");
  if (secret.letters !== letters) fail.push(t.id + " секрет " + secret.letters + " != " + letters);
}

const m1 = data.sequences.find((s) => s.id === "m1");
const orf = Bio.firstOrf(m1.mrna);
if (!orf || Bio.translate(orf.coding) !== Bio.openSecret(m1.secret).letters) fail.push("модель 1 не сходится с секретом");

console.log(fail.length ? fail.join("\n") : "OK js solver: " + data.tasks.length + " задач, эталон = 3 балла, концы проверяются");
process.exit(fail.length ? 1 : 0);
