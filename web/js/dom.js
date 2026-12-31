// Small helpers shared by the other files.
const SVG = "http://www.w3.org/2000/svg";

export const $ = (id) => document.getElementById(id);

export function svgElement(name, attributes, parent) {
  const node = document.createElementNS(SVG, name);
  for (const [key, value] of Object.entries(attributes)) node.setAttribute(key, value);
  parent?.append(node);
  return node;
}

export const cssColor = (name) =>
  getComputedStyle(document.documentElement).getPropertyValue(name).trim();

/** Lines of a grid whose cells are centred on whole numbers, starting at 1. */
export function drawGrid(columns, rows, parent) {
  let d = "";
  for (let i = 0; i <= columns; i++) d += `M${i + 0.5} .5V${rows + 0.5}`;
  for (let j = 0; j <= rows; j++) d += `M.5 ${j + 0.5}H${columns + 0.5}`;
  svgElement("path", { d, class: "grid" }, parent);
}

/** Show a grid in the middle of a square drawing, with a margin around it.
    Very small grids get more margin, so their dots are not huge. */
export function centerGrid(svg, columns, rows, margin) {
  const side = Math.max(9, Math.max(columns, rows) + 2 * margin);
  svg.setAttribute(
    "viewBox",
    `${(columns + 1 - side) / 2} ${(rows + 1 - side) / 2} ${side} ${side}`,
  );
}

/** Points keep a visible size in large grids. */
export const pointZoom = (size) => (size > 20 ? 1.5 : 1);
