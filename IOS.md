# iOS uygulaması
- `ios/` yerel Swift kabuğu. Dış bağımlılık ve SDK yok. Oyun `Web/` klasörü olarak pakete kopyalanır ve `dontmelt://app/` adresinden sunulur, ağ kullanılmaz.
- **Neden WKWebView?** Oyunun bütün gölgelendiricileri WebGL2 ile yazıldı; WKWebView bunu Metal üzerinde çalıştırır, sahne birebir korunur. Capacitor aynı görünümü kullanır ama eklenti katmanı getirir; burada gereken tek şey titreşim, kayıt ve ısı bilgisi olduğundan küçük bir kabuk yetti. Metal'e baştan yazmak görselliği yeniden kurmak demekti.
- Bundle ID `com.lvstedy.dontmelt`, sürüm 1.0.0, en az iOS 16.4, yalnız iPhone, dikey.
- `ios/genproj.py` Xcode projesini üretir. `ios/Tests` gerçek WKWebView içinde, `ios/UITests` gerçek dokunuşla çalışır.

## Derleme (`.github/workflows/ios.yml`)
Commit mesajı seçer: `[test]` simülatörde test eder ve Release arşivini derler. `[upload]` arşivler, imzalar, App Store Connect'e yükler, işlenmesini bekler. İncelemeye göndermez.

`[upload]` için gerekenler:
1. App Store Connect'te `com.lvstedy.dontmelt` kimlikli uygulama kaydı (Apple bunu API ile açtırmıyor).
2. Depo gizli değerleri: `ASC_KEY_ID`, `ASC_ISSUER_ID`, `ASC_KEY_P8`. Anahtar **Admin** rolünde olmalı; Apple bulut dağıtım imzasına App Manager rolüyle izin vermiyor.
İmza Apple'ın bulutta tuttuğu dağıtım sertifikasıyla yapılır; başka uygulamaların sertifika ve profillerine dokunulmaz.
Depo herkese açık: iş akışı yalnız tek dala yapılan push ile çalışır, dışarıdan gelen PR'lar tetikleyemez. Anahtarlar yalnız Actions gizli değerlerinde durur, imzalı dosyalar artifact olarak saklanmaz, imza günlükleri ad ve takım kimliği gizlenerek yazılır.
