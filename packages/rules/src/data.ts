// Data for Homestead Harvest. The mechanics follow the 1979 farm-economy board game; every name and line of text is our own.
import type { Bill, Fate, OtbKind, Ridge, Section, Space } from './types.js';

export const SEC: Section[] = [ // harvest sections on the 49-week track (0-based space ids)
  { id: 'winter', name: 'Winter', from: 0, to: 18, crop: null },
  { id: 'hay1', name: '1st Hay Cutting', from: 19, to: 22, crop: 'hay' },
  { id: 'cherry', name: 'Cherry Picking', from: 23, to: 25, crop: 'cherry' },
  { id: 'hay2', name: '2nd Hay Cutting', from: 26, to: 28, crop: 'hay' },
  { id: 'wheat', name: 'Wheat Harvest', from: 29, to: 33, crop: 'wheat' },
  { id: 'hay3', name: '3rd Hay Cutting', from: 34, to: 35, crop: 'hay' },
  { id: 'stock', name: 'Cattle Sale', from: 36, to: 39, crop: 'cows' },
  { id: 'hay4', name: '4th Hay Cutting', from: 40, to: 41, crop: 'hay' },
  { id: 'apple', name: 'Apple Picking', from: 42, to: 45, crop: 'apple' },
  { id: 'corn', name: 'Corn Harvest', from: 46, to: 48, crop: 'corn' }
];
/** Sale Bills can be used from Christmas through Planting Day (spaces 0 to 14). */
export const BUY_LAST = 14;

