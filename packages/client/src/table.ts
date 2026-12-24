import type { Room } from 'colyseus.js';
import {
  BILLS, BOT_LEVELS, BUY_LAST, CREDIT, CROPNAME, FATE, GOALS, OTB, RIDGES, SP, money, rulesSummary, secAt,
  type BotLevel, type GameView, type SeatView,
} from '@homestead/rules';
import { Template } from './dc.js';
import { GEOM, DESKTOP, PHONE, KEYF } from './tpl.js';
import { forget, net, remember, type ChatLine, type TableInfo } from './net.js';
import { $, $$, ask, closeModal, esc, initials, toast } from './ui.js';
import { voice } from './voice.js';
import { bridge } from './launcher-bridge.js';
import { av } from './launcher-av.js';
import { turnAlerts } from './launcher-turn.js';
import { dice, gameLook, onLooksChange, shade, styleTag, tableTheme, wantLooks } from './cosmetics.js';
import { rankDelta, rankTag } from './rank-badge.js';

// ---- Locker looks: each farmer's Homestead tractor rides beside their pawn, the roller's dice, the host's table theme.
const seatId = (i: number) => { const s = TI?.seats[i]; return s && !s.bot ? s.id : null; };
const tractorCache = new Map<string, string>();
function tractorUrl(body: string, trim: string): string {
  const k = body + trim;
  if (!tractorCache.has(k)) {
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 60 46"><rect x="6" y="18" width="30" height="14" rx="3" fill="${body}" stroke="#1c0f07" stroke-width="2.5"/><path d="M30 6h14v14H30z" fill="${body}" stroke="#1c0f07" stroke-width="2.5"/><rect x="33" y="9" width="8" height="7" fill="#cfe9ff" stroke="#1c0f07" stroke-width="1.5"/><rect x="10" y="8" width="4" height="10" fill="#3a3a3a" stroke="#1c0f07" stroke-width="1.5"/><rect x="6" y="22" width="30" height="3" fill="${trim}"/><circle cx="14" cy="36" r="7" fill="#2b2b2b" stroke="#1c0f07" stroke-width="2"/><circle cx="14" cy="36" r="2.6" fill="${trim}"/><circle cx="42" cy="33" r="11" fill="#2b2b2b" stroke="#1c0f07" stroke-width="2.5"/><circle cx="42" cy="33" r="4.4" fill="${trim}"/></svg>`;
    tractorCache.set(k, `url("data:image/svg+xml;charset=utf-8,${encodeURIComponent(svg)}")`);
  }
  return tractorCache.get(k)!;
}
function lookCss(v: GameView) {
  wantLooks(TI?.seats.filter(s => !s.bot).map(s => s.id) ?? []);
  tableTheme(TI?.seats.find(s => s.host && !s.bot)?.id, (t, felt) => `div[style*="#6b4426,#3b2213 62%"] { background: radial-gradient(ellipse at 50% 55%, ${shade(felt, 0.1)}, ${shade(felt, -0.4)} 62%, ${shade(t.room, -0.6)}) !important; }`);
  const d = dice(seatId(v.turn));
  styleTag('fgDice', d ? `div[style*="#fffaf0,#e9dcc0"] { background: radial-gradient(circle at 35% 30%, ${shade(d.face, 0.25)}, ${d.face}) !important; border-color: ${d.edge} !important; }
div[style*="#fffaf0,#e9dcc0"] > span { background: ${d.pip} !important; }` : null);
}

let room: Room | null = null;
let TI: TableInfo | null = null;
let chat: ChatLine[] = [];
let ratings: any = null;
let result: any = null;
let voiceTried = '';

type Lay = 'desktop' | 'phone';
let lay: Lay = 'desktop';
let tpl: Template | null = null;
let tplLay: Lay | null = null;

/** Things only this screen cares about. */
const ui = {
  zoom: 0, zoomLay: '' as string, help: false, chart: false, info: -1, drawer: false, overHidden: '',
  flashSeen: 0, flashUntil: 0,
};
let flashTimer = 0;

const V = () => TI?.view ?? null;
const you = () => (TI?.you ?? null) as number | null;
const motionOk = () => !(typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches);

export const currentRoom = () => room;
export const inTable = () => !!room;

/* ------------------------------------------------------------------ joining */

export async function enter(r: Room) {
  if (room && room !== r) await leave(false);
  room = r; TI = null; chat = []; ratings = null; result = null; voiceTried = ''; ui.overHidden = ''; ui.info = -1; ui.drawer = false;
  remember(r);
  r.onMessage('table', (t: TableInfo) => { TI = t; render(); });
  r.onMessage('chat', (l: ChatLine) => { chat.push(l); chat = chat.slice(-200); renderChat(); });
  r.onMessage('chatHistory', (ls: ChatLine[]) => { chat = ls; renderChat(); });
  r.onMessage('error', (m: string) => { if (!/not your turn|Not time|No harvest|Nothing to close|Finish what/.test(m)) toast(m); });
  r.onMessage('notice', (m: string) => toast(m));
  r.onMessage('result', (res: any) => { result = res; render(); });
  r.onMessage('ratings', (rr: any) => { ratings = rr; render(); });
  r.onMessage('pong', () => {});
  r.onLeave(code => {
    if (room !== r) return;
    room = null; TI = null; forget(); bridge.setTable(null); void voice.leave();
    if (code === 4001) toast('The host removed you from the table.');
    else if (code > 1000) toast('Disconnected from the table.');
    renderEmpty();
  });
  location.hash = 'play';
}

