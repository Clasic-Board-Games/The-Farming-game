import type { BotLevel } from './types.js';

export type GoalId = 250000 | 150000 | 100000;
export type LadderId = 'classic';

/** Everything the host can set for a table. */
export interface Rules {
  /** Net worth that wins. The full game is $250,000; the shorter goals play casual. */
  goal: GoalId;
}

export interface TableSettings extends Rules { name: string; players: number; ranked: boolean }

export const GOALS: Record<GoalId, { label: string; blurb: string; minutes: string; rankable: boolean }> = {
  250000: { label: '$250,000', blurb: 'The full game: first farm worth $250,000 wins.', minutes: '60–120', rankable: true },
  150000: { label: '$150,000', blurb: 'A shorter evening. Casual.', minutes: '40–70', rankable: false },
  100000: { label: '$100,000', blurb: 'Quick game. Casual.', minutes: '25–45', rankable: false },
};
export const GOAL_IDS = [250000, 150000, 100000] as const;

export const MIN_PLAYERS = 2;
export const MAX_PLAYERS = 6;
export const BOT_LEVELS: Record<BotLevel, string> = { 1: 'Greenhorn', 2: 'Hired Hand', 3: 'Foreman', 4: 'Cattle Baron' };
export const BOT_BLURB: Record<BotLevel, string> = {
  1: 'Greenhorn: careful with money, buys only when there is plenty in the bank',
  2: 'Hired Hand: buys what the Sale Bills offer and keeps a little cash',
  3: 'Foreman: borrows for down payments and goes after ridges and orchards',
  4: 'Cattle Baron: runs lean on cash and buys everything worth having',
};

export const LADDERS: Record<LadderId, { label: string; desc: string; players: number }> = {
  classic: { label: 'Valley ladder', desc: 'The full $250,000 game for two to six farmers.', players: 4 },
};

export function sanitizeRules(input: any): Rules {
  const g = Number(input?.goal);
  return { goal: (GOAL_IDS as readonly number[]).includes(g) ? (g as GoalId) : 250000 };
}

export function sanitizeTable(input: any): TableSettings {
  const rules = sanitizeRules(input);
  const name = String(input?.name ?? 'My farm table').replace(/[\u0000-\u001f]/g, '').trim().slice(0, 40) || 'My farm table';
  const p = Math.round(Number(input?.players));
  const players = p >= MIN_PLAYERS && p <= MAX_PLAYERS ? p : 4;
  return { ...rules, name, players, ranked: input?.ranked !== false };
}

/** Only the full $250,000 game is ranked. */
export function ladderFor(r: Rules, players: number): LadderId | null {
  void players;
  return GOALS[r.goal].rankable ? 'classic' : null;
}

/** Plain-language summary of the rules, shown before joining a table. */
export function rulesSummary(r: Rules, players = 4): string[] {
  void players;
  return [
    `Goal: ${GOALS[r.goal].blurb}`,
    'Everyone starts with $5,000 cash, a $5,000 bank note, 10 acres of hay, 10 acres of grain and 2 Sale Bills.',
    'Roll and move around the year. Passing Christmas pays the $5,000 town wage.',
    'Land in a harvest season once a year with that crop and roll for your check off the harvest chart, then pay a Bills Due card.',
    'In winter (Christmas to Planting Day) use Sale Bills at the end of your turn: 20% down, the rest on a bank note, up to $50,000 of credit.',
    'Grazing ridges are exclusive: whoever leases one keeps it. Short of cash, the bank lends; past the credit line, a forced sale.',
    'No turn timer.',
  ];
}
