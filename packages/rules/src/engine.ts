// Homestead Harvest rules engine: the farm economy, money, buying, harvests, Bills Due and Almanac cards.
// Pure functions over plain state (no timers, no DOM). The turn director in flow.ts decides what happens when.
import { BILLS, BUY_LAST, CHART, COLORS, CREDIT, FATE, GOAL, N, OTB, RID, RIDGES, SEC, SP, WAGE } from './data.js';
import type { Bill, BotLevel, Crop, Fate, OtbKind, RidgeId, Section } from './types.js';
import type { LadderId, Rules } from './modes.js';

export interface YearFlags {
  /** Hay checks multiplier for this year (Mild spell). */
  hayX: number;
  /** Corn checks multiplier for this year (Planting Day). */
  cornX: number;
  /** Tax audit: no harvest checks for the rest of the year. */
  garnish: boolean;
  weeds: boolean;
  cherryHalf: boolean;
  /** Harvest sections already brought in this year. */
  done: Record<string, boolean>;
  /** Drought: the next wage is lost. */
  noWage: boolean;
}

export interface PlayerStats { harvests: number; earned: number; spent: number; bestCheck: number; bought: number; forcedSales: number; billsPaid: number }

export interface Player {
  id: string; name: string; color: string; seat: number; bot: boolean; level: BotLevel;
  cash: number; notes: number; hay: number; grain: number; fruit: number; cows: number;
  ridges: Partial<Record<RidgeId, boolean>>; tractor: boolean; harvester: boolean;
  pos: number; hand: OtbKind[]; yr: YearFlags; calfYears: number; out: boolean;
  /** Years this player has started (the shared year shown is the furthest along). */
  years: number;
  stats: PlayerStats;
}

export interface LogLine { n: number; text: string; seat: number }

export interface Decks { otb: OtbKind[]; fate: number[]; fateDis: number[]; bill: number[]; billDis: number[] }

export interface FinalSeat { seat: number; place: number; net: number; out: boolean }

export interface GameState {
  rules: Rules; ladder: LadderId | null; goal: number;
  players: Player[]; decks: Decks; turn: number; year: number;
  log: LogLine[]; logN: number; over: boolean; winner: number; endReason: string;
  final: FinalSeat[] | null; seed: number; rng: number; startedAt: number; endedAt: number | null;
  /** What the table shows right now: set by the turn director. */
  ui: Ui;
}

export type Modal =
  | { type: 'space'; pos: number }
  | { type: 'harvest'; crop: Crop; sec: string; mod: number; perAcre: number; row: number[]; rolled: boolean; rolling: boolean; roll: number | null; base: number | null; value: number | null; notes: string[] }
  | { type: 'bill'; card: number; amt: number; notes: string[] }
  | { type: 'otb'; kind: OtbKind | null }
  | { type: 'fate'; card: number; choice: boolean; applied: boolean; amt: number; notes: string[]; others: string[]; took: boolean }
  | { type: 'auction'; sold: string[]; out: boolean };

export interface Ui {
  phase: 'roll' | 'bot' | 'moving' | 'harvest' | 'harvested' | 'act' | 'over';
  dice: number; rolling: boolean; diceFor: 'move' | 'harvest';
  modal: Modal | null; moving: boolean; waitOk: boolean;
  flash: { text: string; tone: 'good' | 'bad'; id: number } | null;
  /** Counts turns, so clients can tell a new turn from an update. */
  turnN: number;
}

/* ------------------------------------------------------------------ random (seeded, so a game can be replayed) */

export function rand(s: GameState): number {
  let t = (s.rng = (s.rng + 0x6d2b79f5) | 0);
  t = Math.imul(t ^ (t >>> 15), t | 1);
  t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
}
export const rnd = (s: GameState, n: number) => Math.floor(rand(s) * n);
export const d6 = (s: GameState) => 1 + rnd(s, 6);
function shuffle<T>(s: GameState, a: T[]): T[] { for (let i = a.length - 1; i > 0; i--) { const j = rnd(s, i + 1); [a[i], a[j]] = [a[j], a[i]]; } return a; }

