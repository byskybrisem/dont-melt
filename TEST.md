# Doğrulama özeti (25 Aralık 2026, tam oyun ve dükkân)

| Kontrol | Ortam | Sonuç |
|---|---|---|
| `tests/browser.mjs dist`: açılış, dokunma, erime, duraklatma, kaybetme, tek dokunuşla yeniden başlama, kazanma, yıldız ve kristal kaydı, harita, küp alma, hediye, görev, ayar, dil, sıfırlama, sonsuz mod, ikinci şans, paylaşma görseli, günlük koşu, klavye, fare, beş mutfak, dört ekran boyu | Gerçek Chromium 158, 440×956, gerçek dokunma olayları, yazılımsal çizim | 54/54 |
| `ONLY=shop tests/browser.mjs`: tarayıcıda satış yok, fiyatlar, alma, vazgeçme, aynı ödemenin iki kez sayılmaması, iade, geri yükleme, Çifte Kristal, sıfırlama | Gerçek Chromium 158; App Store'un yerine test yanıt verir | 18/18 |
| `tests/level.test.mjs`: her desen ve parkur geçilebilir | Node | geçti; dikkatli bot 24/24, insan gibi oynayan bot 24/24 (ortalama %46 buz), dağınık bot 3/24 |
| `tools/levels.mjs`: 40 bölümün her biri | Node | hepsi geçilebilir, insan gibi oynayan bot her birinde 5/5 |
| `tests/save.test.mjs`: yıldız, görev, hediye, satın alma, ikinci şans, bozuk kayıt | Node | geçti |
| `tests/nogl.test.mjs`: WebGL2 yoksa anlaşılır hata ekranı | jsdom | geçti |
| Swift derlemesi ve imzasız Release arşivi | GitHub Mac, Xcode 26 | geçti |
| Uygulama içi testler: ağsız açılış, GL hatası 0, duraklatma, ısı sınırı, tam tur + kayıt + iPhone paylaşma ekranı, beş mutfak | iPhone Pro Max simülatörü | 7/7 |
| Gerçek dokunuş testleri: açılış, geçme, oynama, sürükleme, arka plandan dönüş, yeniden açılışta ilerleme, HDR'siz yedek, TR/EN mağaza ekranları | iPhone Pro Max simülatörü | 4/4 |
| Satın alma testleri: beş ürün ve fiyat, tekrar alma, geri yükleme, iade, ebeveyn onayı, yarıda kalan ödeme, mağaza yokken; bir de dokunarak alma | iOS 26.2 simülatörü, Xcode'un deneme mağazası (gerçek StoreKit çağrıları, gerçek para yok) | 7/7 + 1/1 |

- 60 saniyelik parkur simülatörde 53,0 sn sürdü, %63 buzla bitti; kare süresi ortanca 22 ms, p95 50 ms (en düşük kalite kademesi). Bu bulut Mac'in değeri, telefonun değil.
- Çizim yükü: kare başına 45–107 çizim çağrısı, 0,25–1,4 milyon üçgen (tüm geçişler toplamı). Aynı anda en çok üç mutfak bellekte tutulur.
- İndirme: 23 MB, 147 dosya; ilk açılışta yalnız ortak dosyalar ve açık mutfak iner.

- Xcode'un deneme mağazası iOS 26.5 simülatöründe komut satırından ürün vermiyor (Apple'ın bildiği hata, FB22237318); satın alma testleri bu yüzden 26.2'de koşar.

## Doğrulanmayanlar
- Gerçek App Store satın alması: ürünler App Store Connect'te açılmadan ve uygulama TestFlight'a çıkmadan denenemez.
- Gerçek iPhone: çalıştırılmadı. Kare hızı, ısınma, pil, ses, titreşim ve dokunma hissi bilinmiyor. Sayfa `#fps` ile açılınca kare hızı görünür.
- Zorluk ve ilgi gerçek oyuncuyla ölçülmedi; bölümler botlarla ayarlandı.
- Fotoğraflar'a kaydetme izni ve paylaşma hedefleri elle denenmedi; yalnız paylaşma ekranının açıldığı görüldü.
