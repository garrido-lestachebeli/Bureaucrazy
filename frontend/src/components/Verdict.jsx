export default function Verdict({ verdict, dayLog, busy, error, onContinue, onLeave }) {
  const qualified = verdict.actual_outcome === "qualified";
  const status = verdict.game.status;
  let nextLabel = "Next request";
  if (verdict.day_complete && status === "active") {
    nextLabel = "Open the next day";
  }

  return (
    <>
      <header className="topbar">
        <div>
          <p className="form-code light">Form MD-19 · Decision</p>
          <h1 className="brand">Bureaucrazy</h1>
        </div>
        <p className="tally single">Day {verdict.day_number} review</p>
      </header>
      <main className="desk-frame">
        <article className="sheet verdict-sheet">
          <p className={`verdict-mark ${verdict.correct ? "ok" : "bad"}`}>
            {verdict.correct ? "Correct" : "Mistake"}
          </p>
          <p className="kicker">{verdict.applicant_name}</p>
          <p className="sentence small">{verdict.sentence}</p>
          <p>
            {verdict.player_decision === "timeout"
              ? "The clock ran out before a stamp was pressed. That is a mistake."
              : `You ${verdict.player_decision === "approve" ? "approved" : "denied"} this request.`}{" "}
            The applicant was {qualified ? "qualified" : "not qualified"}.
          </p>
          <h2>{qualified ? "Every posted rule was met." : "Where the file fell short"}</h2>
          {verdict.failed_requirements.length === 0 ? null : (
            <ul className="rules">
              {verdict.failed_requirements.map((rule) => (
                <li key={rule}>{rule}</li>
              ))}
            </ul>
          )}
          {verdict.day_complete && (
            <section className="day-close">
              <h2>Day {verdict.day_number} is closed</h2>
              <p>
                Mistakes on the log: {verdict.mistakes_on_day}. Allowed:{" "}
                {verdict.game.mistakes_allowed}.
              </p>
              {status === "lost" && <p>That is over the limit. Turn in your stamp.</p>}
              {status === "won" && (
                <p>Five days on the desk, and the log still fits the rule. The bureau will see you Monday.</p>
              )}
              {status === "active" && (
                <p>Tomorrow the folder gains a new agency rule and a new position rule.</p>
              )}
              {dayLog.length > 0 && (
                <ol className="log">
                  {dayLog.map((row) => (
                    <li key={row.request_id}>
                      <span>
                        {row.full_name} — {row.organization_name}, {row.role_title}
                      </span>
                      <span>
                        {row.player_decision === "approve"
                          ? "Approved"
                          : row.player_decision === "deny"
                            ? "Denied"
                            : "Time expired"}{" "}
                        ·{" "}
                        {row.decision_correct ? "Correct" : "Mistake"}
                      </span>
                    </li>
                  ))}
                </ol>
              )}
            </section>
          )}
          <div className="stamp-row">
            {status === "active" ? (
              <button className="stamp approve" type="button" disabled={busy} onClick={onContinue}>
                {nextLabel}
              </button>
            ) : (
              <button className="stamp deny" type="button" onClick={onLeave}>
                {status === "won" ? "Leave the desk" : "Start another week"}
              </button>
            )}
          </div>
          {error && <p className="error">{error}</p>}
        </article>
      </main>
    </>
  );
}
