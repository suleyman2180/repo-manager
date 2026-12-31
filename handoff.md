# repo-manager — Teknik devir ve iş planı

27 Aralık 2026 · İncelemeye hazır · [İncelenen main sürümü](https://github.com/suleyman2180/repo-manager/commit/1d185ce21870f93fbe1337298a75c03eaa35250e) · Çalışma dalı `handoff/repo-review-20261227-7750`

## Mevcut durum ve kanıtlar

`repo-manager.sh` ve `repo_manager_gui.py` GitHub işlemleri sunuyor. README örneği `--dry-run` kullanıyor. Kabuk betiğindeki `getopts` ise `-n` seçeneğini işliyor. Lisans metinleri hem betikte hem `licenses.py` tarafında yer alıyor. `tests/test_repo_manager.py` içinde dokuz test metodu var. README rozeti sabit metne dayanıyor.

## İlk adım

Önce `bash -n repo-manager.sh` ve `bash repo-manager.sh -h` çalıştır. Ağ bağlantısı ve gerçek uzak deposu olmayan geçici dizinde sahte git ve gh komutlarıyla belgelenen seçenekleri karşılaştır.

## Öncelikli işler ve kabul ölçütleri

- [ ] **P1 — Kuru çalıştırmayı güvenilir kıl** README ile ayrıştırıcıyı aynı seçeneklerde buluştur. `-n` sırasında doğrudan LICENSE yazan bölümleri de kontrol et. Öncesi ve sonrası dosya listesi, içerik ve Git durumu değişmemeli. Uzakta işlem yapılmamalı.

- [ ] **P2 — Lisans tutarlılığı** MIT, Apache ve GPL seçimlerini GUI ve CLI üzerinde aynı örnek ad ve yıl ile karşılaştır. Mevcut LICENSE veya LICENCE bulunduğunda dosyayı koru. İptal durumunda yeni dosya oluşmamalı.

- [ ] **P3 — Test sonucunu görünür kıl** Yol ve ayar testlerine kabuk senaryoları ekle. Yetkisiz veya iptal edilen işlemi de kapsa. README rozetini gerçek CI sonucuna bağla veya sabit başarı sayısını kaldır.

## Doğrulama ve teslim

`python3 -m unittest discover -s tests -v` çalıştır. Sahte git ve gh çağrı günlüğünü, çıkış kodlarını ve geçici dizindeki farkları kontrol et. Grafik arayüz testleri için ekran gereksinimini ayrıca belirt.

Bu devirde yalnızca belge değişti. Bulgular seçili dosyaların statik incelemesine dayanıyor. Çalışma zamanı testleri yapılmadı. İşleri kapatırken denenen sürümü, ortamı ve beklenen sonuçla gerçekleşen sonucu kaydet.

## 29 Aralık — P1 CLI ara teslimi

- Durum: CLI kuru deneme ve iptal regresyonları doğrulandı; GUI ve tam lisans şablonları sonraki adım.
- Başlangıç: handoff dalı `60d5c47de721e26aba1886cd8fbd55970a23dc0f` (main `1d185ce`).
- `-n` ve `--dry-run` eşdeğer; planlanan .gitignore ve kullanıcı ayarları kuru çalıştırmada yazılmaz. Normalde .gitignore, README/lisans ve korumalı dosya kopyası yalnızca onay sonrası yazılır; çakışan hedef ezilmez. Kuru çalıştırmada henüz oluşturulmamış hedefe cd yapılmaz; Git ve gh yazan komutlar çalışmaz. Git kimliği için ilk ayar dry-run'da saklanmaz; salt okunur Git durumunda optional locks kapalı.
- Kanıt: ilk 5 yeni regresyonun baz sürümde 5'i de başarısız oldu. `bash -n repo-manager.sh`, `python3 -m unittest discover -s tests -v` (16/16), `git diff --check` başarılı. Sahte Git/gh ve geçici HOME ile dosya değişikliği ve komut günlüğü kontrol edildi. Gerçek uzak işlem, ekranlı GUI ve gerçek cihaz testi yok. Kota: bilinmiyor.
- Kalan: GUI dry-run/iptal lisans ve ayar yazmaları, tam Apache/GPL ve aynı CLI/GUI lisans üretimi; CI ve README.

## 29 Aralık — P1 GUI ve P2 lisans teslimi

- GUI yeni repo ve güncelleme akışındaki ön-onay .gitignore, README, lisans ve korumalı dosya kopyaları planlanıp son onaydan sonra uygulanıyor. Dry-run durumunda yazılmıyor; mevcut kopya hedefleri ve lisans varyantları (LICENCE.txt dahil) korunuyor. GUI başlangıcındaki Git ayarı yazması push aşamasına ertelendi.
- CLI ve GUI ortak `licenses.py` üreticisini kullanıyor; Apache 2.0 ve GPL v3 tam metinleri Debian/Ubuntu ortak lisans metinleriyle birebir, proje bildirimi ayrı. Projenin kendi MIT LICENSE dosyası değişmedi. README gerçek kısa seçenekleri ve Python 3.10+ gereksinimini gösteriyor; sabit başarı rozeti kaldırıldı.
- İlk GUI regresyonunda 5 beklenen başarısızlık, lisans regresyonunda 4 beklenen başarısızlık; düzeltilmiş sürümde 25/25 test başarılı. Gerçek CLI akışı sahte git/gh ile üç lisansın ortak çıktı eşitliğini ve mevcut LICENCE.txt korumasını doğruladı. GUI görev metotları başsız test edildi, ekranlı tıklama ve gerçek uzak işlemler çalıştırılmadı. CI iş akışı ve çalışma sonucu ayrıca değerlendirilecek.

## 29 Aralık — P3 CI ve son doğrulama

- İki ek regresyon: GitHub CLI kimlik doğrulaması reddedildiğinde sıfır değişiklik ve mevcut olmayan korumalı hedefte GUI kuru deneme. Toplam 27/27 başarılı (Python 3.12.16); bash sözdizimi ve yardım çıktısı, Python derleme kontrolü, CI YAML yapısı ve diff kontrolü başarılı.
- `.github/workflows/tests.yml`: Ubuntu 22.04/24.04, yalnızca salt okunur içerik yetkisi; testler fake Git/gh ile, gerçek depoya işlem yok. CI sonucu uzaktaki çalıştırma kaydıyla ayrıca doğrulanmalı. Sabit başarı rozeti kullanılmıyor.
- Kalan doğrulamalar: tam grafik arayüz ekranlı kullanım (ortamda Xvfb yok), CI iş akışının uzak koşusu; gerçek GitHub push/commit akışları test sırasında çalıştırılmadı. 5 Ocak oturumunda sadece kalan test/belge işleri.

## 1 Ocak 2027 — Windows açılış, kurulum ve regresyon teslimi

- Başlangıç: `ddfd0f147ee695ae50a5837f5e0a9e009283f8f8`; ana dal `1d185ce21870f93fbe1337298a75c03eaa35250e` korunmuştur. Kullanıcı Windows'ta programın açılmadığını bildirdi; kendi cihazının hata mesajı, Python sürümü ve başlatma yöntemi henüz bilinmiyor.
- Kurulum artık eksik kaynak dosyaları, Python <3.10 ve giderilemeyen bağımlılıklarda yanlış başarı bildirmiyor. Tcl yorumlayıcısı kontrol ediliyor; Windows masaüstü yolu PowerShell'den UTF-8/base64 olarak alınıyor; kısayol hata gösterebilen `launcher.py` dosyasını hedefliyor. Konsolsuz Python'da yerel hata diyaloğu, konsollu kullanımda hata metni; `baslat.cmd` ile çift tıklama ve başarısız açılışta görünür mesaj/çıkış kodu.
- Windows CI ilk çalışmada gerçek CP1252 yönlendirilmiş konsol hatasını yakaladı: lisans dosyası yazılsa bile Türkçe çıktı `UnicodeEncodeError` veriyordu. UTF-8 çıktı ve yerel CP1252 regresyonu ile düzeltildi. Sürücü/UNC kökleri ve büyük-küçük harf farklılıkları tehlikeli klasör kontrolünde korunuyor. Testler gerçek GitHub işlemi, kurulum, oturum açma ve gerçek kullanıcı verisi kullanmıyor.
- Uzak kod commit'leri: `6611fef` bağımlılık/masaüstü, `ce21ced` başlangıç hata bildirimi, `4290b91` tam kaynak kontrolü/kısayol, `40aa049` native Windows CI, `2fc1117` lisans UTF-8, `6dd8a5a` CMD başlatıcı, `e472529` Windows kök dizin koruması, `09d6e68` CMD dizin eşitliği/çıkış kodu testi, `9c5fd38` Windows kullanım belgesi.
- Kanıt: yerel Python 3.12.16 ile 37 test başarılı, üç Windows'a özel test yalnızca Linux'ta atlandı; Bash sözdizimi/yardım, Python derleme, diff ve CI YAML kontrolü başarılı. [GitHub Actions 53042659829](https://github.com/suleyman2180/repo-manager/actions/runs/53042659829) `09d6e68` üzerinde Ubuntu 22.04/24.04 ve Windows işlerinin tamamını başarılı gösteriyor. Windows Python 3.12.10 / Tcl 8.6.15: 26 taşınabilir test + 3 gerçek Windows testi (Tk penceresi ve 7 sekme, COM .lnk dosyası ve Türkçe yol, CMD başarılı/başarısız süreç ve çalışma dizini) başarılı. CMD testinin ilk yol karşılaştırması Windows kısa/uzun dizin adlarının aynı konumu ifade etmesi nedeniyle yanlış negatifti; `samefile` ile gerçek dizin kimliği doğrulandı. Gerçek hesap erişimi, fiziksel kullanıcı bilgisayarı ve Windows 3.10/3.11 ayrı sürümler test edilmedi.
- Kullanım: bu dalın tamamını indirin, Python 3.10+ ve Tcl/Tk, Git, gh hazırlayın; `baslat.cmd` veya `py -3 launcher.py`; masaüstü kısayolu için `py -3 kurulum.py`. Ayrıntılar README'de. Kullanıcının özel cihazındaki nedeni tam doğrulamak için gerekirse açılış hatası/Python sürümü istenmeli.
- Ana dala otomatik merge veya gerçek GitHub hesabı üzerinde uygulama işlemi yapılmadı; doğrulanan değişiklikler yalnızca devir dalında. 5 Ocak'ta çözülmemiş gerçek kullanıcı hatası veya yeni CI başarısızlığı varsa ele alın, aksi halde aynı değişiklikleri tekrar yapmayın.
