import { useEffect, useRef, useState } from "react";

const SECTIONS = [
  { id: "organizations", label: "Agencies" },
  { id: "roles", label: "Positions" },
];

function formatClock(seconds) {
  const whole = Math.max(0, Math.ceil(seconds - 1e-6));
  const minutes = Math.floor(whole / 60);
  const rest = whole % 60;
  return `${minutes}:${String(rest).padStart(2, "0")}`;
}

function DecisionClock({ allowed, remaining, busy, onExpire }) {
  const [left, setLeft] = useState(remaining);
  const busyRef = useRef(busy);
  const onExpireRef = useRef(onExpire);
  busyRef.current = busy;
  onExpireRef.current = onExpire;

  useEffect(() => {
    const started = performance.now();
    let fired = false;
    const id = window.setInterval(() => {
      const next = Math.max(0, remaining - (performance.now() - started) / 1000);
      setLeft(next);
      if (next <= 0 && !fired && !busyRef.current) {
        fired = true;
        onExpireRef.current();
      }
    }, 100);
    return () => window.clearInterval(id);
  }, [allowed, remaining]);

  const urgent = left <= Math.max(8, allowed * 0.2);
  const portion = allowed > 0 ? Math.max(0, Math.min(1, left / allowed)) : 0;

  return (
    <>
      <div
        className={urgent ? "timer-bar low" : "timer-bar"}
        role="timer"
        aria-label={`${formatClock(left)} left to stamp this request`}
      >
        <div className="timer-track">
          <div className="timer-fill" style={{ width: `${portion * 100}%` }} />
        </div>
        <span className="timer-readout">{formatClock(left)}</span>
      </div>
      {urgent && <div className="alarm-flash" aria-hidden="true" />}
    </>
  );
}

function RuleFolder({ folder }) {
  const [section, setSection] = useState("organizations");
  const [page, setPage] = useState(null);
  const sheets = folder[section];
  const sheet = page === null ? null : sheets[page];

  function openSection(nextSection) {
    setSection(nextSection);
    setPage(null);
  }

  function turn(delta) {
    if (page === null) {
      if (delta > 0 && sheets.length > 0) {
        setPage(0);
      }
      return;
    }
    const next = page + delta;
    if (next < 0) {
      setPage(null);
      return;
    }
    if (next < sheets.length) {
      setPage(next);
    }
  }

  return (
    <article className="sheet rule-folder">
      <p className="kicker">Rule folder</p>
      <div className="folder-tabs" role="tablist">
        {SECTIONS.map((item) => (
          <button
            key={item.id}
            type="button"
            role="tab"
            aria-selected={section === item.id}
            className={section === item.id ? "folder-tab active" : "folder-tab"}
            onClick={() => openSection(item.id)}
          >
            {item.label}
          </button>
        ))}
      </div>
      <div className="folder-page">
        {sheet === null ? (
          <>
            <p className="kicker tight">Index</p>
            <h2>{section === "organizations" ? "Agencies" : "Positions"}</h2>
            <ol className="folder-index">
              {sheets.map((entry, index) => (
                <li key={entry.name}>
                  <button type="button" onClick={() => setPage(index)}>
                    <span className="index-name">{entry.name}</span>
                  </button>
                </li>
              ))}
            </ol>
          </>
        ) : (
          <>
            <p className="kicker tight">{section === "organizations" ? "Agency" : "Position"}</p>
            <h2>{sheet.name}</h2>
            {sheet.rules.length === 0 ? (
              <p className="empty">No requirement posted.</p>
            ) : (
              <ul className="rules">
                {sheet.rules.map((rule) => (
                  <li key={rule}>{rule}</li>
                ))}
              </ul>
            )}
          </>
        )}
      </div>
      <div className="page-turn">
        <button className="turn-index" type="button" onClick={() => setPage(null)} disabled={page === null}>
          Index
        </button>
        <button type="button" onClick={() => turn(-1)} disabled={page === null}>
          Previous
        </button>
        <button type="button" onClick={() => turn(1)} disabled={page === sheets.length - 1}>
          Next
        </button>
      </div>
    </article>
  );
}

