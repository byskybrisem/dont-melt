# Varlıklar, kaynakları ve lisansları

| Varlık | Kaynak | Lisans |
|---|---|---|
| Mutfak modülleri, engeller, dondurucu (`assets/*.json`) | Bu proje için kodla modellendi (`blender/kit.py`, `modules.py`, `props.py`) | Özgün |
| Pişmiş ışık ve renk atlasları, tezgâh ışık haritaları, yansıma haritaları (`*.webp`) | Yukarıdaki modellerden Blender Cycles ile üretildi | Özgün |
| Ahşap, çelik, taş, buzlanma dokuları (`*_a.jpg`, `*_n.jpg`) | `tools/textures.py`, matematiksel gürültüden | Özgün |
| Buhar ve gürültü dokuları (`puffs.png`, `noise2.png`) | `tools/puffs.py` | Özgün |
| Buz, su, alev, ısı gölgelendiricileri | `src/render/` | Özgün |
| Sesler | `src/audio.js` içinde anlık sentez; örnek/kayıt yok | Özgün |
| Three.js r185 (`src/lib/three.*.js`) | npm `three` | MIT (`src/lib/THREE_LICENSE.txt`) |
| Big Shoulders yazı tipi (`src/font.css`) | npm `@fontsource-variable/big-shoulders` | SIL OFL 1.1 (`src/lib/BigShoulders_OFL.txt`) |

Yalnız üretimde kullanılan, pakete girmeyen araçlar: Blender/bpy (GPL, çıktıya bulaşmaz), Intel Open Image Denoise (Apache 2.0), numpy, Pillow.
Etiketler ve kutulardaki baskılar soyut desenlerdir; gerçek marka yoktur. İlham alınan oyundan kod, malzeme, karakter, arayüz ya da ses alınmadı.

iOS paketi: `ios/` altındaki Swift kodu ve simge (`tools/icon.mjs`, `tools/icon_grade.py` ile oyunun kendi sahnesinden) özgündür. Apple çerçeveleri dışında kitaplık ya da SDK yoktur.