export async function leave(goLobby = true) {
  turnAlerts.report(null);
  const r = room;
  room = null; TI = null; forget(); bridge.setTable(null);
  await voice.leave();
  closeModal();
  if (r) await r.leave(true).catch(() => {});
  renderEmpty();
  if (goLobby) location.hash = 'lobby';
}

export async function tryResume() {
  const r = await net.resume();
  if (r) await enter(r);
  return !!r;
}

function renderEmpty() {
  turnAlerts.report(null);
  $('#empty').hidden = false; $('#waiting').hidden = true; $('#table').hidden = true;
  $('#game').classList.add('idle'); document.body.classList.remove('talk', 'ingame');
}

/* ------------------------------------------------------------------ voice and cameras */

let voiceErr = '';
let voiceBusy = false;

async function joinVoice(manual: boolean) {
  if (!TI || TI.you === null || voiceBusy) return;
  const key = `table:${TI.roomId}`;
  voiceBusy = true; render();
  try { await voice.join(key, { mic: true, cam: av.get().joinCamera !== false }); voiceErr = ''; }
  catch (e: any) {
    voiceErr = e?.message ?? 'Voice is unavailable';
    if (manual || !voiceErr.includes('Permission')) toast(`Voice and cameras couldn't connect: ${voiceErr}. Tap Mic or Camera to try again.`);
  }
  voiceBusy = false; render();
}

async function syncVoice() {
  if (!TI || TI.you === null) { if (voice.key.startsWith('table:')) await voice.leave(); return; }
  const key = `table:${TI.roomId}`;
  if (TI.status === 'playing' && voice.key !== key && voiceTried !== key) {
    voiceTried = key; // one automatic try per table; the Mic and Camera buttons try again
    await joinVoice(false);
  }
}
const voiceLive = () => !!TI && !!voice.room && voice.key === `table:${TI.roomId}`;

/** Move each player's camera <video> into the camera frame at their seat. */
function placeVideos() {
  if (!TI) return;
  TI.seats.forEach((s, i) => {
    const box = document.querySelector<HTMLElement>(`#tpl [data-cam="${i}"]`);
    const el = i === you() ? voice.localVideo : voice.videos.get(s.id) ?? null;
    if (!box) { if (el && el.closest('#tpl')) el.remove(); return; }
    const cur = box.querySelector('video');
    if (cur && cur !== el) cur.remove();
    el?.classList.toggle('me', i === you());
    if (el && el.parentElement !== box) { box.appendChild(el); void el.play().catch(() => {}); }
  });
}

async function avClick(cam: boolean) {
  if (!voiceLive()) { await joinVoice(true); return; }
  if (cam) { const want = !voice.camOn; await voice.setCamera(want); if (want && !voice.camOn) toast('Camera is off. If it should be on, allow camera access for this site in your browser.'); }
  else await voice.setMic(!voice.micOn);
  render();
}

/* ------------------------------------------------------------------ layout */

function pickLayout(): Lay {
  return innerWidth < 1000 && innerHeight < 600 ? 'phone' : 'desktop';
}

/** Scale the fixed-size table to fit the screen. */
function fit() {
  const g = GEOM[lay], el = $('#table');
  const sc = Math.min(innerWidth / g.W, innerHeight / g.H);
  el.style.width = `${g.W}px`; el.style.height = `${g.H}px`;
  el.style.transform = `translate(-50%, -50%) scale(${sc})`;
  document.body.classList.toggle('lay-phonegame', lay === 'phone');
}

function ensureTpl() {
  const want = pickLayout();
  if (tpl && tplLay === want) return;
  lay = want; tplLay = want;
  const host = $('#tpl');
  host.innerHTML = '';
  tpl = new Template(want === 'phone' ? PHONE : DESKTOP, host);
  if (ui.zoomLay !== want) { ui.zoom = GEOM[want].Z0; ui.zoomLay = want; }
  fit();
}

/* ------------------------------------------------------------------ render */

function render() {
  if (!TI) return;
  $('#empty').hidden = true;
  renderWaiting();
  void syncVoice();
  const v = TI.view;
  $('#table').hidden = !v;
  $('#game').classList.toggle('idle', !v); document.body.classList.toggle('ingame', !!v);
  if (!v) { turnAlerts.report(null); return; }
  ensureTpl();
  tpl!.render(vals(v));
  const cur = v.players[v.turn], me = you();
  turnAlerts.report(TI.status === 'playing' && !v.over && cur ? { key: `${v.year}:${v.turn}`, isMe: me !== null && v.turn === me, name: cur.name } : null);
  placeVideos();
  reportTable();
  scheduleFlash(v);
}

