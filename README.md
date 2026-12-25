# DON'T MELT

Canlıymış gibi kayan bir buz küpünü sıcak mutfak tezgâhlarından dondurucuya ulaştırdığın 3B mobil oyun. Tek parmak, internetsiz. Hesap, sunucu, reklam ve izleme yok; ilerleme yalnız cihazda durur. iPhone uygulamasında isteğe bağlı satın alma var.

## Çalıştırma
Derleme adımı yok. Klasörü herhangi bir statik sunucudan aç: `npx http-server . -p 8080` → `http://localhost:8080`. (Dosyaya çift tıklamak yetmez, modüller http ister.)
`tools/dist.sh` yüklenen klasörü (`dist/`) üretir. Sayfayı `#fps` ile açarsan kare hızı, kalite kademesi ve çizim sayısı görünür.

## Oyunda ne var
- **Açılış:** oyunun kendi motorunda çekilen 11 saniyelik film, geçilebilir. İlk ana ekranda yalnız Oyna vardır; koleksiyon ve görevler 2., sonsuz mod 3., günlük koşu 5. bölümden sonra açılır.
- **40 bölüm, 5 mutfak:** Ahşap Mutfak, Çelik Hat, Taş Servis, Pastane, Gece Pazarı. Her bölümde üç yıldız: dondurucuya ulaş, yeterince buzla bitir, kristalleri topla. Son mutfaklar yıldızla açılır.
- **Sonsuz mod** gitgide hızlanır. **Günün koşusu** herkese aynı parkurdur, 60 saniye.
- **15 küp:** içine donmuş bir şey olan buzlar; kristalle ya da yıldızla açılır, oynanışı değiştirmez. Eriyince içindeki tezgâhta kalır.
- **Dükkân (yalnız iPhone):** Özel Küpler ve Çifte Kristal bir kez alınır, kristaller tükenir. Ürünler tek yerde durur: `src/meta/shop.js`; `node tools/products.mjs` test mağazasını ve `store/URUNLER.md` listesini ondan üretir. 40 bölümün hepsi ödemeden biter.
- Günlük hediye, üçlü görevler, koşu başına bir kez "yeniden don", paylaşma görseli.
- Tek parmak sürükle, fareyi oynat ya da ← → / A D. Boşluk/Enter: başla, yeniden başla.
- Buz sürekli erir; çarpma ve sıcak yüzey daha çok eritir. Kırık buz büyütür, dondurma dört saniye korur, tereyağı hızlandırır, kıl payı geçiş biraz buz geri verir.
- Engeller: döküm tava, alevli tava, raylı tava, rezistans, buhar jeti, zemin buharı, ısı perdesi, satır, dökülen çaydanlık, kaynayan karamel, teppan. Hepsi önce ışık, köz, gölge ya da uyarı lambasıyla haber verir ve her bölümün tohumu çözücüyle geçilebilir diye doğrulanmıştır (`tools/levels.mjs`).

## Yapı
| Yol | İş |
|---|---|
| `src/core/` | Oyun kuralları: ayarlar, parkur, bölümler, simülasyon. DOM ve çizim bilmez, başka kabuğa olduğu gibi taşınır |
| `src/render/` | Three.js sahnesi: `world` pişmiş mutfak + tezgâh, `ice` buz gölgelendiricisi, `hazards`, `fx` su izi/buhar/alev, `post`, `view` kare akışı |
| `src/meta/` | Kayıt, yıldızlar, küpler, görevler, satılan ürünler, TR/EN metinler |
| `src/shop.js`, `ios/DontMelt/Shop.swift` | Satın almanın sayfa ve StoreKit 2 tarafı |
| `src/main.js`, `src/ui.js`, `src/intro.js`, `src/share.js`, `src/audio.js` | Akış, ekranlar, açılış, paylaşma görseli, sentezlenen ses |
| `blender/` | Mutfağı kodla modelleyen ve ışığını Cycles ile pişiren betikler (`python bake.py 2048 48 A1`, `props.py 1536 32`, `props2.py bake 1536 64`; `pip install bpy`) |
| `tools/` | Doku üretimi, paketleme |
| `tests/` | `level.test.mjs` geçilebilirlik, `save.test.mjs` kayıt, `browser.mjs` gerçek Chromium'da dokunuşla uçtan uca test, `look.mjs`/`kitchens.mjs`/`intro.mjs` kare alma (son üçü ayrıca `npm i --no-save gl@next sharp pngjs jsdom` ister) |

## Kare akışı
Su izi haritası → tezgâh yansıması için aynalı sahne → buzun arkasını kırması için saydamsız sahne → 4x MSAA HDR ana sahne → bloom, ısı bozulması, ton eşleme. Mutfağın ışığı önceden pişmiş olduğundan gerçek zamanlı gölge ya da ışık hesabı yoktur.
Kalite 6 kademe; 43 fps altında çözünürlük kendiliğinden iner.

## iOS
Yerel Swift kabuğu `ios/` altında; ayrıntı `IOS.md`.

## Testler
`TEST.md`: ne ölçüldü, ne ölçülemedi.

## Kaynak ve lisans
`ASSETS.md` dosyasına bak.
