# «3BiT» №2: материалы для сборки

Всё, что найдено для второго номера в архивах авторов. Номер на Spectrum не вышел; здесь собраны материалы, из которых собирается его образ `release/e-zine2/2026-rebuild/3BIT_02.TRD` (`build.bat`). Состав образа — порядок файлов, атрибуты TR-DOS, md5 — задаёт `manifest.toml`, он пишется руками ([tools/FORMATS.md](../../../tools/FORMATS.md), раздел 6).

Как и в №01, всё содержимое номера лежит в `3bitdata.hrp/`, по папкам архива данных:

- `music/`, `screen/`, `code/` — из незаконченного архива данных `3bitdata.hrp` №2, найденного вместе с исходниками оболочки №2 (`sources/e-zine2/found/`, «Редактирован: 1.07.2005»). В `code/` пока лежит и интро «3bit#2» `3B2C.C`, скомпилированное и упакованное, как лежало на рабочем диске со статьями; в архиве его не было.
- `text/` — статьи в формате Text Maker, самые поздние найденные варианты (правки до 21.04.2006), как их готовили для оболочки; плюс пять статей, найденных только как тексты без разметки.

Отдельно от архива, файлами диска — `boot/`: бут диска (раздел «Бут» ниже) и `blast/blast.B`: игра Balloon Blast к статье `blast` (раздел «Игра Balloon Blast» ниже).

Файлы — данные с диска TR-DOS как есть (тексты в CP866, кроме отмеченного); в статьях поправлены только концы строк (раздел «Правки концов строк»). Расширения статей на PC сведены к трём: `.txt` — текст, `.add` — дополнительный текст, `.spr` — спрайты; на диске у части файлов были другие (раздел «Статьи»). Рядом с экранами и шрифтом — `<имя>.png` для просмотра. Формат текстов и спрайтов — [tools/FORMATS.md](../../../tools/FORMATS.md), раздел 4.1. `content.json` — содержание для просмотрщика статей, пишется руками.

## Архив данных

Порядок строк — порядок файлов в архиве `3bitdata.hrp` №2.