/** The flash text (+$1,000 and so on) shows for a moment each time it changes. */
function scheduleFlash(v: GameView) {
  const f = v.ui.flash;
  if (!f || f.id === ui.flashSeen) return;
  ui.flashSeen = f.id; ui.flashUntil = Date.now() + 1600;
  clearTimeout(flashTimer);
  flashTimer = window.setTimeout(() => render(), 1650);
}

/** Seat order around the table for the camera frames: you bottom-left, then clockwise. */
const SLOTS: Record<number, string[]> = { 1: [], 2: ['cC'], 3: ['cB', 'cC'], 4: ['cB', 'cC', 'cD'], 5: ['cE', 'cB', 'cC', 'cD'], 6: ['cE', 'cB', 'cC', 'cF', 'cD'] };
/** Farm plots in the valley: index into GEOM.FARM_POS (up to 4 farmers) or FARM_POS6, starting with you. */
const PLOTS: Record<number, number[]> = { 1: [0], 2: [0, 2], 3: [0, 1, 2], 4: [0, 1, 2, 3], 5: [0, 1, 2, 3, 4], 6: [0, 1, 2, 3, 4, 5] };

function vals(v: GameView): Record<string, any> {
  const g = GEOM[lay], ui2 = v.ui, me = you() ?? 0, mp = v.players[me], cur = v.players[v.turn];
  const n = v.players.length, order = Array.from({ length: n }, (_, k) => (me + k) % n);
  const isMe = v.turn === me && !v.over;
  const sec = secAt(cur.pos);
  const Vv: Record<string, any> = {};
  lookCss(v);
  for (let i = 0; i < SP.length; i++) Vv['sp' + i] = () => { ui.info = i; render(); };

  // ---- top bar
  Vv.year = `Year ${v.year}`;
  Vv.secName = sec.name + (cur.pos <= BUY_LAST ? ' · buying season' : '');
  Vv.turnName = v.over ? 'Game over' : isMe ? 'Your turn' : `${cur.name}'s turn`;
  Vv.turnStyle = `display:flex;align-items:center;gap:8px;padding:6px 14px 6px 8px;border-radius:999px;background:#2b1a0f;border:2px solid ${cur.color};color:#fff1cf;font:700 15px Bitter,serif;white-space:nowrap`;
  Vv.turnDot = `width:14px;height:14px;border-radius:50%;background:${cur.color};box-shadow:0 0 0 3px #fff1cf33`;
  const live = voiceLive(), micOn = live && voice.micOn, camOn = live && voice.camOn;
  Vv.micLabel = voiceBusy ? 'Connecting…' : micOn ? 'Mic on' : 'Mic off';
  Vv.camLabel = voiceBusy ? 'Connecting…' : camOn ? 'Camera on' : 'Camera off';
  const avBtn = (on: boolean) => `display:flex;align-items:center;gap:6px;height:38px;padding:0 12px;border-radius:10px;cursor:pointer;font:800 13px Bitter,serif;letter-spacing:.3px;${on ? 'background:#2f6b25;border:2px solid #7fc06a;color:#eaffdf' : `background:#7c1f16;border:2px ${live ? 'solid' : 'dashed'} #e46a5a;color:#ffe2dc`}`;
  Vv.micStyle = avBtn(micOn); Vv.camStyle = avBtn(camOn);
  Vv.micOn = micOn; Vv.micOff = !micOn; Vv.camOn = camOn; Vv.camOff = !camOn;
  Vv.toggleMic = () => void avClick(false);
  Vv.toggleCam = () => void avClick(true);
  Vv.openAV = () => av.open();
  Vv.toggleHelp = () => { ui.help = !ui.help; ui.chart = false; render(); };
  Vv.toggleChart = () => { ui.chart = !ui.chart; ui.help = false; render(); };
  Vv.helpShow = ui.help; Vv.chartShow = ui.chart;
  Vv.zoomIn = () => { ui.zoom = Math.min(ui.zoom + 0.08, g.ZMAX); render(); };
  Vv.zoomOut = () => { ui.zoom = Math.max(ui.zoom - 0.08, g.ZMIN); render(); };
  Vv.zoomLabel = `${Math.round(ui.zoom / g.Z0 * 100)}%`;

  // ---- board plane
  const CXY = GEOM.CXY as unknown as [number, number][];
  const follow = ui.zoom > g.Z0 + 0.01, c0 = CXY[cur.pos];
  const fx = follow ? (900 - c0[0]) * 0.6 : 0, fy = follow ? (700 - c0[1]) * 0.6 : 0;
  Vv.planeStyle = `position:absolute;left:0;top:0;width:1800px;height:1400px;transform-style:preserve-3d;transform-origin:900px 700px;transition:transform .5s ease;transform:translate(${g.PCX - 900}px,${g.PCY - 700}px) scale(${ui.zoom}) rotateX(${g.TILT}deg) translate(${fx}px,${fy}px)`;
  Vv.hlStyle = `position:absolute;left:${c0[0] - 70}px;top:${c0[1] - 70}px;width:140px;height:140px;border-radius:50%;border:6px solid ${cur.color};box-shadow:0 0 30px ${cur.color},inset 0 0 20px ${cur.color};animation:fgPulse 1.4s ease-in-out infinite;pointer-events:none;transition:left .18s,top .18s`;
  const counts: Record<number, number> = {};
  Vv.pawns = v.players.map((p, i) => {
    if (p.out) return { st: 'display:none', sh: 'display:none', up: 'display:none', body: p.color };
    const k = counts[p.pos] = (counts[p.pos] ?? 0) + 1;
    const c = CXY[p.pos], ox = ((k - 1) % 2) * 44 - 22, oy = Math.floor((k - 1) / 2) * 40 - 18;
    const moving = ui2.moving && i === v.turn && motionOk();
    const tl = gameLook(seatId(i)), tr = tl && tl.a.length >= 2 ? tractorUrl(String(tl.a[0]), String(tl.a[1])) : null;
    return {
      st: `position:absolute;left:${c[0] + ox}px;top:${c[1] + oy}px;width:0;height:0;transition:left .17s ease-out,top .17s ease-out;transform-style:preserve-3d;z-index:${10 + i}`,
      sh: 'position:absolute;left:-30px;top:-12px;width:60px;height:24px;border-radius:50%;background:rgba(30,15,5,.45)',
      up: `position:absolute;left:-34px;top:-118px;width:${tr ? 112 : 68}px;height:120px;transform-origin:34px 100%;transform:rotateX(-${g.TILT}deg);${tr ? `background:${tr} no-repeat right bottom / 50px 38px;` : ''}${moving ? 'animation:fgHop .19s ease-in-out infinite' : ''}`,
      body: p.color,
    };
  });
  // farms: you get the near-left plot, the others follow clockwise
  const six = n > 4;
  const FP = (six ? GEOM.FARM_POS6 : GEOM.FARM_POS) as unknown as [number, number][];
  const plots = PLOTS[Math.min(6, Math.max(1, n))];
  Vv.farms = order.map((i, k) => {
    const p = v.players[i];
    const tiles: any[] = [];
    const T = (kind: string, label: string, bg: string) => tiles.push({ st: `width:52px;height:44px;border-radius:8px;border:3px solid #2b1a0f;display:flex;align-items:center;justify-content:center;background:${bg}`, label, hay: kind === 'hay', grain: kind === 'grain', fruit: kind === 'fruit', cow: kind === 'cow', mach: kind === 'mach' });
    for (let h = 0; h < Math.floor(p.hay / 10); h++) T('hay', '10 acres hay', 'repeating-linear-gradient(0deg,#9cc46a 0 6px,#7fae4e 6px 12px)');
    for (let h = 0; h < Math.floor(p.grain / 10); h++) T('grain', '10 acres grain', 'repeating-linear-gradient(0deg,#f0cc6a 0 6px,#ddb04a 6px 12px)');
    for (let h = 0; h < Math.floor(p.fruit / 5); h++) T('fruit', '5 acres fruit', 'radial-gradient(circle at 30% 30%,#e0574a 0 4px,transparent 5px),radial-gradient(circle at 70% 60%,#e0574a 0 4px,transparent 5px),#5f8f3a');
    for (let h = 0; h < Math.floor(p.cows / 10); h++) T('cow', '10 cows on the home place', '#d9cba4');
    if (p.tractor) T('mach', 'Tractor', '#c9a46a');
    if (p.harvester) T('mach', 'Harvester', '#e0b84a');
    const pos = FP[plots[k] ?? k] ?? FP[0];
    return {
      box: `position:absolute;left:${pos[0]}px;top:${pos[1]}px;width:440px;height:306px;transform-origin:0 0;${six ? 'transform:scale(.68);' : ''}${p.out ? 'opacity:.35;filter:grayscale(1)' : i === v.turn ? `filter:drop-shadow(0 0 18px ${p.color})` : ''}`,
      roof: `position:absolute;left:0;top:0;width:0;height:0;border-left:52px solid transparent;border-right:52px solid transparent;border-bottom:34px solid ${p.color}`,
      tag: `position:absolute;left:14px;top:12px;padding:4px 14px;border-radius:8px;background:${p.color};border:3px solid #2b1a0f;font:400 22px Rye,serif;color:#fff8e6;max-width:260px;overflow:hidden;white-space:nowrap;text-overflow:ellipsis`,
      name: p.name + (i === me ? ' (you)' : ''),
      tiles: tiles.slice(0, 15),
      summary: `${p.hay} hay · ${p.grain} grain · ${p.fruit} fruit · ${p.allCows} cows${p.ridgeCows ? ` (${p.ridgeCows} on ridge)` : ''}`,
    };
  });
  const RX = GEOM.RIDGE_X as unknown as number[];
  Vv.ridges = RIDGES.map((r, k) => {
    const holder = v.players.find(p => p.ridges.includes(r.id));
    return {
      pos: `position:absolute;left:${RX[k] + 70}px;top:${GEOM.IY0 + 40}px;width:120px;height:100px`,
      flag: `position:absolute;left:6px;top:0;min-width:70px;height:40px;padding:0 10px;box-sizing:border-box;display:flex;align-items:center;font:800 16px Bitter,serif;border:3px solid #2b1a0f;border-left:0;color:#fff8e6;background:${holder ? holder.color : '#8a7a5a'};clip-path:polygon(0 0,100% 0,88% 50%,100% 100%,0 100%)`,
      label: holder ? holder.name : 'OPEN',
    };
  });

  // ---- dice
  const faces: Record<number, string> = { 1: 'rotateX(0deg) rotateY(0deg)', 2: 'rotateY(-90deg)', 3: 'rotateX(-90deg)', 4: 'rotateX(90deg)', 5: 'rotateY(90deg)', 6: 'rotateY(180deg)' };
  const m = ui2.modal;
  Vv.diceShow = ui2.phase === 'moving' || (m?.type === 'harvest' && m.rolled) || ui2.rolling;
  Vv.diceCube = `position:absolute;inset:0;transform-style:preserve-3d;${ui2.rolling && motionOk() ? 'animation:fgTumble .5s linear infinite' : `transition:transform .45s cubic-bezier(.2,1.6,.4,1);transform:${faces[ui2.dice || 1]}`}`;
  Vv.diceLabel = ui2.diceFor === 'harvest' ? 'Harvest roll' : `${cur.name} moves`;

  // ---- flash
  const f = ui2.flash;
  Vv.flashShow = !!f && f.id === ui.flashSeen && Date.now() < ui.flashUntil + 50 || (!!f && f.id !== ui.flashSeen);
  if (f) {
    Vv.flashText = f.text;
    Vv.flashStyle = `position:absolute;left:50%;top:44%;transform:translate(-50%,-50%);font:400 46px Rye,serif;white-space:nowrap;pointer-events:none;z-index:65;animation:fgFloat 1.6s ease-out forwards;color:${f.tone === 'good' ? '#c9f29a' : '#ffb3a6'};text-shadow:0 4px 0 #2b1a0f,0 0 24px #000`;
  }

  // ---- cards on the table
  Vv.mSpace = m?.type === 'space'; Vv.mHarvest = m?.type === 'harvest'; Vv.mBill = m?.type === 'bill';
  Vv.mOtb = m?.type === 'otb'; Vv.mFate = m?.type === 'fate'; Vv.mAuction = m?.type === 'auction';
  Vv.who = isMe ? 'You' : cur.name; Vv.whoColor = `color:${cur.color}`;
  if (m?.type === 'space') { const sp = SP[m.pos]; Vv.spMonth = sp.m; Vv.spTitle = sp.t; Vv.spText = sp.f; Vv.spSec = secAt(m.pos).name; }
  if (m?.type === 'harvest') {
    Vv.hvCrop = CROPNAME[m.crop]; Vv.hvRolled = m.value !== null; Vv.hvWaiting = !m.rolled && isMe; Vv.hvBotWait = !m.rolled && !isMe; Vv.hvRolling = m.rolling;
    Vv.hvRow = m.row.map((val, i) => { const on = m.roll === i + 1; return { n: i + 1, v: money(val), st: `flex:1;padding:8px 2px;border-radius:8px;text-align:center;border:2px solid #2b1a0f;${on ? 'background:#2f6b25;color:#fff;transform:scale(1.08);box-shadow:0 0 18px #9be37a' : 'background:#fff8e6;color:#2b1a0f'}` }; });
    Vv.hvValue = money(m.value ?? 0); Vv.hvNotes = m.notes.join(' · ') || 'Straight off the chart'; Vv.hvRoll = m.roll;
    Vv.hvSize = m.crop === 'cows' ? `${cur.allCows} head` : m.crop === 'cherry' || m.crop === 'apple' ? `${cur.fruit} acres` : m.crop === 'hay' ? `${cur.hay} acres` : `${cur.grain} acres`;
  }
  Vv.rollHarvest = () => act({ t: 'harvest' });
  if (m?.type === 'bill') { const c = BILLS[m.card]; Vv.blTitle = c.title; Vv.blText = c.text; Vv.blAmt = m.amt ? money(-m.amt) : 'Nothing owed'; Vv.blNotes = m.notes.join(' · '); }
  if (m?.type === 'otb') {
    const o = m.kind ? OTB[m.kind] : null;
    Vv.otTitle = o ? o.title : 'Sale Bill';
    Vv.otWhat = o ? o.what : 'A Sale Bill (kept face down)';
    Vv.otPrice = o ? money(o.price) : '';
    Vv.otNote = o ? `${o.note} · 20% down, the rest on a bank note` : `${cur.name} keeps Sale Bills secret`;
  }
  if (m?.type === 'fate') {
    const c = FATE[m.card];
    Vv.ftTitle = c.title; Vv.ftText = c.text; Vv.ftChoice = !m.applied && m.choice && isMe; Vv.ftApplied = m.applied;
    Vv.ftAmt = m.applied && m.amt ? `${m.amt > 0 ? '+' : ''}${money(m.amt)}` : '';
    Vv.ftNotes = m.applied ? [...m.notes, ...m.others].join(' · ') : '';
  }
  Vv.ftYes = () => act({ t: 'aunt', yes: true }); Vv.ftNo = () => act({ t: 'aunt', yes: false });
  if (m?.type === 'auction') { Vv.auSold = m.sold.map(t => ({ t })); Vv.auOut = m.out; }
  Vv.okShow = ui2.waitOk && isMe;
  Vv.doOk = () => act({ t: 'ok' });

  // ---- a square, tapped
  Vv.infoShow = ui.info >= 0;
  if (ui.info >= 0) { const sp = SP[ui.info]; Vv.inMonth = sp.m; Vv.inTitle = sp.t; Vv.inText = sp.f; Vv.inSec = secAt(ui.info).name; }
  Vv.closeInfo = () => { ui.info = -1; render(); };

  // ---- camera frames
  for (const k of ['cA', 'cB', 'cC', 'cD', 'cE', 'cF']) Vv[k] = { show: false, seat: '' };
  const slots = ['cA', ...SLOTS[Math.min(6, Math.max(1, n))]];
  order.forEach((i, k) => { const key = slots[k]; if (key) Vv[key] = camFor(v, i, me); });

  // ---- your farm
  Vv.myNet = money(mp.net); Vv.myGoal = money(v.goal);
  Vv.myBar = `height:100%;border-radius:6px;background:linear-gradient(90deg,#c9952a,#f0cc6a);width:${Math.max(1, Math.min(100, mp.net / v.goal * 100))}%`;
  Vv.myCash = money(mp.cash); Vv.myNotes = money(mp.notes); Vv.myCredit = money(CREDIT - mp.notes);
  Vv.myHay = `${mp.hay} ac`; Vv.myGrain = `${mp.grain} ac`; Vv.myFruit = `${mp.fruit} ac`; Vv.myCows = `${mp.allCows} head`;
  Vv.myTractor = mp.tractor ? 'Tractor' : 'No tractor'; Vv.myHarv = mp.harvester ? 'Harvester' : 'No harvester';
  Vv.myFlags = [mp.yr.hayX > 1 ? 'Hay ×2 this year' : '', mp.yr.cornX > 1 ? 'Corn ×2 this year' : '', mp.yr.garnish ? 'Checks garnished' : '', mp.yr.weeds ? 'Wheat ½' : '', mp.yr.cherryHalf ? 'Cherries ½' : '', mp.calfYears > 0 && mp.calfYears < 3 ? 'Heavy calves' : '', mp.yr.noWage ? 'No wage this year' : '', ...mp.ridges.map(r => RIDGES.find(x => x.id === r)?.name ?? r)].filter(Boolean).map(t => ({ t }));
  const actPhase = isMe && ui2.phase === 'act';
  Vv.hand = (v.hand ?? []).map((h, i) => {
    const o = OTB[h.kind];
    return {
      title: o.title, what: o.what, price: money(o.price), down: `${money(o.price * 0.2)} down`,
      can: h.ok && actPhase, cant: !(h.ok && actPhase),
      why: !actPhase ? (mp.pos <= BUY_LAST ? 'Buy at the end of your turn' : 'Winter only') : h.why,
      buy: () => act({ t: 'buy', i }),
    };
  });
  Vv.handCount = v.hand?.length ?? 0; Vv.noHand = !v.hand?.length;
  Vv.buyHint = mp.pos <= BUY_LAST ? 'Buying season: use a Sale Bill at the end of your turn.' : 'Sale Bills can only be used from Christmas to Planting Day.';
  Vv.b1 = () => act({ t: 'borrow', n: 1000 }); Vv.b5 = () => act({ t: 'borrow', n: 5000 });
  Vv.r1 = () => act({ t: 'repay', n: 1000 }); Vv.r5 = () => act({ t: 'repay', n: 5000 });
  Vv.showRoll = isMe && ui2.phase === 'roll';
  Vv.showHv = isMe && m?.type === 'harvest' && !m.rolled;
  Vv.showOk = Vv.okShow;
  Vv.showEnd = actPhase;
  Vv.showWait = !v.over && !Vv.showRoll && !Vv.showHv && !Vv.showOk && !Vv.showEnd;
  Vv.waitText = isMe ? (m?.type === 'fate' && !m.applied && m.choice ? 'Make your choice on the card' : 'Working…') : `${cur.name} is farming…`;
  Vv.roll = () => act({ t: 'roll' });
  Vv.endTurn = () => act({ t: 'end' });
  Vv.log = v.log.slice(-g.LOGN).reverse().map(l => ({ t: l.text, dot: `width:9px;height:9px;border-radius:50%;flex:none;margin-top:5px;background:${l.seat >= 0 ? v.players[l.seat]?.color ?? '#6b5236' : '#6b5236'}` }));

  // ---- game over
  const mid = TI!.matchId;
  Vv.overShow = v.over && ui.overHidden !== mid;
  if (v.over && v.final) {
    const w = v.players[v.winner];
    Vv.winner = v.winner === me ? 'You win!' : `${w?.name ?? ''} wins!`;
    Vv.winnerColor = `color:${w?.color ?? '#2b1a0f'}`;
    Vv.overReason = v.endReason;
    const pidOf = (seat: number) => { const x = TI!.seats[seat]; return x && !x.bot ? x.id : ''; };
    const delta = (seat: number) => { const pid = result?.seats?.find((s: any) => s.seat === seat)?.playerId; const r = ratings?.ratings?.find((x: any) => x.playerId === pid); return rankDelta(r); };
    Vv.standings = v.final.map(fs => {
      const p = v.players[fs.seat], d = delta(fs.seat);
      return { place: fs.place, pid: pidOf(fs.seat), name: (fs.seat === me ? 'You' : p.name) + (fs.out ? ' (went under)' : ''), net: money(fs.net), dot: `width:14px;height:14px;border-radius:50%;background:${p.color}`, delta: d === null ? '' : `${d >= 0 ? '+' : ''}${d}`, dstyle: `width:36px;text-align:right;font:800 12px Bitter,serif;color:${d === null ? '#7a4a28' : d >= 0 ? '#2f6b25' : '#9e2b1f'}` };
    });
    const humans = TI!.seats.filter(s => !s.bot).length;
    Vv.overNote = !result ? '' : result.ranked ? (!ratings ? 'Sending the result to your launcher…' : ratings.ratings?.length ? 'Ranks updated by your launcher.' : humans < 2 ? 'Saved as a win or loss. Ranks only move when two or more people play.' : 'Saved by your launcher.') : 'Casual game: wins and losses count, ranks do not change.';
  }
  Vv.isHost = !!TI!.seats[me]?.host;
  Vv.again = () => room?.send('rematch');
  Vv.toLobby = () => void leave();
  Vv.closeOver = () => { ui.overHidden = mid; render(); };

  Vv.drawerShow = ui.drawer; Vv.toggleDrawer = () => { ui.drawer = !ui.drawer; render(); };
  return Vv;
}

