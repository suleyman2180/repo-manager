"""repo-manager Lisans Yönetimi Modülü

Bu modül, yeni GitHub repoları oluşturulurken projede lisans dosyası
bulunmadığında kullanılabilecek popüler açık kaynak lisans şablonlarını
(MIT, Apache 2.0, GNU GPL v3) ve yardımcı fonksiyonları içerir.
"""
import datetime
from pathlib import Path

LICENSE_NAMES = ("LICENSE", "LICENSE.md", "LICENSE.txt", "LICENCE", "LICENCE.md", "LICENCE.txt")

TEMPLATES = {
    "MIT": """MIT License

Copyright (c) {year} {author}

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
""",
    "Apache-2.0": (Path(__file__).resolve().parent / "license_templates" / "Apache-2.0.txt").read_text(encoding="utf-8"),
    "GPL-3.0": (Path(__file__).resolve().parent / "license_templates" / "GPL-3.0.txt").read_text(encoding="utf-8"),
}


def has_license(directory: str | Path) -> bool:
    """Belirtilen dizinde herhangi bir lisans dosyası olup olmadığını denetler."""
    path = Path(directory)
    if not path.is_dir():
        return False
    return any((path / name).exists() or (path / name).is_symlink() for name in LICENSE_NAMES)


def get_license_text(license_type: str, author: str = "") -> str:
    """Seçilen lisans türü için şablonu üretir (yıl ve yazar bilgisi eklenerek)."""
    tmpl = TEMPLATES.get(license_type)
    if not tmpl:
        return ""
    year = datetime.datetime.now().year
    clean_author = (author or "").strip() or "Project Contributors"
    if license_type == "MIT":
        return tmpl.format(year=year, author=clean_author)
    # Proje bildirimi ayrı tutulur, kanonik lisans metni değiştirilmez.
    return f"Project copyright (c) {year} {clean_author}\n\n" + tmpl


def write_license(directory: str | Path, license_type: str, author: str = "") -> Path | None:
    """Belirtilen dizine LICENSE dosyası oluşturur ve yazar."""
    text = get_license_text(license_type, author)
    if not text:
        return None
    if has_license(directory):
        return None
    target = Path(directory) / "LICENSE"
    try:
        with target.open("x", encoding="utf-8") as fh:
            fh.write(text)
    except FileExistsError:
        return None
    return target


if __name__ == "__main__":
    import argparse
    import sys
    # Windows pipes may default to cp1252, which cannot encode Turkish
    # messages. Keep the CLI output UTF-8 like the license files.
    if sys.stdout is not None:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="Ortak CLI/GUI lisans oluşturucu")
    parser.add_argument("directory")
    parser.add_argument("license_type", choices=TEMPLATES)
    parser.add_argument("author", nargs="?", default="")
    args = parser.parse_args()
    result = write_license(args.directory, args.license_type, args.author)
    if sys.stdout is not None:
        print("LICENSE oluşturuldu." if result else "Mevcut lisans korundu; dosya oluşturulmadı.")
