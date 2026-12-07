// Turn director: runs everything that happens on a turn, one step at a time, with pauses so the table can
// follow along (dice tumble, pawns hop square by square, cards show). Bots and seats on autopilot play themselves.
// The server owns one Director per table; `render` pushes the state to everyone after each step.
import { BILLS, BUY_LAST, CREDIT, CROPNAME, FATE, N, OTB, SP } from './data.js';
import {
  allCows, applyBill, applyFate, auction, borrow, botBuy, botTakesAunt, buy, chartRow, d6, draw, drawOtb, harvestValue, log, money,
  net, newYear, owns, pay, repay, secAt, type FinalSeat, type GameState,
} from './engine.js';
import type { Crop } from './types.js';

export interface Hooks {
  render(): void;
  /** Run fn after ms (the server uses its room clock; tests run it right away). */
  wait(ms: number, fn: () => void): void;
}

/** What a person can send. */
export type Action =
  | { t: 'roll' } | { t: 'harvest' } | { t: 'ok' } | { t: 'aunt'; yes: boolean }
  | { t: 'buy'; i: number } | { t: 'borrow'; n: number } | { t: 'repay'; n: number } | { t: 'end' };

type Step =
  | { k: 'space'; pos: number }
  | { k: 'harvest'; crop: Crop; sec: string; mod: number; perAcre: number }
  | { k: 'cash'; amt: number; why: string }
  | { k: 'bill' } | { k: 'otb' } | { k: 'fate' }
  | { k: 'move'; to: number; back: boolean };

/** Pause lengths in ms. Bots move a little faster than people see their own cards. */
const MS = { botStart: 900, dice: 1100, afterDice: 350, hop: 190, space: 1500, botSpace: 1300, cash: 900, noCash: 200, botHarvest: 1100, bill: 1800, otb: 1500, fate: 2200, auntBot: 1600, move: 400, auction: 2600, botAct: 700, botEnd: 900, outEnd: 800 };

export class Director {
  private q: Step[] = [];
  private okId = 0;
  private flashN = 0;
  /** Multiplies every pause (0 in tests). */
  speed = 1;

  constructor(public s: GameState, private hooks: Hooks) {}

  private P() { return this.s.players[this.s.turn]; }
  private isBot() { return this.P().bot; }
  private R() { this.hooks.render(); }
  private W(ms: number, fn: () => void) { this.hooks.wait(Math.round(ms * this.speed * (this.isBot() ? 0.8 : 1)), fn); }
  private flash(text: string, tone: 'good' | 'bad') { this.s.ui.flash = { text, tone, id: ++this.flashN }; }

  /* ---------------------------------------------------------------- what a seat may do */

  /** Is the game waiting on this seat right now (and not on a timer)? */
  waitingOn(seat: number) {
    const s = this.s, ui = s.ui, m = ui.modal;
    if (s.over || s.turn !== seat) return false;
    if (ui.phase === 'roll') return true;
    if (m?.type === 'harvest' && !m.rolled) return true;
    if (m?.type === 'fate' && !m.applied && m.choice) return true;
    if (ui.waitOk) return true;
    return ui.phase === 'act';
  }

  /** A person's move. Returns an error message, or null when it was done. */
  act(seat: number, a: Action): string | null {
    const s = this.s;
    if (s.over) return 'The game is over';
    if (s.turn !== seat) return 'It is not your turn';
    if (this.P().bot) return 'A bot is playing this seat';
    const ui = s.ui, m = ui.modal;
    switch (a?.t) {
      case 'roll': if (ui.phase !== 'roll') return 'Not time to roll'; this.roll(); return null;
      case 'harvest': if (m?.type !== 'harvest' || m.rolled) return 'No harvest to roll for'; this.harvestRoll(); return null;
      case 'ok': if (!ui.waitOk) return 'Nothing to close'; this.ok(); return null;
      case 'aunt': if (m?.type !== 'fate' || m.applied || !m.choice) return 'No choice to make'; this.resolveFate(m.card, !!a.yes); return null;
      case 'buy': {
        if (ui.phase !== 'act') return 'Buy at the end of your turn';
        if (!buy(s, seat, Math.floor(Number(a.i)))) return 'You cannot use that Sale Bill now';
        this.flash('Bought!', 'good'); this.R(); return null;
      }
      case 'borrow': if (!borrow(s, seat, Number(a.n))) return 'The bank will not lend more'; this.R(); return null;
      case 'repay': if (!repay(s, seat, Number(a.n))) return 'Nothing to pay down'; this.R(); return null;
      case 'end': if (ui.phase !== 'act') return 'Finish what is on the table first'; this.endTurn(); return null;
      default: return 'Unknown move';
    }
  }

