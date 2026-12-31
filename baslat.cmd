@echo off
setlocal
set PYTHONUTF8=1
pushd "%~dp0" || exit /b 1

where py.exe >nul 2>&1
if errorlevel 1 goto fallback
py -3 launcher.py
set "RC=%ERRORLEVEL%"
goto finished

:fallback
where python.exe >nul 2>&1
if errorlevel 1 goto missing
python launcher.py
set "RC=%ERRORLEVEL%"
goto finished

:missing
echo Python bulunamadi. Python 3.10+ ve Tcl/Tk kurun.
set "RC=1"

:finished
if not "%RC%"=="0" (
    echo Repo Manager baslatilamadi. Yukaridaki hata mesajini kontrol edin.
    pause
)
popd
exit /b %RC%