/* ------------------------------------------------------------------ helpers */

export function money(n: number) { const v = Math.abs(Math.round(n)).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ','); return (n < 0 ? '-$' : '$') + v; }
export function secAt(pos: number): Section { return SEC.find(x => pos >= x.from && pos <= x.to) ?? SEC[0]; }
export function grainYield(roll: number, acres: number) {
  const n = Math.floor(acres / 10); if (n < 1) return 0;
  const v = CHART.grainV[roll - 1], m = CHART.grainM[roll - 1], pairs = Math.floor(n / 2);
  return v + pairs * (m[0] + m[1]) - (n % 2 === 0 ? m[1] : 0);
}
export function ridgeCows(p: Player) { return RIDGES.reduce((c, r) => c + (p.ridges[r.id] ? r.cows : 0), 0); }
export function allCows(p: Player) { return p.cows + ridgeCows(p); }
export function acres(p: Player) { return p.hay + p.grain + p.fruit; }
/** Net worth: cash less notes, land at cost, cows at $500 a head, machines at $10,000, ridges at lease plus cows. */
export function net(p: Player) {
  let v = p.cash - p.notes + p.hay * 2000 + p.grain * 2000 + p.fruit * 5000 + p.cows * 500 + (p.tractor ? 10000 : 0) + (p.harvester ? 10000 : 0);
  for (const r of RIDGES) if (p.ridges[r.id]) v += r.lease + r.cows * 500;
  return v;
}
export function baseYield(crop: Crop, p: Player, roll: number) {
  if (crop === 'hay') return CHART.hay[roll - 1] * Math.floor(p.hay / 10);
  if (crop === 'wheat' || crop === 'corn') return grainYield(roll, p.grain);
  if (crop === 'cherry' || crop === 'apple') return CHART.fruit[roll - 1] * Math.floor(p.fruit / 5);
  if (crop === 'cows') return CHART.cows[roll - 1] * Math.floor(allCows(p) / 10);
  return 0;
}
export function chartRow(crop: Crop, p: Player) { return [1, 2, 3, 4, 5, 6].map(r => baseYield(crop, p, r)); }
export function owns(crop: Crop, p: Player) {
  if (crop === 'hay') return p.hay > 0;
  if (crop === 'wheat' || crop === 'corn') return p.grain > 0;
  if (crop === 'cherry' || crop === 'apple') return p.fruit > 0;
  return allCows(p) > 0;
}
export function freshYear(): YearFlags { return { hayX: 1, cornX: 1, garnish: false, weeds: false, cherryHalf: false, done: {}, noWage: false }; }

/* ------------------------------------------------------------------ setup */

export interface SeatInput { id: string; name: string; bot: boolean; level: BotLevel }

export function createGame(opts: { players: SeatInput[]; rules: Rules; ladder: LadderId | null; seed?: number; now?: number }): GameState {
  const seed = opts.seed ?? Math.floor(Math.random() * 2 ** 31);
  const otb: OtbKind[] = [];
  (Object.keys(OTB) as OtbKind[]).forEach(k => { for (let i = 0; i < OTB[k].n; i++) otb.push(k); });
  const s: GameState = {
    rules: opts.rules, ladder: opts.ladder, goal: opts.rules.goal || GOAL,
    players: [], decks: { otb: [], fate: [], fateDis: [], bill: [], billDis: [] }, turn: 0, year: 1,
    log: [], logN: 0, over: false, winner: -1, endReason: '', final: null, seed, rng: seed, startedAt: opts.now ?? Date.now(), endedAt: null,
    ui: { phase: 'roll', dice: 1, rolling: false, diceFor: 'move', modal: null, moving: false, waitOk: false, flash: null, turnN: 0 },
  };
  s.decks.otb = shuffle(s, otb);
  s.decks.fate = shuffle(s, FATE.map((_, i) => i));
  s.decks.bill = shuffle(s, BILLS.map((_, i) => i));
  s.players = opts.players.map((p, i) => ({
    id: p.id, name: p.name, color: COLORS[i % COLORS.length], seat: i, bot: p.bot, level: p.level,
    cash: 5000, notes: 5000, hay: 10, grain: 10, fruit: 0, cows: 0, ridges: {}, tractor: false, harvester: false,
    pos: 0, hand: [], yr: freshYear(), calfYears: 0, out: false, years: 1,
    stats: { harvests: 0, earned: 0, spent: 0, bestCheck: 0, bought: 0, forcedSales: 0, billsPaid: 0 },
  }));
  // Every farmer starts with two Sale Bills.
  for (const p of s.players) { p.hand.push(drawOtb(s), drawOtb(s)); }
  log(s, `A new year begins in Cottonwood Valley. First farm worth ${money(s.goal)} wins.`);
  return s;
}

