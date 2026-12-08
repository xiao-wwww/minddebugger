import React, { useState } from "react";
import { createRoot } from "react-dom/client";
import "./style.css";
import { demoRequest } from "./demo";
const publicDemo = import.meta.env.VITE_CURATED_DEMO === "1";
const offlineEntry = "https://xiao-wwww.github.io/minddebugger/?offline=1";
const liveOrigin = import.meta.env.VITE_PUBLIC_LIVE_ORIGIN as
  | string
  | undefined;

function configuredOrigin() {
  const fallback = "https://minddebugger-live.onrender.com";
  try {
    const url = new URL(liveOrigin || fallback);
    return url.protocol === "https:" && !url.username && !url.password ? url.origin : fallback;
  } catch {
    return fallback;
  }
}
const liveEntry = configuredOrigin();

class ServiceError extends Error {
  constructor(
    message: string,
    readonly status: number,
  ) {
    super(message);
  }
}

type Step = {
  line: number;
  bindings: Record<string, { ref: string } | null>;
  objects: Record<string, (number | { ref: string })[]>;
  stdout: string[];
};
type Workspace = {
  id: string;
  phase: string;
  mode: string;
  provider: string;
  interpretation?: string;
  ai?: {
    operation: string;
    status: string;
    model: string;
    valid?: number;
    useful?: number;
  }[];
  revision: number;
  count: number;
  attempts: number;
  attempt: number;
  events?: {
    id: string;
    after: Record<string, number>;
    before: Record<string, number>;
  }[];
  uncertainty: number;
  gain?: number;
  question?: { id: string; source: string; choices: string[]; origin: string };
  history: { id: string; answer: string; simulated: boolean }[];
  tests: {
    level: number;
    answer: string;
    expected: string;
    passed: boolean;
    attempt: number;
  }[];
  witness?: {
    id: string;
    source: string;
    prediction: string;
    observed: string | null;
    actual: { stdout: string; trace: Step[] };
  };
  posterior?: Record<string, number>;
  hypothesis_names?: Record<string, string>;
  fit?: Record<string, number>;
  result?: string;
  reason?: string;
  rule?: string;
  patch?: string;
  explanation?: string;
  restatement?: string;
  verification?: string;
  candidate_count: number;
};
async function request(path: string, method: string, body?: unknown) {
  if (publicDemo) return demoRequest(path, method, body);
  const headers: Record<string, string> = {
    "X-Session": sessionStorage.getItem("session") || "",
  };
  if (body) headers["Content-Type"] = "application/json";
  const r = await fetch("/api/" + path, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
    signal: AbortSignal.timeout(100000),
  });
  if (!r.ok) {
    const err = await r.json().catch(() => ({}));
    throw new ServiceError(
      typeof err.detail === "string"
        ? err.detail
        : "Request could not be completed.",
      r.status,
    );
  }
  return r.json();
}
function Code({ source, active }: { source: string; active?: number }) {
  return (
    <div className="code" aria-label="Python source">
      {source.split("\n").map((l, i) => (
        <div className={active === i + 1 ? "line current" : "line"} key={i}>
          <small>{i + 1}</small>
          <code>
            {l.split(/(print|append|\d+)/g).map((t, j) => (
              <span
                className={
                  /^\d+$/.test(t)
                    ? "number"
                    : /^(print|append)$/.test(t)
                      ? "fn"
                      : ""
                }
                key={j}
              >
                {t}
              </span>
            ))}
          </code>
        </div>
      ))}
    </div>
  );
}
function ObjectGraph({
  current,
  previous,
}: {
  current: Step;
  previous?: Step;
}) {
  return (
    <div className="object-graph" aria-label="Name and object relationships">
      {Object.entries(current.objects).map(([id, items]) => {
        const edges = Object.entries(current.bindings)
          .filter(([, value]) => value?.ref === id)
          .map(([name]) => name);
        for (const [parent, elements] of Object.entries(current.objects))
          elements.forEach((value, index) => {
            if (typeof value === "object" && value.ref === id)
              edges.push(parent + "[" + index + "]");
          });
        return (
          <div className="object-row" key={id}>
            <div className="incoming">
              {edges.map((name) => (
                <code
                  key={name}
                  className={
                    name in current.bindings &&
                    previous?.bindings[name]?.ref !== id
                      ? "new-edge"
                      : ""
                  }
                >
                  {name}
                </code>
              ))}
            </div>
            <span aria-hidden="true">→</span>
            <div className="object-node">
              <small>{id}</small>
              <code>
                [
                {items
                  .map((x) => (typeof x === "number" ? x : "→ " + x.ref))
                  .join(", ")}
                ]
              </code>
            </div>
          </div>
        );
      })}
      {Object.entries(current.bindings)
        .filter(([, v]) => v === null)
        .map(([k]) => (
          <div className="object-row" key={k}>
            <code>{k}</code>
            <span>→</span>
            <code>None</code>
          </div>
        ))}
    </div>
  );
}

