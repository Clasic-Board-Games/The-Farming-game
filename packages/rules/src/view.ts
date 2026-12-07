import { CREDIT } from './data.js';
import { canUse, net, ridgeCows, allCows, type FinalSeat, type GameState, type LogLine, type Modal, type Player, type Ui } from './engine.js';
import type { LadderId, Rules } from './modes.js';
import type { BotLevel, OtbKind } from './types.js';

export interface SeatView {
  name: string; color: string; bot: boolean; level: BotLevel | null; out: boolean;
  cash: number; notes: number; net: number; hay: number; grain: number; fruit: number; cows: number; ridgeCows: number; allCows: number;
  ridges: string[]; tractor: boolean; harvester: boolean; pos: number; cards: number;
  yr: Player['yr']; calfYears: number;
}

export interface HandCard { kind: OtbKind; ok: boolean; why: string }

export interface GameView {
  rules: Rules; ladder: LadderId | null; goal: number; year: number; turn: number; over: boolean; winner: number; endReason: string;
  players: SeatView[]; ui: Ui; log: LogLine[]; final: FinalSeat[] | null; credit: number;
  /** Your seat's Sale Bills (others only see how many you hold). */
  hand: HandCard[] | null;
  you: number | null;
}

export function viewFor(s: GameState, seat: number | null): GameView {
  const players: SeatView[] = s.players.map(p => ({
    name: p.name, color: p.color, bot: p.bot, level: p.bot ? p.level : null, out: p.out,
    cash: p.cash, notes: p.notes, net: net(p), hay: p.hay, grain: p.grain, fruit: p.fruit, cows: p.cows, ridgeCows: ridgeCows(p), allCows: allCows(p),
    ridges: Object.keys(p.ridges).filter(k => p.ridges[k as keyof typeof p.ridges]), tractor: p.tractor, harvester: p.harvester, pos: p.pos,
    cards: p.hand.length, yr: p.yr, calfYears: p.calfYears,
  }));
  // A Sale Bill someone just drew stays face down for everyone else.
  let modal: Modal | null = s.ui.modal;
  if (modal?.type === 'otb' && s.turn !== seat) modal = { type: 'otb', kind: null };
  const mine = seat !== null && seat >= 0 && s.players[seat] ? s.players[seat] : null;
  return {
    rules: s.rules, ladder: s.ladder, goal: s.goal, year: s.year, turn: s.turn, over: s.over, winner: s.winner, endReason: s.endReason,
    players, ui: { ...s.ui, modal }, log: s.log.slice(-40), final: s.final, credit: CREDIT,
    hand: mine ? mine.hand.map(kind => { const c = canUse(s, seat!, kind); return { kind, ok: c.ok, why: c.ok ? '' : c.why }; }) : null,
    you: mine ? seat : null,
  };
}
