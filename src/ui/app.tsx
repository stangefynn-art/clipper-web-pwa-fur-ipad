import { signal } from '@preact/signals';
import { lazy, Suspense } from 'preact/compat';
import { settings, saveSettings } from '../data/db';
import { Overlays, Page, route } from './kit';
import { Home } from './home';
import { VideoPage } from './video';
import { SearchPage } from './search';
import { ReviewPage } from './review';
import { renderState } from '../media/render';
import { progress } from '../media/analyze';
import { autoState } from '../brain/brain';
import { useState } from 'preact/hooks';

const ClipPage = lazy(() => import('./clip').then(m => ({ default: m.ClipPage })));
const DonePage = lazy(() => import('./done').then(m => ({ default: m.DonePage })));
const Accounts = lazy(() => import('./accounts').then(m => ({ default: m.AccountsPage })));
const PostPage = lazy(() => import('./accounts').then(m => ({ default: m.PostPage })));
const Campaigns = lazy(() => import('./campaigns').then(m => ({ default: m.CampaignsPage })));
const CampaignEdit = lazy(() => import('./campaigns').then(m => ({ default: m.CampaignPage })));
const More = lazy(() => import('./more').then(m => ({ default: m.MorePage })));
const SelfTest = lazy(() => import('./selftest').then(m => ({ default: m.SelfTest })));

const waiting = signal<ServiceWorker | null>(null);
(window as any).__update = (w: ServiceWorker) => { waiting.value = w; };
const busy = () => !!(renderState.value || progress.value || autoState.value);

export function App() {
  if (!settings.value.intro_done && route.value !== '/selbsttest') return <><Intro /><Overlays /></>;
  const [, a, b] = route.value.split('?')[0]!.split('/');
  const page = !a ? <Home /> : a === 'video' ? <VideoPage id={b!} key={b} /> : a === 'suche' ? <SearchPage id={b!} key={b} /> : a === 'pruefen' ? <ReviewPage id={b} key={b} /> : a === 'clip' ? <ClipPage id={b!} key={b} /> : a === 'fertig' ? <DonePage /> : a === 'konten' ? <Accounts /> : a === 'posten' ? <PostPage id={b!} key={b} /> : a === 'kampagnen' ? <Campaigns /> : a === 'kampagne' ? <CampaignEdit id={b!} key={b} /> : a === 'mehr' ? <More sub={b} /> : a === 'selbsttest' ? <SelfTest /> : <Page title="Nicht gefunden"><p>Diese Seite gibt es nicht. <a href="#/">Zur Startseite</a></p></Page>;
  return <>
    <Suspense fallback={<main><p class="mute">Einen Moment …</p></main>}>{page}</Suspense>
    {waiting.value && !busy() && <div class="toast row nowrap" style="z-index:50"><span class="grow">Eine neue Version ist da.</span><button class="sm" onClick={() => { navigator.serviceWorker.addEventListener('controllerchange', () => location.reload(), { once: true }); waiting.value?.postMessage('skipWaiting'); waiting.value = null; }}>Aktualisieren</button></div>}
    <Overlays />
  </>;
}
const ios = /iP(ad|hone|od)/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
export const isStandalone = () => matchMedia('(display-mode: standalone)').matches || !!(navigator as any).standalone;
export const needsInstall = () => ios && !isStandalone();
function Intro() {
  const [i, set] = useState(0), done = () => saveSettings({ intro_done: true });
  const S = [
    { t: 'Aus langen Streams werden kurze Clips', c: <><p>Du wählst ein Video. Die App schreibt den Text mit, findet die stärksten Momente und baut daraus fertige Clips für TikTok und YouTube Shorts.</p><p class="mute">Alles passiert auf deinem Gerät. Deine Videos werden nie hochgeladen.</p></> },
    { t: 'Claude hilft beim Aussuchen', c: <><p>Die App gibt dir fertige Anfragen zum Kopieren. Du fügst sie in der Claude-App ein und bringst die Antwort zurück. Das kostet nichts extra.</p><p class="mute">Dabei geht nur der gesprochene Text an Claude, nie das Video.</p></> },
    { t: 'Zwei Dinge für den Start', c: <><p><b>App offen lassen:</b> Wenn du zu einer anderen App wechselst, macht das iPad hier Pause. Der Fortschritt bleibt gespeichert.</p>{needsInstall() && <p><b>Installieren:</b> Tippe in Safari auf Teilen und dann auf „Zum Home-Bildschirm“. So bleiben deine Daten besser erhalten. Öffne die App danach von dort, denn sie hat einen eigenen Speicher.</p>}<p><b>Nur erlaubtes Material:</b> Benutze nur Videos, die du verwenden darfst.</p></> },
  ], s = S[i]!;
  return <main style="justify-content:center;max-width:620px"><div class="card" style="gap:18px;padding:26px"><p class="mute small">{i + 1} von 3</p><h1>{s.t}</h1><div class="col">{s.c}</div><div class="row between">{i ? <button onClick={() => set(i - 1)}>Zurück</button> : <button class="ghost" onClick={done}>Überspringen</button>}{i < 2 ? <button class="primary" onClick={() => set(i + 1)}>Weiter</button> : <button class="primary" onClick={() => { void done(); location.hash = '#/selbsttest'; }}>Gerät prüfen und loslegen</button>}</div></div></main>;
}