function camFor(v: GameView, i: number, me: number) {
  const p: SeatView = v.players[i], s = TI!.seats[i], mine = i === me;
  const live = voiceLive();
  const talking = !!s && !s.bot && live ? voice.isTalking(s.id, mine) : false;
  const tag = s?.bot ? `${s.level ?? 'Bot'} bot` : s?.autopilot ? 'autopilot' : s && !s.connected ? 'away' : p.out ? 'went under' : '';
  return {
    show: true, seat: String(i), pid: s && !s.bot ? s.id : '', name: p.name + (mine ? ' (you)' : ''), init: initials(p.name), nw: money(p.net),
    frame: `position:absolute;inset:0;border-radius:14px;padding:7px;box-sizing:border-box;background:linear-gradient(145deg,#8a5a33,#4a2c16);border:3px solid #2b1a0f;box-shadow:0 10px 24px rgba(0,0,0,.45)${talking ? ',0 0 0 4px #9be37a' : ''}${i === v.turn ? `;outline:4px solid ${p.color};outline-offset:3px` : ''}${p.out ? ';filter:grayscale(1);opacity:.6' : ''}`,
    dot: `width:12px;height:12px;border-radius:50%;flex:none;background:${p.color}`,
    bar: `height:100%;border-radius:4px;background:${p.color};width:${Math.max(2, Math.min(100, p.net / v.goal * 100))}%`,
    camOff: mine && !(live && voice.camOn),
    muted: mine ? !(live && voice.micOn) : false,
    talk: talking && !(mine && !voice.micOn),
    tag, tagShow: !!tag,
  };
}

