// The transformation of a Shift sequence into a Bose sequence, step by step.
import { $, centerGrid, drawGrid, pointZoom, svgElement } from "./dom.js";

const DURATION = 1100; // milliseconds of each step

const sleep = (time) => new Promise((resolve) => setTimeout(resolve, time));
const calm = matchMedia("(prefers-reduced-motion: reduce)");

export function createTransform() {
  const [playButton, ...stepButtons] = $("stb-steps").children;
  let stb = null; // the steps, as calculated by api.py
  let modulus = 0;
  let step = 0; // step shown or being reached: 0 Shift, 1 multiplied, 2 added
  let settled = true; // whether the dots have arrived at the step
  let heights = [];
  let circles = [];
  let run = 0; // changes to stop an animation that is no longer wanted

  const sequences = () => [stb.shift, stb.scaled, stb.result];

  function setHeights(values) {
    heights = values;
    circles.forEach((circle, i) => circle.setAttribute("cy", values[i]));
  }

  function note() {
    if (step === 0) return "This is the Shift sequence.";
    if (step === 1) {
      return stb.lam === 1
        ? "Here λ = 1, so multiplying changes nothing."
        : `Every value was multiplied by ${stb.lam}. We keep only the remainder after dividing by ${modulus}, and write ${modulus} instead of 0.`;
    }
    if (!stb.matches) return "The result is not the Bose sequence. Please report this as an error.";
    const movement =
      stb.mu === 0
        ? "Here μ = 0, so nothing moves in this step."
        : `Every dot moved down ${stb.mu}. Those that leave at the bottom come back at the top.`;
    return `${movement} Now every dot is on the Bose sequence, which was calculated separately.`;
  }

  function describe() {
    stepButtons.forEach((button, i) => {
      button.setAttribute("aria-pressed", i === step);
    });
    $("stb-values").textContent = sequences()[step].join(", ");
    $("stb-note").textContent = note();
  }

  /** Move the dots to a step. Returns false if another animation took over. */
  async function animate(next, mine) {
    const start = heights;
    const end = sequences()[next];
    // Adding mu moves all the dots down together, around the edge of the grid.
    const adding = next === 2 && step === 1 && settled;
    step = next;
    settled = false;
    describe();
    if (!calm.matches && start.some((y, i) => y !== end[i])) {
      const begin = performance.now();
      let time = 0;
      while (time < 1) {
        const now = await new Promise(requestAnimationFrame);
        if (mine !== run) return false;
        time = Math.max(0, Math.min(1, (now - begin) / DURATION));
        const part = time * time * (3 - 2 * time);
        setHeights(
          start.map((y, i) =>
            adding ? ((y - 0.5 + stb.mu * part) % modulus) + 0.5 : y + (end[i] - y) * part,
          ),
        );
      }
    }
    setHeights(end);
    settled = true;
    return true;
  }

  async function pause(mine) {
    await sleep(500);
    return mine === run;
  }

  /** Go to a step; the last one always passes through the multiplication. */
  async function goTo(next) {
    const mine = ++run;
    if (next === 2 && !(step === 1 && settled) && !(step === 2 && settled)) {
      if (!(await animate(1, mine)) || !(await pause(mine))) return;
    }
    await animate(next, mine);
  }

  async function play() {
    const mine = ++run;
    step = 0;
    settled = true;
    setHeights(stb.shift);
    describe();
    for (const next of [1, 2]) {
      if (!(await pause(mine)) || !(await animate(next, mine))) return;
    }
  }

  /** The operations with the first value, for example "9 × 9 = 81 → 1". */
  function example() {
    const [first, scaled, result] = [stb.shift[0], stb.scaled[0], stb.result[0]];
    const write = (total, rest) => (total === rest ? `${total}` : `${total} → ${rest}`);
    const product = write(stb.lam * first, scaled);
    return `First value: ${stb.lam} × ${first} = ${product}. Then ${scaled} + ${stb.mu} = ${write(scaled + stb.mu, result)}.`;
  }

  function draw() {
    const { lam, mu } = stb;
    const svg = $("stb-board");
    const columns = stb.shift.length;
    const size = Math.max(columns, modulus);
    const zoom = pointZoom(size);
    $("stb-formula").textContent = `B ≡ ${lam}·S + ${mu} (mod ${modulus})`;
    $("stb-example").textContent = example();
    stepButtons[1].textContent = `Multiply: ${lam}·S`;
    stepButtons[2].textContent = `Add: ${lam}·S + ${mu}`;
    svg.replaceChildren();
    centerGrid(svg, columns, modulus, size * 0.06 + 0.5);
    drawGrid(columns, modulus, svg);
    const target = svgElement("g", { class: "target", "stroke-width": 0.1 * zoom }, svg);
    const dots = svgElement("g", { class: "original" }, svg);
    circles = stb.shift.map((value, i) => {
      svgElement("circle", { cx: i + 1, cy: stb.result[i], r: 0.4 * zoom }, target);
      return svgElement("circle", { cx: i + 1, r: 0.27 * zoom }, dots);
    });
    setHeights(stb.shift);
  }

  playButton.addEventListener("click", play);
  stepButtons.forEach((button, i) => button.addEventListener("click", () => goTo(i)));

  return {
    /** Show the section for Shift and Bose sequences and hide it for the visitor's. */
    show(data) {
      run++;
      step = 0;
      settled = true;
      $("stb").hidden = !data.stb;
      if (!data.stb) return;
      stb = data.stb;
      modulus = data.modulus;
      draw();
      describe();
    },
  };
}
