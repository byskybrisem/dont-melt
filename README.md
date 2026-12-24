# DON'T MELT

Canlıymış gibi kayan bir buz küpünü, sıcak bir endüstriyel mutfak tezgâhında 60 saniye içinde dondurucuya ulaştırdığın 3B mobil oyun prototipi. Hesap, sunucu, reklam, satın alma ve izleme yok; rekor yalnız cihazda (`localStorage`) durur.

## Çalıştırma
Derleme adımı yok. Klasörü herhangi bir statik sunucudan aç: `npx http-server . -p 8080` → `http://localhost:8080`. (Dosyaya çift tıklamak yetmez, modüller http ister.)
`tools/dist.sh` yüklenen klasörü (`dist/`) üretir. Sayfayı `#fps` ile açarsan kare hızı, kalite kademesi ve çizim sayısı görünür.

## Oynanış
- Tek parmak sürükle (göreli), fareyi oynat ya da ← → / A D. Boşluk/Enter: başla, yeniden başla.
- Buz sürekli erir; çarpma ve sıcak yüzey daha çok eritir. Kırık buz +%3, kıl payı geçiş +%0,8.
- Engeller: kızgın döküm tava, alevli tava, raylı tava, rezistans, yandan buhar jeti, zemin buharı, boşluklu ısı perdesi. Hepsi önce ışık, köz ya da uyarı lambasıyla haber verir.
- 22 elle yazılmış desen, 5 zorluk kademesi; her tur farklı dizilir. `src/core/level.js` içindeki çözücü her desenin geçilebildiğini kanıtlar.

## Yapı
| Yol | İş |
|---|---|
| `src/core/` | Oyun kuralları: ayarlar, parkur, simülasyon. DOM ve çizim bilmez, başka kabuğa olduğu gibi taşınır |
| `src/render/` | Three.js sahnesi: `world` pişmiş mutfak + tezgâh, `ice` buz gölgelendiricisi, `hazards`, `fx` su izi/buhar/alev, `post`, `view` kare akışı |
| `src/main.js`, `src/audio.js` | Girdi, arayüz, uyarlanır kalite, sentezlenen ses |
| `blender/` | Mutfağı kodla modelleyen ve ışığını Cycles ile pişiren betikler (`python bake.py 2048 24 A1`, `props.py 1536 32`; `pip install bpy`) |
| `tools/` | Doku üretimi, paketleme |
| `tests/` | `level.test.mjs` geçilebilirlik, `app.test.mjs` sayfanın uçtan uca testi, `browser.mjs` Playwright ile gerçek tarayıcı testi, `look.mjs`/`scenes.mjs` kare alma |

## Kare akışı
Su izi haritası → tezgâh yansıması için aynalı sahne → buzun arkasını kırması için saydamsız sahne → 4x MSAA HDR ana sahne → bloom, ısı bozulması, ton eşleme. Mutfağın ışığı önceden pişmiş olduğundan gerçek zamanlı gölge ya da ışık hesabı yoktur.
Kalite 6 kademe; 43 fps altında çözünürlük kendiliğinden iner.

## iOS'a taşıma
Oyun tek bir WebGL2 tuvali ve göreli dosyalardan oluşur. Capacitor ya da WKWebView kabuğuna `dist/` klasörü olduğu gibi konur; ağ gerekmez. Titreşim için kabukta `UIImpactFeedbackGenerator`, `src/main.js` içindeki `navigator.vibrate` satırına bağlanır. `src/core` ayrıca Swift/Unity/Godot'ya çevrilebilecek kadar küçüktür.

## Testler
`TEST.md`: ne ölçüldü, ne ölçülemedi.

## Kaynak ve lisans
`ASSETS.md` dosyasına bak.
