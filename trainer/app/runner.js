/* Runs student Python off the main thread, so a runaway loop can be stopped
   without freezing the app. Each run gets a fresh namespace. */
importScripts("pyodide/stdlib.js");
const nativeFetch = self.fetch.bind(self);
self.fetch = (u, o) => {
  if (String(u).includes("python_stdlib.zip") && self.__STDLIB_B64) {
    const b = atob(self.__STDLIB_B64), a = new Uint8Array(b.length);
    for (let i = 0; i < b.length; i++) a[i] = b.charCodeAt(i);
    return Promise.resolve(new Response(a, { status: 200, headers: { "Content-Type": "application/zip" } }));
  }
  return nativeFetch(u, o);
};
importScripts("pyodide/pyodide.js");

const ready = loadPyodide({ indexURL: new URL("pyodide/", self.location.href).href }).then(
  py => { postMessage({ type: "ready" }); return py; },
  err => { postMessage({ type: "fatal", error: String((err && err.message) || err) }); throw err; }
);

self.onmessage = async e => {
  const m = e.data;
  if (!m || m.type !== "run") return;
  let py;
  try { py = await ready; } catch (err) { postMessage({ type: "done", id: m.id, ok: false, error: "Python failed to start" }); return; }
  py.setStdout({ batched: t => postMessage({ type: "out", id: m.id, text: t + "\n" }) });
  py.setStderr({ batched: t => postMessage({ type: "err", id: m.id, text: t + "\n" }) });
  const g = py.globals.get("dict")();
  g.set("__name__", "__main__");
  let ok = true, error = "";
  try {
    await py.runPythonAsync(m.code, { globals: g });
  } catch (err) {
    ok = false;
    error = String((err && err.message) || err);
  }
  try { py.runPython("import sys\nsys.stdout.flush()\nsys.stderr.flush()"); } catch (_) {}
  g.destroy();
  postMessage({ type: "done", id: m.id, ok, error });
};