export function draw(s: GameState, deck: 'fate' | 'bill'): number {
  const dis = deck === 'fate' ? s.decks.fateDis : s.decks.billDis;
  if (!s.decks[deck].length) s.decks[deck] = shuffle(s, dis.splice(0));
  const c = s.decks[deck].shift()!;
  dis.push(c);
  return c;
}
/** Sale Bills are kept until used; a used one goes back under the deck. */
export function drawOtb(s: GameState): OtbKind {
  if (!s.decks.otb.length) { const kinds = Object.keys(OTB) as OtbKind[]; return kinds[rnd(s, kinds.length)]; }
  return s.decks.otb.shift()!;
}
export function log(s: GameState, text: string, seat = -1) {
  s.log.push({ n: ++s.logN, text, seat });
  if (s.log.length > 80) s.log.shift();
}

/* ------------------------------------------------------------------ money and credit */

/** amt > 0: the player pays. Short of cash, the bank lends in $1,000 steps up to the $50,000 line; past that, a forced sale. */
export function pay(s: GameState, pi: number, amt: number): string[] {
  const p = s.players[pi];
  p.cash -= amt;
  if (amt > 0) p.stats.spent += amt; else p.stats.earned -= amt;
  const notes: string[] = [];
  if (p.cash < 0) {
    const need = Math.ceil(-p.cash / 1000) * 1000, take = Math.min(need, CREDIT - p.notes);
    if (take > 0) { p.notes += take; p.cash += take; notes.push(`Bank note +${money(take)}`); }
  }
  return notes;
}
export function borrow(s: GameState, pi: number, amt: number) {
  const p = s.players[pi]; amt = Math.min(Math.max(0, Math.floor(amt / 1000) * 1000), CREDIT - p.notes);
  if (amt <= 0) return 0;
  p.notes += amt; p.cash += amt; log(s, `${p.name} borrows ${money(amt)}`, pi); return amt;
}
export function repay(s: GameState, pi: number, amt: number) {
  const p = s.players[pi]; amt = Math.min(Math.max(0, Math.floor(amt / 1000) * 1000), p.notes, Math.floor(p.cash / 1000) * 1000);
  if (amt <= 0) return 0;
  p.notes -= amt; p.cash -= amt; log(s, `${p.name} pays down ${money(amt)}`, pi); return amt;
}

