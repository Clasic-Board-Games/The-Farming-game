import { describe, expect, it } from 'vitest';
import {
  BILLS, CHART, Director, FATE, N, OTB, SEC, SP, applyBill, buy, canUse, createGame, grainYield, harvestValue, net, sanitizeTable, viewFor,
  type GameState, type SeatInput,
} from '../src/index.js';

const seats = (n: number, bots = true): SeatInput[] => Array.from({ length: n }, (_, i) => ({ id: `p${i}`, name: `P${i}`, bot: bots, level: (1 + (i % 4)) as 1 | 2 | 3 | 4 }));

/** Run a director with no pauses: waits go on a queue that is drained in a loop. */
function runner(s: GameState) {
  const q: (() => void)[] = [];
  const d = new Director(s, { render() {}, wait(_ms, fn) { q.push(fn); } });
  d.speed = 0;
  const drain = (max = 2_000_000) => { let k = 0; while (q.length && k++ < max) q.shift()!(); return k; };
  return { d, q, drain };
}

describe('board data', () => {
  it('has the 49 weeks, the sections in order and the decks at their sizes', () => {
    expect(N).toBe(49);
    expect(SEC[0].from).toBe(0);
    expect(SEC[SEC.length - 1].to).toBe(48);
    for (let i = 1; i < SEC.length; i++) expect(SEC[i].from).toBe(SEC[i - 1].to + 1);
    expect(Object.values(OTB).reduce((a, o) => a + o.n, 0)).toBe(40);
    expect(BILLS.length).toBe(24);
    expect(FATE.length).toBe(23);
    expect(SP.filter(s => s.corner).length).toBe(4);
  });
  it('reads the grain chart the way the printed one steps by 10 acres', () => {
    expect(grainYield(1, 10)).toBe(800);
    expect(grainYield(1, 20)).toBe(1500);
    expect(grainYield(1, 30)).toBe(2300);
    expect(grainYield(6, 40)).toBe(28000);
    expect(grainYield(3, 5)).toBe(0);
    expect(CHART.hay[5]).toBe(3000);
  });
});

describe('money and buying', () => {
  it('starts every farm the same way', () => {
    const s = createGame({ players: seats(3), rules: { goal: 250000 }, ladder: 'classic', seed: 1 });
    for (const p of s.players) {
      expect([p.cash, p.notes, p.hay, p.grain, p.hand.length]).toEqual([5000, 5000, 10, 10, 2]);
      expect(net(p)).toBe(40000);
    }
  });
  it('buys with 20% down and the rest on a note, only in winter, within the credit line', () => {
    const s = createGame({ players: seats(2, false), rules: { goal: 250000 }, ladder: null, seed: 2 });
    const p = s.players[0];
    p.hand = ['fruit', 'eagle'];
    expect(canUse(s, 0, 'fruit')).toMatchObject({ ok: true, down: 5000, loan: 20000 });
    expect(buy(s, 0, 0)).toBe(true);
    expect([p.cash, p.notes, p.fruit]).toEqual([0, 25000, 5]);
    p.cash = 20000;
    expect(canUse(s, 0, 'eagle')).toMatchObject({ ok: false, why: 'Over $50,000 credit' });
    p.pos = 20;
    p.hand.push('hay');
    expect(canUse(s, 0, 'hay')).toMatchObject({ ok: false, why: 'Winter only' });
  });
  it('keeps grazing ridges exclusive', () => {
    const s = createGame({ players: seats(2, false), rules: { goal: 250000 }, ladder: null, seed: 3 });
    s.players[0].ridges.juniper = true;
    s.players[1].hand = ['juniper'];
    s.players[1].cash = 9000;
    expect(canUse(s, 1, 'juniper')).toMatchObject({ ok: false });
  });
  it('lends in $1,000 steps when a bill comes due', () => {
    const s = createGame({ players: seats(2, false), rules: { goal: 250000 }, ladder: null, seed: 4 });
    s.players[0].cash = 200;
    applyBill(s, 0, { e: 'pay', amt: 1000, title: 't', text: 't' });
    expect([s.players[0].cash, s.players[0].notes]).toEqual([200, 6000]);
  });
  it('applies harvest modifiers', () => {
    const s = createGame({ players: seats(2, false), rules: { goal: 250000 }, ladder: null, seed: 5 });
    const p = s.players[0];
    p.yr.hayX = 2;
    expect(harvestValue(s, 0, 'hay', 6, 0.5, 0).value).toBe(3000);
    expect(harvestValue(s, 0, 'wheat', 1, 1, 50).value).toBe(800 + 500);
    p.yr.garnish = true;
    expect(harvestValue(s, 0, 'wheat', 6, 1, 0).value).toBe(0);
  });
});