export default function Desk({ game, caseFile, busy, error, onDecide, onLeave }) {
  const requestNumber = Math.min(game.cases_judged_today + 1, game.cases_per_day);
  const folder = caseFile.rule_folder;
  const deciding = useRef(false);

  useEffect(() => {
    if (!busy) {
      deciding.current = false;
    }
  }, [busy, caseFile.sentence]);

  function choose(decision) {
    if (deciding.current || busy) {
      return;
    }
    deciding.current = true;
    onDecide(decision);
  }

  return (
    <>
      <header className="topbar">
        <div>
          <p className="form-code light">Form MD-19 · Day file</p>
          <h1 className="brand">Bureaucrazy</h1>
        </div>
        <ul className="tally">
          <li>
            Day {game.current_day}
          </li>
          <li>
            Request {requestNumber} of {game.cases_per_day}
          </li>
          <li>
            Mistakes {game.mistakes_today} of {game.mistakes_allowed}
          </li>
        </ul>
      </header>
      <main className="desk-frame">
        <DecisionClock
          key={caseFile.sentence}
          allowed={caseFile.timer.seconds_allowed}
          remaining={caseFile.timer.seconds_remaining}
          busy={busy}
          onExpire={() => choose("timeout")}
        />
        <article className="sheet request-sheet">
          <p className="kicker">Request</p>
          <p className="sentence">{caseFile.sentence}</p>
        </article>
        <div className="columns">
          <RuleFolder key={caseFile.sentence} folder={folder} />
          <article className="sheet file-sheet">
            <p className="file-number">{caseFile.applicant.file_number}</p>
            <p className="kicker">Applicant file</p>
            <h2>{caseFile.applicant.full_name}</h2>
            <p className="age">Age {caseFile.applicant.age}</p>
            <h3>Licenses</h3>
            {caseFile.applicant.certifications.length === 0 ? (
              <p className="empty">No licenses on file.</p>
            ) : (
              <ul>
                {caseFile.applicant.certifications.map((name) => (
                  <li key={name}>{name}</li>
                ))}
              </ul>
            )}
            <h3>Assets</h3>
            {caseFile.applicant.assets.length === 0 ? (
              <p className="empty">No assets declared.</p>
            ) : (
              <ul>
                {caseFile.applicant.assets.map((asset) => (
                  <li key={asset.name}>
                    {asset.name}
                    <span className="qty"> × {asset.quantity}</span>
                  </li>
                ))}
              </ul>
            )}
            <h3>Employment</h3>
            {caseFile.applicant.jobs.length === 0 ? (
              <p className="empty">No employment on record.</p>
            ) : (
              <ul className="jobs">
                {caseFile.applicant.jobs.map((job) => (
                  <li key={`${job.organization}-${job.span}`}>
                    <strong>{job.organization}</strong>
                    <span>
                      {job.title} · {job.span}
                    </span>
                  </li>
                ))}
              </ul>
            )}
          </article>
        </div>
        <div className="stamp-row">
          <button
            className="stamp approve"
            type="button"
            disabled={busy}
            onClick={() => choose("approve")}
          >
            Approve
          </button>
          <button
            className="stamp deny"
            type="button"
            disabled={busy}
            onClick={() => choose("deny")}
          >
            Deny
          </button>
          <button
            className="dev-pass"
            type="button"
            disabled={busy}
            onClick={() => choose("developer")}
          >
            Dev: correct
          </button>
        </div>
        {error && <p className="error on-desk">{error}</p>}
        <button className="text-button on-desk" type="button" onClick={onLeave}>
          Return to the lobby
        </button>
      </main>
    </>
  );
}
