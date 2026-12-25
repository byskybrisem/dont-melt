// What can be bought. This list is the only place to change a product: the game, the test store (tools/products.mjs) and the App Store list are all made from it.
// Prices are never written into the game. The app shows the one the App Store returns for the player's country; `try` and `usd` are only the proposal.
export const PREFIX = 'com.lvstedy.dontmelt.';
export const PRODUCTS = [
  { key: 'cubes', id: PREFIX + 'cubes.special', pack: true, try: 99.99, usd: 2.99, tr: ['Özel Küpler', 'Taç, roket, dinozor ve astronot küpü'], en: ['Special Cubes', 'Crown, rocket, dinosaur and astronaut'] },
  { key: 'double', id: PREFIX + 'crystals.double', pack: true, try: 129.99, usd: 3.99, tr: ['Çifte Kristal', 'Kristaller ikiye katlanır, yeniden don bedava'], en: ['Double Crystals', 'Crystals count twice, refreeze is free'] },
  { key: 'g500', id: PREFIX + 'crystals.500', gems: 500, try: 39.99, usd: 0.99, tr: ['500 Kristal', 'Küp açmak ve yeniden donmak için'], en: ['500 Crystals', 'For cubes and second chances'] },
  { key: 'g1500', id: PREFIX + 'crystals.1500', gems: 1500, try: 99.99, usd: 2.99, tr: ['1500 Kristal', 'Küp açmak ve yeniden donmak için'], en: ['1500 Crystals', 'For cubes and second chances'] },
  { key: 'g4000', id: PREFIX + 'crystals.4000', gems: 4000, try: 199.99, usd: 5.99, tr: ['4000 Kristal', 'Küp açmak ve yeniden donmak için'], en: ['4000 Crystals', 'For cubes and second chances'] },
];
export const byId = id => PRODUCTS.find(p => p.id === id), byKey = k => PRODUCTS.find(p => p.key === k), PACKS = PRODUCTS.filter(p => p.pack).map(p => p.key);
/** Books one paid transaction. The same one can arrive twice (the app was closed halfway), so its number is remembered. Returns the product when something was added. */
export function grant(s, id, tx) { const p = byId(id); if (!p || s.tx.includes(tx)) return null; s.tx = [...s.tx, tx].slice(-200); if (p.gems) s.gems += p.gems; else if (!s.packs.includes(p.key)) s.packs.push(p.key); return p; }
/** Apple gave the money back: a pack closes again, crystals go as far as there are any. */
export function revoke(s, id, tx) { const p = byId(id), k = '-' + tx; if (!p || s.tx.includes(k)) return null; if (p.gems) { if (!s.tx.includes(tx)) return null; s.gems = Math.max(0, s.gems - p.gems); } else s.packs = s.packs.filter(x => x !== p.key); s.tx = [...s.tx, k].slice(-200); return p; }
/** What the App Store says about the lasting packs. An unknown one keeps the state stored here, so playing without internet never takes a pack away. */
export function sync(s, have, gone) { for (const id of have) { const p = byId(id); if (p?.pack && !s.packs.includes(p.key)) s.packs.push(p.key); } for (const id of gone) { const p = byId(id); if (p?.pack) s.packs = s.packs.filter(k => k !== p.key); } }
