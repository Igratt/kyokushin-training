import { useCallback, useEffect, useMemo, useRef, useState, type ReactElement } from 'react';
import { App as CapacitorApp } from '@capacitor/app';
import type { GuidedList, Program, Session, Settings, WorkoutRecord } from './types';
import { DEFAULT_PROGRAM_ID, allPrograms, exerciseKey, findProgram } from './data/programs';
import { isNative, restTimer, saveJsonFile } from './native';
import { mergeHistory, storage, upsertRecord } from './storage';
import { createSession, lastPerformance, lastWeights, migrateSession, reduce, restTimerText, stretchTimerText, toRecord, workTimerText, type Action } from './workout/engine';
import { primeAudio } from './hooks';
import type { RestTimerOptions } from './native';
import Stretch from './screens/Stretch';
import Home from './screens/Home';
import Preview from './screens/Preview';
import Active from './screens/Active';
import Complete from './screens/Complete';
import History from './screens/History';
import SettingsScreen from './screens/Settings';
import WeightDialog from './screens/WeightDialog';

type View =
  | { name: 'home' }
  | { name: 'preview'; dayId: string }
  | { name: 'active' }
  | { name: 'complete' }
  | { name: 'history' }
  | { name: 'historyDetail'; id: string }
  | { name: 'settings' }
  | { name: 'stretch'; list: GuidedList };

