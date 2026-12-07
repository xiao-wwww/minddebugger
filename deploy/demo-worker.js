/* Load the same Python session controller used by the API inside a dedicated worker. */
const runtime = new URL("./runtime/", self.location.href).href;
importScripts(runtime + "pyodide.js");
const ready = (async () => {
  const python = await loadPyodide({indexURL: runtime});
  python.FS.mkdirTree("/home/pyodide/backend");
  for (const name of ["__init__", "program", "engine", "session", "demo", "experiments"]) {
    const file = name + (name === "experiments" ? ".json" : ".py");
    const response = await fetch(runtime + file);
    if (!response.ok) throw Error("Demo asset unavailable");
    const dest = name === "experiments" ? "/" : name === "demo" ? "/home/pyodide/" : "/home/pyodide/backend/";
    python.FS.writeFile(dest + file, await response.text());
  }
  python.runPython("from demo import dispatch; import json");
  return python;
})();
onmessage = async ({data}) => {
  try {
    const python = await ready;
    python.globals.set("request_json", JSON.stringify(data.args));
    const result = JSON.parse(python.runPython("dispatch(*json.loads(request_json))"));
    postMessage({id:data.id,result});
  } catch {
    postMessage({id:data.id,error:"The curated demo could not load or this action expired. Refresh to retry."});
  }
};
