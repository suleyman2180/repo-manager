"""Start Repo Manager and make errors visible from a Windows pythonw shortcut."""
import importlib
import os
import sys

TITLE = "Repo Manager"


def report_error(message):
    """A pythonw process has no console: use the native Windows error dialog."""
    if sys.stderr is not None:
        try:
            print(f"{TITLE}: {message}", file=sys.stderr)
            return
        except (OSError, UnicodeError):
            pass
    if os.name == "nt":
        import ctypes
        ctypes.windll.user32.MessageBoxW(None, message, TITLE, 0x10)


def main():
    if sys.version_info < (3, 10):
        report_error("Python 3.10 veya daha yeni bir sürüm gerekli. "
                     "Python kurulumunda Tcl/Tk desteğini etkinleştirin.")
        return 1
    try:
        gui = importlib.import_module("repo_manager_gui")
        gui.App().mainloop()
    except KeyboardInterrupt:
        return 130
    except (Exception, SystemExit) as exc:
        if isinstance(exc, SystemExit) and exc.code in (None, 0):
            return 0
        report_error(f"Uygulama başlatılamadı: {type(exc).__name__}: {exc}\n"
                     "Tüm proje dosyalarını aynı klasöre çıkarın, Python/Tkinter "
                     "kurulumunu kontrol edin. Terminalden launcher.py çalıştırabilirsiniz.")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
