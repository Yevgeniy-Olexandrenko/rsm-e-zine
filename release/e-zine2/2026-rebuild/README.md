# «3BiT» №2: собранный образ

`3BIT_02.TRD` собирает `build.bat` (или `python tools/scripts/build.py e-zine2`) из `sources/e-zine2/restored/` и `assets/e-zine2/unreleased/`. Номер на Spectrum не вышел, эталона нет: образ — попытка собрать №2 из найденной незаконченной оболочки (июль 2005) и материалов номера.

На диске (метка `3BIT #02`):

- `3BIT #02.B` — сектор BASIC-загрузчика с автозапуском и оболочка «3BIT E-ZINE System 2», 62 сектора;
- `3bitdata.hrp` — архив данных HRIP, 4 части: плеер PT3 и шрифты листалки, 4 фоновые картинки, 32 мелодии и 23 статьи с меню по предварительной структуре номера;
- `blast` — игра Balloon Blast (Splinter/3NC) к статье о ней, 64 сектора; запуск — `RUN "blast"`.

Запуск — `RUN "3BIT #02"` в эмуляторе ZX Spectrum 128K с TR-DOS. Интро «3bit#2» в образе пока нет; что и почему — в `assets/e-zine2/unreleased/README.md` и `tools/FORMATS.md` (разделы 4.5 и 6).
