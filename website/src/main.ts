import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";

type Scaling = "per_user" | "common";
type Scheme = "strict" | "maxmin" | "karma";
interface Block { fairness: Record<Scheme, number>; usage: Record<Scheme, number>; d_karma_minus_maxmin: number }
interface Window { start_s: number; seed: number; contrast: number; per_user: Block; common: Block }
type Data = StudyData & { windows: Window[]; windows_source: string; windows_source_sha256: string };

const PREFS_KEY = "study-033-prefs";
const SAVED_START = 1519506000; // 2018-02-24 21:00 UTC, the window with the widest gap between scalings
const SCALING_NAME: Record<Scaling, string> = { per_user: "Equal average demand", common: "Relative sizes kept" };

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

const state = { selected: 0, compare: 1, scaling: "per_user" as Scaling };
let playback: Playback | undefined;

function label(w: Window): string {
  const d = new Date(w.start_s * 1000);
  const day = d.toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric", timeZone: "UTC" });
  const hh = String(d.getUTCHours()).padStart(2, "0");
  return `${day}, ${hh}:00 UTC`;
}
const f3 = (x: number) => x.toFixed(3);

function el(tag: string, cls?: string, text?: string): HTMLElement {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text !== undefined) e.textContent = text;
  return e;
}

function ledger(target: HTMLElement, w: Window, scaling: Scaling): void {
  const b = w[scaling];
  const lead: Scheme = b.fairness.karma > b.fairness.maxmin ? "karma" : "maxmin";
  target.replaceChildren();
  target.append(el("p", "ledger-head", `${label(w)}, ${SCALING_NAME[scaling]}`));
  for (const [scheme, name] of [["karma", "Karma"], ["maxmin", "Max-min"]] as [Scheme, string][]) {
    const row = el("div", `ledger-row${scheme === lead ? " lead" : ""}`);
    row.append(el("span", "ledger-name", name));
    const track = el("span", "track");
    track.setAttribute("aria-hidden", "true");
    const bar = el("span", "bar");
    bar.style.transform = `scaleX(${Math.max(0.004, b.fairness[scheme])})`;
    track.append(bar);
    row.append(track, el("span", "ledger-value", f3(b.fairness[scheme])));
    target.append(row);
  }
  const dl = el("dl", "pair-list");
  const facts: [string, string][] = [
    ["Gap D, Karma minus max-min", (b.d_karma_minus_maxmin >= 0 ? "+" : "") + f3(b.d_karma_minus_maxmin)],
    ["Usage, Karma and max-min", f3(b.usage.karma)],
    ["Strict partitioning fairness", f3(b.fairness.strict)],
    ["Contrast C for this window", f3(w.contrast)],
  ];
  for (const [k, v] of facts) {
    dl.append(el("dt", undefined, k), el("dd", undefined, v));
  }
  target.append(dl);
  target.append(el("p", "verdict", lead === "karma" ? "Karma ahead in this window" : "Max-min ahead or level in this window"));
}

function renderBench(data: Data): void {
  const list = $("#windows");
  list.querySelectorAll("button").forEach((btn, i) => {
    btn.setAttribute("aria-pressed", String(i === state.selected));
    const w = data.windows[i];
    btn.querySelector(".mark")!.textContent = w[state.scaling].d_karma_minus_maxmin > 0 ? "Karma ahead" : "Max-min ahead or level";
  });
  ledger($("#evidence"), data.windows[state.selected], state.scaling);
  ledger($("#comparison"), data.windows[state.compare], state.scaling);
  const sel = $<HTMLSelectElement>("#compare");
  sel.value = String(state.compare);
  document.querySelectorAll<HTMLInputElement>("input[name=scaling]").forEach((r) => { r.checked = r.value === state.scaling; });
  writePrefs(PREFS_KEY, { scaling: state.scaling, selected: state.selected });
}

