@echo off
setlocal
set "PYTHONUTF8=1"
pushd "%~dp0"
pygbag --build .
if errorlevel 1 goto :failed

powershell -NoProfile -ExecutionPolicy Bypass -Command "$path = 'build\web\index.html'; $html = [IO.File]::ReadAllText($path); $old = 'https://pygame-web.github.io/cdn/0.9.3//browserfs.min.js'; $new = 'https://cdn.jsdelivr.net/npm/browserfs@1.4.3/dist/browserfs.min.js'; if (-not $html.Contains($old)) { throw 'Expected Pygbag BrowserFS script URL was not found.' }; [IO.File]::WriteAllText($path, $html.Replace($old, $new), [Text.UTF8Encoding]::new($false))"
if errorlevel 1 goto :failed

popd
exit /b 0

:failed
set "RESULT=%ERRORLEVEL%"
popd
exit /b %RESULT%