export const SP: Space[] = [
  { m: 'Dec 25', t: 'Christmas at the Homestead', f: 'Land here: $1,000 Christmas bonus. Passing pays your $5,000 town wage.', a: { cash: 1000 }, corner: 1 },
  { m: 'Jan 1', t: 'Bank interest', f: 'Pay the bank 10% of your notes.', a: { interest: 0.1 } },
  { m: 'Jan 2', t: 'Snowed in', f: 'Snowed in by the stove. Draw a Sale Bill.', a: { otb: 1 } },
  { m: 'Jan 3', t: 'Hard freeze', f: 'Water troughs freeze solid. Pay $500 if you own cattle.', a: { ifCows: -500 } },
  { m: 'Jan 4', t: 'Mild spell', f: 'Easy winter. Every hay harvest you make this year is doubled.', a: { hayYear: 2 } },
  { m: 'Feb 1', t: 'Early thaw', f: 'In the field two weeks early. Collect $1,000.', a: { cash: 1000 } },
  { m: 'Feb 2', t: 'Mired in mud', f: 'Pickup sunk to the axles in the corral. Draw an Almanac card.', a: { fate: 1 } },
  { m: 'Feb 3', t: 'Soft ground', f: 'Ground is ready early. Go straight to Planting Day.', a: { goto: 14 } },
  { m: 'Feb 4', t: 'Rained out', f: 'Rain all week. Draw a Sale Bill.', a: { otb: 1 } },
  { m: 'Mar 1', t: 'Winter kill', f: 'Your wheat froze out. Pay $2,000 to reseed.', a: { ifGrain: -2000 } },
  { m: 'Mar 2', t: 'Late plowing', f: 'Plowing starts late. Pay $500.', a: { cash: -500 } },
  { m: 'Mar 3', t: 'Bad back', f: 'Threw your back out. Go back to January, week 2.', a: { back: 2 } },
  { m: 'Mar 4', t: 'Frost watch', f: 'Smudge pots burn all night in the orchard. Pay $2,000 if you own fruit.', a: { ifFruit: -2000 } },
  { m: 'Apr 1', t: 'Day off', f: 'Plowing is done. Take a day off and draw a Sale Bill.', a: { otb: 1 } },
  { m: 'Apr 2', t: 'Planting Day', f: 'Corn goes in right on time. Your corn harvest is doubled this year.', a: { cornYear: 2 }, corner: 1 },
  { m: 'Apr 3', t: 'Washed out', f: 'Rain shuts down field work. Pay $500.', a: { cash: -500 } },
  { m: 'Apr 4', t: 'Broken chain', f: 'Drive chain snaps on the planter. Pay $1,000.', a: { cash: -1000 } },
  { m: 'May 1', t: 'Green valley', f: 'The whole valley greens up. Collect $500.', a: { cash: 500 } },
  { m: 'May 2', t: 'Wind storm', f: 'Wind blows out the corn seed. Pay $500 to replant.', a: { cash: -500 } },
  { m: 'May 3', t: 'Prime cutting', f: 'Hay cut at exactly the right time. Collect a $1,000 bonus.', a: { cash: 1000 } },
  { m: 'May 4', t: 'Holiday weekend', f: 'Long weekend in town. Draw a Sale Bill.', a: { otb: 1 } },
  { m: 'Jun 1', t: 'Soaked windrows', f: 'Rain hits your hay before baling. This hay check is cut in half.', a: { mod: 0.5 } },
  { m: 'Jun 2', t: 'Growing weather', f: 'Warm nights, good rain. Collect $500.', a: { cash: 500 } },
  { m: 'Jun 3', t: 'Split cherries', f: 'A cloudburst splits the cherries. This cherry check is cut in half.', a: { mod: 0.5 } },
  { m: 'Jun 4', t: 'Dust storm', f: 'Dust storm rolls through. Draw an Almanac card.', a: { fate: 1 } },
  { m: 'Jul 4', t: 'Fourth of July Picnic', f: 'Fireworks over the grange hall. Nothing to pay today.', a: {}, corner: 1 },
  { m: 'Jul 1', t: 'Second cutting', f: 'Perfect weather for second cutting. This hay check is doubled.', a: { mod: 2 } },
  { m: 'Jul 2', t: 'Scorcher', f: 'Too hot to work. Draw a Sale Bill.', a: { otb: 1 } },
  { m: 'Jul 3', t: '112 in the shade', f: 'Take your hay check, then mop your brow and go to the Harvest Moon Social.', a: { goto: 36 } },
  { m: 'Jul 4', t: 'Heads filling', f: 'Wheat heads fill out beautifully. Add $50 per acre to this wheat check.', a: { perAcre: 50 } },
  { m: 'Aug 1', t: 'Ahead of schedule', f: 'Farming like an old hand. Go ahead to February, week 4, and collect your $5,000 wage.', a: { goto: 8 } },
  { m: 'Aug 2', t: 'Thunderheads', f: 'Storm clouds build. Collect $1,000 if you own a harvester.', a: { ifHarvester: 1000 } },
  { m: 'Aug 3', t: 'Clean finish', f: 'Wheat is in without one breakdown. Collect $500.', a: { cash: 500 } },
  { m: 'Aug 4', t: 'Sprouted wheat', f: 'Rain sprouts wheat still standing. Take $50 per acre off this wheat check.', a: { perAcre: -50 } },
  { m: 'Sep 1', t: 'Tractor run', f: 'Tractor owners: bale your hay, then drive to November, week 3, collect $1,000 there and pick your fruit.', a: { tractorGoto: 45 } },
  { m: 'Sep 2', t: 'County fair', f: 'Blue skies at the county fair. Draw a Sale Bill.', a: { otb: 1 } },
  { m: 'Sep 21', t: 'Harvest Moon Social', f: 'The harvest moon smiles on you. Collect $500.', a: { cash: 500 }, corner: 1 },
  { m: 'Sep 3', t: 'Market slump', f: 'Cattle prices slide. This cattle check is cut in half.', a: { mod: 0.5 } },
  { m: 'Sep 4', t: 'Moth damage', f: 'Moths get into the apples. Pay $2,000 if you own fruit.', a: { ifFruit: -2000 } },
  { m: 'Oct 1', t: 'Warm spell', f: 'Summer lingers. Collect $500.', a: { cash: 500 } },
  { m: 'Oct 2', t: 'Bird season', f: 'Good pheasant hunting. Draw an Almanac card.', a: { fate: 1 } },
  { m: 'Oct 3', t: 'Baler parked', f: 'Park the baler for winter. Draw a Sale Bill.', a: { otb: 1 } },
  { m: 'Oct 4', t: 'Deer camp', f: 'Off to deer camp. Draw an Almanac card.', a: { fate: 1 } },
  { m: 'Nov 1', t: 'Ditches shut', f: 'Irrigation is shut off for the year. Draw a Sale Bill.', a: { otb: 1 } },
  { m: 'Nov 2', t: 'Winding down', f: 'Harvest winds up in fine weather. Collect $500.', a: { cash: 500 } },
  { m: 'Nov 3', t: 'Weather holds', f: 'Clear and dry. Collect $1,000.', a: { cash: 1000 } },
  { m: 'Nov 4', t: 'Early freeze', f: 'An early freeze nips next year’s buds. Pay $1,000 if you own fruit.', a: { ifFruit: -1000 } },
  { m: 'Dec 1', t: 'Picking weather', f: 'Cold and dry, perfect for picking field corn. Collect $500.', a: { cash: 500 } },
  { m: 'Dec 2', t: 'First snow', f: 'First snow of the year. Draw an Almanac card.', a: { fate: 1 } }
];
export const N = SP.length;