  /** The seat just became a bot (left, kicked): if the game is waiting on it, play on. */
  kick() {
    const s = this.s, ui = s.ui, m = ui.modal;
    if (s.over || !this.isBot()) return;
    if (ui.phase === 'roll') { ui.phase = 'bot'; this.W(MS.botStart, () => this.roll()); return; }
    if (m?.type === 'harvest' && !m.rolled) { this.W(MS.botHarvest, () => this.harvestRoll()); return; }
    if (m?.type === 'fate' && !m.applied && m.choice) { this.W(MS.auntBot, () => this.resolveFate(m.card, botTakesAunt(s, s.turn))); return; }
    if (ui.waitOk) { const id = this.okId; this.W(MS.bill, () => { if (id === this.okId) this.ok(); }); return; }
    if (ui.phase === 'act') this.botAct();
  }

  /* ---------------------------------------------------------------- the turn */

  start() { this.startTurn(); }

  private startTurn() {
    const s = this.s, p = this.P();
    if (p.out) return this.advance();
    s.ui.phase = this.isBot() ? 'bot' : 'roll';
    s.ui.modal = null; s.ui.turnN++;
    this.R();
    if (this.isBot()) this.W(MS.botStart, () => this.roll());
  }

  private roll() {
    const s = this.s, ui = s.ui;
    if (ui.phase !== 'roll' && ui.phase !== 'bot') return;
    ui.phase = 'moving';
    const r = d6(s);
    ui.rolling = true; ui.dice = r; ui.diceFor = 'move'; this.R();
    this.W(MS.dice, () => {
      ui.rolling = false; this.R();
      log(s, `${this.P().name} rolls ${r}`, s.turn);
      this.W(MS.afterDice, () => this.walk(r, false, () => this.land(this.P().pos)));
    });
  }

  /** Move one square at a time. Passing Christmas starts a new year. */
  private walk(n: number, back: boolean, done: () => void) {
    const p = this.P();
    this.s.ui.moving = true;
    const step = (k: number) => {
      if (k >= n) { this.s.ui.moving = false; this.R(); return done(); }
      if (back) p.pos = (p.pos + N - 1) % N;
      else { p.pos = (p.pos + 1) % N; if (p.pos === 0) this.yearTurn(); }
      this.R();
      this.W(MS.hop, () => step(k + 1));
    };
    step(0);
  }
  private walkTo(to: number, back: boolean, done: () => void) {
    const p = this.P(), n = back ? (p.pos - to + N) % N : (to - p.pos + N) % N;
    this.walk(n, back, done);
  }
  private yearTurn() {
    const s = this.s, p = this.P();
    const got = newYear(s, s.turn);
    log(s, got ? `${p.name} collects the $5,000 town wage. New year.` : `${p.name} loses this year's wage to the drought.`, s.turn);
    this.flash(got ? '+$5,000 wage' : 'No wage this year', got ? 'good' : 'bad');
  }

  private land(pos: number) {
    const p = this.P(), sp = SP[pos], a = sp.a, sec = secAt(pos), q: Step[] = [];
    q.push({ k: 'space', pos });
    if (sec.crop && owns(sec.crop, p) && !p.yr.done[sec.id]) q.push({ k: 'harvest', crop: sec.crop, sec: sec.id, mod: a.mod ?? 1, perAcre: a.perAcre ?? 0 });
    if (a.cash) q.push({ k: 'cash', amt: a.cash, why: sp.t });
    if (a.interest) q.push({ k: 'cash', amt: -Math.round(p.notes * a.interest), why: `Interest on ${money(p.notes)} in notes` });
    if (a.ifCows) q.push({ k: 'cash', amt: allCows(p) ? a.ifCows : 0, why: allCows(p) ? sp.t : 'No cattle, nothing to pay' });
    if (a.ifFruit) q.push({ k: 'cash', amt: p.fruit ? a.ifFruit : 0, why: p.fruit ? sp.t : 'No fruit, nothing to pay' });
    if (a.ifGrain) q.push({ k: 'cash', amt: p.grain ? a.ifGrain : 0, why: p.grain ? sp.t : 'No grain, nothing to pay' });
    if (a.ifHarvester) q.push({ k: 'cash', amt: p.harvester ? a.ifHarvester : 0, why: p.harvester ? 'Your combine is ready' : 'No harvester' });
    if (a.hayYear) p.yr.hayX = Math.max(p.yr.hayX, a.hayYear);
    if (a.cornYear) p.yr.cornX = a.cornYear;
    if (a.otb) q.push({ k: 'otb' });
    if (a.fate) q.push({ k: 'fate' });
    if (a.goto != null) q.push({ k: 'move', to: a.goto, back: false });
    if (a.back != null) q.push({ k: 'move', to: a.back, back: true });
    if (a.tractorGoto != null && p.tractor) q.push({ k: 'move', to: a.tractorGoto, back: false });
    this.q = q;
    this.next();
  }

