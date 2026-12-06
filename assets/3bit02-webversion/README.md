# «3BiT» №2: статьи

Статьи второго номера журнала. На ZX Spectrum №2 не вышел: статьи были подготовлены, а опубликовали их на сайте в виде, переведённом для PC. Здесь лежат версии для Spectrum в формате Text Maker с диска `3bit2full.trd` (метка `E_ZINE`), как их готовили для оболочки. Судя по текстам (2005 год, DiHalt'06), это 2006 год.

Файлы — сырые данные с диска без изменений (CP866). Формат текстов и спрайтов описан в [tools/FORMATS.md](../../tools/FORMATS.md), раздел 4.1. Рядом с каждым текстом лежит страница `<имя>.html`: текст так, как его показала бы листалка №01 (шрифты, цвета, спрайты), и он же в UTF-8. Страница `zahvat0.html` включает и дополнительный текст `zahvat0.add`. `index.html` — оглавление папки: меню слева, статья справа. Страницы и оглавление пишет та же утилита, что и `extract.py` для статей образа (FORMATS.md, раздел 4.1); спрайты и дополнительный текст она находит по имени файла:

```
python tools/scripts/textmaker.py assets/3bit02-webversion/*.txt assets/3bit02-webversion/atoy06f.t
```

| Файл | Имя TR-DOS | Тип | START | LENGTH | Секторов | Статья |
|---|---|---|---|---|---|---|
| `ubufrle.txt` | `ubufrle` | `t` | `#7478` | 18923 | 74 | Алгоритм сжатия Unbuffered RLE — Дмитрий Сахань, ред. Dr.Lion/RSM |
| `recenzia.txt` | `recenzia` | `t` | `#7478` | 7225 | 29 | Рецензия на 3Bit #01 — scalesmann (scl^mc) |
| `forever.txt` | `forever` | `t` | `#7478` | 4159 | 17 | Forever HEX — Voxel/Triumph |
| `Scorp.txt` | `Scorp` | `t` | `#7478` | 14786 | 58 | Интервью со Scorpion'ом — Cooper/RSM |
| `Titus.txt` | `Titus` | `t` | `#7478` | 7920 | 31 | Интервью с Titus (ex-Mortal Kombat Hackers Group) — Kyv/Triumph |
| `blast.spr` | `blast` | `s` | `#7270` | 7033 | 28 | спрайты к `blast.txt` (24 спрайта) |
| `blast.txt` | `blast` | `t` | `#7478` | 3172 | 13 | Balloon Blast — Splinter/3NC |
| `Spextr05.txt` | `Spextr05` | `t` | `#7478` | 11111 | 44 | NedoSpeXtream'05, или Party, которого не было — S<0rp!0n |
| `dihalt06.txt` | `dihalt06` | `t` | `#7478` | 5013 | 20 | Отчёт о DiHalt'06 — krb [dl corp] |
| `kazah.txt` | `kazah` | `t` | `#7478` | 6596 | 26 | Каза][станский трип — Ice Di/3UMF |
| `zahvat0.add` | `zahvat0` | `a` | `#6464` | 15324 | 60 | дополнительный текст к `zahvat0.txt` |
| `zahvat0.txt` | `zahvat0` | `t` | `#7478` | 24120 | 95 | Захват звука: оптимизация — GriV |
| `rsm.$pr` | `rsm` | `$` | `#7270` | 9189 | 36 | спрайты к `rsm.txt` (52 спрайта) |
| `rsm.txt` | `rsm` | `t` | `#7478` | 10114 | 40 | История группы — Cooper/RSM |
| `gshmem.txt` | `gshmem` | `t` | `#7478` | 9533 | 38 | Драйвер памяти для Speccy с поддержкой памяти GS |
| `scene0.txt` | `scene0` | `t` | `#7478` | 5512 | 22 | Почему мы не понимаем друг друга — scalesmann (scl^mc) |
| `gs_progr.txt` | `gs_progr` | `t` | `#7478` | 24580 | 97 | General Sound изнутри — psb |
| `ayscen.txt` | `ayscen` | `t` | `#7478` | 4781 | 19 | Ay Scene — Newart |
| `real_unr.txt` | `real_unr` | `t` | `#7478` | 6965 | 28 | Real vs Unreal — Cooper^RSM |
| `atoy06f.t` | `atoy06f` | `t` | `#813D` | 11867 | 47 | AToy 2005 — riskej/simbols |
| `fuckscen.txt` | `fuckscen` | `t` | `#7478` | 6299 | 25 | Fuck you, scene! — Cooper/RSM |

Особенности:

- `zahvat0.add` — дополнительный текст: тип `a`, оболочка грузит его на страницу `#14` и переходит к нему кодом `#03` (FORMATS.md, раздел 4.1). В №01 таких файлов нет.
- У спрайтов `rsm` тип TR-DOS `$`, а не `s`; START `"pr"` даёт на PC имя `rsm.$pr`. Оболочка №01 ищет спрайты с типом `s`, так что этот файл, видимо, ещё не переименовали (**[гипотеза]**).
- `atoy06f.t` записан со START `#813D`, как статьи в `assets/3bit01-unpublished/`, а не со START `"xt"`; поэтому на PC его расширение `.t`.

На диске также были редакторы Text Maker 1.10f (`TM.B`, `TM__1.10.s`) и ACE 0.93 (`ACE0.93.B`) — чужие программы, сюда не взяты. В свободном месте диска есть обрывки других текстов (разбор музыкального конкурса, фрагменты старых исходников оболочки), целых файлов из них не собрать.
