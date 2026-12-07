@echo off
rem Локальный просмотр сайта: просмотрщик статей загружает файлы, а браузер
rem не даёт этого странице, открытой с диска. Запускает веб-сервер Python
rem в корне репозитория и открывает главную страницу. Остановка — Ctrl+C.
rem Сервер запрещает кэширование (Cache-Control: no-store): после правки или
rem замены файлов браузер сразу показывает новые, без Ctrl+F5.
cd /d "%~dp0"
start "" http://localhost:8000/
python -c "import http.server as s; h = s.SimpleHTTPRequestHandler; e = h.end_headers; h.end_headers = lambda self: (self.send_header('Cache-Control', 'no-store'), e(self)); s.test(HandlerClass=h, port=8000, bind='127.0.0.1')"
