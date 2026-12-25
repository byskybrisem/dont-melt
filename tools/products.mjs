// From src/meta/shop.js: the StoreKit test stores for Xcode and the list to type into App Store Connect. node tools/products.mjs
import fs from 'fs'; import { PRODUCTS } from '../src/meta/shop.js';
for (const p of PRODUCTS) for (const l of ['tr', 'en']) { if (p[l][0].length > 30 || p[l][1].length > 45) throw new Error(`too long for App Store Connect: ${p.key} ${l} ${p[l].map(s => s.length)}`); }
const file = { identifier: 'D0E7A11C', nonRenewingSubscriptions: [], products: PRODUCTS.map((p, i) => ({ displayPrice: String(p.try), familyShareable: false, internalID: 'D0E7A1' + String(10 + i), localizations: [['tr', 'tr'], ['en_US', 'en']].map(([locale, l]) => ({ description: p[l][1], displayName: p[l][0], locale })), productID: p.id, referenceName: p.en[0], type: p.pack ? 'NonConsumable' : 'Consumable' })), settings: { _failTransactionsEnabled: false, _locale: 'tr', _storefront: 'TUR', _storeKitErrors: [] }, subscriptionGroups: [], version: { major: 3, minor: 0 } };
for (const d of ['Tests', 'UITests']) fs.writeFileSync(new URL(`../ios/${d}/DontMelt.storekit`, import.meta.url), JSON.stringify(file, null, 2) + '\n');
const money = (v, c) => v.toFixed(2).replace('.', c === 'TRY' ? ',' : '.') + (c === 'TRY' ? ' TL' : ' USD');
fs.writeFileSync(new URL('../store/URUNLER.md', import.meta.url), `# Uygulama içi satın almalar
Bu dosya \`src/meta/shop.js\` içinden üretilir (\`node tools/products.mjs\`). Fiyatlar öneridir; oyunda her zaman App Store'un gösterdiği fiyat yazar.

| Sıra | Product ID | Tür | Referans adı | TR ad | TR açıklama | EN ad | EN açıklama | Öneri (TR) | Öneri (ABD) |
|---|---|---|---|---|---|---|---|---|---|
${PRODUCTS.map((p, i) => `| ${i + 1} | \`${p.id}\` | ${p.pack ? 'Non-Consumable' : 'Consumable'} | ${p.en[0]} | ${p.tr[0]} | ${p.tr[1]} | ${p.en[0]} | ${p.en[1]} | ${money(p.try, 'TRY')} | ${money(p.usd, 'USD')} |`).join('\n')}

- Family Sharing: hepsinde kapalı.
- İnceleme görseli: dükkân ekranı (\`store/dukkan-inceleme.jpg\`), beş üründe de aynı görsel kullanılabilir.
- İnceleme notu: "Shop opens after level 2 from the crystal counter at the top left. All levels can be finished without buying anything. Restore Purchases is at the bottom of the Shop and in Settings."
- Product ID bir kez kaydedilince değiştirilemez ve silinse bile yeniden kullanılamaz.
`); console.log(PRODUCTS.length, 'products');