/** Forced sale: lots go to the other farmers (or the bank) from 50% of value until bills are paid and $5,000 is in hand. */
export function auction(s: GameState, pi: number): string[] {
  const p = s.players[pi], sold: string[] = [];
  while (p.cash < 5000) {
    const L: { k: string; name: string; val: number }[] = [];
    if (p.tractor) L.push({ k: 'tractor', name: 'Tractor', val: 10000 });
    if (p.harvester) L.push({ k: 'harvester', name: 'Harvester', val: 10000 });
    for (let i = 0; i < Math.floor(p.cows / 10); i++) L.push({ k: 'cows', name: '10 cows', val: 5000 });
    for (const r of RIDGES) if (p.ridges[r.id]) L.push({ k: r.id, name: `${r.name} lease`, val: r.lease + r.cows * 500 });
    for (let i = 0; i < Math.floor(p.fruit / 5); i++) L.push({ k: 'fruit', name: '5 acres fruit', val: 25000 });
    for (let i = 0; i < Math.floor(p.grain / 10); i++) L.push({ k: 'grain', name: '10 acres grain', val: 20000 });
    for (let i = 0; i < Math.floor(p.hay / 10); i++) L.push({ k: 'hay', name: '10 acres hay', val: 20000 });
    if (!L.length) break;
    const lot = L[0];
    const bidders = s.players.filter((o, j) => j !== pi && !o.out && o.cash > lot.val * 0.5);
    let price = Math.round(lot.val * (0.5 + rand(s) * 0.2) / 500) * 500;
    let buyer: Player | null = null;
    if (bidders.length) {
      buyer = bidders[rnd(s, bidders.length)];
      price = Math.min(price, Math.floor(buyer.cash / 500) * 500);
      if (price < lot.val * 0.5) { buyer = null; price = lot.val * 0.5; }
    } else price = lot.val * 0.5;
    if (lot.k === 'tractor') { p.tractor = false; if (buyer) buyer.tractor = true; }
    else if (lot.k === 'harvester') { p.harvester = false; if (buyer) buyer.harvester = true; }
    else if (lot.k === 'cows') { p.cows -= 10; if (buyer) buyer.cows += 10; }
    else if (RID[lot.k]) { delete p.ridges[lot.k as RidgeId]; if (buyer) buyer.ridges[lot.k as RidgeId] = true; }
    else { const q = lot.k === 'fruit' ? 5 : 10; const k = lot.k as 'fruit' | 'grain' | 'hay'; p[k] -= q; if (buyer) buyer[k] += q; }
    if (buyer) buyer.cash -= price;
    p.cash += price;
    sold.push(`${lot.name} to ${buyer ? buyer.name : 'the bank'} for ${money(price)}`);
  }
  p.stats.forcedSales++;
  if (p.cash < 0) p.out = true;
  return sold;
}

/* ------------------------------------------------------------------ buying with a Sale Bill (20% down, the rest on a note) */

export function canUse(s: GameState, pi: number, kind: OtbKind): { ok: true; down: number; loan: number } | { ok: false; why: string } {
  const p = s.players[pi], o = OTB[kind];
  if (p.pos > BUY_LAST) return { ok: false, why: 'Winter only' };
  if (kind === 'cows' && p.cows + 10 > 20) return { ok: false, why: 'Home place holds 20 cows' };
  if (kind === 'tractor' && p.tractor) return { ok: false, why: 'Already own one' };
  if (kind === 'harvester' && p.harvester) return { ok: false, why: 'Already own one' };
  if (RID[kind]) { const holder = s.players.find(x => x.ridges[kind as RidgeId]); if (holder) return { ok: false, why: `Leased by ${holder.name}` }; }
  const down = o.price * 0.2, loan = o.price - down;
  if (p.notes + loan > CREDIT) return { ok: false, why: 'Over $50,000 credit' };
  if (p.cash < down) return { ok: false, why: `Need ${money(down)} down` };
  return { ok: true, down, loan };
}
export function buy(s: GameState, pi: number, handIdx: number) {
  const p = s.players[pi], kind = p.hand[handIdx];
  if (!kind) return false;
  const c = canUse(s, pi, kind); if (!c.ok) return false;
  p.cash -= c.down; p.notes += c.loan; p.stats.spent += c.down; p.stats.bought++;
  if (kind === 'hay' || kind === 'grain') p[kind] += 10;
  else if (kind === 'fruit') p.fruit += 5;
  else if (kind === 'cows') p.cows += 10;
  else if (kind === 'tractor') p.tractor = true;
  else if (kind === 'harvester') p.harvester = true;
  else p.ridges[kind] = true;
  p.hand.splice(handIdx, 1); s.decks.otb.push(kind);
  log(s, `${p.name} buys ${OTB[kind].what.toLowerCase()} (${money(c.down)} down)`, pi);
  return true;
}