  private next() {
    const s = this.s, ui = s.ui;
    if (s.over) return;
    const it = this.q.shift();
    if (!it) return this.afterQueue();
    const p = this.P(), pi = s.turn;
    switch (it.k) {
      case 'space': {
        const sp = SP[it.pos];
        ui.modal = { type: 'space', pos: it.pos };
        log(s, `${p.name} lands on ${sp.m}: ${sp.t}`, pi);
        this.R();
        this.W(this.isBot() ? MS.botSpace : MS.space, () => { ui.modal = null; this.next(); });
        return;
      }
      case 'cash': {
        if (it.amt) {
          const n = pay(s, pi, -it.amt);
          this.flash(`${it.amt > 0 ? '+' : ''}${money(it.amt)}`, it.amt > 0 ? 'good' : 'bad');
          log(s, `${p.name} ${it.amt > 0 ? 'collects' : 'pays'} ${money(Math.abs(it.amt))} (${it.why})`, pi);
          this.noteLoans(n);
        }
        this.R(); this.W(it.amt ? MS.cash : MS.noCash, () => this.next());
        return;
      }
      case 'harvest': {
        ui.modal = { type: 'harvest', crop: it.crop, sec: it.sec, mod: it.mod, perAcre: it.perAcre, row: chartRow(it.crop, p), rolled: false, rolling: false, roll: null, base: null, value: null, notes: [] };
        ui.phase = 'harvest';
        this.R();
        if (this.isBot()) this.W(MS.botHarvest, () => this.harvestRoll());
        return;
      }
      case 'bill': {
        const ci = draw(s, 'bill'), card = BILLS[ci], res = applyBill(s, pi, card);
        ui.modal = { type: 'bill', card: ci, amt: res.amt, notes: res.notes };
        if (res.amt) this.flash(money(res.amt), 'bad');
        log(s, `${p.name} draws Bills Due: ${card.title}${res.amt ? `, pays ${money(-res.amt)}` : ', owes nothing'}`, pi);
        this.noteLoans(res.notes);
        this.waitOk(MS.bill);
        return;
      }
      case 'otb': {
        const k = drawOtb(s); p.hand.push(k);
        ui.modal = { type: 'otb', kind: k };
        log(s, `${p.name} draws a Sale Bill`, pi);
        this.waitOk(MS.otb);
        return;
      }
      case 'fate': {
        const fi = draw(s, 'fate'), fc = FATE[fi];
        if (fc.e === 'aunt') {
          const canPay = p.cash + (CREDIT - p.notes) >= 10000;
          ui.modal = { type: 'fate', card: fi, choice: canPay, applied: false, amt: 0, notes: [], others: [], took: false };
          this.R();
          if (this.isBot() || !canPay) this.W(MS.auntBot, () => this.resolveFate(fi, canPay && botTakesAunt(s, pi)));
          return;
        }
        this.resolveFate(fi, false);
        return;
      }
      case 'move': {
        ui.modal = null; this.R();
        this.W(MS.move, () => this.walkTo(it.to, it.back, () => this.land(this.P().pos)));
        return;
      }
    }
  }

  private noteLoans(n: string[]) { for (const x of n) log(this.s, `${this.P().name}: ${x}`, this.s.turn); }

  private resolveFate(fi: number, choice: boolean) {
    const s = this.s, ui = s.ui, p = this.P(), pi = s.turn, fc = FATE[fi];
    const m = ui.modal;
    if (m?.type === 'fate' && m.applied) return;
    const res = applyFate(s, pi, fc, choice);
    ui.modal = { type: 'fate', card: fi, choice: false, applied: true, amt: res.amt, notes: res.notes, others: res.others, took: choice };
    if (res.amt) this.flash(`${res.amt > 0 ? '+' : ''}${money(res.amt)}`, res.amt > 0 ? 'good' : 'bad');
    log(s, `${p.name} draws Almanac: ${fc.title}${res.amt ? `${res.amt > 0 ? ', collects ' : ', pays '}${money(Math.abs(res.amt))}` : ''}`, pi);
    if (res.move) this.q.unshift({ k: 'move', to: res.move.to, back: res.move.back });
    this.waitOk(MS.fate);
  }