| Файл | Имя | Тип | START | LENGTH | Секторов | Что это |
|---|---|---|---|---|---|---|
| `3bitdata.hrp/code/PT3Play!.C` | `PT3Play!` | `C` | `#C000` | 3390 | 14 | плеер PT3, как в №01 (в ассетах нет: собирается) |
| `3bitdata.hrp/code/FntNabor.C` | `FntNabor` | `C` | `#C000` | 6144 | 24 | шрифты листалки, как в №01 |
| `3bitdata.hrp/music/track00.m` | `track00` | `m` | `#CD86` | 1803 | 8 | ...they everywhere... totwilight — seth/ellipse.\_.\_.\_.\_.\_.\_ioizzooi |
| `3bitdata.hrp/music/track01.m` | `track01` | `m` | `#8000` | 2344 | 10 | "das faulen".nocopy — key-jee//triebkraft//2ooi |
| `3bitdata.hrp/music/track02.m` | `track02` | `m` | `#8000` | 5358 | 21 | n.e.fontan.sep2oo3 — neue key-jee{triebkraft} |
| `3bitdata.hrp/music/track03.m` | `track03` | `m` | `#8000` | 2931 | 12 | Bepaokko / P.NayLc      ...\_/aBc — Max-Hi-Fi / 1o.Oct.o1 Time 23:03 |
| `3bitdata.hrp/music/track04.m` | `track04` | `m` | `#8000` | 2920 | 12 | Lullaby / P.NayLc       ...\_/aBc — Max-Hi-Fi / 25.Oct.o1 Time 14:15 |
| `3bitdata.hrp/music/track05.m` | `track05` | `m` | `#8000` | 7021 | 28 | specific.of.sound — djz.hwc |
| `3bitdata.hrp/music/track06.m` | `track06` | `m` | `#CE21` | 2130 | 9 | Cep-yxoB Bce Bpemq B DayHe — BuHT's-crew'DoPa6oTaHo=dj\_Z(thx) |
| `3bitdata.hrp/music/track07.m` | `track07` | `m` | `#CE21` | 5163 | 21 | juize.(remix)............(00:00) |
| `3bitdata.hrp/music/track08.m` | `track08` | `m` | `#CE21` | 3269 | 13 | Primitive\_of\_Time.m .foreVERsion — Black Groove - lfg - 11-sep-1qqq |
| `3bitdata.hrp/music/track09.m` | `track09` | `m` | `#CE21` | 7325 | 29 | pastime\_volume/trope=1/plaintive — deejuize\_hardwave\_XX\_XII-I\_99-MM |
| `3bitdata.hrp/music/track0A.m` | `track0A` | `m` | `#8000` | 6653 | 26 | SeCtOr\_ThEmOz\_(4Mitch23)\_rmx\_byZ — DJ\_Z/HardWaveCrew/05.12.99/17:22 |
| `3bitdata.hrp/music/track0B.m` | `track0B` | `m` | `#8000` | 4180 | 17 | mindfields &lt;slowbase>   \*02:50\* — /c/ c.ech.3umf dwr:o8.o3.z0oI HF |
| `3bitdata.hrp/music/track0C.m` | `track0C` | `m` | `#8000` | 3303 | 13 | "For You" (Speccy Mix) — (c) 2oo2 Cj.Echo^Triumph roxx! |
| `3bitdata.hrp/music/track0D.m` | `track0D` | `m` | `#8000` | 7037 | 28 | TrAck: dEpRivAt!On ... ;( — Mm&lt;M of Sage 16.Oct.99 twr 18:30 |
| `3bitdata.hrp/music/track0E.m` | `track0E` | `m` | `#8000` | 2822 | 12 | AsSuRed ... Hi! My Frends ... — Mm&lt;M of Sage 14.Apr.XX twr 00:37 |
| `3bitdata.hrp/music/track0F.m` | `track0F` | `m` | `#8000` | 5049 | 20 | Laxity ... Hi my fan's ;) ... — Mm&lt;M of Sage 12.May.XX twr 21:52 |
| `3bitdata.hrp/music/track10.m` | `track10` | `m` | `#8000` | 2836 | 12 | Blow master. catch your Body'aga — C-Jeff/gbg:gift>body>wrecker>smk |
| `3bitdata.hrp/music/track11.m` | `track11` | `m` | `#8000` | 7420 | 29 | .feel. c.Robbie Williams .>ascii — &lt;-j3ff&lt;gbg:ascii'o3.copy:1o.3.o3 |
| `3bitdata.hrp/music/track12.m` | `track12` | `m` | `#8000` | 2312 | 10 | Last time  ...no copy... — &lt;j\_Flexo/green bit group/xxl 7B2 |
| `3bitdata.hrp/music/track13.m` | `track13` | `m` | `#C900` | 3443 | 14 | Hexinya mins by Fatal Snipe#00 — PT3 Compilation by Dr.Lion/RSM |
| `3bitdata.hrp/music/track14.m` | `track14` | `m` | `#8000` | 3859 | 16 | "the awakening...".nocopy — key-jee//triebkraft//o4.feb.2ooi |
| `3bitdata.hrp/music/track15.m` | `track15` | `m` | `#8000` | 2838 | 12 | Song from Benny Hill's show — Mast/FtL 9.01.99 |
| `3bitdata.hrp/music/track16.m` | `track16` | `m` | `#8000` | 7064 | 28 | Insomnia — Mast/FtL 15.04.99 |
| `3bitdata.hrp/music/track17.m` | `track17` | `m` | `#8000` | 11397 | 45 | pheelone — fatal snipe add c-jeff |
| `3bitdata.hrp/music/track18.m` | `track18` | `m` | `#8000` | 8340 | 33 | Autumn is calling... — Megus/Brainwave. September, 2001 |
| `3bitdata.hrp/music/track19.m` | `track19` | `m` | `#8000` | 3261 | 13 | AWAKE BY JOE/DIGITAL REALITY ... — 1997 AD! |
| `3bitdata.hrp/music/track1A.m` | `track1A` | `m` | `#8000` | 4248 | 17 | Matrix vol.1 by Fatal Snipe#00 |
| `3bitdata.hrp/screen/wallpap3.scr` | `wallpap3` | `s` | `#7263` | 6912 | 27 |  |
| `3bitdata.hrp/screen/wallpap0.scr` | `wallpap0` | `s` | `#7263` | 6912 | 27 |  |
| `3bitdata.hrp/screen/wallpap1.scr` | `wallpap1` | `s` | `#7263` | 6912 | 27 |  |
| `3bitdata.hrp/screen/wallpap2.scr` | `wallpap2` | `s` | `#7263` | 6912 | 27 |  |
| `3bitdata.hrp/music/track1B.m` | `track1B` | `m` | `#2020` | 5376 | 21 | SPEED...FOR...LIFE — (c) 2004 Voxel.triumph |
| `3bitdata.hrp/music/track1C.m` | `track1C` | `m` | `#2020` | 3840 | 15 | NUMB CARZ/SONG 01 — (c)2004 Voxel.triumph |
| `3bitdata.hrp/music/track1D.m` | `track1D` | `m` | `#2020` | 1536 | 6 | LITLE POP — (c)2005 Voxel.triumph |
| `3bitdata.hrp/music/track1E.m` | `track1E` | `m` | `#2020` | 3072 | 12 | FINAL FANTASY 3 — (c)2005 Voxel\_triumph |
| `3bitdata.hrp/music/track1F.m` | `track1F` | `m` | `#2020` | 3328 | 13 | ALL DAYS — (c)2005 Voxel.3umf |

- В архиве были и пять статей (`ubufrle`, `zahvat0` + `.add`, `recenzia`, `scene0`, `gs_progr`) — ранние варианты статей из `text/`: например, `recenzia` там 5622 байта, без послесловия Cooper'а. Их заменили поздние варианты; совпадал побайтно только `zahvat0.add`.
- Мелодии называются `trackXX` (в №01 — `musicXX`), их 32, как и в №01 (`ModNumb EQU 32` в `mMAIN!.H`), все другие. Заголовки и авторы записаны в самих модулях PT3.
- Фоновые картинки `wallpap0`–`wallpap3` — новые, с картинками №01 не совпадают.
- `PT3Play!.C` и `FntNabor.C` побайтно совпадали с файлами №01. Плеер поэтому в ассетах не лежит: сборка №2 собирает его из `sources/e-zine2/restored/PT3x0A.asm`, без приклеенного модуля «DARK!» (1742 байта вместо 3390): музыка заставки в №2 не нужна.

## Статьи

Порядок первых 18 строк — порядок файлов на диске, где лежал этот набор статей; последние пять найдены на другом рабочем диске.

Название — заголовок статьи в меню (не длиннее 20 символов, как в оболочке). Названия со звёздочкой (\*) — оригинальные, из таблицы `TxtDATA` в `mWinData.H` оболочки №2; остальные составлены по заголовкам статей.

| Файл | Имя TR-DOS | Тип | START | LENGTH | Секторов | Название | Статья |
|---|---|---|---|---|---|---|---|
| `3bitdata.hrp/text/ubufrle.txt` | `ubufrle` | `t` | `#7478` | 18923 | 74 | Unbuffered RLE \* | Алгоритм сжатия Unbuffered RLE — Дмитрий Сахань, ред. Dr.Lion/RSM |
| `3bitdata.hrp/text/recenzia.txt` | `recenzia` | `t` | `#7478` | 7225 | 29 | 3Bit #01 рецензия \* | Рецензия на 3Bit #01 — scalesmann (scl^mc) |
| `3bitdata.hrp/text/forever.txt` | `forever` | `t` | `#7478` | 4159 | 17 | Forever HEX | Forever HEX — Voxel/Triumph |
| `3bitdata.hrp/text/Scorp.txt` | `Scorp` | `t` | `#7478` | 14786 | 58 | Интервью: Scorpion | Интервью со Scorpion'ом — Cooper/RSM |
| `3bitdata.hrp/text/Titus.txt` | `Titus` | `t` | `#7478` | 7920 | 31 | Интервью: Titus | Интервью с Titus (ex-Mortal Kombat Hackers Group) — Kyv/Triumph |
| `3bitdata.hrp/text/blast.spr` | `blast` | `s` | `#7270` | 7033 | 28 |  | спрайты к `blast.txt` (24 спрайта) |
| `3bitdata.hrp/text/blast.txt` | `blast` | `t` | `#7478` | 3172 | 13 | Balloon Blast | Balloon Blast — Splinter/3NC |
| `3bitdata.hrp/text/Spextr05.txt` | `Spextr05` | `t` | `#7478` | 11111 | 44 | NedoSpeXtream'05 | NedoSpeXtream'05, или Party, которого не было — S<0rp!0n |
| `3bitdata.hrp/text/dihalt06.txt` | `dihalt06` | `t` | `#7478` | 5013 | 20 | DiHalt'06 | Отчёт о DiHalt'06 — krb [dl corp] |
| `3bitdata.hrp/text/kazah.txt` | `kazah` | `t` | `#7478` | 6596 | 26 | Каза][станский трип | Каза][станский трип — Ice Di/3UMF |
| `3bitdata.hrp/text/zahvat0.add` | `zahvat0` | `a` | `#6464` | 15386 | 61 |  | дополнительный текст к `zahvat0.txt` |
| `3bitdata.hrp/text/zahvat0.txt` | `zahvat0` | `t` | `#7478` | 24195 | 95 | Захват звука на ZX \* | Захват звука: оптимизация — GriV |
| `3bitdata.hrp/text/rsm.spr` | `rsm` | `$` | `#7270` | 9189 | 36 |  | спрайты к `rsm.txt` (52 спрайта) |
| `3bitdata.hrp/text/rsm.txt` | `rsm` | `t` | `#7478` | 10113 | 40 | История группы | История группы — Cooper/RSM |
| `3bitdata.hrp/text/gshmem.txt` | `gshmem` | `t` | `#7478` | 9533 | 38 | Драйвер памяти GS | Драйвер памяти для Speccy с поддержкой памяти GS |
| `3bitdata.hrp/text/scene0.txt` | `scene0` | `t` | `#7478` | 5512 | 22 | Взгляд со стороны \* | Почему мы не понимаем друг друга — scalesmann (scl^mc) |
| `3bitdata.hrp/text/gs_progr.txt` | `gs_progr` | `t` | `#7478` | 24582 | 97 | GS Direct coding \* | General Sound изнутри — psb |
| `3bitdata.hrp/text/ayscen.txt` | `ayscen` | `t` | `#7478` | 4781 | 19 | Ay Scene | Ay Scene — Newart |
| `3bitdata.hrp/text/real_unr.txt` | `real_unr` | `t` | `#7478` | 6965 | 28 | Real vs Unreal | Real vs Unreal — Cooper^RSM |
| `3bitdata.hrp/text/atoy06f.txt` | `atoy06f` | `t` | `#813D` | 11867 | 47 | AToy 2005 | AToy 2005 — riskej/simbols |
| `3bitdata.hrp/text/fuckscen.txt` | `fuckscen` | `t` | `#7478` | 6299 | 25 | Fuck you, scene! | Fuck you, scene! — Cooper/RSM |
| `3bitdata.hrp/text/jpegeng.txt` | `jpegeng` | `C` | `#0008` | 28526 | 112 | Jpeg-декодер | Jpeg-декодер — S&lt;0rp!0n/RSM |
| `3bitdata.hrp/text/jpegeng.add` | `jpegeng` | `a` | `#6464` | 7978 | 32 |  | дополнительный текст к `jpegeng.txt` (вырезан из него) |
| `3bitdata.hrp/text/cc6_vega.txt` | `cc6_vega` | `C` | `#03A3` | 10171 | 40 | Интервью: Vega, Frog | Интервью с Vega и Frog (Chaos Constructions 2006) — Вячеслав Калинин/Newart |
| `3bitdata.hrp/text/cc6_info.txt` | `cc6_info` | `C` | `#0F6C` | 13399 | 53 | CC'06: информация | cc`06 официальная информация — Оргкомитет |
| `3bitdata.hrp/text/kagan.txt` | `sb` | `C` | `#7530` | 7091 | 28 | Интервью: К.Каган | Интервью с Кириллом Каганом (художник, сценарист); автор не указан |
| `3bitdata.hrp/text/ziutek.txt` | `ziutek~1` | `C` | `#7530` | 2930 | 12 | Интервью: Ziutek | Интервью с Ziutek^ESI — Diver^4d; текст в CP1251 |

Особенности:

- `zahvat0.add` — дополнительный текст: тип `a`, оболочка грузит его на страницу `#14` и переходит к нему кодом `#03` (FORMATS.md, раздел 4.1). В №01 таких файлов нет.
- У спрайтов `rsm` тип TR-DOS `$`, а не `s`; START `"pr"` давал на PC имя `rsm.$pr`, здесь файл назван `rsm.spr`. Оболочка ищет спрайты с типом `s`, так что этот файл, видимо, ещё не переименовали (**[гипотеза]**). В архив образа №2 он записан с типом `s`, статьи с типом `C` — с типом `t` (`manifest.toml`).
- `atoy06f` записан со START `#813D`, как статьи в `assets/e-zine1/unpublished/`, а не со START `"xt"`, поэтому на PC у него было расширение `.t`; здесь — `.txt`.
- В `TxtDATA` оболочки статья `scene0` («Почему мы не понимаем друг друга») названа «Взгляд со стороны». Так же озаглавлен ранний черновик рецензии `recenzia`; возможно, названия перепутаны (**[гипотеза]**). Названия сохранены как в оригинале.
- Последние пять статей записаны на диске как файлы кода (тип `C`; на PC — `.C`, у `sb` и `ziutek~1` — `.C0u`), здесь они тоже `.txt`; `sb` назван `kagan.txt`, `ziutek~1` — `ziutek.txt`. Это тексты без разметки Text Maker и без завершающего `#00`. `jpegeng`, `cc6_vega`, `cc6_info` уже оформлены как статьи (заголовок, подпись, линия, строки до 42 символов, конец строки — CR), хотя `jpegeng` набрана в 64 колонки. `kagan` и `ziutek` — сырые тексты с CRLF: в `kagan` строки до 38 символов, в `ziutek` абзацы не разбиты на строки, а сам текст в CP1251 (пришёл с PC и не перекодирован).

## Структура номера

Предварительная: разделы и статьи в том порядке, в каком их планируется дать в меню. По ней построены меню `content.json` и меню оболочки в образе (`sources/e-zine2/restored/windata.toml`), цвета разделов в них одинаковые: у разделов, которые были в №01, — цвет их окна там («От авторов» — как у «От редакции»; «Программирование», «Игромания», «Интервью», «Разное»), у PartyZone и «Есть мнение» — свои.

- **От авторов** — История группы (`rsm`).
- **Программирование** — Unbuffered RLE (`ubufrle`); Захват звука на ZX (`zahvat0`); Драйвер памяти GS (`gshmem`); GS Direct coding (`gs_progr`); Jpeg-декодер (`jpegeng`), не готова.
- **NedoSpeXtream'05** — пункт главного меню, сразу статья (`Spextr05`).
- **Игромания** — Balloon Blast (`blast`).
- **Интервью** — Scorpion (`Scorp`); Titus (`Titus`); Vega and Frog (`cc6_vega`), не готова; Ziutek (`ziutek`), не готова, кодировка; К.Каган (`kagan`), не готова.
- **PartyZone** — Forever HEX (`forever`); DiHalt'06 (`dihalt06`); AToy 2005 (`atoy06f`); CC'06: информация (`cc6_info`).
- **Есть мнение** — 3Bit #01 рецензия (`recenzia`); Fuck you, scene! (`fuckscen`); Real vs Unreal (`real_unr`); Взгляд со стороны (`scene0`); Ay Scene (`ayscen`).
- **Разное** — Каза][станский трип (`kazah`).

`cc6_info` в структуре не помечена, но, как и остальные статьи с типом `C`, она без разметки Text Maker и без `#00`. В главном меню оболочки пункт — до 12 символов, поэтому там «Программинг», как в №01, и «SpeXtream'05» вместо «NedoSpeXtream'05» (заголовок статьи — полный). `jpegeng` больше буфера текста листалки (36500 байт при 28672), поэтому разрезана на текст и дополнительный текст (раздел «Правки концов строк»).

## Правки концов строк

Найденные статьи поправлены там, где листалка неправильно показывала концы строк (FORMATS.md, раздел 4.1); остальные байты — как на диске. LENGTH в таблице — после правок, прежний указан ниже. Слова не менялись: только переносы, пробелы выключки, разбиение на строки и место кодов цвета в переверстанных строках.

- Перенос слова в конце строки был набран `─` (`#C4`, в шрифте — линия во всю ширину знакоместа) вместо `-`. Заменено 168 раз: `real_unr` — 50, `fuckscen` — 46, `scene0` — 26, `rsm` — 20, `recenzia` — 12, `dihalt06` — 6, `Spextr05` — 5, `atoy06f`, `ayscen`, `jpegeng` — по одному. В статьях №01 перенос всегда `-`. Размеры не изменились.
- Хвост после последнего `#0D` листалка не показывает, поэтому дописан конец строки. В `gs_progr.txt` (было 24580 байт) так пропадала закрывающая красная линия: хвост теперь `0D 0A 00`, как у других статей. В `jpegeng.txt` (36499) и `cc6_vega.txt` (10170) — тоже линия, дописан `#0D`; в `ziutek.txt` (2928) — последний абзац, дописаны `0D 0A`.
- Строки шире шрифта (их конец листалка обрезает) переверстаны. `zahvat0.txt` (было 24120 байт): абзац «Другой алгоритм — подразумевающий сжатие…», набранный по 43 символа, ещё две строки текста и три комментария в коде. `zahvat0.add` (15324): два комментария в коде. `rsm.txt` (10114): в строке из 43 символов убран лишний пробел. `cc6_info.txt`: три строки по 43–44 символа, слова перенесены на следующие строки, размер тот же.
- В переверстанных строках с цветными словами (абзац `zahvat0.txt` и строка `rsm.txt`) границы цвета поставлены так, чтобы цвет не налезал на соседние буквы. Буква шрифта 6×8 занимает части двух знакомест по 8 точек, а атрибут знакоместу даёт последняя попавшая в него колонка (таблица `ATTR_42`). Поэтому код цвета перенесён через соседний пробел (пробел невидим), пробелы выключки подобраны, а в `сигнала.` и `Speak Easy.` точка окрашена вместе со словом. В остальных строках найденных статей налезание осталось как у авторов — так же было и в вышедшем №01.

- `jpegeng.txt` (36500 байт) разрезан перед заголовком «2. Деквантизация вектора из 64х элементов» (смещение 28523, после пустой строки): начало осталось в `jpegeng.txt` и кончается строкой с кодом `#03` и `#00` (28526 байт), остальное — в `jpegeng.add`, с `#00` в конце (7978 байт). Так устроен `zahvat0`: листалка по `#03` продолжает строки дополнительным текстом.

Не поправлено: `jpegeng` набрана в 64 колонки (466 строк из 824 шире 42), в `ziutek.txt` абзацы не разбиты на строки — эти статьи надо верстать целиком. CR и CR LF вперемешку — не ошибка: листалка LF пропускает.

## Бут

| Файл | Имя TR-DOS | Тип | START | LENGTH | Секторов |
|---|---|---|---|---|---|
| `boot/boot.B` | `boot` | `B` | `#0056` | 86 | 56 |

BOOT v1.01 Dr.Lion / Real Soft Makers (1999): меню файлов диска со звёздами, анализаторами каналов AY, бегущей строкой и музыкой; `RUN` без имени запускает его, выбранный файл бут запускает сам. Найден в архивах авторов на сборнике ранних работ группы, где он был тремя файлами: `boot` (BASIC), `boot.cod` (код, самораспаковщик Hrust 1 на `#61A8`) и `boot.mus` (мелодия). Здесь он лежит готовым файлом: исходников и правила сборки нет.

- Один файл BASIC на 56 секторов: сектор BASIC, 41 сектор кода, 14 секторов мелодии. Загрузчик в `REM` дочитывает 41 сектор от текущей позиции диска (`#5CF4`) на `#C000` и переходит туда; код распаковывает бут на `#61A8` и запускает его, а тот так же дочитывает 40 секторов мелодии (не больше 10240 байт) на `#C000`. От имени файла и места на диске это не зависит.
- Код сжат Hrust 2 двумя блоками и распаковывается копией `DeHrust` (`DeHripV1.asm`, Dr.Lion, 2004), как интро №2; после распаковки — те же `SP`, `HL'` = `#2758` и `EI`, что оставлял самораспаковщик Hrust 1.
- Мелодия — проигрыватель PT3 с «Squeaky» (KenoTron/ETC), как на найденном диске; INIT `#C000`, PLAY `#C005`, бут сам определяет тип проигрывателя. Её автор прислал братьям в 1999 году, вместе с бутом она и осталась.
- Справка к буту (`BOOT.HLP`, исполняемый текст Text Maker) в образ не взята: в ней домашний адрес автора.

## Игра Balloon Blast

| Файл | Имя TR-DOS | Тип | START | LENGTH | Секторов |
|---|---|---|---|---|---|
| `blast/blast.B` | `blast` (на диске — `boot`) | `B` | `#00E8` | 232 | 64 |

Игра Splinter/3NC, о которой статья `blast` («Balloon Blast»): графика — Angel/3NC, музыка — Nik-o. Найдена в архивах авторов вместе с материалами статей №2, на отдельном диске, где кроме неё были только черновик статьи и экран игры. По статье игра ещё в работе, так что это, видимо, ранняя версия, которую готовили для диска №2 (**[гипотеза]**).

- Один файл BASIC на 64 сектора: программа (232 байта) с кодом загрузчика внутри, за ней — сама игра. Загрузчик дочитывает 62 сектора от текущей позиции диска (`#5CF4`), сразу за сектором BASIC, — от имени файла и места на диске это не зависит. Последний, 64-й сектор пустой; файл взят с диска как есть.
- На найденном диске файл назывался `boot`. В образе №2 он называется `blast`: имя `boot` занято бутом диска (TR-DOS запускает его по `RUN` без имени). Запуск игры — `RUN "blast"` или из бута.
- В эмуляторе игра пока не проверялась.

## Интро

| Файл | Имя TR-DOS | Тип | START | LENGTH | Секторов |
|---|---|---|---|---|---|
| `3bitdata.hrp/code/3B2C.C` | `3B2C` | `C` | `#6000` | 37607 | 147 |

Готовое интро второго номера, исходников нет. Лежит в `3bitdata.hrp/code/` как найдено, хотя в архив данных №2 не входило. Грузится на `#6000` и запускается оттуда же; нужен Spectrum 128K. В образ №2 входит его первая часть, собранная из частей этого файла: `intro.asm` в `sources/e-zine2/restored/` (ниже). Устройство (по дизассемблированию загрузчика и распакованным блокам):

- Загрузчик на `#6000` очищает экраны, раскладывает блоки по страницам памяти и вызывает их. Блоки сжаты самораспаковщиками Hrust 1 (сигнатура `HR` в заголовке распаковщика).
- Первая часть — эффекты под мелодию «dreame.dance» (Voxel/Triumph, 2006) с плеером PT3: надпись «Real Soft Makers und Triumph show», фото пяти авторов с подписями (cooper, kyv, dr.Lion, scorpion, ice'Di), логотип «3bit #2».
- В конце первой части блок второй части («Decrunch part 2») копируется на `#6000` и распаковывается поверх загрузчика. Вторая часть — эффект «Rubber Bar», мелодия «Kick Da Break» (Fatal Snipe, 2002) и бегущая строка с титрами.

Титры называют состав журнала: «3bit#2 — Electronic Disk Zine from RSM + 3umf Groups»; cooper — главный редактор, dr.Lion — главный кодер, scorpion — код интро и статьи, ice'Di — логотип интро, kyv — музыка и статьи.

Как интро связано с оболочкой (запускалась ли оболочка после него) — неизвестно: вторая часть ждёт нажатия пробела (**[гипотеза]**: дальше управление уходит к загрузчику журнала).

### Интро в образе №2

Вторая часть отрезана, первая разложена на части в `sources/e-zine2/restored/`: код (`intro.C`, `#6000`–`#6619` как в найденном файле), картинки и подписи — PNG (сборка переводит их в блоки), мелодия отдельно; всё это сборка пакует Hrust 2, а интро распаковывает при запуске. Плеер — PT3x0A, как у оболочки. Мелодия заменена: вместо «dreame.dance», которую интро обрывало на 42-й секунде, — «11» (Karbofos, `intro.m`), длина интро подогнана под неё. Интро собирается в файл `3BIT #02.B` между сектором BASIC и оболочкой; как оно устроено и как его запускает загрузчик — `tools/FORMATS.md`, раздел 4.5.