export default function App() {
  const [imported, setImported] = useState<Program[]>(() => storage.loadPrograms());
  const programs = useMemo(() => allPrograms(imported), [imported]);
  const [session, setSession] = useState<Session | null>(() => migrateSession(storage.loadSession(), allPrograms(storage.loadPrograms())));
  const [history, setHistory] = useState<WorkoutRecord[]>(() => storage.loadHistory());
  const [restOverrides, setRestOverrides] = useState<Record<string, number>>(() => storage.loadRestOverrides());
  const [settings, setSettings] = useState<Settings>(() => storage.loadSettings());
  const [view, setView] = useState<View>({ name: 'home' });
  const [toast, setToast] = useState<string | null>(null);
  const program = findProgram(programs, settings.programId);

  // Everything that matters survives a refresh, a closed app or a dead battery.
  useEffect(() => {
    storage.saveSession(session);
  }, [session]);
  useEffect(() => {
    storage.saveHistory(history);
  }, [history]);
  useEffect(() => {
    storage.saveRestOverrides(restOverrides);
  }, [restOverrides]);
  useEffect(() => {
    storage.saveSettings(settings);
  }, [settings]);
  useEffect(() => {
    storage.savePrograms(imported);
  }, [imported]);
  useEffect(() => {
    if (!toast) return;
    const id = window.setTimeout(() => setToast(null), 2600);
    return () => window.clearTimeout(id);
  }, [toast]);

  // Each set goes straight into the history, so a workout is never lost by closing the app,
  // skipping the summary or starting another day.
  useEffect(() => {
    if (!session) return;
    const rec = toRecord(session);
    setHistory((h) => (rec.totalSetsDone > 0 ? upsertRecord(h, rec) : h.some((r) => r.id === rec.id) ? h.filter((r) => r.id !== rec.id) : h));
  }, [session]);

  const dispatch = useCallback((a: Action) => {
    setSession((s) => (s ? reduce(s, a) : s));
  }, []);
  const suggested = useMemo(() => lastWeights(history, session?.id), [history, session?.id]);
  const lastPerf = useMemo(() => lastPerformance(history, session?.id), [history, session?.id]);

  // Android app: countdown in the notification shade and an alarm that rings even when the app is hidden,
  // for rests between sets, for the hold of a timed set (plank) and for every stretch hold of the cool-down.
  const timerKey = useRef('boot');
  useEffect(() => {
    const s = session;
    const flags = { sound: settings.sound, vibrate: settings.vibrate };
    let spec: { key: string; opts: RestTimerOptions } | null = null;
    if (s && s.phase === 'RESTING' && s.restEndsAt && s.restTarget && s.restEndsAt > Date.now()) {
      spec = { key: `rest:${s.id}:${s.restEndsAt}`, opts: { endAt: s.restEndsAt, ...restTimerText(s), ...flags, tone: 'rest' } };
    } else if (s && s.phase === 'ACTIVE_SET' && s.work?.phase === 'hold' && s.work.endsAt > Date.now()) {
      spec = { key: `work:${s.id}:${s.exerciseIndex}:${s.work.side}:${s.work.endsAt}`, opts: { endAt: s.work.endsAt, ...workTimerText(s), ...flags, tone: 'short' } };
    } else if (s?.stretch && s.stretch.phase === 'hold' && s.stretch.endsAt > Date.now()) {
      spec = { key: `stretch:${s.id}:${s.stretch.index}:${s.stretch.endsAt}`, opts: { endAt: s.stretch.endsAt, ...stretchTimerText(s), ...flags, tone: 'short' } };
    }
    if (spec) {
      const key = `${spec.key}:${settings.sound}:${settings.vibrate}`;
      if (timerKey.current === key) return;
      timerKey.current = key;
      restTimer.start(spec.opts);
    } else if (timerKey.current !== '') {
      timerKey.current = '';
      restTimer.cancel();
    }
  }, [session, settings.sound, settings.vibrate]);

  // The last set of the last exercise finishes the workout: show the summary.
  useEffect(() => {
    if (session?.phase === 'FINISHED' && view.name === 'active') setView({ name: 'complete' });
  }, [session?.phase, view.name]);
  useEffect(() => {
    if (!session && (view.name === 'active' || view.name === 'complete' || view.name === 'stretch')) setView({ name: 'home' });
  }, [session, view.name]);
  // Warm-up finished or left: on to the workout. Cool-down finished or left: back to the summary.
  useEffect(() => {
    if (view.name === 'stretch' && session && !session.stretch) setView(view.list === 'warmup' ? { name: 'active' } : { name: 'complete' });
  }, [session, view]);

  const startStretch = (list: GuidedList) => {
    primeAudio();
    restTimer.prepare();
    dispatch({ type: 'STRETCH_START', now: Date.now(), list });
    setView({ name: 'stretch', list });
  };

  /** How many times this day of this program was done before: drives the alternation of exercise variants. */
  const rotationFor = (dayId: string) =>
    history.filter((r) => (r.programId ?? DEFAULT_PROGRAM_ID) === program.id && r.dayId === dayId && r.id !== session?.id).length;

  const startWorkout = (dayId: string, choices?: number[]) => {
    const day = program.days.find((d) => d.id === dayId);
    if (!day) return;
    // A workout that is still open gets finished first; its sets are already in the history.
    if (session && session.phase !== 'FINISHED') {
      const rec = toRecord(reduce(session, { type: 'FINISH', now: Date.now() }));
      if (rec.totalSetsDone > 0) setHistory((h) => upsertRecord(h, rec));
    }
    restTimer.prepare();
    setSession(createSession(program, day, { restOverrides, now: Date.now(), choices }));
    setView({ name: 'active' });
  };
  const closeSession = () => {
    setSession(null);
    setView({ name: 'home' });
  };
  const deleteRecord = (id: string) => {
    setHistory((h) => h.filter((r) => r.id !== id));
    if (session?.id === id) setSession(null);
    setToast('Treniruotė ištrinta');
  };
  const setRest = (key: string, seconds: number | null) =>
    setRestOverrides((o) => {
      const next = { ...o };
      if (seconds === null) delete next[key];
      else next[key] = seconds;
      return next;
    });

  const importProgram = (p: Program) => {
    setImported((list) => [...list.filter((x) => x.id !== p.id), p]);
    setSettings((s) => ({ ...s, programId: p.id }));
    setToast(`Programa „${p.programName}“ įkelta ir pasirinkta`);
  };
  const deleteProgram = (id: string) => {
    setImported((list) => list.filter((x) => x.id !== id));
    if (settings.programId === id) setSettings((s) => ({ ...s, programId: undefined }));
    setToast('Programa ištrinta');
  };
  const exportBackup = async () => {
    const data = JSON.stringify(
      { app: 'Kyokushin Training', version: 2, exportedAt: new Date().toISOString(), history, programs: imported, settings, restOverrides },
      null,
      2,
    );
    try {
      await saveJsonFile(`kyokushin-kopija-${new Date().toISOString().slice(0, 10)}.json`, data);
    } catch (e) {
      if (!/cancel/i.test(String((e as Error)?.message))) setToast('Nepavyko sukurti kopijos');
    }
  };
  const importBackup = (raw: unknown): string => {
    const d = raw as { history?: unknown; programs?: unknown };
    if (!d || typeof d !== 'object' || !Array.isArray(d.history)) throw new Error('Tai ne Kyokushin kopijos failas (nėra „history“).');
    const incoming = mergeHistory(d.history as WorkoutRecord[], []);
    setHistory((h) => mergeHistory(h, incoming));
    if (Array.isArray(d.programs)) {
      const ok: Program[] = [];
      for (const p of d.programs) if (p && typeof p === 'object' && Array.isArray((p as Program).days)) ok.push({ ...(p as Program), source: 'imported' });
      if (ok.length) setImported((list) => [...list.filter((x) => !ok.some((o) => o.id === x.id)), ...ok]);
    }
    return `Įkelta treniruočių: ${incoming.length}`;
  };

  // Android back button: one screen back instead of closing the app. A running workout is always saved.
  const live = useRef({ view, session });
  live.current = { view, session };
  useEffect(() => {
    if (!isNative) return;
    const handle = CapacitorApp.addListener('backButton', () => {
      const { view: v, session: s } = live.current;
      if (s?.pendingWeightFor && (v.name === 'active' || v.name === 'complete')) {
        dispatch({ type: 'RESOLVE_WEIGHT', exerciseId: s.pendingWeightFor, value: null });
        return;
      }
      if (v.name === 'home') {
        CapacitorApp.minimizeApp().catch(() => undefined);
        return;
      }
      if (v.name === 'historyDetail') {
        setView({ name: 'history' });
        return;
      }
      if (v.name === 'stretch') {
        dispatch({ type: 'STRETCH_EXIT', now: Date.now() });
        return;
      }
      if (v.name === 'complete') {
        setSession(null);
        setView({ name: 'home' });
        return;
      }
      setView({ name: 'home' });
    });
    return () => {
      handle.then((h) => h.remove()).catch(() => undefined);
    };
  }, [dispatch]);

  let screen: ReactElement;
  switch (view.name) {
    case 'preview': {
      const day = program.days.find((d) => d.id === view.dayId);
      screen = day ? (
        <Preview
          key={program.id + day.id}
          program={program}
          day={day}
          rotation={rotationFor(day.id)}
          restOverrides={restOverrides}
          onSetRest={setRest}
          onStart={(choices) => startWorkout(day.id, choices)}
          onBack={() => setView({ name: 'home' })}
          active={session}
        />
      ) : (
        <></>
      );
      break;
    }
    case 'active':
      screen = session ? (
        <Active
          session={session}
          dispatch={dispatch}
          settings={settings}
          suggested={suggested}
          last={lastPerf}
          onWarmup={() => startStretch('warmup')}
          onExit={() => setView({ name: 'home' })}
        />
      ) : (
        <></>
      );
      break;
    case 'complete':
      screen = session ? (
        <Complete
          session={session}
          suggested={suggested}
          dispatch={dispatch}
          onClose={closeSession}
          onDelete={() => {
            deleteRecord(session.id);
            setView({ name: 'home' });
          }}
          onReopen={() => {
            dispatch({ type: 'REOPEN' });
            setView({ name: 'active' });
          }}
          onStretch={() => startStretch('cooldown')}
        />
      ) : (
        <></>
      );
      break;
    case 'stretch':
      screen = session?.stretch ? (
        <Stretch session={session} dispatch={dispatch} settings={settings} onExit={() => dispatch({ type: 'STRETCH_EXIT', now: Date.now() })} />
      ) : (
        <></>
      );
      break;
    case 'history':
      screen = <History history={history} activeId={session?.id} onOpen={(id) => setView({ name: 'historyDetail', id })} onBack={() => setView({ name: 'home' })} />;
      break;
    case 'historyDetail':
      screen = (
        <History
          history={history}
          activeId={session?.id}
          detailId={view.id}
          onOpen={(id) => setView({ name: 'historyDetail', id })}
          onBack={() => setView({ name: 'history' })}
          onDelete={(id) => {
            deleteRecord(id);
            setView({ name: 'history' });
          }}
        />
      );
      break;
    case 'settings':
      screen = (
        <SettingsScreen
          programs={programs}
          program={program}
          settings={settings}
          historyCount={history.length}
          onSettings={setSettings}
          onSelectProgram={(id) => setSettings((s) => ({ ...s, programId: id }))}
          onImportProgram={importProgram}
          onDeleteProgram={deleteProgram}
          onExportBackup={exportBackup}
          onImportBackup={importBackup}
          onToast={setToast}
          onBack={() => setView({ name: 'home' })}
        />
      );
      break;
    default:
      screen = (
        <Home
          program={program}
          session={session}
          history={history}
          onPickDay={(d) => setView({ name: 'preview', dayId: d })}
          onResume={() =>
            setView(
              session?.stretch
                ? { name: 'stretch', list: session.stretch.list ?? 'cooldown' }
                : session?.phase === 'FINISHED'
                  ? { name: 'complete' }
                  : { name: 'active' },
            )
          }
          onFinishActive={() => {
            dispatch({ type: 'FINISH', now: Date.now() });
            setView({ name: 'complete' });
          }}
          onCloseFinished={closeSession}
          onHistory={() => setView({ name: 'history' })}
          onSettings={() => setView({ name: 'settings' })}
        />
      );
  }

  const pending =
    session?.pendingWeightFor && (view.name === 'active' || view.name === 'complete')
      ? session.day.exercises.findIndex((e) => e.id === session.pendingWeightFor)
      : -1;
  const pendingEx = session && pending >= 0 ? session.day.exercises[pending] : null;

  return (
    <>
      {screen}
      {session && pendingEx && (
        <WeightDialog
          key={session.id + pendingEx.id}
          exercise={pendingEx}
          color={session.day.color}
          setsDone={session.logs[pending].sets.length}
          suggested={suggested[exerciseKey(pendingEx.name)]}
          current={session.weights[pendingEx.id]}
          onSave={(value) => dispatch({ type: 'RESOLVE_WEIGHT', exerciseId: pendingEx.id, value })}
          onClose={() => dispatch({ type: 'RESOLVE_WEIGHT', exerciseId: pendingEx.id, value: null })}
        />
      )}
      {toast && (
        <div className="toast" role="status">
          {toast}
        </div>
      )}
    </>
  );
}
