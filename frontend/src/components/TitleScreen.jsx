export default function TitleScreen({ canResume, busy, error, onStart, onResume }) {
  return (
    <main className="desk-frame title-frame">
      <article className="sheet title-sheet">
        <p className="form-code">Form MD-19 · Rev. B</p>
        <h1>Bureaucrazy</h1>
        <p className="lede">Municipal Employment Desk</p>
        <p>
          A request arrives as one sentence. The rules are posted on the wall. The file is
          whatever the applicant brought. Approve the people who meet every rule. Deny the rest.
          The bureau allows one mistake in a day. Each new day posts one more agency rule and one
          more position rule. Some rules only apply when their condition is true.
          One mistake too many in a day, and the game is lost.
        </p>
        <div className="stamp-row">
          <button className="stamp approve" type="button" onClick={onStart} disabled={busy}>
            Open the desk
          </button>
          {canResume && (
            <button className="text-button" type="button" onClick={onResume} disabled={busy}>
              Resume the open file
            </button>
          )}
        </div>
        {error && <p className="error">{error}</p>}
      </article>
    </main>
  );
}
