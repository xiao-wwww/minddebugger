let worker: Worker | undefined;
let serial = 0;
const pending = new Map<
  number,
  { resolve: (r: unknown) => void; reject: (e: Error) => void }
>();
export function demoRequest(
  path: string,
  method: string,
  body: unknown,
): Promise<any> {
  if (!worker) {
    worker = new Worker(new URL("demo-worker.js", document.baseURI));
    worker.onmessage = ({ data }) => {
      const callback = pending.get(data.id);
      if (!callback) return;
      pending.delete(data.id);
      if (data.error) callback.reject(new Error(data.error));
      else {
        if (data.result.state)
          sessionStorage.setItem(
            "demo-state",
            JSON.stringify(data.result.state),
          );
        else sessionStorage.removeItem("demo-state");
        callback.resolve(data.result.data);
      }
    };
    worker.onerror = () => {
      for (const c of pending.values())
        c.reject(
          new Error("Browser demo runtime unavailable. Reload to retry."),
        );
      pending.clear();
      worker?.terminate();
      worker = undefined;
    };
  }
  const id = ++serial;
  const args = [
    path,
    method,
    body || {},
    JSON.parse(sessionStorage.getItem("demo-state") || "null"),
  ];
  return new Promise((resolve, reject) => {
    pending.set(id, { resolve, reject });
    worker!.postMessage({ id, args });
  });
}
