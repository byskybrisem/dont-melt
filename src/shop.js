// The page's half of buying. The other half is ios/DontMelt/Shop.swift; in a browser there is no App Store and the shop only shows what the app sells.
import { native, post } from './platform.js'; import { PRODUCTS, byId, grant, revoke, sync } from './meta/shop.js';
export class Shop {
  /** g: {saves() -> every save object a purchase must reach, keep(), changed(event)} */
  constructor(g) { this.g = g; this.st = native ? 'load' : 'web'; this.price = {}; this.busy = null; this.note = ''; }
  load() { if (!native) return; this.st = 'load'; post('shop', { op: 'load', ids: PRODUCTS.map(p => p.id), packs: PRODUCTS.filter(p => p.pack).map(p => p.id) }); }
  buy(key) { const p = PRODUCTS.find(q => q.key === key); if (this.st !== 'ok' || this.busy || !p || !this.price[p.id]) return; this.busy = key; this.note = ''; post('shop', { op: 'buy', id: p.id }); this.g.changed('busy'); }
  restore() { if (!native || this.busy) return; this.busy = 'restore'; this.note = ''; post('shop', { op: 'restore' }); this.g.changed('busy'); }
  /** every answer of the app comes in here */
  on(m) {
    if (m.type === 'list') { this.price = Object.fromEntries(m.items); this.st = m.items.length ? (m.allowed === false ? 'off' : 'ok') : 'error'; return this.g.changed('list'); }
    if (m.type === 'bought') { let p = null; for (const s of this.g.saves()) p = grant(s, m.id, m.tx) || p; this.g.keep(); post('shop', { op: 'done', tx: m.tx }); /* only now may the App Store forget it */ if (p) { this.note = ''; this.g.changed('bought', p); } return; }
    if (m.type === 'revoked') { let p = null; for (const s of this.g.saves()) p = revoke(s, m.id, m.tx) || p; if (p) { this.g.keep(); this.g.changed('revoked', p); } return; }
    if (m.type === 'owned') { for (const s of this.g.saves()) sync(s, m.have, m.gone); this.g.keep(); return this.g.changed('owned'); }
    if (m.type === 'end') { /* a purchase or restore sheet closed: ok, cancel, pending, fail */ const was = this.busy; this.busy = null; this.note = m.how === 'ok' ? (was === 'restore' ? (m.count ? 'restored' : 'nothing') : '') : m.how === 'cancel' ? '' : m.how; this.g.changed('end'); }
  }
}
export { byId };