describe('whole games', () => {
  it('plays 150 bot games to the end without breaking the books', () => {
    let years = 0;
    for (let g = 0; g < 150; g++) {
      const n = 2 + (g % 5);
      const s = createGame({ players: seats(n), rules: { goal: [250000, 150000, 100000][g % 3] as 250000 }, ladder: null, seed: 1000 + g });
      const { d, drain } = runner(s);
      d.start();
      drain();
      expect(s.over, `game ${g}`).toBe(true);
      expect(s.final).toHaveLength(n);
      expect(s.final![0].seat).toBe(s.winner);
      for (const p of s.players) {
        expect(p.notes).toBeLessThanOrEqual(50000);
        expect(p.notes % 1000).toBe(0);
        expect(Number.isFinite(p.cash)).toBe(true);
        if (!p.out) expect(p.cash).toBeGreaterThanOrEqual(0);
      }
      const w = s.players[s.winner];
      expect(w.out || net(w) >= s.goal || s.players.filter(p => !p.out).length === 1).toBe(true);
      years += s.year;
    }
    expect(years / 150).toBeLessThan(40);
  });

  it('waits for a person at each choice and accepts only their moves', () => {
    const s = createGame({ players: [{ id: 'a', name: 'Ann', bot: false, level: 2 }, { id: 'b', name: 'Bot', bot: true, level: 2 }], rules: { goal: 250000 }, ladder: null, seed: 9 });
    const { d, drain } = runner(s);
    d.start();
    drain();
    expect(s.ui.phase).toBe('roll');
    expect(d.act(1, { t: 'roll' })).toBe('It is not your turn');
    expect(d.act(0, { t: 'end' })).toBeTruthy();
    let guard = 0;
    while (!s.over && guard++ < 5000) {
      if (s.turn === 0) {
        const ui = s.ui, m = ui.modal;
        const a = ui.phase === 'roll' ? { t: 'roll' as const }
          : m?.type === 'harvest' && !m.rolled ? { t: 'harvest' as const }
            : m?.type === 'fate' && !m.applied && m.choice ? { t: 'aunt' as const, yes: false }
              : ui.waitOk ? { t: 'ok' as const }
                : ui.phase === 'act' ? { t: 'end' as const } : null;
        expect(a, JSON.stringify(ui)).not.toBeNull();
        expect(d.act(0, a!)).toBeNull();
      }
      drain();
    }
    expect(s.over).toBe(true);
  });

  it('lets a bot take over a seat that is waiting', () => {
    const s = createGame({ players: [{ id: 'a', name: 'Ann', bot: false, level: 2 }, { id: 'b', name: 'Bot', bot: true, level: 2 }], rules: { goal: 100000 }, ladder: null, seed: 11 });
    const { d, drain } = runner(s);
    d.start(); drain();
    expect(s.ui.phase).toBe('roll');
    s.players[0].bot = true; s.players[0].level = 1;
    d.kick(); drain();
    expect(s.over).toBe(true);
  });

  it('hides Sale Bills from the other seats', () => {
    const s = createGame({ players: seats(3, false), rules: { goal: 250000 }, ladder: null, seed: 12 });
    s.ui.modal = { type: 'otb', kind: 'eagle' };
    const v0 = viewFor(s, 0), v1 = viewFor(s, 1), vn = viewFor(s, null);
    expect(v0.hand).toHaveLength(2);
    expect(v1.hand).toHaveLength(2);
    expect(vn.hand).toBeNull();
    expect((v0.ui.modal as any).kind).toBe('eagle');
    expect((v1.ui.modal as any).kind).toBeNull();
    expect(JSON.stringify(v1)).not.toContain(JSON.stringify(s.players[0].hand));
    expect(JSON.stringify(v1)).not.toContain('"decks"');
  });

  it('sanitizes table settings', () => {
    expect(sanitizeTable({ goal: 7, players: 9 })).toMatchObject({ goal: 250000, players: 4 });
    expect(sanitizeTable({ goal: 100000, players: 6 })).toMatchObject({ goal: 100000, players: 6 });
  });
});