/* ------------------------------------------------------------------ harvest */

export function harvestValue(s: GameState, pi: number, crop: Crop, roll: number, mod: number, perAcre: number) {
  const p = s.players[pi], base = baseYield(crop, p, roll), notes: string[] = [];
  let v = base;
  if (crop === 'hay' && p.yr.hayX > 1) { v *= p.yr.hayX; notes.push(`Mild winter x${p.yr.hayX}`); }
  if (crop === 'corn' && p.yr.cornX > 1) { v *= p.yr.cornX; notes.push('Planted on time x2'); }
  if (crop === 'wheat' && p.yr.weeds) { v *= 0.5; notes.push('Weedy wheat x1/2'); }
  if (crop === 'cherry' && p.yr.cherryHalf) { v *= 0.5; notes.push('Cherry scare x1/2'); }
  if (crop === 'cows' && p.calfYears > 0 && p.calfYears < 3) { v *= 1.5; notes.push('Heavy calves +50%'); }
  if (mod && mod !== 1) { v *= mod; notes.push(mod > 1 ? 'This square x2' : 'This square x1/2'); }
  if (perAcre) { v += perAcre * p.grain; notes.push(`${perAcre > 0 ? '+' : '-'}$${Math.abs(perAcre)} x ${p.grain} acres`); }
  v = Math.max(0, Math.round(v));
  if (p.yr.garnish) { notes.push('Garnished by the tax office'); v = 0; }
  return { base, value: v, notes };
}

/* ------------------------------------------------------------------ Bills Due and Almanac */

export function applyBill(s: GameState, pi: number, card: Bill) {
  const p = s.players[pi];
  let amt = 0;
  if (card.e === 'pay') amt = card.amt;
  else if (card.e === 'perAcre') amt = card.amt * acres(p);
  else if (card.e === 'perGrain') amt = card.amt * p.grain;
  else if (card.e === 'interest') amt = Math.round(p.notes * card.amt);
  else if (card.e === 'noTractor') amt = p.tractor ? 0 : card.amt;
  else if (card.e === 'noHarvester') amt = p.harvester ? 0 : card.amt;
  else if (card.e === 'ifCows') amt = allCows(p) ? card.amt : 0;
  else if (card.e === 'perCow') amt = card.amt * allCows(p);
  if (amt) p.stats.billsPaid += amt;
  return { amt: -amt, notes: pay(s, pi, amt) };
}

export function applyFate(s: GameState, pi: number, card: Fate, choice: boolean) {
  const p = s.players[pi], extra: string[] = [], others: string[] = [];
  let amt = 0, move: { to: number; back: boolean } | null = null;
  const v = card.v ?? 0;
  switch (card.e) {
    case 'interest': amt = -Math.round(p.notes * v); break;
    case 'garnish': p.yr.garnish = true; break;
    case 'ash':
      amt = 500 * p.hay;
      s.players.forEach((o, j) => {
        if (j === pi || o.out) return;
        const r = d6(s), hit = r % 2 === 0 && o.hay > 0;
        if (hit) pay(s, j, 100 * o.hay);
        others.push(`${o.name} rolls ${r}${hit ? `, pays ${money(100 * o.hay)}` : ', escapes'}`);
      });
      break;
    case 'perFruit': amt = v * p.fruit; break;
    case 'perHay': amt = v * p.hay; break;
    case 'perGrain': amt = v * p.grain; break;
    case 'perAcre': amt = v * acres(p); break;
    case 'aunt': if (choice) { amt = -10000; p.hay += 10; extra.push('+10 acres of hay'); } break;
    case 'noTractor': amt = p.tractor ? 0 : -v; break;
    case 'noHarvester': amt = p.harvester ? 0 : -v; break;
    case 'cull': if (p.cows) extra.push(`Lost ${p.cows} cows`); p.cows = 0; break;
    case 'ifCows': amt = allCows(p) ? v : 0; break;
    case 'drought': move = { to: 2, back: true }; p.yr.noWage = true; break;
    case 'cash': amt = v; break;
    case 'weeds': p.yr.weeds = true; break;
    case 'cherry': if (!p.yr.done.cherry) p.yr.cherryHalf = true; break;
    case 'combine':
      if (p.harvester) s.players.forEach((o, j) => {
        if (j === pi || o.out || o.harvester) return;
        pay(s, j, v); amt += v; others.push(`${o.name} pays ${money(v)}`);
      });
      break;
    // Counts down at each new year: the rest of this year does not count, the next two years do.
    case 'calves': p.calfYears = 3; break;
  }
  const n = pay(s, pi, -amt);
  return { amt, notes: n.concat(extra), others, move };
}