function chart(data: Data): void {
  const byId = Object.fromEntries(data.claims.map((c) => [c.id, c.display_values]));
  const groups: [string, number, number][] = [
    ["Equal average demand", Number(byId.C3[1]), Number(byId.C3[2])],
    ["Relative sizes kept", Number(byId.C4[2]), Number(byId.C4[3])],
  ];
  const W = 560, rowH = 36, gap = 40, left = 112, right = 64;
  const H = groups.length * (2 * rowH + gap) + 24;
  const ns = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(ns, "svg");
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  svg.setAttribute("role", "img");
  svg.setAttribute("aria-label", groups.map(([g, k, m]) => `${g}: Karma ${f3(k)}, max-min ${f3(m)}`).join("; "));
  const plot = W - left - right;
  const add = (tag: string, attrs: Record<string, string | number>, text?: string) => {
    const n = document.createElementNS(ns, tag);
    for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, String(v));
    if (text) n.textContent = text;
    svg.append(n);
  };
  add("line", { x1: left, x2: left, y1: 0, y2: H - 20, class: "axis" });
  add("text", { x: left, y: H - 4, class: "tick" }, "0");
  add("text", { x: left + plot, y: H - 4, class: "tick", "text-anchor": "end" }, "1");
  groups.forEach(([g, k, m], gi) => {
    const y0 = gi * (2 * rowH + gap);
    add("text", { x: 0, y: y0 + 16, class: "group" }, g);
    [["Karma", k, "karma"], ["Max-min", m, "maxmin"]].forEach(([name, v, cls], i) => {
      const y = y0 + 28 + i * rowH;
      const lead = (cls === "karma") === (k > m);
      add("text", { x: left - 8, y: y + 16, class: "name", "text-anchor": "end" }, String(name));
      add("rect", { x: left, y, width: Math.max(1, plot * Number(v)), height: rowH - 12, class: `b ${lead ? "lead" : "rest"}` });
      add("text", { x: left + plot * Number(v) + 6, y: y + 16, class: "val" }, f3(Number(v)));
    });
  });
  $("#chart").replaceChildren(svg);
}

function render(data: Data): void {
  const prefs = readPrefs(PREFS_KEY, { scaling: "per_user", selected: 0 });
  state.scaling = prefs.scaling === "common" ? "common" : "per_user";
  state.selected = Number.isInteger(prefs.selected) && prefs.selected >= 0 && prefs.selected < data.windows.length ? prefs.selected : 0;
  state.compare = state.selected === 1 ? 0 : 1;

  const saved = data.windows.find((w) => w.start_s === SAVED_START) ?? data.windows[0];
  ledger($("#saved-ledger"), saved, "per_user");

  const list = $("#windows");
  list.replaceChildren();
  data.windows.forEach((w, i) => {
    const li = el("li");
    const btn = el("button") as HTMLButtonElement;
    btn.type = "button";
    btn.dataset.index = String(i);
    btn.append(el("span", "when", label(w)), el("span", "mark"));
    btn.addEventListener("click", () => { state.selected = i; if (state.compare === i) state.compare = (i + 1) % data.windows.length; renderBench(data); });
    li.append(btn);
    list.append(li);
  });
  const sel = $<HTMLSelectElement>("#compare");
  sel.replaceChildren(...data.windows.map((w, i) => { const o = document.createElement("option"); o.value = String(i); o.textContent = label(w); return o; }));
  sel.onchange = () => { state.compare = Number(sel.value); renderBench(data); };
  document.querySelectorAll<HTMLInputElement>("input[name=scaling]").forEach((r) => {
    r.onchange = () => { state.scaling = r.value as Scaling; renderBench(data); };
  });

  const exportWindows = (idx: number[]) => downloadJson(
    "karma-window-comparison.json",
    { windows_source: data.windows_source, windows_source_sha256: data.windows_source_sha256, scaling_shown: state.scaling, windows: idx.map((i) => data.windows[i]) },
    data, ["C1", "C3", "C4"]);
  $("#export").onclick = () => exportWindows([state.selected, state.compare]);
  $("#export-top").onclick = () => exportWindows([data.windows.indexOf(saved)]);

  const playState = $("#playstate");
  playback = new Playback(data.windows.length, 1200, (i) => { state.selected = i; state.compare = i === 0 ? 1 : 0; renderBench(data); }, (s) => { playState.textContent = s; });
  $("#play").onclick = () => { if (state.selected >= data.windows.length - 1) playback!.jump(0); playback!.play(); };
  $("#pause").onclick = () => playback!.pause();
  const syncMotion = () => { $("#play").hidden = reducedMotion.matches; $("#pause").hidden = reducedMotion.matches; };
  syncMotion();
  reducedMotion.addEventListener("change", syncMotion);

  const claims = $("#claims");
  claims.replaceChildren(...data.claims.map((c) => el("li", undefined, `${c.id}: ${c.text}`)));

  chart(data);
  renderBench(data);
}

function isData(d: StudyData): d is Data {
  return Array.isArray((d as Data).windows) && (d as Data).windows.length > 0 && typeof (d as Data).windows_source_sha256 === "string";
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  app.hidden = true;
  try {
    const data = await loadData();
    if (!isData(data)) throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
