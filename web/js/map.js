// The autocorrelation of the sequence: a flat map, or bars in 3D.
import { cssColor } from "./dom.js";

const COLORS = ["--sheet", "--line", "--soft", "--ink", "--one", "--magenta"];

function colorOf(count, u, v) {
  if (count === 0) return "--sheet";
  if (u === 0 && v === 0) return "--ink";
  return count === 1 ? "--one" : "--magenta";
}

/** onPick({u, v}) asks to move the copy to the chosen cell. */
export function createMap(canvas, box, { onPick }) {
  const context = canvas.getContext("2d");
  let surface = null;
  let move = { u: 0, v: 0 };
  let solid = true;
  let turn = 0.35; // angles of the 3D view, in radians
  let tilt = 0.55;
  let drag = null;
  let frame = 0;

  const maxU = () => (surface.length - 1) / 2;
  const maxV = () => (surface[0].length - 1) / 2;

  function resize(width, height) {
    const scale = window.devicePixelRatio || 1;
    canvas.width = Math.round(width);
    canvas.height = Math.round(height);
    canvas.style.width = `${canvas.width / scale}px`;
    canvas.style.height = `${canvas.height / scale}px`;
  }

  function draw() {
    if (!surface) return;
    const scale = window.devicePixelRatio || 1;
    const padding = parseFloat(getComputedStyle(box).paddingLeft);
    const available = (box.clientWidth - 2 * padding) * scale;
    const colors = Object.fromEntries(COLORS.map((name) => [name, cssColor(name)]));
    canvas.classList.toggle("solid", solid);
    canvas.setAttribute(
      "aria-label",
      solid
        ? "Bars in 3D: the height is the number of coincidences of each move."
        : "Map of coincidences: each square is a move of the copy.",
    );
    if (solid) drawSolid(available, scale, colors);
    else drawFlat(available, scale, colors);
  }

  /** Draw once in the next frame, however many times it is asked. */
  function drawSoon() {
    cancelAnimationFrame(frame);
    frame = requestAnimationFrame(draw);
  }

  function drawFlat(available, scale, colors) {
    const rows = surface.length;
    const columns = surface[0].length;
    const cell = Math.max(1, Math.floor((available - 1) / Math.max(rows, columns)));
    const gap = cell > 5 ? 1 : 0; // lines between cells
    resize(columns * cell + gap, rows * cell + gap);
    context.fillStyle = colors["--line"];
    context.fillRect(0, 0, canvas.width, canvas.height);
    surface.forEach((row, a) =>
      row.forEach((count, b) => {
        context.fillStyle = colors[colorOf(count, a - maxU(), b - maxV())];
        context.fillRect(b * cell + gap, a * cell + gap, cell - gap, cell - gap);
      }),
    );
    // Mark the current move: inside large cells, but around small ones.
    const border = Math.max(2 * scale, cell * 0.12);
    const inset = cell > 12 * scale ? border / 2 : -border;
    const side = cell + gap - 2 * inset;
    context.lineWidth = border;
    context.strokeStyle = colors["--ink"];
    context.strokeRect(
      (move.v + maxV()) * cell + inset, (move.u + maxU()) * cell + inset, side, side,
    );
  }

  function drawSolid(available, scale, colors) {
    resize(available, available);
    const peak = surface[maxU()][maxV()];
    const halfU = maxU() + 0.5;
    const halfV = maxV() + 0.5;
    const size = Math.max(halfU, halfV) * 2;
    const unit = (0.7 * size) / peak; // height of one coincidence, in cells
    const zoom = available / (size * 1.5);
    const [cos, sin] = [Math.cos(turn), Math.sin(turn)];
    const [cosTilt, sinTilt] = [Math.cos(tilt), Math.sin(tilt)];
    // Centre the drawing: the tower rises above the floor, which has its own depth.
    const tower = unit * peak * cosTilt;
    const floorDepth = (halfV * Math.abs(sin) + halfU * Math.abs(cos)) * sinTilt;
    const middleY = available / 2 + ((Math.max(tower, floorDepth) - floorDepth) / 2) * zoom;
    const project = (v, u, z) => [
      available / 2 + (v * cos - u * sin) * zoom,
      middleY + ((v * sin + u * cos) * sinTilt - z * cosTilt) * zoom,
    ];
    let outlined = true;
    const polygon = (points, fill, shade = 0) => {
      context.beginPath();
      points.forEach((point) => context.lineTo(...project(...point)));
      context.closePath();
      context.fillStyle = fill;
      context.fill();
      if (shade) {
        context.fillStyle = `rgba(0, 0, 0, ${shade})`;
        context.fill();
      }
      if (outlined) context.stroke();
    };

    context.lineWidth = scale * 0.5;
    context.strokeStyle = colors["--line"];
    const floor = [[-halfV, -halfU, 0], [halfV, -halfU, 0], [halfV, halfU, 0], [-halfV, halfU, 0]];
    polygon(floor, colors["--sheet"]);
    if (size <= 60) {
      context.beginPath();
      for (let v = -halfV; v <= halfV; v++) {
        context.moveTo(...project(v, -halfU, 0));
        context.lineTo(...project(v, halfU, 0));
      }
      for (let u = -halfU; u <= halfU; u++) {
        context.moveTo(...project(-halfV, u, 0));
        context.lineTo(...project(halfV, u, 0));
      }
      context.stroke();
    }

    // The labels go before the bars, so they stay behind them.
    context.fillStyle = colors["--soft"];
    context.font = `${14 * scale}px ${getComputedStyle(document.body).fontFamily}`;
    context.textAlign = "center";
    context.textBaseline = "middle";
    const away = size * 0.07 + 0.6;
    const label = (text, v, u) => {
      // Behind the floor, a label must be higher than the low bars in front of it.
      const z = v * sin + u * cos < 0 ? unit * 1.4 : 0;
      context.fillText(text, ...project(v, u, z));
    };
    label("right", halfV + away, 0);
    label("left", -halfV - away, 0);
    label("down", 0, halfU + away);
    label("up", 0, -halfU - away);

    const bars = [];
    surface.forEach((row, a) =>
      row.forEach((count, b) => {
        const [u, v] = [a - maxU(), b - maxV()];
        const chosen = u === move.u && v === move.v;
        if (count || chosen) bars.push({ u, v, count, chosen, depth: v * sin + u * cos });
      }),
    );
    bars.sort((one, other) => one.depth - other.depth); // the nearest are drawn last
    const wide = 0.42;
    for (const { u, v, count, chosen } of bars) {
      const z = count * unit;
      const [left, right, back, front] = [v - wide, v + wide, u - wide, u + wide];
      const fill = colors[colorOf(count, u, v)];
      context.strokeStyle = colors[chosen ? "--magenta" : "--sheet"];
      context.lineWidth = scale * (chosen ? 2.5 : 0.5);
      outlined = chosen || zoom > 8 * scale; // outlines would hide small bars
      if (count) {
        const sideU = cos > 0 ? front : back; // only the faces towards the viewer
        const sideV = sin > 0 ? right : left;
        polygon([[left, sideU, 0], [right, sideU, 0], [right, sideU, z], [left, sideU, z]], fill, 0.2);
        polygon([[sideV, back, 0], [sideV, front, 0], [sideV, front, z], [sideV, back, z]], fill, 0.4);
      }
      polygon([[left, back, z], [right, back, z], [right, front, z], [left, front, z]], fill);
    }

    // A pin above the current move, which the tower could hide.
    const base = surface[move.u + maxU()][move.v + maxV()] * unit;
    const head = base + size * 0.2;
    context.strokeStyle = context.fillStyle = colors["--magenta"];
    context.lineWidth = scale * 2;
    context.beginPath();
    context.moveTo(...project(move.v, move.u, base));
    context.lineTo(...project(move.v, move.u, head));
    context.stroke();
    context.beginPath();
    context.arc(...project(move.v, move.u, head), scale * 5, 0, 2 * Math.PI);
    context.fill();
  }

  function pick(event) {
    const area = canvas.getBoundingClientRect();
    const row = Math.floor(((event.clientY - area.top) / area.height) * surface.length);
    const column = Math.floor(((event.clientX - area.left) / area.width) * surface[0].length);
    onPick({ u: row - maxU(), v: column - maxV() });
  }

  canvas.addEventListener("pointerdown", (event) => {
    if (!surface || event.button !== 0 || !event.isPrimary) return;
    canvas.setPointerCapture(event.pointerId);
    // A finger may be scrolling the page: wait to see what it does.
    const waiting = event.pointerType === "touch";
    drag = { x: event.clientX, y: event.clientY, turn, tilt, waiting };
    if (!solid && !waiting) pick(event);
  });
  canvas.addEventListener("pointermove", (event) => {
    if (!drag || !event.isPrimary) return;
    if (Math.hypot(event.clientX - drag.x, event.clientY - drag.y) > 10) drag.waiting = false;
    if (drag.waiting) return;
    if (!solid) {
      pick(event);
      return;
    }
    turn = drag.turn - (event.clientX - drag.x) * 0.01;
    tilt = Math.max(0.15, Math.min(1.5, drag.tilt + (event.clientY - drag.y) * 0.01));
    drawSoon();
  });
  canvas.addEventListener("pointerup", (event) => {
    if (drag?.waiting && !solid) pick(event); // a tap
    drag = null;
  });
  canvas.addEventListener("pointercancel", () => (drag = null));
  new ResizeObserver(draw).observe(box);
  matchMedia("(prefers-color-scheme: dark)").addEventListener("change", draw);

  return {
    show(data, next) {
      surface = data.surface;
      move = next;
      draw();
    },
    setSolid(value) {
      solid = value;
      draw();
    },
    /** Turn the 3D view; positive angles go to the right. */
    turnBy(angle) {
      turn -= angle;
      draw();
    },
  };
}
