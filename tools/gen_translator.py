"""Build translator/neon-translator.html: a single offline page that decodes and writes the Neon Odyssey scripts."""
import base64, json, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
LANGS = [("Common", "NeonCommon"), ("Common Sign Language", "NeonSign"), ("Smuggler's Slang", "NeonSmugglersSlang"),
  ("Hadalic", "NeonHadalic"), ("Sideric", "NeonSideric"), ("Pixlish", "NeonPixlish"), ("Dissonant", "NeonDissonant"),
  ("Ryliath", "NeonRyliath"), ("Lyric", "NeonLyric"), ("SIGNAL", "NeonSIGNAL"), ("Clysmic", "NeonClysmic"),
  ("Promean", "NeonPromean"), ("Astronian", "NeonAstronian"), ("Boru", "NeonBoru"), ("Magmari", "NeonMagmari"),
  ("Typhan", "NeonTyphan"), ("Selash", "NeonSelash"), ("Zoic", "NeonZoic"), ("Rosidian", "NeonRosidian"),
  ("Morlith", "NeonMorlith"), ("Chroma", "NeonChroma"), ("Phytoss", "NeonPhytoss"), ("Shensi", "NeonShensi"),
  ("Sleemese", "NeonSleemese"), ("Nimboo", "NeonNimboo"), ("Khora", "NeonKhora"), ("Ossik", "NeonOssik")]

faces = "\n".join(
  f"@font-face{{font-family:'{f}';src:url(data:font/ttf;base64,{base64.b64encode((ROOT / 'fonts' / (f + '.ttf')).read_bytes()).decode()}) format('truetype');}}"
  for _, f in LANGS)