const act = (a: object) => room?.send('act', a);

/* ------------------------------------------------------------------ chat, waiting room */

function renderChat() {
  const f = $('#gchat');
  f.innerHTML = chat.map(m => m.sys ? `<div class="sys">${esc(m.text)}</div>` : voice.blocked.has(m.id) ? '<div class="sys">Message from a blocked player hidden.</div>' : `<div><b>${esc(m.name)}</b> ${esc(m.text)}</div>`).join('');
  f.scrollTop = f.scrollHeight;
}

function reportTable() {
  const t = TI;
  if (!t || t.you === null) { bridge.setTable(null); return; }
  const people = t.seats.filter(s => !s.bot).length;
  bridge.setTable({ id: t.roomId, name: t.settings.name, status: t.status === 'waiting' ? 'waiting' : 'playing', openSeats: t.status === 'waiting' ? Math.max(0, t.settings.players - people) : 0 });
}

function put(sel: string, html: string) { const el = $(sel); if (el.dataset.html !== html) { el.innerHTML = html; el.dataset.html = html; } }

function renderWaiting() {
  const t = TI!;
  reportTable();
  const w = $('#waiting');
  w.hidden = t.status !== 'waiting';
  if (w.hidden) return;
  const invited = bridge.invited(t.roomId, t.seats.map(s => s.id)).filter(i => i.status !== 'declined').length;
  const host = t.seats[t.you ?? -1]?.host;
  $('#wTitle').textContent = `${t.settings.name}: waiting for farmers`;
  put('#wSeats', t.seats.map((s, i) => `<div class="seatrow"><span class="lb-who"><span class="dot ${s.connected ? '' : 'off'}"></span>${s.bot ? '' : bridge.avatarImg(s.id, s.name) + rankTag(s.id)}${esc(s.name)}${s.bot ? ` <span class="note">${s.level} bot</span>` : ''}${s.host ? ' <span class="tag">host</span>' : ''}</span>${host && s.bot ? `<button class="pm" data-rm="${i}">Remove</button>` : ''}</div>`).join('') +
    bridge.invitedHtml(t.roomId, t.seats.map(s => s.id)) +
    Array.from({ length: Math.max(0, t.settings.players - t.seats.length - invited) }, () => '<div class="seatrow note">Open seat: a bot takes it if you start now</div>').join(''));
  $('#wRules').innerHTML = t.summary.slice(0, 5).map(x => `<li>${esc(x)}</li>`).join('');
  $('#wHost').hidden = !host;
  put('#wInvite', bridge.inviteButtonHtml('Invite family'));
  $('#wNote').textContent = host ? 'Family members can join from the lobby. Start now to fill empty seats with bots.' : 'Waiting for the host to start.';
  $('#wRank').textContent = t.ladder ? 'Ranked on the Valley ladder. Ranks move only when two or more people play.' : `${GOALS[t.settings.goal].label} goal: casual, ranks do not change.`;
}