export const RIDGES: Ridge[] = [
  { id: 'juniper', name: 'Juniper Ridge', cows: 20, lease: 10000 },
  { id: 'coyote', name: 'Coyote Ridge', cows: 30, lease: 15000 },
  { id: 'thunder', name: 'Thunderhead Ridge', cows: 40, lease: 20000 },
  { id: 'eagle', name: 'Eagle Rock Ridge', cows: 50, lease: 25000 }
];
export const RID: Record<string, Ridge> = Object.fromEntries(RIDGES.map(r => [r.id, r]));

export const OTB: Record<OtbKind, { n: number; title: string; what: string; price: number; note: string }> = {
  hay: { n: 5, title: 'Neighbor Retiring', what: '10 acres of hay ground', price: 20000, note: '$2,000 an acre' },
  grain: { n: 5, title: 'Estate Auction', what: '10 acres of grain ground', price: 20000, note: '$2,000 an acre' },
  fruit: { n: 6, title: 'Orchard Foreclosure', what: '5 acres of fruit trees', price: 25000, note: '$5,000 an acre' },
  cows: { n: 6, title: 'Cattle Auction', what: '10 bred cows', price: 5000, note: '$500 a head' },
  tractor: { n: 3, title: 'Farm Sale', what: 'A used tractor', price: 10000, note: 'runs good' },
  harvester: { n: 3, title: 'Implement Sale', what: 'A used combine harvester', price: 10000, note: 'field ready' },
  juniper: { n: 3, title: 'Grazing Lease', what: 'Lifetime lease on Juniper Ridge + 20 bred cows', price: 20000, note: '$10,000 lease, $500 a head' },
  coyote: { n: 3, title: 'Grazing Lease', what: 'Lifetime lease on Coyote Ridge + 30 bred cows', price: 30000, note: '$15,000 lease, $500 a head' },
  thunder: { n: 3, title: 'Grazing Lease', what: 'Lifetime lease on Thunderhead Ridge + 40 bred cows', price: 40000, note: '$20,000 lease, $500 a head' },
  eagle: { n: 3, title: 'Grazing Lease', what: 'Lifetime lease on Eagle Rock Ridge + 50 bred cows', price: 50000, note: '$25,000 lease, $500 a head' }
};
/** Feed bill per cow on the Bills Due card. Still to be checked against a printed card (some versions say $500). */
export const FEED_PER_COW = 100;

export const BILLS: Bill[] = [];
function bills(n: number, e: Bill['e'], amt: number, title: string, text: string) { for (let i = 0; i < n; i++) BILLS.push({ e, amt, title, text }); }
  bills(2, 'pay', 500, 'Breakdown', 'The baler throws a bearing. Pay $500.');
bills(2, 'pay', 1000, 'Waiting on Parts', 'The combine sits in the shop a week. Pay $1,000.');
bills(2, 'pay', 500, 'Parts Counter', 'Your tab at the implement dealer. Pay $500.');
bills(2, 'pay', 1000, 'Diesel Delivery', 'The fuel truck came by. Pay $1,000.');
bills(2, 'perAcre', 100, 'Fertilizer', 'Spring fertilizer bill. Pay $100 for every acre you farm.');
bills(2, 'pay', 3000, 'Seed Bill', 'Seed is paid for at harvest. Pay $3,000.');
bills(2, 'interest', 0.1, 'Half-Year Interest', 'Interest is due at the bank. Pay 10% of your notes.');
bills(2, 'noTractor', 2000, 'Hired Tractor', 'You rented a tractor. Pay $2,000 if you do not own one.');
bills(2, 'noHarvester', 2000, 'Hired Combine', 'You hired a custom combine. Pay $2,000 if you do not own a harvester.');
bills(1, 'pay', 1500, 'Property Tax', 'County land tax is due. Pay $1,500.');
bills(1, 'pay', 1500, 'Insurance', 'Farm and barn insurance. Pay $1,500.');
bills(1, 'pay', 500, 'Pump Power', 'The electric co-op bills for irrigation pumps. Pay $500.');
bills(1, 'perGrain', 100, 'Wireworms', 'Wireworms in the grain ground. Pay $100 per grain acre to treat it.');
bills(1, 'ifCows', 500, 'Vet Call', 'The vet came out for the herd. Pay $500 if you own cattle.');
bills(1, 'perCow', FEED_PER_COW, 'Feed Store', `Winter feed and mineral. Pay $${FEED_PER_COW} per cow you own.`);