/** Passing Christmas: collect the town wage (unless a drought took it) and start a fresh year. */
export function newYear(s: GameState, pi: number) {
  const p = s.players[pi];
  let got = 0;
  if (!p.yr.noWage) { p.cash += WAGE; p.stats.earned += WAGE; got = WAGE; }
  p.yr = freshYear();
  if (p.calfYears > 0) p.calfYears--;
  p.years++;
  s.year = Math.max(s.year, p.years);
  return got;
}

/* ------------------------------------------------------------------ bots */

const PREF: Record<BotLevel, OtbKind[]> = {
  1: ['hay', 'grain', 'cows', 'tractor', 'fruit', 'harvester', 'juniper', 'coyote', 'thunder', 'eagle'],
  2: ['eagle', 'thunder', 'coyote', 'juniper', 'fruit', 'grain', 'hay', 'cows', 'harvester', 'tractor'],
  3: ['eagle', 'thunder', 'fruit', 'coyote', 'juniper', 'grain', 'hay', 'harvester', 'tractor', 'cows'],
  4: ['eagle', 'thunder', 'fruit', 'coyote', 'juniper', 'grain', 'hay', 'harvester', 'tractor', 'cows'],
};
/** Cash a bot keeps after a down payment, by level. Better bots run leaner and borrow for down payments. */
const CUSHION: Record<BotLevel, number> = { 1: 4000, 2: 1500, 3: 1000, 4: 500 };

/** Buying season and bank moves for a bot (or a seat on autopilot). Returns what it bought. */
export function botBuy(s: GameState, pi: number): OtbKind[] {
  const p = s.players[pi], lv = p.level, did: OtbKind[] = [];
  if (p.pos <= BUY_LAST) {
    let again = true;
    while (again) {
      again = false;
      for (const k of PREF[lv]) {
        const idx = p.hand.indexOf(k); if (idx < 0) continue;
        let c = canUse(s, pi, k);
        // Foremen and Cattle Barons borrow to cover a down payment when the land is worth it.
        if (!c.ok && lv >= 3 && c.why.startsWith('Need')) {
          const down = OTB[k].price * 0.2, loan = OTB[k].price - down, short = Math.ceil((down + CUSHION[lv] - p.cash) / 1000) * 1000;
          if (p.notes + loan + short <= CREDIT) { borrow(s, pi, short); c = canUse(s, pi, k); }
        }
        if (c.ok && p.cash - c.down >= CUSHION[lv]) { buy(s, pi, idx); did.push(k); again = true; break; }
      }
    }
  }
  const keep = lv === 1 ? 12000 : lv === 4 ? 6000 : 8000;
  if (p.cash > keep + 4000 && p.notes > 0 && (lv < 3 || p.pos > BUY_LAST)) repay(s, pi, Math.min(p.notes, Math.floor((p.cash - keep) / 1000) * 1000));
  return did;
}
/** Aunt Opal's will: take the 10 acres for $10,000? */
export function botTakesAunt(s: GameState, pi: number) {
  const p = s.players[pi];
  return p.level >= 2 && p.cash + (CREDIT - p.notes) >= 10000 && p.notes <= 35000;
}

export { N, SP, BUY_LAST };