  private waitOk(ms: number) {
    this.s.ui.waitOk = true;
    const id = ++this.okId;
    this.R();
    if (this.isBot()) this.W(ms, () => { if (id === this.okId) this.ok(); });
  }
  private ok() {
    const ui = this.s.ui;
    if (!ui.waitOk) return;
    ui.waitOk = false; ui.modal = null; this.okId++;
    this.R(); this.next();
  }

  private harvestRoll() {
    const s = this.s, ui = s.ui, m = ui.modal;
    if (!m || m.type !== 'harvest' || m.rolled) return;
    const p = this.P(), r = d6(s);
    m.rolled = true; m.rolling = true; ui.dice = r; ui.rolling = true; ui.diceFor = 'harvest'; this.R();
    this.W(MS.dice, () => {
      ui.rolling = false; m.rolling = false;
      const hv = harvestValue(s, s.turn, m.crop, r, m.mod, m.perAcre);
      p.yr.done[m.sec] = true; p.stats.harvests++;
      m.roll = r; m.base = hv.base; m.value = hv.value; m.notes = hv.notes;
      p.cash += hv.value; p.stats.earned += hv.value; p.stats.bestCheck = Math.max(p.stats.bestCheck, hv.value);
      if (hv.value) this.flash(`+${money(hv.value)}`, 'good');
      log(s, `${p.name} harvests ${CROPNAME[m.crop].toLowerCase()}: rolled ${r}, check for ${money(hv.value)}`, s.turn);
      // Every harvest is followed by a Bills Due card.
      this.q.unshift({ k: 'bill' });
      ui.phase = 'harvested';
      this.waitOk(2000);
    });
  }

  private afterQueue() {
    const s = this.s, ui = s.ui, p = this.P(), pi = s.turn;
    if (p.out) { ui.modal = null; this.R(); this.W(MS.outEnd, () => this.endTurn(true)); return; }
    if (p.cash < 0) {
      const sold = auction(s, pi);
      ui.modal = { type: 'auction', sold, out: p.out };
      log(s, p.out ? `${p.name} is bankrupt and out of the game` : `${p.name} holds a forced sale to pay the bills`, pi);
      this.waitOk(MS.auction);
      return;
    }
    ui.phase = 'act'; ui.modal = null; this.R();
    if (this.isBot()) this.botAct();
  }

  private botAct() {
    const s = this.s, pi = s.turn, p = this.P();
    this.W(MS.botAct, () => {
      if (s.over || s.turn !== pi || s.ui.phase !== 'act') return;
      const did = botBuy(s, pi);
      if (did.length) this.flash(`${p.name} buys ${did.length === 1 ? OTB[did[0]].what.toLowerCase() : did.length + ' things'}`, 'good');
      this.R(); this.W(MS.botEnd, () => { if (s.turn === pi && s.ui.phase === 'act') this.endTurn(); });
    });
  }

  private endTurn(force = false) {
    const s = this.s, p = this.P();
    if (s.ui.phase !== 'act' && !force) return;
    if (!p.out && net(p) >= s.goal) return this.finish(s.turn, `${p.name} reached ${money(s.goal)} and quit the town job!`);
    const alive = s.players.filter(x => !x.out);
    if (alive.length === 1) return this.finish(s.players.indexOf(alive[0]), `${alive[0].name} is the last farm standing.`);
    if (!alive.length) return this.finish(s.turn, 'Every farm went under.');
    this.advance();
  }
  private advance() {
    const s = this.s;
    s.turn = (s.turn + 1) % s.players.length;
    this.startTurn();
  }

  private finish(winner: number, reason: string) {
    const s = this.s;
    s.over = true; s.winner = winner; s.endReason = reason; s.endedAt = Date.now();
    s.ui.phase = 'over'; s.ui.modal = null; s.ui.waitOk = false;
    s.final = finalStandings(s);
    log(s, reason, winner);
    this.R();
  }
}

/** Places: the winner first, then everyone still farming by net worth, then the farms that went under. */
export function finalStandings(s: GameState): FinalSeat[] {
  const rows = s.players.map((p, i) => ({ seat: i, net: net(p), out: p.out }));
  rows.sort((a, b) => (b.seat === s.winner ? 1 : 0) - (a.seat === s.winner ? 1 : 0) || Number(a.out) - Number(b.out) || b.net - a.net);
  return rows.map((r, k) => ({ ...r, place: k + 1 }));
}

export { BUY_LAST };
