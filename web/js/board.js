// The dots of the sequence, with a copy that can be moved over them.
import { centerGrid, drawGrid, pointZoom, svgElement } from "./dom.js";

const ARROWS = {
  ArrowUp: [-1, 0], ArrowDown: [1, 0], ArrowLeft: [0, -1], ArrowRight: [0, 1],
};

/** onMove({u, v}) asks to move the copy; onEdit(column, row) asks to change a value. */
export function createBoard(svg, { onMove, onEdit }) {
  let sequence = [];
  let editable = false;
  let rows = 0;
  let move = { u: 0, v: 0 };
  let copy, hits, radius;
  let drag = null;

  /** Draw a sequence. When it can be edited, at least minRows rows are offered. */
  function draw(data, minRows = 1) {
    sequence = data.sequence;
    editable = data.kind === "custom";
    const columns = sequence.length;
    rows = Math.max(...sequence, editable ? minRows : 1);
    const size = Math.max(columns, rows);
    const zoom = pointZoom(size);
    radius = 0.4 * zoom;
    svg.replaceChildren();
    svg.classList.toggle("editable", editable);
    centerGrid(svg, columns, rows, Math.ceil(size * 0.3));
    drawGrid(columns, rows, svg);
    if (editable) {
      const place = { x: columns + 0.5, y: 0.5, width: 1, height: rows };
      svgElement("rect", { ...place, class: "new-column" }, svg);
    }
    if (data.parallelogram) {
      const points = data.parallelogram.map((i) => `${i + 1},${sequence[i]}`).join(" ");
      svgElement("polygon", { points, class: "parallelogram" }, svg);
    }
    const original = svgElement("g", { class: "original" }, svg);
    hits = svgElement("g", {}, svg);
    copy = svgElement("g", { class: "copy", "stroke-width": 0.13 * zoom }, svg);
    sequence.forEach((value, i) => {
      svgElement("circle", { cx: i + 1, cy: value, r: 0.27 * zoom }, original);
      svgElement("circle", { cx: i + 1, cy: value, r: radius }, copy);
    });
    if (size <= 14) {
      // Values above the columns, and row numbers on the left.
      const numbers = svgElement("g", { class: "numbers" }, svg);
      const write = (x, y, text) => {
        svgElement("text", { x, y }, numbers).textContent = text;
      };
      sequence.forEach((value, i) => write(i + 1, 0, value));
      for (let row = 1; row <= rows; row++) write(0, row, row);
    }
  }

  function place(next) {
    move = next;
    copy.style.transform = `translate(${move.v}px, ${move.u}px)`;
    const meeting = [];
    sequence.forEach((value, i) => {
      if (sequence[i + move.v] === value + move.u) {
        meeting.push({ cx: i + 1 + move.v, cy: value + move.u, r: radius });
      }
    });
    const moved = move.u !== 0 || move.v !== 0;
    const name = moved && meeting.length > 1 ? "hit many" : "hit";
    hits.replaceChildren();
    for (const circle of meeting) svgElement("circle", { ...circle, class: name }, hits);
  }

  function toGrid(event) {
    const point = new DOMPoint(event.clientX, event.clientY);
    return point.matrixTransform(svg.getScreenCTM().inverse());
  }

  svg.addEventListener("pointerdown", (event) => {
    if (!sequence.length || event.button !== 0 || !event.isPrimary) return;
    svg.setPointerCapture(event.pointerId);
    drag = { start: toGrid(event), x: event.clientX, y: event.clientY, move, moved: false };
  });
  svg.addEventListener("pointermove", (event) => {
    if (!drag || !event.isPrimary) return;
    // Small movements of the hand are still a click.
    const tolerance = event.pointerType === "touch" ? 10 : 6;
    if (Math.hypot(event.clientX - drag.x, event.clientY - drag.y) > tolerance) drag.moved = true;
    if (!drag.moved) return;
    const point = toGrid(event);
    const next = {
      u: drag.move.u + Math.round(point.y - drag.start.y),
      v: drag.move.v + Math.round(point.x - drag.start.x),
    };
    if (next.u !== move.u || next.v !== move.v) onMove(next);
  });
  svg.addEventListener("pointerup", (event) => {
    if (!drag || !event.isPrimary) return;
    // A click, without moving the copy, edits the sequence.
    if (!drag.moved && editable) {
      const column = Math.round(drag.start.x);
      const row = Math.round(drag.start.y);
      if (column >= 1 && column <= sequence.length + 1 && row >= 1 && row <= rows) {
        onEdit(column, row);
      }
    }
    drag = null;
  });
  svg.addEventListener("pointercancel", () => (drag = null));
  svg.addEventListener("keydown", (event) => {
    const step = ARROWS[event.key];
    if (!step || !sequence.length || event.altKey || event.ctrlKey || event.metaKey) return;
    event.preventDefault();
    onMove({ u: move.u + step[0], v: move.v + step[1] });
  });

  return { draw, place };
}