export const FATE: Fate[] = [
  { e: 'interest', v: 0.1, title: 'Rates Go Up', text: 'The bank raises its rates. Pay 10% of your notes as extra interest.' },
  { e: 'garnish', title: 'Tax Audit', text: 'The tax office finds a mistake on your return. For the rest of this year you still pay Bills Due at harvest, but collect no harvest checks.' },
  { e: 'ash', title: 'Ash Cloud', text: 'The mountain blows its top and the ash misses you. Clean hay is scarce: collect $500 per hay acre. Every other farmer rolls: on an even roll they pay $100 per hay acre to clean up.' },
  { e: 'perFruit', v: -300, title: 'Cutworms', text: 'Cutworms chew the fruit buds and the spray is banned. Pay $300 per fruit acre.' },
  { e: 'aunt', title: 'Aunt Opal’s Will', text: 'Great-Aunt Opal leaves you 10 acres of hay, if you can pay $10,000 in cash for the taxes and the last of her mortgage.' },
  { e: 'perHay', v: 100, title: 'Show Horses', text: 'City folks next door buy your best hay for their show horses. Collect $100 per hay acre.' },
  { e: 'noTractor', v: 3000, title: 'Hired Help', text: 'Custom hire bill. If you have no tractor, pay $3,000.' },
  { e: 'noTractor', v: 3000, title: 'Hired Help', text: 'Custom hire bill. If you have no tractor, pay $3,000.' },
  { e: 'noHarvester', v: 2500, title: 'Grain Embargo', text: 'An embargo hits while you wait for the custom combine. Pay $2,500 if you do not own a harvester.' },
  { e: 'cull', title: 'Bad Feed', text: 'A contaminated load of feed. The inspector orders the cattle on your home place destroyed, with no payment. Cattle on leased ridges are safe.' },
  { e: 'ifCows', v: 2000, title: 'Held Calves', text: 'You held some calves back and the market jumped. Collect $2,000 if you own cattle.' },
  { e: 'perFruit', v: -500, title: 'Orchard Quarantine', text: 'A fruit fly turns up in your trap and the export buyer walks. Pay $500 per fruit acre.' },
  { e: 'drought', title: 'Drought Year', text: 'Dry as a bone. Go back to January, week 2. You will not collect your $5,000 wage for the year you lose.' },
  { e: 'perAcre', v: 100, title: 'Gas Lease', text: 'A drilling outfit leases your mineral rights. Collect $100 per acre you farm.' },
  { e: 'cash', v: 2000, title: 'Export Sale', text: 'A big overseas wheat sale lifts prices. Collect $2,000.' },
  { e: 'weeds', title: 'Weedy Wheat', text: 'Too windy to spray this spring. Your wheat harvest is cut in half for the rest of the year.' },
  { e: 'perFruit', v: -1000, title: 'Truckers Strike', text: 'Fruit rots on the docks. Pay $1,000 per fruit acre.' },
  { e: 'cherry', title: 'Cherry Scare', text: 'A TV scare over orchard spray sinks cherry prices. Your cherry check is cut in half this year, if you have not picked yet.' },
  { e: 'perGrain', v: 100, title: 'Disaster Relief', text: 'A federal disaster payment comes through. Collect $100 per grain acre.' },
  { e: 'cash', v: -7000, title: 'Income Tax', text: 'Income tax time. Pay $7,000.' },
  { e: 'cash', v: 1000, title: 'Co-op Holds Out', text: 'Your marketing co-op held out for a better price and won. Collect $1,000.' },
  { e: 'combine', v: 2000, title: 'Custom Combining', text: 'You hire out your combine. If you own a harvester, collect $2,000 from every farmer who does not.' },
  { e: 'calves', title: 'Heavy Calves', text: 'Good records and sharp management pay off at weaning. Collect 50% more on your cattle checks for the next two years.' }
];
export const CHART = {
  hay: [400, 600, 1000, 1500, 2200, 3000], // per 10 acres
  cows: [1400, 2000, 2800, 3800, 5000, 7500], // per 10 head
  fruit: [2000, 3500, 6000, 9000, 13000, 17500], // per 5 acres
  grainV: [800, 1500, 2500, 3800, 5300, 7000], // first 10 acres
  grainM: [[700, 800], [1500, 1500], [2500, 2500], [3700, 3800], [5200, 5300], [7000, 7000]]
};
export const CREDIT = 50000;
export const WAGE = 5000;
export const GOAL = 250000;
export const COLORS = ['#c0392b', '#2e6fb5', '#d99a1e', '#3f8a3a', '#7d4fa3', '#1f8f8a'];
export const CROPNAME: Record<string, string> = { hay: 'Hay', wheat: 'Wheat', corn: 'Corn', cherry: 'Cherries', apple: 'Apples', cows: 'Cattle' };