/* ------------------------------------------------------------------ setup */

export function initTable() {
  const kf = document.createElement('style'); kf.textContent = KEYF; document.head.appendChild(kf);
  bridge.onChange(() => { if (TI && TI.status === 'waiting') renderWaiting(); });
  addEventListener('resize', () => { if (!TI?.view) return; const want = pickLayout(); if (want !== tplLay) { tpl = null; render(); } else fit(); });
  $('#chatBtn').addEventListener('click', () => document.body.classList.toggle('talk'));
  $('#talkClose').addEventListener('click', () => document.body.classList.remove('talk'));
  $('#rulesBtn').addEventListener('click', () => {
    const r = V()?.rules ?? TI?.settings;
    if (r) void ask('Rules at this table', `<ul>${rulesSummary(r, TI?.seats.length ?? 4).map(x => `<li>${esc(x)}</li>`).join('')}</ul><div class="row"><button class="pri" data-v="x">Close</button></div>`);
  });
  $('#gsay').addEventListener('submit', e => { e.preventDefault(); const i = $<HTMLInputElement>('#gmsg'); if (i.value.trim()) room?.send('chat', { text: i.value }); i.value = ''; });
  $('#gemo').addEventListener('click', e => { const b = e.target as HTMLElement; if (b.tagName === 'BUTTON') room?.send('chat', { text: b.textContent }); });
  $('#leaveBtn').addEventListener('click', async () => {
    if (TI?.status === 'playing' && (await ask('Leave the table?', '<p>A Greenhorn bot runs your farm. In a ranked game this counts as your result.</p><div class="row"><button class="pri" data-v="go">Leave</button><button data-v="x">Stay</button></div>')) !== 'go') return;
    void leave();
  });
  $<HTMLSelectElement>('#wLvl').innerHTML = ([1, 2, 3, 4] as BotLevel[]).map(l => `<option value="${l}" ${l === 2 ? 'selected' : ''}>${BOT_LEVELS[l]}</option>`).join('');
  $('#wLeave').addEventListener('click', () => void leave());
  $('#wStart').addEventListener('click', () => room?.send('start'));
  $('#wBot').addEventListener('click', () => room?.send('addBot', { level: +$<HTMLSelectElement>('#wLvl').value }));
  $('#wSeats').addEventListener('click', e => { const b = (e.target as HTMLElement).closest<HTMLElement>('[data-rm]'); if (b) room?.send('removeSeat', { seat: +b.dataset.rm! }); });
  document.addEventListener('keydown', e => {
    if (!$('#play').classList.contains('on') || (e.target as HTMLElement).tagName === 'INPUT') return;
    if (e.key === 'Escape') { document.body.classList.remove('talk'); ui.info = -1; ui.help = false; ui.chart = false; ui.drawer = false; render(); }
    const g = GEOM[lay];
    if (e.key === '+' || e.key === '=') { ui.zoom = Math.min(ui.zoom + 0.08, g.ZMAX); render(); }
    if (e.key === '-') { ui.zoom = Math.max(ui.zoom - 0.08, g.ZMIN); render(); }
    const v = V();
    if (v && v.turn === you() && !v.over && (e.key === ' ' || e.key === 'Enter') && !(e.target as HTMLElement).closest('button')) {
      e.preventDefault();
      const ui2 = v.ui, m = ui2.modal;
      if (ui2.phase === 'roll') act({ t: 'roll' });
      else if (m?.type === 'harvest' && !m.rolled) act({ t: 'harvest' });
      else if (ui2.waitOk) act({ t: 'ok' });
    }
  });
  voice.onChange(() => render());
  void $$;
  renderEmpty();
}

onLooksChange(() => { if (TI?.view) render(); });
