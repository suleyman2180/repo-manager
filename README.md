<!-- SerUP brand -->
<p align="center">
  <a href="https://serup.com.tr/">
    <img src="assets/brand/serup-badge.png" width="72" height="72" alt="SerUP amblemi">
  </a>
  <br>
  <strong><a href="https://serup.com.tr/">SerUP</a></strong>
</p>
<!-- /SerUP brand -->

# 🚀 repo-manager (GitHub Yönetim Paneli)

[![Lisans: MIT](https://img.shields.io/badge/Lisans-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10+-3776AB.svg?logo=python&logoColor=white)](https://www.python.org/)
[![Bash](https://img.shields.io/badge/Bash-4.0+-4EAA25.svg?logo=gnu-bash&logoColor=white)](https://www.gnu.org/software/bash/)
[![GUI](https://img.shields.io/badge/Aray%C3%BCz-Tkinter%20(Koyu%20Tema)-0e639c.svg)]()

**repo-manager**, GitHub CLI (`gh`) ve Git operasyonlarını hem **modern bir masaüstü grafik arayüzü (GUI)** hem de **gelişmiş bir terminal aracı (CLI)** ile zahmetsizce yönetmenizi sağlayan hepsi-bir-arada bir geliştirici aracıdır.

---

## ✨ Öne Çıkan Özellikler

- **Çift Modlu Çalışma:** İster şık ve modern koyu temalı masaüstü arayüzünü (`repo_manager_gui.py`), isterseniz terminal dostu zengin bash betiğini (`repo-manager.sh`) kullanın.
- **🛡️ Dahili Güvenlik Kalkanı:**
  - `dangerous()` filtresi: Sistem kök dizinlerinin (`/`, `~`, `/Desktop`, `/tmp` vb.) yanlışlıkla repo olarak yüklenmesini engeller.
  - Hassas Dosya Taraması: `.env`, `.pem`, `*.key`, `credentials`, `secrets` gibi dosyaları push öncesi tespit edip uyarır.
  - 100MB Büyük Dosya Koruması: GitHub'ın reddedeceği devasa dosyaları önceden yakalar.
- **📜 Akıllı Lisans Sihirbazı (Yeni):**
  - Yeni repo oluşturulurken dizinde lisans dosyası yoksa otomatik olarak devreye girer.
  - **MIT**, **Apache 2.0** veya **GNU GPL v3** lisanslarından birini seçtirerek yazar adı ve güncel yıl ile projeye `LICENSE` dosyası oluşturur. CLI ve GUI aynı şablonları kullanır; Apache 2.0 ve GPL v3 metinleri tam olarak bulunur.
- **⚡ Asenkron ve Donmayan Arayüz:** Arka planda `threading` ve `Queue` kuyruk mimarisi sayesinde uzun süren git işlemlerinde bile pencere donmaz.
- **Kuru Çalıştırma (`--dry-run`):** Planı Git/gh yazan komutlar ve proje dosyası değişiklikleri olmadan izleme. GUI’de kuru çalıştırma kutusunu işaretleyin; GitHub durumunu sorgulamak için salt okunur erişim gerekebilir.
- **Masaüstü Entegrasyonu:** Linux, macOS ve Windows sistemlerine özel tek tıkla masaüstü başlatıcıları oluşturur.

---

## 🛠️ Sistem Gereksinimleri

- **Python 3.10+** ve Tcl/Tk (Windows: Python kurulumunda **tcl/tk and IDLE**; Ubuntu: `python3-tk`)
- **Git**
- **GitHub CLI (`gh`)** (`gh auth login` ile GitHub hesabınıza giriş yapılmış olmalıdır)

---

## 📦 Kurulum

Projenin tamamını (Python dosyaları ve `license_templates/` dahil) indirin, ZIP ise çıkarın. Linux/macOS'ta proje dizininden etkileşimli kurulum sihirbazını çalıştırın:

```bash
python3 kurulum.py
```

### Kurulum Seçenekleri:
```bash
python3 kurulum.py            # Etkileşimli kurulum (bağımlılıkları ve ayarları sorar)
python3 kurulum.py -y         # Tüm sorulara otomatik 'Evet' yanıtı verir
python3 kurulum.py --no-deps  # Bağımlılık denetimini atlar
python3 kurulum.py --kaldir   # Oluşturulan masaüstü kısayollarını kaldırır
```

Linux/macOS'ta **GitHub Manager** (GUI) ve **GitHub Manager (Terminal)** kısayolları oluşturulur. Windows'ta GUI için masaüstü kısayolu oluşturulur; Bash sürümünü Git Bash veya WSL ile elle başlatabilirsiniz.

### Windows'ta açma ve hata giderme

1. Python 3.10 veya daha yeni bir sürüm kurun; Tcl/Tk desteği etkin olmalı. Git ve GitHub CLI (`gh`) da gerekli.
2. ZIP'in tamamını bir klasöre çıkarın. **`baslat.cmd`** dosyasına çift tıklayarak arayüzü açabilirsiniz. Bir hata oluşursa pencere açık kalır.
3. Masaüstü kısayolunu kurmak veya güncellemek için PowerShell'i proje klasöründe açın:

   ```powershell
   py -3 kurulum.py
   ```

   Python Launcher (`py`) yoksa `python kurulum.py` kullanın. Kurulum bir eksik bağımlılık bildirirse onu giderin ve yeni bir terminal açıp tekrar deneyin. `--no-deps` yalnızca bağımlılıkları kendiniz yönetiyorsanız kullanılmalıdır.

Arayüz açılmazsa terminalde hatayı görüntüleyin:

```powershell
py -3 --version
py -3 -m tkinter
git --version
gh --version
gh auth status
py -3 launcher.py
```

`py -3 -m tkinter` küçük bir test penceresi açmalıdır. Pencereyi kapattıktan sonra diğer komutları çalıştırın. `gh auth status` oturum açık değilse kendi terminalinizde `gh auth login` çalıştırın. `py` bulunmazsa komutlarda `py -3` yerine `python` kullanın. Hata mesajını paylaşırken parola, token ya da hesap bilgilerinizi gizleyin.

---

## 🖥️ Kullanım Rehberi

### 1. Grafik Arayüzü (GUI) Başlatma
```bash
python3 launcher.py
```

Windows'ta `baslat.cmd` veya `py -3 launcher.py` kullanın. Eski `repo_manager_gui.py` giriş noktası da başlatıcıya yönlendirir.
Sekmeler:
- **Yeni Repo:** Yerel bir dizinden GitHub'da public/private repo oluşturur, README ve lisansı son onaydan sonra ekler; mevcut LICENSE/LICENCE dosyasını korur.
- **Repoyu Güncelle:** Seçilen yerel klasör veya dosyadaki değişiklikleri `main` dalına commit ve push eder.
- **Klonla:** GitHub repolarını veya URL'lerini yerel diske indirir.
- **Issue:** Repolardaki issue'ları listeler veya yeni hata kaydı açar.
- **Pull Request:** Açık PR'ları listeler veya yerel daldan yeni PR oluşturur.
- **Gist:** Dosyalarınızdan hızlıca gizli veya genel Gist üretir.
- **Ayarlar:** Varsayılan Git adı, e-posta, varsayılan proje dizini ve görünürlük ayarları (`~/.gh_panel_config`).

### 2. Terminal (CLI) Başlatma
```bash
./repo-manager.sh
```
Parametreli hızlı çalıştırma:
```bash
./repo-manager.sh -r "kullanici/projem" -d "$HOME/projeler/projem" -m "Yeni özellik"
./repo-manager.sh --dry-run -r "kullanici/projem" -d "$HOME/projeler/projem" -m "Yeni özellik"
# -n ile --dry-run aynı işlevi görür.
```

---

## 🧪 Testlerin Çalıştırılması

Proje çekirdek modülleri, güvenlik mekanizmaları, kurulum ve lisans şablonları için testler içerir. Tam Bash/GUI regresyon paketi Linux üzerinde, taşınabilir Python testleri ve gerçek Tk/kısayol/başlatıcı duman testleri Windows CI üzerinde çalışır.

```bash
python3 -m unittest discover -s tests -v
```

---

## 📄 Lisans

Bu proje [MIT Lisansı](LICENSE) kapsamında açık kaynak olarak lisanslanmıştır.

