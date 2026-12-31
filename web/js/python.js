// Sends questions to the Python package, which runs in worker.js.

/**
 * onStatus receives "ready" or "failed"; onResult and onError answer only the
 * latest question, so a slow old answer never replaces a newer one.
 */
export function startPython({ onStatus, onResult, onError }) {
  const worker = new Worker(new URL("worker.js", import.meta.url), { type: "module" });
  let lastQuestion = 0;
  const python = { status: "loading" };

  function setStatus(status) {
    python.status = status;
    onStatus(status);
  }

  worker.onerror = () => setStatus("failed");
  worker.onmessage = ({ data: reply }) => {
    if (reply.type === "ready") setStatus("ready");
    if (reply.type === "failed") {
      console.error(reply.message);
      setStatus("failed");
    }
    if (reply.id !== lastQuestion) return;
    if (reply.type === "result") onResult(reply.value);
    if (reply.type === "error") onError(reply.message);
  };

  /** Call a function of api.py. */
  python.ask = (name, ...args) => worker.postMessage({ id: ++lastQuestion, name, args });
  /** Ignore the answer to the latest question. */
  python.forget = () => lastQuestion++;
  return python;
}
