import React, { useState, useEffect, useRef } from "react";
import { createRoot } from "react-dom/client";
import {
  Layers,
  FileUp,
  ArrowRight,
  Download,
  ShieldCheck,
  RotateCcw,
  Check,
  ChevronRight,
  Target,
  Search,
  BookOpen,
  BarChart3,
  X,
  Sparkles,
} from "lucide-react";
import "./style.css";

const cap = (s) => s.charAt(0).toUpperCase() + s.slice(1);
async function api(path, data) {
  const file = data instanceof FormData;
  const res = await fetch(
    "/api/" + path,
    data
      ? {
          method: "POST",
          headers: file ? {} : { "Content-Type": "application/json" },
          body: file ? data : JSON.stringify(data),
        }
      : {},
  );
  if (!res.ok) {
    const error = await res.json().catch(() => ({}));
    throw Error(
      typeof error.detail === "string"
        ? error.detail
        : "Check your input and try again.",
    );
  }
  return path === "report" ? res.blob() : res.json();
}

function RolePicker({ roles, value, choose }) {
  const [query, set] = useState(null);
  const matches =
    query === null
      ? []
      : roles
          .filter((r) =>
            r
              .toLowerCase()
              .includes(
                query.toLowerCase().replace(/^ai /, "artificial intelligence "),
              ),
          )
          .slice(0, 60);
  return (
    <div className="picker">
      <Search size={16} />
      <input
        aria-label="Target occupation"
        value={query ?? cap(value)}
        placeholder="Search occupations"
        onFocus={() => set("")}
        onChange={(e) => set(e.target.value)}
        onBlur={(e) => {
          if (!e.currentTarget.parentElement.contains(e.relatedTarget))
            set(null);
        }}
        onKeyDown={(e) => {
          if (e.key === "Escape") e.target.blur();
          if (e.key === "Enter" && matches.length) {
            choose(matches[0]);
            e.target.blur();
          }
        }}
      />
      {query !== null && (
        <div
          className="list"
          onBlur={(e) => {
            if (!e.currentTarget.parentElement.contains(e.relatedTarget))
              set(null);
          }}
        >
          {!matches.length && <p>No results. Try another term.</p>}
          {matches.map((t) => (
            <button
              key={t}
              onMouseDown={(e) => e.preventDefault()}
              onClick={() => {
                choose(t);
                set(null);
              }}
            >
              {cap(t)}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}

function Result({ r, select, tab, setTab }) {
  const t = r.target;
  const metrics = [
    ["Essential coverage", t.keyword, 40],
    ["TF-IDF similarity", t.tfidf, 20],
    ["Semantic similarity", t.semantic, 40],
  ];
  return (
    <section>
      <div className="hero">
        <div className="ring" style={{ "--angle": t.combined * 3.6 + "deg" }}>
          <div>
            <strong>{t.combined}</strong>
            <small>OUT OF 100</small>
          </div>
        </div>
        <div>
          <small>TARGET MATCH</small>
          <h2>{cap(t.title)}</h2>
          <span>
            {Object.keys(r.found).length} of {r.total} essential skills
            mentioned
          </span>
          <details>
            <summary>How is this calculated?</summary>Weighted sum of the three
            scores below, using unrounded values and a zero floor for semantic
            similarity. This measures CV wording and skill mentions. It cannot
            predict hiring.
          </details>
        </div>
      </div>
      <div className="metrics">
        {metrics.map(([label, val, weight]) => (
          <div key={label}>
            {label}
            <b>
              {val}
              <em>{weight}% weight</em>
            </b>
            <div className="track">
              <div style={{ width: Math.max(0, val) + "%" }} />
            </div>
          </div>
        ))}
      </div>
      <nav>
        {["Skill gaps", "Career matches", "Learning plan"].map((name, i) => {
          const Icon = [Target, BarChart3, BookOpen][i];
          return (
            <button key={i} aria-pressed={tab === i} onClick={() => setTab(i)}>
              <Icon size={17} />
              {name}
            </button>
          );
        })}
      </nav>
      <article>
        {tab === 0 && (
          <>
            <h3>Skills in your CV</h3>
            <div className="tags">
              {r.tools.map((s) => (
                <span key={s}>{s}</span>
              ))}
              {!r.tools.length && "No common technical terms detected."}
            </div>
            <details>
              <summary>
                Review essential skill evidence ({Object.keys(r.found).length})
              </summary>
              {Object.entries(r.found).map(([k, v]) => (
                <div className="line" key={k}>
                  <Check size={15} />
                  {cap(k)} <em>“{v}”</em>
                </div>
              ))}
              {!Object.keys(r.found).length &&
                "No essential skill phrases detected."}
            </details>
            {!!r.extra.length && (
              <details>
                <summary>Other ESCO terms ({r.extra.length})</summary>
                {r.extra.join(" · ")}
              </details>
            )}
            <hr />
            <h3>
              Missing evidence <i>{r.missing.length}</i>
            </h3>
            <p>
              Check these skills before adding them to your CV. A missing phrase
              can also mean you described the skill differently.
            </p>
            <div className="tags amber">
              {r.missing.slice(0, 6).map((s) => (
                <span key={s}>{s}</span>
              ))}
            </div>
            {r.missing.length > 6 && (
              <details>
                <summary>Show {r.missing.length - 6} more</summary>
                {r.missing.slice(6).join(" · ")}
              </details>
            )}
            <details>
              <summary>About this occupation</summary>
              {r.description}
              <p>
                <a href={r.uri} target="_blank" rel="noreferrer">
                  ESCO record ↗
                </a>
              </p>
            </details>
          </>
        )}
        {tab === 1 && (
          <>
            <h3>Highest scoring occupations</h3>
            <p>
              Select a role to explore its essential skills. Seniority and
              qualifications need a separate review.
            </p>
            <div className="scroll">
              <table>
                <thead>
                  <tr>
                    {[
                      "Occupation",
                      "Keywords",
                      "TF-IDF",
                      "Semantic",
                      "Score",
                    ].map((v) => (
                      <th key={v}>{v}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {r.matches.map((m) => (
                    <tr key={m.title}>
                      <td>
                        <button onClick={() => select(m.title)}>
                          {cap(m.title)} <ChevronRight size={14} />
                        </button>
                      </td>
                      {[m.keyword, m.tfidf, m.semantic, m.combined].map(
                        (v, i) => (
                          <td key={i}>{v}</td>
                        ),
                      )}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </>
        )}
        {tab === 2 && (
          <>
            <h3>Practice plan for {t.title}</h3>
            <p>
              Start with gaps shared by the most closely matched occupations.
              Save one piece of evidence each week.
            </p>
            {r.plan.map((s, i) => (
              <div className="week" key={s.skill}>
                <small>WEEK 0{i + 1}</small>
                <h3>{cap(s.skill)}</h3>
                {s.task}
              </div>
            ))}
            {!r.plan.length &&
              "All essential terms detected. Document a project showing your strongest skills."}
          </>
        )}
      </article>
    </section>
  );
}

function App() {
  const [catalog, setCatalog] = useState({ roles: [] }),
    [text, setText] = useState(""),
    [title, setTitle] = useState("data analyst");
  const [result, setResult] = useState(),
    [busy, setBusy] = useState(true),
    [error, setError] = useState(""),
    [tab, setTab] = useState(0);
  const [sample, setSample] = useState(true);
  const file = useRef();
  async function run(job) {
    setBusy(true);
    setError("");
    try {
      await job();
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }
  async function analyze(body) {
    setResult(await api("analyze", body));
    setTab(0);
  }
  function example(c) {
    setSample(true);
    setText(c.example);
    setTitle("data analyst");
    return analyze({ title: "data analyst", text: c.example });
  }
  useEffect(() => {
    run(async () => {
      const c = await api("catalog");
      setCatalog(c);
      await example(c);
    });
  }, []);
  function edit(v) {
    setText(v);
    setSample(false);
    setResult(null);
    setError("");
  }
  function select(v) {
    setTitle(v);
    setResult(null);
    if (text.trim().length >= 20) run(() => analyze({ title: v, text }));
  }
  function upload(f) {
    if (!f) return;
    edit("");
    run(async () => {
      const form = new FormData();
      form.append("file", f);
      edit((await api("extract", form)).text);
    });
  }
  function download() {
    run(async () => {
      const link = document.createElement("a");
      link.href = URL.createObjectURL(await api("report", { title, text }));
      link.download = "skillmatch-report.pdf";
      link.click();
      setTimeout(() => URL.revokeObjectURL(link.href), 30000);
    });
  }
  return (
    <>
      <header>
        <div>
          <b>
            <Layers />
            SkillMatch <span>AI</span>
          </b>
          <small>
            ESCO 1.2.0 &nbsp; / &nbsp;{" "}
            {catalog.roles.length.toLocaleString("en-US")} occupations
          </small>
        </div>
      </header>
      <main>
        <div className="heading">
          <div>
            <h1>Career explorer</h1>
            <p>Compare your CV with the skills behind each occupation.</p>
          </div>
          <button
            className="outline"
            disabled={busy || !result}
            onClick={download}
          >
            <Download size={16} />
            Download PDF
          </button>
        </div>
        {error && (
          <div className="error" role="alert">
            {error}
          </div>
        )}
        <fieldset disabled={busy}>
          <div className="grid">
            <aside>
              <div className="row">
                <h3>Your profile</h3>
                <button
                  className="link"
                  onClick={() => run(() => example(catalog))}
                >
                  <RotateCcw size={14} />
                  Try sample
                </button>
              </div>
              <label>Target occupation</label>
              <RolePicker roles={catalog.roles} value={title} choose={select} />
              <label>CV or résumé</label>
              <input
                ref={file}
                type="file"
                hidden
                accept=".pdf"
                onChange={(e) => {
                  upload(e.target.files[0]);
                  e.target.value = "";
                }}
              />
              <button
                className="upload"
                onClick={() => file.current.click()}
                onDragOver={(e) => e.preventDefault()}
                onDrop={(e) => {
                  e.preventDefault();
                  if (!busy) upload(e.dataTransfer.files[0]);
                }}
              >
                <FileUp />
                <b>Upload or drop a PDF</b>
                <span>Text-based · 5 MB max</span>
              </button>
              <div className="row">
                <label htmlFor="cv">
                  {sample ? "Sample CV" : "Paste or edit text"}
                </label>
                <button
                  className="link"
                  onClick={() => {
                    edit("");
                    document.getElementById("cv").focus();
                  }}
                >
                  <X size={14} />
                  Clear
                </button>
              </div>
              <textarea
                id="cv"
                maxLength={20000}
                value={text}
                placeholder="Paste your experience, skills and projects here…"
                onChange={(e) => edit(e.target.value)}
              />
              <button
                className="primary"
                disabled={!text.trim()}
                onClick={() => run(() => analyze({ title, text }))}
              >
                {busy ? "Working…" : "Analyze CV"}
                <ArrowRight size={18} />
              </button>
              <p className="privacy">
                <ShieldCheck size={17} />
                CVs are processed on this server and discarded after analysis.
              </p>
            </aside>
            {result ? (
              <div className="panel">
                {sample && (
                  <div className="demo">
                    <Sparkles size={14} />
                    Sample analysis · Upload your CV to personalize it
                  </div>
                )}
                <Result r={result} select={select} tab={tab} setTab={setTab} />
              </div>
            ) : (
              <article className="empty">
                <Target size={40} />
                <h2>
                  {busy ? "Preparing your analysis…" : "Ready when you are"}
                </h2>
                Choose a role, add your CV and select Analyze CV.
              </article>
            )}
          </div>
        </fieldset>
        <footer>
          This service uses the ESCO classification of the European Commission. Adapted English v1.2.0.
          &nbsp; / &nbsp; Career exploration only
        </footer>
      </main>
    </>
  );
}
createRoot(document.getElementById("root")).render(<App />);