HTML = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Neon Odyssey Translator</title>
<style>
__FACES__
:root{--bg:#0d0b1a;--panel:#171332;--line:#3a2f6b;--neon:#ff3cac;--cyan:#2de2e6;--text:#e9e6ff;--dim:#9d97c7}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(circle at 20% 0,#2a1250,var(--bg) 60%);color:var(--text);font:16px/1.4 system-ui,sans-serif;min-height:100vh}
header{padding:16px 20px;border-bottom:1px solid var(--line);display:flex;flex-wrap:wrap;gap:12px;align-items:center}
h1{margin:0;font-size:22px;letter-spacing:2px;color:var(--neon);text-shadow:0 0 10px var(--neon)}
select,button,textarea{font:inherit;color:var(--text);background:var(--panel);border:1px solid var(--line);border-radius:8px}
select{padding:8px 10px;min-width:220px}
main{max-width:1000px;margin:0 auto;padding:16px}
.tabs{display:flex;gap:8px;margin-bottom:12px}.tabs button{padding:8px 16px;cursor:pointer}
.tabs button.on{border-color:var(--cyan);color:var(--cyan);box-shadow:0 0 8px var(--cyan)}
.panel{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:14px;margin-bottom:14px}
.label{color:var(--dim);font-size:13px;text-transform:uppercase;letter-spacing:1px;margin-bottom:6px;display:flex;justify-content:space-between;align-items:center;gap:8px}
.script{font-size:34px;line-height:1.5;min-height:56px;word-wrap:break-word;color:var(--cyan)}
.plain{font-size:20px;min-height:32px;white-space:pre-wrap;word-wrap:break-word}
textarea{width:100%;min-height:110px;padding:10px;resize:vertical}
.keys{display:grid;grid-template-columns:repeat(auto-fill,minmax(58px,1fr));gap:6px}
.keys button{height:58px;font-size:30px;cursor:pointer;color:var(--cyan)}.keys button:hover{border-color:var(--neon)}
.keys button.wide{font:15px system-ui;color:var(--text)}
.alpha{display:grid;grid-template-columns:repeat(auto-fill,minmax(52px,1fr));gap:6px;text-align:center}
.alpha div{border:1px solid var(--line);border-radius:8px;padding:4px}.alpha b{display:block;font-size:28px;color:var(--cyan);font-weight:normal}
.alpha span{color:var(--dim);font-size:14px}.small{padding:4px 10px;cursor:pointer;font-size:13px}
.hidden{display:none}footer{color:var(--dim);font-size:13px;text-align:center;padding:10px}
</style></head><body>
<header><h1>NEON ODYSSEY TRANSLATOR</h1>
<label>Language <select id="lang"></select></label></header>
<main>
<div class="tabs"><button data-tab="tap" class="on">Read symbols</button><button data-tab="text">Text ↔ Script</button><button data-tab="alpha">Alphabet</button></div>

<section id="tap">
<div class="panel"><div class="label">Tap the symbols you see on the letter, in order</div><div class="keys" id="keys"></div></div>
<div class="panel"><div class="label">Symbols <button class="small" id="clearTap">Clear</button></div><div class="script" id="tapScript"></div></div>
<div class="panel"><div class="label">Translation <button class="small" data-copy="tapPlain">Copy</button></div><div class="plain" id="tapPlain"></div></div>
</section>

<section id="text" class="hidden">
<div class="panel"><div class="label">Paste text copied from the LibreOffice file or its PDF, or type a reply</div><textarea id="input" placeholder="Paste or type here…"></textarea></div>
<div class="panel"><div class="label">In the script</div><div class="script" id="outScript"></div></div>
<div class="panel"><div class="label">Plain text <button class="small" data-copy="outPlain">Copy</button></div><div class="plain" id="outPlain"></div></div>
</section>

<section id="alpha" class="hidden"><div class="panel"><div class="alpha" id="alphaGrid"></div></div></section>
<footer>Works offline. To write a letter in LibreOffice: type it, select it and pick the font with the language's name (e.g. Neon Hadalic).</footer>
</main>
<script>
const LANGS = __LANGS__;
const KEYS = "abcdefghijklmnopqrstuvwxyz0123456789.,?!'\"-:;()".split("");
const $ = id => document.getElementById(id);
const sel = $("lang");
LANGS.forEach(([name, font], i) => sel.add(new Option(name, font)));
sel.value = localStorage.neonLang || "NeonHadalic";
let tapped = "";
function font() { return `'${sel.value}'`; }
function render() {
  localStorage.neonLang = sel.value;
  for (const id of ["tapScript", "outScript"]) $(id).style.fontFamily = font();
  $("keys").innerHTML = "";
  for (const k of KEYS) {
    const b = document.createElement("button"); b.textContent = k; b.style.fontFamily = font(); b.title = "";
    b.onclick = () => { tapped += k; update(); }; $("keys").append(b);
  }
  for (const [label, fn] of [["Space", () => tapped += " "], ["New line", () => tapped += "\n"], ["⌫ Undo", () => tapped = tapped.slice(0, -1)]]) {
    const b = document.createElement("button"); b.className = "wide"; b.textContent = label; b.onclick = () => { fn(); update(); }; $("keys").append(b);
  }
  $("alphaGrid").innerHTML = KEYS.map(k => `<div><b style="font-family:${font()}">${k}</b><span>${k}</span></div>`).join("");
  update();
}
function update() {
  $("tapScript").textContent = tapped; $("tapPlain").textContent = tapped;
  const t = $("input").value; $("outScript").textContent = t; $("outPlain").textContent = t;
}
sel.onchange = render; $("input").oninput = update;
$("clearTap").onclick = () => { tapped = ""; update(); };
document.querySelectorAll("[data-copy]").forEach(b => b.onclick = () => navigator.clipboard?.writeText($(b.dataset.copy).textContent));
document.querySelectorAll(".tabs button").forEach(b => b.onclick = () => {
  document.querySelectorAll(".tabs button").forEach(x => x.classList.toggle("on", x === b));
  for (const s of ["tap", "text", "alpha"]) $(s).classList.toggle("hidden", s !== b.dataset.tab);
});
render();
</script></body></html>
"""
out = ROOT / "translator" / "neon-translator.html"
out.parent.mkdir(exist_ok=True)
out.write_text(HTML.replace("__FACES__", faces).replace("__LANGS__", json.dumps(LANGS)), encoding="utf-8")
print(out, out.stat().st_size)
