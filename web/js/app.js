// Connects the controls, the Python package and the drawings.
import { $ } from "./dom.js";
import { createBoard } from "./board.js";
import { CHALLENGES } from "./challenges.js";
import { createMap } from "./map.js";
import { startPython } from "./python.js";
import { createTransform } from "./transform.js";

const MAX_CUSTOM = 50; // longest sequence and largest value a visitor can write
const SLOW = 30000; // milliseconds before saying that Python is taking long

// Prime powers from 4 to 49, written as [p, r]. With 2 and 3 there is little to see.
const FIELDS = [
  [2, 2], [5, 1], [7, 1], [2, 3], [3, 2], [11, 1], [13, 1], [2, 4], [17, 1], [19, 1],
  [23, 1], [5, 2], [3, 3], [29, 1], [31, 1], [2, 5], [37, 1], [41, 1], [43, 1], [47, 1],
  [7, 2],
];

let data = null; // the sequence on screen, as described by api.py
let asked = false; // whether Python was asked for something

const board = createBoard($("board"), { onMove: moveCopy, onEdit: editValue });
const map = createMap($("map"), $("map-box"), { onPick: moveCopy });
const transform = createTransform();
const python = startPython({
  onStatus(status) {
    document.documentElement.dataset.python = status;
    if (status === "ready") {
      $("status").textContent = "";
      return;
    }
    $("status").textContent =
      "Python could not be loaded, so new sequences are not available. Check your connection and reload the page.";
    if ($("message").textContent) tell("Python could not be loaded.", true);
  },
  onResult(value) {
    tell("");
    show(value);
    if (value.kind !== "custom") pointToDots();
  },
  onError(message) {
    if (python.status !== "failed") tell(message, true);
  },
});
setTimeout(() => {
  if (python.status === "loading") {
    $("status").textContent = "Python is taking longer than usual to load…";
  }
}, SLOW);

/* ---------- Controls ---------- */

const checked = (name) => document.querySelector(`input[name=${name}]:checked`).value;
const challenge = () => CHALLENGES[checked("challenge")];

/** Write a message beside the controls and, for the visitor's sequence, above the grid. */
function tell(message, isError = false) {
  const places = checked("kind") === "custom" ? ["message", "answer"] : ["message"];
  for (const id of places) {
    $(id).textContent = message;
    $(id).classList.toggle("error", isError);
  }
}

/** The dots can be out of sight when a sequence is chosen: offer a way back. */
function pointToDots() {
  const link = document.createElement("a");
  link.href = "#explore";
  link.textContent = "See the dots ↑";
  const name = data.kind === "shift" ? "Shift" : "Bose";
  $("message").replaceChildren(`Now showing ${name}, length ${data.sequence.length}. `, link);
}

function goToDots() {
  const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
  $("explore").scrollIntoView({ behavior: calm ? "auto" : "smooth" });
}

function ask(...question) {
  asked = true;
  if (python.status === "failed") {
    tell("Python could not be loaded.", true);
    return;
  }
  const waiting = "Python is still loading. Your sequence will appear in a few seconds.";
  tell(python.status === "loading" ? waiting : "");
  python.ask(...question);
}

const readWords = () => $("custom").value.split(/[\s,;]+/).filter(Boolean);

/** Read the visitor's sequence: its values, or the problem that it has. */
function readCustom() {
  const words = readWords();
  const wrong = words.find((word) => !/^\d+$/.test(word) || +word < 1 || +word > MAX_CUSTOM);
  let problem = "";
  if (wrong) problem = `“${wrong}” is not a whole number from 1 to ${MAX_CUSTOM}.`;
  else if (words.length < 2) problem = "Write at least 2 numbers.";
  else if (words.length > MAX_CUSTOM) problem = `Write at most ${MAX_CUSTOM} numbers.`;
  return { values: words.map(Number), problem };
}

/** While the text has a problem, the drawing belongs to an older sequence. */
function markProblem(problem) {
  $("custom").setAttribute("aria-invalid", Boolean(problem));
  $("explore").classList.toggle("stale", Boolean(problem));
}

function requestCustom() {
  const { values, problem } = readCustom();
  markProblem(problem);
  if (problem) {
    python.forget();
    tell(problem, true);
  } else {
    ask("check", values);
  }
}

/** Without exponents, api.py chooses them. */
function requestField(m = null, w = null) {
  const [p, r] = FIELDS[$("q").value];
  markProblem("");
  ask("construct", checked("kind"), p, r, m, w);
}

function write(values) {
  $("custom").value = values.join(" ");
  requestCustom();
}

function startChallenge() {
  $("challenge").textContent = challenge().text;
  $("restart").hidden = !challenge().start;
  if (challenge().start) write(challenge().start);
  else requestCustom();
}

/** Change a value of the visitor's sequence, or add one after the last. */
function editValue(column, row) {
  const { values, problem } = readCustom();
  if (problem) {
    requestCustom(); // explain it instead of losing what is written
    return;
  }
  if (column > MAX_CUSTOM) return;
  values[Math.min(column - 1, values.length)] = row;
  write(values);
}

function power(p, r) {
  return r === 1 ? `${p}` : `${p ** r} = ${p}${"⁰¹²³⁴⁵"[r]}`;
}

