export type Crop = 'hay' | 'cherry' | 'wheat' | 'cows' | 'apple' | 'corn';
export type RidgeId = 'juniper' | 'coyote' | 'thunder' | 'eagle';
export type OtbKind = 'hay' | 'grain' | 'fruit' | 'cows' | 'tractor' | 'harvester' | RidgeId;

/** A stretch of the year's track. Landing in a crop section once a year brings in that harvest. */
export interface Section { id: string; name: string; from: number; to: number; crop: Crop | null }

export interface SpaceAction {
  cash?: number; interest?: number; otb?: number; fate?: number;
  ifCows?: number; ifFruit?: number; ifGrain?: number; ifHarvester?: number;
  hayYear?: number; cornYear?: number; goto?: number; back?: number; tractorGoto?: number;
  /** Multiplies this harvest check. */
  mod?: number;
  /** Dollars per grain acre added to (or taken off) this wheat check. */
  perAcre?: number;
}

/** One square: m = week label, t = short title, f = full text, a = what happens. */
export interface Space { m: string; t: string; f: string; a: SpaceAction; corner?: number }

export interface Ridge { id: RidgeId; name: string; cows: number; lease: number }

export interface Bill { e: 'pay' | 'perAcre' | 'perGrain' | 'interest' | 'noTractor' | 'noHarvester' | 'ifCows' | 'perCow'; amt: number; title: string; text: string }

export interface Fate {
  e: 'interest' | 'garnish' | 'ash' | 'perFruit' | 'aunt' | 'perHay' | 'noTractor' | 'noHarvester' | 'cull' | 'ifCows' | 'drought'
    | 'perAcre' | 'cash' | 'weeds' | 'cherry' | 'perGrain' | 'combine' | 'calves';
  v?: number; title: string; text: string;
}

/** Bot strength: 1 Greenhorn, 2 Hired Hand, 3 Foreman, 4 Cattle Baron. */
export type BotLevel = 1 | 2 | 3 | 4;