function App() {
  const [s, set] = useState<Workspace | null>(null),
    [mode, setMode] = useState("demo"),
    [desc, describe] = useState(""),
    [err, error] = useState(""),
    [busy, loading] = useState(false),
    [step, stepTo] = useState(0),
    [rule, write] = useState(""),
    [playing, play] = useState(false);
  const [discovery, setDiscovery] = useState("Live service status unchecked.");
  const [probe, checkAgain] = useState(0);
  const publicHost = React.useRef(
    !publicDemo && location.hostname.endsWith(".onrender.com"),
  );
  React.useEffect(() => {
    if (publicDemo) {
      if (probe === 0 && new URLSearchParams(location.search).has("offline")) return;
      let active = true;
      let controller: AbortController;
      let retry: number;
      async function check(index: number) {
        const current = new AbortController();
        controller = current;
        setDiscovery("Checking the live service. A sleeping server may take a minute to wake.");
        const timer = window.setTimeout(() => current.abort(), [4000, 15000, 45000][index]);
        try {
          const response = await fetch(liveEntry + "/api/health", {
            signal: current.signal, credentials: "omit", referrerPolicy: "no-referrer",
          });
          if (!response.ok) throw Error();
          const health = await response.json();
          if (!health.ready || !health.public_live) throw Error();
          if (active) setDiscovery(health.live_configured ? "Live AI is ready." : "Live AI quota or provider is unavailable.");
        } catch {
          if (!active) return;
          if (index < 2) retry = window.setTimeout(() => check(index + 1), 1500);
          else setDiscovery("The service has not responded. Open it directly or try again.");
        } finally {
          window.clearTimeout(timer);
        }
      }
      void check(0);
      return () => { active = false; controller?.abort(); window.clearTimeout(retry); };
    }
    request("health", "GET")
      .then((h) => {
        publicHost.current = h.public_live;
        if (h.public_live && !sessionStorage.getItem("session")) {
          if (h.live_configured) setMode("free");
          else location.replace(offlineEntry);
        }
      })
      .catch(() => {
        if (publicHost.current && !sessionStorage.getItem("session")) location.replace(offlineEntry);
      });
  }, [probe]);
  React.useEffect(() => {
    if (!playing) return;
    const end = (s?.witness?.actual.trace.length ?? 0) - 1;
    if (step >= end || (s?.phase !== "REPAIRING" && s?.phase !== "COMPLETED")) {
      play(false);
      return;
    }
    const timer = window.setTimeout(() => stepTo(step + 1), 1100);
    return () => window.clearTimeout(timer);
  }, [playing, step, s]);
  React.useEffect(() => {
    if (sessionStorage.getItem("session"))
      request("session", "GET")
        .then(set)
        .catch((e) => {
          if (
            publicHost.current &&
            e.status === 404
          ) {
            sessionStorage.removeItem("session");
            location.replace(offlineEntry);
          } else error(e.message);
        });
  }, []);
  React.useEffect(() => {
    if (s?.phase === "REPAIRING") write(s.restatement || "");
  }, [s?.id, s?.phase, s?.restatement]);
  async function run(fn: () => Promise<void>) {
    if (busy) return;
    loading(true);
    error("");
    try {
      await fn();
    } catch (e) {
      if (e instanceof ServiceError && e.status === 429) {
        error(e.message + " Please wait before retrying.");
        return;
      }
      if (publicHost.current &&
          ((e instanceof ServiceError && e.status === 404) ||
          (!sessionStorage.getItem("session") && (e instanceof TypeError ||
            (e as Error).name === "TimeoutError" || (e instanceof ServiceError && e.status >= 500))))) {
        sessionStorage.removeItem("session");
        location.replace(offlineEntry);
        return;
      }
      error(
        (e as Error).name === "TimeoutError"
          ? "The server took too long. Refresh your session before retrying."
          : (e as Error).message,
      );
    } finally {
      loading(false);
    }
  }
  function begin() {
    run(async () => {
      const data = await request("session", "POST", {
        mode,
        scope,
        description: desc,
      });
      sessionStorage.setItem("session", data.token);
      set(data.workspace);
      stepTo(0);
      write("");
    });
  }
  function act(kind: string, value = "") {
    if (s)
      run(async () =>
        set(
          await request("action", "POST", {
            revision: s.revision,
            kind,
            question: s.question?.id || "",
            value,
          }),
        ),
      );
  }
  function reset() {
    run(async () => {
      await request("session", "DELETE");
      sessionStorage.removeItem("session");
      set(null);
    });
  }
  const [scope, scopeTo] = useState("assignment_aliasing");
  const phases = ["Input", "Diagnose", "Debug & repair", "Verify", "Report"];
  const stage = !s
    ? 0
    : ({ DIAGNOSING: 1, REPAIRING: 2, VERIFYING: 3, COMPLETED: 4 }[s.phase] ??
      0);
  const witness = s?.witness,
    trace = witness?.actual.trace[step];
  return (
    <>
      <header>
        <div className="brand">
          <b aria-hidden="true">μD</b> MindDebugger
        </div>
        <span className="sep">/</span> <span>Python workspace</span>
        <i>
          {publicDemo ? "Offline Demo Mode" : (s?.mode ?? mode) === "free"
            ? "Live AI Mode" : (s?.mode ?? mode) === "guided" ? "Native Guided" : "Native Demo"}
        </i>
      </header>
      <nav aria-label="Session progress">
        {phases.map((p, i) => (
          <span
            key={p}
            className={i === stage ? "active" : ""}
            aria-current={i === stage ? "step" : undefined}
          >
            {p}
          </span>
        ))}
      </nav>
      {err && (
        <div role="alert">
          {err}{" "}
          <button
            onClick={() => {
              error("");
              if (s)
                request("session", "GET")
                  .then(set)
                  .catch((e) => error(e.message));
            }}
          >
            Dismiss & refresh
          </button>
          {!publicDemo && (
            <a href={offlineEntry}>
              Open Offline Demo Mode ↗
            </a>
          )}
        </div>
      )}
      <main>
        <aside>
          <label>Session</label>
          <h3>{s ? "Evidence log" : "Entry points"}</h3>
          {!s ? (
            <div role="group" aria-label="Entry mode">
              {[
                ["demo", "Interactive demo"],
                ["guided", "Guided diagnosis"],
                ["free", "Free diagnosis"],
              ]
                .filter(([id]) => !publicDemo || id === "demo")
                .map(([id, title]) => (
                  <button
                    key={id}
                    className={id === mode ? "tab selected" : "tab"}
                    onClick={() => setMode(id)}
                  >
                    {title}
                  </button>
                ))}
            </div>
          ) : (
            <>
              <p className="meta">
                {s.mode} · {s.id.slice(0, 8)}
              </p>
              {s.history.map((e, i) => (
                <div className="record" key={e.id}>
                  <small>
                    Experiment {i + 1}
                    {e.simulated ? " · simulated" : ""}
                  </small>
                  <pre>{e.answer}</pre>
                </div>
              ))}
              {!s.count && <p>Your predictions appear here.</p>}
              {s.phase !== "COMPLETED" && (
                <button disabled={busy} onClick={() => act("stop")}>
                  End attempt
                </button>
              )}
            </>
          )}
        </aside>
        <section>
          <label>Experiment workspace</label>
          {!s ? (
            <>
              <h1>Debug your thinking.</h1>
              <p className="lede">
                Two learners can give the same wrong answer for different
                reasons. Predict a few Python outputs; MindDebugger picks the
                next experiment to tell those rules apart.
              </p>
              {publicDemo && (
                <p>
                  <a className="live-entry" href={liveEntry} rel="noreferrer">
                    Enter Live AI Mode →
                  </a>{" "}
                  <span role="status">{discovery}</span>{" "}
                  <button onClick={() => checkAgain(probe + 1)}>Check live status</button>
                </p>
              )}
              <div className="sheet">
                <h2>
                  {mode === "demo"
                    ? "Assignment & aliasing"
                    : mode === "guided"
                      ? "Guided diagnosis"
                      : "Describe your rule"}
                </h2>
                {mode === "free" ? (
                  <>
                    <p>
                      Live AI sends your description to OpenAI. Leave out
                      personal details.
                    </p>
                    <textarea
                      aria-label="Your understanding"
                      maxLength={1200}
                      value={desc}
                      onChange={(e) => describe(e.target.value)}
                      placeholder="When two names refer to the same list, I think…"
                    />
                    <button
                      onClick={() =>
                        describe(
                          "I think reassigning b after b = a also changes a.",
                        )
                      }
                    >
                      Use an example rule
                    </button>
                  </>
                ) : (
                  <p>
                    {mode === "demo"
                      ? "Answer yourself or use the labeled simulated learner during diagnosis. Transfer tests always use your own predictions."
                      : scope === "list_mutation"
                        ? "Explore append and list addition. Choose the complete output of each program."
                        : "Explore assignment and aliasing in a single Python frame. Choose the complete output of each program."}
                  </p>
                )}
                {mode === "guided" && (
                  <p>
                    <label>
                      Concept{" "}
                      <select
                        value={scope}
                        onChange={(e) => scopeTo(e.target.value)}
                      >
                        <option value="assignment_aliasing">
                          Assignment &amp; aliasing
                        </option>
                        <option value="list_mutation">List mutation</option>
                      </select>
                    </label>
                  </p>
                )}
                {publicDemo && (
                  <p>
                    Public simulation runs in your browser using the same Python
                    diagnosis engine and recorded CPython execution traces.
                    {new URLSearchParams(location.search).has("offline") &&
                      " The live service is unavailable. Start a fresh offline session here."}
                  </p>
                )}
                <button
                  className="primary"
                  disabled={busy || (mode === "free" && !desc.trim())}
                  onClick={begin}
                >
                  {busy ? "Preparing experiments…" : "Start session →"}
                </button>
              </div>
            </>
          ) : s.question ? (
            <>
              <h1>{stage === 3 ? "Transfer test" : "Predict the output"}</h1>
              <p className="meta">
                {stage === 3
                  ? "Fresh exercise " +
                    (s.tests.filter((t) => t.attempt === s.attempts).length +
                      1) +
                    " of 3"
                  : "Question " + (s.count + 1) + " of 8"}
              </p>
              <p className="meta">{s.question.origin}</p>
              <Code source={s.question.source} />
              <h3>What does this program print?</h3>
              <div className="choices">
                {s.question.choices.map((c) => (
                  <button
                    key={c}
                    disabled={busy}
                    onClick={() => act("answer", c)}
                  >
                    <code>{c}</code>
                  </button>
                ))}
              </div>
              {s.mode === "demo" && stage === 1 && (
                <button
                  className="simulate"
                  disabled={busy}
                  onClick={() => act("simulate")}
                >
                  Use simulated prediction
                </button>
              )}
            </>
          ) : (
            <>
              <h1>
                {stage === 2 ? "Inspect the mismatch" : "Mind Debug Report"}
              </h1>
              <p className="status">
                {s.result === "CONFIRMED"
                  ? "Evidence supports this hypothesis"
                  : s.result?.replaceAll("_", " ")}
              </p>
              <p>{s.reason}</p>
              {s.mode === "free" && (
                <>
                  {s.interpretation && (
                    <p>
                      <strong>OpenAI interpreted your rule</strong>
                      <br />
                      {s.interpretation}
                    </p>
                  )}
                  {s.provider.includes("curated repair") && (
                    <p role="status">
                      Live repair was unavailable. This correction comes from
                      the verified rule library.
                    </p>
                  )}
                  <details>
                    <summary>AI contributions in this session</summary>
                    {(s.ai || []).map((event, i) => (
                      <p key={i}>
                        <strong>
                          {{
                            understand: "English interpretation",
                            compose_v2: "Composed experiments",
                            generate: "Template experiments",
                            explain: "Targeted repair",
                          }[event.operation] || event.operation}
                        </strong>
                        {" · "}
                        {event.status === "ok"
                          ? "Completed"
                          : "Unavailable"} · {event.model}
                        {event.useful !== undefined && (
                          <>
                            <br />
                            {event.valid} validated · {event.useful} admitted
                          </>
                        )}
                      </p>
                    ))}
                    <p>{s.provider}</p>
                  </details>
                </>
              )}
              {witness && (
                <>
                  <h2>Compact reproduction</h2>
                  <Code source={witness.source} active={trace?.line} />
                  <div className="compare">
                    <div>
                      <label>Observed prediction</label>
                      <pre>{witness.observed ?? "New witness"}</pre>
                    </div>
                    <div>
                      <label>Python output</label>
                      <pre>{witness.actual.stdout}</pre>
                    </div>
                  </div>
                  <div className="rule-diff">
                    <div>
                      <label>Rule supported by your answers</label>
                      <p>{s.rule}</p>
                    </div>
                    <div>
                      <label>Corrected Python rule</label>
                      <p>{s.patch}</p>
                    </div>
                  </div>
                  {s.explanation && <p>{s.explanation}</p>}
                </>
              )}
              {stage === 2 && (
                <>
                  <textarea
                    aria-label="Restate the corrected rule"
                    placeholder="Restate the rule in your own words"
                    value={rule}
                    maxLength={1200}
                    onChange={(e) => write(e.target.value)}
                  />
                  <button
                    className="primary"
                    disabled={busy}
                    onClick={() => act("repair", rule)}
                  >
                    Start transfer tests →
                  </button>
                </>
              )}
              {stage === 4 && (
                <>
                  <h3>
                    {s.result === "CONFIRMED"
                      ? s.verification
                      : "Evidence summary"}
                  </h3>
                  {s.tests.map((t, i) => (
                    <p key={i}>
                      Attempt {t.attempt} · Level {t.level} ·{" "}
                      {t.passed ? "Passed" : "Needs practice"}
                      <br />
                      <code>Expected {t.expected}</code>
                    </p>
                  ))}
                  <p>
                    Results describe this session and the supported model
                    family. Long-term learning has not been measured.
                  </p>
                  <details>
                    <summary>Inspect session evidence</summary>
                    <pre className="json">{JSON.stringify(s, null, 2)}</pre>
                  </details>
                  {s.attempt === 1 && (
                    <button
                      disabled={busy}
                      onClick={() => {
                        stepTo(0);
                        write("");
                        act("restart");
                      }}
                    >
                      Start fresh diagnosis
                    </button>
                  )}
                  {s.result === "CONFIRMED" &&
                    s.attempts < 2 &&
                    s.verification !== "Verified in Session" && (
                      <button
                        disabled={busy}
                        onClick={() => act("retry")}
                      >
                        Retry transfer tests
                      </button>
                    )}
                  <button disabled={busy} onClick={reset}>
                    Delete session & start again
                  </button>
                </>
              )}
            </>
          )}
        </section>
        <aside className="diagnostics">
          <label>Diagnostics</label>
          {!s ? (
            <>
              <h3>Tested scope</h3>
              <p>
                List assignment, shared references, rebinding, slices, append
                and concatenation.
              </p>
              <h3>Execution</h3>
              <p>
                {publicDemo
                  ? "This browser replays traces recorded by CPython."
                  : "Programs run in a restricted CPython worker."}{" "}
                Object identities become visible after diagnosis.
              </p>
            </>
          ) : (
            <>
              <h3>Uncertainty</h3>
              <strong className="metric">
                {s.uncertainty.toFixed(2)} <small>bits</small>
              </strong>
              <p>
                {s.candidate_count} candidate rules · {s.count}/8 questions
              </p>
              {s.gain !== undefined && (
                <p>
                  Expected information gain <b>{s.gain.toFixed(3)} bits</b>
                </p>
              )}
              {s.posterior && (
                <>
                  <h3>Model-conditioned belief</h3>
                  {Object.entries(s.posterior)
                    .sort((a, b) => b[1] - a[1])
                    .map(([m, p], index) => {
                      const previous = s.events?.at(-1)?.before[m];
                      const delta =
                        previous === undefined
                          ? undefined
                          : (p - previous) * 100;
                      return (
                        <div
                          className={
                            "hypothesis" + (index === 0 ? " leading" : "")
                          }
                          key={m}
                        >
                          <small>
                            {m} · {s.hypothesis_names?.[m] || "Candidate rule"}
                          </small>
                          <div className="belief">
                            <meter
                              aria-label={m + " probability"}
                              value={p}
                              min={0}
                              max={1}
                            />
                            <b>{(p * 100).toFixed(1)}%</b>
                            {delta !== undefined && Math.abs(delta) >= 0.05 && (
                              <small title="Percentage-point change after the latest answer">
                                {delta > 0 ? "+" : ""}
                                {delta.toFixed(1)} pp
                              </small>
                            )}
                          </div>
                        </div>
                      );
                    })}
                </>
              )}
              {trace && stage !== 3 && (
                <>
                  <h3>Object trace</h3>
                  <p>
                    Step {step + 1} of {witness!.actual.trace.length} · after
                    line {trace.line}
                  </p>
                  <ObjectGraph
                    current={trace}
                    previous={witness!.actual.trace[step - 1]}
                  />
                  <div className="controls">
                    <button
                      aria-pressed={playing}
                      onClick={() => {
                        if (step + 1 === witness!.actual.trace.length)
                          stepTo(0);
                        play(!playing);
                      }}
                    >
                      {playing ? "Pause" : "Play trace"}
                    </button>
                    <button
                      disabled={step === 0}
                      onClick={() => stepTo(step - 1)}
                    >
                      Previous
                    </button>
                    <button
                      disabled={step + 1 >= witness!.actual.trace.length}
                      onClick={() => stepTo(step + 1)}
                    >
                      Next
                    </button>
                  </div>
                </>
              )}
              {stage === 4 && s.events && s.events.length > 0 && (
                <details open>
                  <summary>Belief history</summary>
                  <div className="history">
                    <table>
                      <caption>Posterior after each answer (%)</caption>
                      <thead>
                        <tr>
                          <th>Rule</th>
                          {s.events.map((_, i) => (
                            <th key={i}>Q{i + 1}</th>
                          ))}
                        </tr>
                      </thead>
                      <tbody>
                        {Object.keys(s.events[0].after).map((m) => (
                          <tr key={m}>
                            <th>{m}</th>
                            {s.events!.map((e, i) => (
                              <td key={i}>{(100 * e.after[m]).toFixed(0)}</td>
                            ))}
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </details>
              )}
            </>
          )}
        </aside>
      </main>
      <footer>
        <span>{busy ? "Working…" : s?.phase.toLowerCase() || "Ready"}</span>
        <a href="https://xiao-wwww.github.io/minddebugger/walkthrough.webm">
          Watch v0.2.0 Live AI recording ↗
        </a>
        <a href="https://github.com/xiao-wwww/minddebugger/blob/main/docs/BENCHMARK.md">
          Synthetic benchmark ↗
        </a>
      </footer>
    </>
  );
}
createRoot(document.getElementById("root")!).render(<App />);
