import { useEffect, useState } from "react";
import { decide, getCase, getGame, history, startGame } from "./api";
import Desk from "./components/Desk";
import TitleScreen from "./components/TitleScreen";
import Verdict from "./components/Verdict";

const STORAGE_KEY = "bureaucrazy.gameId";

export default function App() {
  const [screen, setScreen] = useState("loading");
  const [game, setGame] = useState(null);
  const [caseFile, setCaseFile] = useState(null);
  const [verdict, setVerdict] = useState(null);
  const [dayLog, setDayLog] = useState([]);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    const saved = localStorage.getItem(STORAGE_KEY);
    if (!saved) {
      setScreen("title");
      return;
    }
    getGame(saved)
      .then(async (loaded) => {
        setGame(loaded);
        if (loaded.status !== "active") {
          setScreen("title");
          return;
        }
        const openCase = await getCase(loaded.game_id);
        setCaseFile(openCase);
        setScreen("desk");
      })
      .catch(() => {
        localStorage.removeItem(STORAGE_KEY);
        setGame(null);
        setScreen("title");
      });
  }, []);

  async function openDesk() {
    setBusy(true);
    setError("");
    try {
      const created = await startGame();
      localStorage.setItem(STORAGE_KEY, String(created.game_id));
      const openCase = await getCase(created.game_id);
      setGame(created);
      setCaseFile(openCase);
      setVerdict(null);
      setDayLog([]);
      setScreen("desk");
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  async function resume() {
    if (!game || game.status !== "active") {
      return;
    }
    setBusy(true);
    setError("");
    try {
      const openCase = await getCase(game.game_id);
      setCaseFile(openCase);
      setScreen("desk");
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  async function judge(decision) {
    setBusy(true);
    setError("");
    try {
      const result = await decide(game.game_id, decision);
      setGame(result.game);
      setVerdict(result);
      if (decision === "developer" && result.game.status === "active") {
        const openCase = await getCase(result.game.game_id);
        setCaseFile(openCase);
        setDayLog([]);
        setScreen("desk");
        return;
      }
      if (result.day_complete) {
        const log = await history(game.game_id);
        setDayLog(log.requests.filter((row) => row.day_number === result.day_number));
      } else {
        setDayLog([]);
      }
      setScreen("verdict");
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  async function continuePlay() {
    if (game.status !== "active") {
      setScreen("title");
      return;
    }
    setBusy(true);
    setError("");
    try {
      const openCase = await getCase(game.game_id);
      setCaseFile(openCase);
      setScreen("desk");
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  function leave() {
    setScreen("title");
    setError("");
  }

  return (
    <div className="office">
      {screen === "loading" && <p className="loading">Pulling the file…</p>}
      {screen === "title" && (
        <TitleScreen
          canResume={game?.status === "active"}
          busy={busy}
          error={error}
          onStart={openDesk}
          onResume={resume}
        />
      )}
      {screen === "desk" && game && caseFile && (
        <Desk
          game={game}
          caseFile={caseFile}
          busy={busy}
          error={error}
          onDecide={judge}
          onLeave={leave}
        />
      )}
      {screen === "verdict" && verdict && (
        <Verdict
          verdict={verdict}
          dayLog={dayLog}
          busy={busy}
          error={error}
          onContinue={continuePlay}
          onLeave={leave}
        />
      )}
    </div>
  );
}
