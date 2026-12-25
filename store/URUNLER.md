# Uygulama içi satın almalar
Bu dosya `src/meta/shop.js` içinden üretilir (`node tools/products.mjs`). Fiyatlar öneridir; oyunda her zaman App Store'un gösterdiği fiyat yazar.

| Sıra | Product ID | Tür | Referans adı | TR ad | TR açıklama | EN ad | EN açıklama | Öneri (TR) | Öneri (ABD) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `com.lvstedy.dontmelt.cubes.special` | Non-Consumable | Special Cubes | Özel Küpler | Taç, roket, dinozor ve astronot küpü | Special Cubes | Crown, rocket, dinosaur and astronaut | 99,99 TL | 2.99 USD |
| 2 | `com.lvstedy.dontmelt.crystals.double` | Non-Consumable | Double Crystals | Çifte Kristal | Kristaller ikiye katlanır, yeniden don bedava | Double Crystals | Crystals count twice, refreeze is free | 129,99 TL | 3.99 USD |
| 3 | `com.lvstedy.dontmelt.crystals.500` | Consumable | 500 Crystals | 500 Kristal | Küp açmak ve yeniden donmak için | 500 Crystals | For cubes and second chances | 39,99 TL | 0.99 USD |
| 4 | `com.lvstedy.dontmelt.crystals.1500` | Consumable | 1500 Crystals | 1500 Kristal | Küp açmak ve yeniden donmak için | 1500 Crystals | For cubes and second chances | 99,99 TL | 2.99 USD |
| 5 | `com.lvstedy.dontmelt.crystals.4000` | Consumable | 4000 Crystals | 4000 Kristal | Küp açmak ve yeniden donmak için | 4000 Crystals | For cubes and second chances | 199,99 TL | 5.99 USD |

- Family Sharing: hepsinde kapalı.
- İnceleme görseli: dükkân ekranı (`store/dukkan-inceleme.jpg`), beş üründe de aynı görsel kullanılabilir.
- İnceleme notu: "Shop opens after level 2 from the crystal counter at the top left. All levels can be finished without buying anything. Restore Purchases is at the bottom of the Shop and in Settings."
- Product ID bir kez kaydedilince değiştirilemez ve silinse bile yeniden kullanılamaz.
