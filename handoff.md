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
