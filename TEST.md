# Doğrulama özeti (24 Aralık 2026, prototip 1)

Ortam: Node + jsdom + yazılımsal WebGL2 (ANGLE/llvmpipe). Bu gerçek bir tarayıcı DEĞİL ve hızı telefonu temsil etmez.

| Kontrol | Sonuç |
|---|---|
| `tests/app.test.mjs dist` (yükleme, dokunuşla başlama, sürükleme, sürekli erime, çarpma, duraklatma, kaybetme, tek dokunuşla yeniden başlama, dondurucuya tam tur, rekor kaydı, klavye, fare, ses düğmesi) | 21/21 |
| Aynı testin `?lang=en` koşusu | 18/21; kalan 3 kontrol Türkçe metin arıyor, oyun akışı aynı |
| `tests/level.test.mjs 3000` | 3000 parkurda geçilemeyen 0, en dar koridor 0,50 birim, tur başına 34–44 engel |
| Dikkatli bot | 60/60 kazandı, ortalama %58 buz, 53,6 sn |
| Dağınık bot | 60/60 kazandı, ortalama %42 buz, 2,5 çarpma |
| Hiç dokunmayan bot | 0/60, yolun yaklaşık %29'unda eridi |
| Çizim yükü | kare başına 52–94 çizim çağrısı, 460–965 bin üçgen (tüm geçişler toplamı) |
| İndirme | yaklaşık 14 MB, 67 dosya |
| Doku belleği | yaklaşık 215 MB (hesap, ölçüm değil) |

## iOS turu (24 Aralık, commit sonrası)
- Oyun testi HDR ve yedek (8 bit, MSAA kapalı) çizimde: 21/21 ve 21/21. WebGL2 yoksa: anlaşılır hata ekranı ve "Tekrar dene" düğmesi (`tests/nogl.test.mjs`, 2/2).
- Çizim sırasında GL hatası: 0 (4 ayrı noktada).
- Swift dosyaları: yalnız sözdizimi denetlendi. Xcode derlemesi, simülatör ve XCTest henüz ÇALIŞTIRILMADI (Mac gerekiyor).

## Doğrulanmayanlar
- Gerçek tarayıcı (Safari/Chrome) ve gerçek iPhone: çalıştırılmadı. `tests/browser.mjs` yazıldı, hiç koşulmadı.
- Gerçek kare hızı, ısınma ve pil. Telefonda sayfa `#fps` ile açılınca kare hızı görünür.
- iOS'ta ses, güvenli alan ve dokunma hissi. Arayüz yerleşimi yalnız ayrı bir CSS motorunda kontrol edildi.
- Rekorun sayfa yeniden açıldıktan sonra da görünmesi (yalnız kaydedildiği test edildi).
