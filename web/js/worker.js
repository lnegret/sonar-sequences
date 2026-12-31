// Runs the Python package in the background, so the page never freezes.
const PYODIDE = "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/";
const PACKAGE = new URL("../../src/sonar_sequences/", import.meta.url);
const MODULES = ["__init__", "field", "constructions", "properties", "stb"];

async function readText(url) {
  const response = await fetch(url, { cache: "no-cache" });
  if (!response.ok) throw new Error(`${url} could not be loaded`);
  return response.text();
}

async function start() {
  const { loadPyodide } = await import(`${PYODIDE}pyodide.mjs`);
  const python = await loadPyodide({ indexURL: PYODIDE, packages: ["numpy"] });
  const [api, ...sources] = await Promise.all([
    readText(new URL("../api.py", import.meta.url)),
    ...MODULES.map((name) => readText(new URL(`${name}.py`, PACKAGE))),
  ]);
  python.FS.mkdirTree("/app/sonar_sequences");
  python.FS.writeFile("/app/api.py", api);
  MODULES.forEach((name, i) =>
    python.FS.writeFile(`/app/sonar_sequences/${name}.py`, sources[i]),
  );
  python.runPython("import sys; sys.path.insert(0, '/app')");
  return python.pyimport("api");
}

const ready = start();
ready.then(
  () => postMessage({ type: "ready" }),
  (error) => postMessage({ type: "failed", message: String(error) }),
);

onmessage = async ({ data: { id, name, args } }) => {
  try {
    const api = await ready;
    postMessage({ type: "result", id, value: JSON.parse(api[name](...args)) });
  } catch (error) {
    // The last line of a Python traceback holds the message.
    const message = String(error.message ?? error).trim().split("\n").pop();
    postMessage({ type: "error", id, message });
  }
};