FIELDS.forEach(([p, r], i) => $("q").add(new Option(power(p, r), i)));
$("controls").addEventListener("submit", (event) => {
  event.preventDefault();
  if (checked("kind") === "custom") requestCustom();
});
$("controls").addEventListener("change", ({ target }) => {
  if (target.name === "kind") {
    const custom = target.value === "custom";
    $("field-options").hidden = custom;
    $("custom-options").hidden = $("task").hidden = !custom;
    $("board-title").textContent = custom ? "Click a square to change a value" : "Drag the circles";
    $("w-label").hidden = target.value === "bose";
    if (custom) {
      startChallenge();
      goToDots();
    } else requestField(Number($("m").value), Number($("w").value));
  } else if (target.name === "challenge") {
    startChallenge();
    goToDots();
  } else if (target.id === "custom") {
    // Wait for Enter or a button: an answer now could move the button being pressed.
  } else if (target.id === "q") requestField();
  else requestField(Number($("m").value), Number($("w").value));
});
$("remove").addEventListener("click", () => write(readWords().slice(0, -1)));
$("restart").addEventListener("click", startChallenge);
for (const input of document.querySelectorAll("input[name=view]")) {
  input.addEventListener("change", () => {
    const solid = input.value === "solid";
    map.setSolid(solid);
    $("turn").hidden = !solid;
    if (data) drawLegend();
  });
}
$("turn-left").addEventListener("click", () => map.turnBy(-0.3));
$("turn-right").addEventListener("click", () => map.turnBy(0.3));
$("center").addEventListener("click", () => data && moveCopy({ u: 0, v: 0 }));

/* ---------- Showing a sequence ---------- */

const height = () => Math.max(...data.sequence);
const coincidences = (u, v) => data.surface[u + height() - 1][v + data.sequence.length - 1];

function fillSelect(select, values, selected) {
  select.replaceChildren(...values.map((value) => new Option(value, value)));
  select.value = selected;
}

function show(value) {
  data = value;
  const custom = data.kind === "custom";
  if (custom) {
    $("answer").textContent = challenge().answer(data);
  } else {
    $("q").value = FIELDS.findIndex(([p, r]) => p === data.p && r === data.r);
    fillSelect($("m"), data.alphas, data.m);
    fillSelect($("w"), data.betas, data.w);
  }
  $("verdict").textContent = data.sonar
    ? "This is a sonar sequence."
    : "This is not a sonar sequence.";
  $("reason").textContent = explain();
  $("sequence").textContent = data.sequence.join(", ");
  // Without a fixed number of rows, always offer one more than those in use.
  board.draw(data, custom ? (challenge().rows ?? Math.min(height() + 1, MAX_CUSTOM)) : 1);
  drawLegend();
  moveCopy(firstMove());
  transform.show(data);
}

/** Why the sequence is not sonar, or what is special about it. */
function explain() {
  if (!data.sonar) {
    const s = data.sequence;
    const [i, j, , k] = data.parallelogram;
    const change = s[j] - s[i];
    const by = change > 0 ? `+${change}` : `${change}`.replace("-", "−");
    const flat = k === j ? " Here the parallelogram is flat: three dots on a line." : "";
    return `From column ${i + 1} to ${j + 1} the value changes by ${by}. From column ${k + 1} to ${k + 1 + j - i} it also changes by ${by}. So one move of the copy meets more than one dot.${flat}`;
  }
  if (data.kind === "custom") return "";
  return `It is also sonar modulo ${data.modulus}: even counting in a circle, like a clock with ${data.modulus} hours, no difference repeats for the same distance.`;
}

/** An instructive move: a repeated difference or, if there is none, one coincidence. */
function firstMove() {
  const s = data.sequence;
  if (data.parallelogram) {
    const [i, j] = data.parallelogram;
    return { u: s[j] - s[i], v: j - i };
  }
  let best = { u: 0, v: 1 };
  let bestDistance = Infinity;
  for (let u = 1 - height(); u < height(); u++) {
    for (let v = 1; v < s.length; v++) {
      const distance = Math.abs(Math.hypot(u, v) - s.length / 3);
      if (coincidences(u, v) === 1 && distance < bestDistance) {
        best = { u, v };
        bestDistance = distance;
      }
    }
  }
  return best;
}

function drawLegend() {
  const entries = [["--one", "One coincidence"]];
  if (!data.sonar) entries.push(["--magenta", "Two or more"]);
  entries.push(["--ink", "No movement"]);
  const items = entries.map(([name, label]) => {
    const item = document.createElement("li");
    const swatch = document.createElement("span");
    swatch.className = "swatch";
    swatch.style.background = `var(${name})`;
    item.append(swatch, label);
    return item;
  });
  const help = document.createElement("li");
  help.textContent =
    checked("view") === "solid"
      ? "Drag to turn it; the pin marks the copy. Choose Map to pick a move"
      : "Click a square to move the copy there";
  $("map-legend").replaceChildren(...items, help);
}

function moveCopy({ u, v }) {
  const limit = (x, max) => Math.max(-max, Math.min(max, x));
  const move = { u: limit(u, height() - 1), v: limit(v, data.sequence.length - 1) };
  board.place(move);
  map.show(data, move);
  const steps = [];
  if (move.v) steps.push(`${Math.abs(move.v)} ${move.v > 0 ? "right" : "left"}`);
  if (move.u) steps.push(`${Math.abs(move.u)} ${move.u > 0 ? "down" : "up"}`);
  const total = coincidences(move.u, move.v);
  const count = document.createElement("strong");
  count.textContent = `${total} ${total === 1 ? "coincidence" : "coincidences"}`;
  count.classList.toggle("many", total > 1 && steps.length > 0);
  $("readout").replaceChildren(
    steps.length ? `Copy moved ${steps.join(" and ")}: ` : "Copy not moved: ",
    count,
  );
}

/* ---------- Start ---------- */

// A stored example, so there is something to explore while Python loads.
try {
  const example = await (await fetch("example.json")).json();
  if (!data) show(example);
} catch (error) {
  console.error(error);
  if (!asked) requestField();
}
