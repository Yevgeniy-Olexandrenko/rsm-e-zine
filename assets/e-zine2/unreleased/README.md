# «3BiT» №2: материалы для сборки

Всё, что найдено для второго номера в архивах авторов. Номер на Spectrum не вышел; здесь собраны материалы, из которых будем пробовать собрать образ.

- `music/`, `screen/`, `code/` — из незаконченного архива данных `3bitdata.hrp` №2, найденного вместе с исходниками оболочки №2 (`sources/e-zine2/found/`, «Редактирован: 1.07.2005»).
- `text/` — статьи в формате Text Maker, самые поздние найденные варианты (правки до 21.04.2006), как их готовили для оболочки; плюс пять статей, найденных только как тексты без разметки.
- `intro/` — интро «3bit#2», скомпилированное и упакованное, как лежало на рабочем диске со статьями.

Файлы — сырые данные с диска TR-DOS без изменений (тексты в CP866, кроме отмеченного). Рядом с экранами и шрифтом — `<имя>.png` для просмотра. Формат текстов и спрайтов — [tools/FORMATS.md](../../../tools/FORMATS.md), раздел 4.1. `content.json` — содержание для просмотрщика статей, пишется руками.

## Архив данных

Порядок строк — порядок файлов в архиве `3bitdata.hrp` №2.

| Файл | Имя | Тип | START | LENGTH | Секторов | Что это |
|---|---|---|---|---|---|---|
| `code/PT3Play!.C` | `PT3Play!` | `C` | `#C000` | 3390 | 14 | плеер PT3, как в №01 |
| `code/FntNabor.C` | `FntNabor` | `C` | `#C000` | 6144 | 24 | шрифты листалки, как в №01 |
| `music/track00.m` | `track00` | `m` | `#CD86` | 1803 | 8 | ...they everywhere... totwilight — seth/ellipse.\_.\_.\_.\_.\_.\_ioizzooi |
| `music/track01.m` | `track01` | `m` | `#8000` | 2344 | 10 | "das faulen".nocopy — key-jee//triebkraft//2ooi |
| `music/track02.m` | `track02` | `m` | `#8000` | 5358 | 21 | n.e.fontan.sep2oo3 — neue key-jee{triebkraft} |
| `music/track03.m` | `track03` | `m` | `#8000` | 2931 | 12 | Bepaokko / P.NayLc      ...\_/aBc — Max-Hi-Fi / 1o.Oct.o1 Time 23:03 |
| `music/track04.m` | `track04` | `m` | `#8000` | 2920 | 12 | Lullaby / P.NayLc       ...\_/aBc — Max-Hi-Fi / 25.Oct.o1 Time 14:15 |
| `music/track05.m` | `track05` | `m` | `#8000` | 7021 | 28 | specific.of.sound — djz.hwc |
| `music/track06.m` | `track06` | `m` | `#CE21` | 2130 | 9 | Cep-yxoB Bce Bpemq B DayHe — BuHT's-crew'DoPa6oTaHo=dj\_Z(thx) |
| `music/track07.m` | `track07` | `m` | `#CE21` | 5163 | 21 | juize.(remix)............(00:00) |
| `music/track08.m` | `track08` | `m` | `#CE21` | 3269 | 13 | Primitive\_of\_Time.m .foreVERsion — Black Groove - lfg - 11-sep-1qqq |
| `music/track09.m` | `track09` | `m` | `#CE21` | 7325 | 29 | pastime\_volume/trope=1/plaintive — deejuize\_hardwave\_XX\_XII-I\_99-MM |
| `music/track0A.m` | `track0A` | `m` | `#8000` | 6653 | 26 | SeCtOr\_ThEmOz\_(4Mitch23)\_rmx\_byZ — DJ\_Z/HardWaveCrew/05.12.99/17:22 |
| `music/track0B.m` | `track0B` | `m` | `#8000` | 4180 | 17 | mindfields &lt;slowbase>   \*02:50\* — /c/ c.ech.3umf dwr:o8.o3.z0oI HF |
| `music/track0C.m` | `track0C` | `m` | `#8000` | 3303 | 13 | "For You" (Speccy Mix) — (c) 2oo2 Cj.Echo^Triumph roxx! |
| `music/track0D.m` | `track0D` | `m` | `#8000` | 7037 | 28 | TrAck: dEpRivAt!On ... ;( — Mm&lt;M of Sage 16.Oct.99 twr 18:30 |
| `music/track0E.m` | `track0E` | `m` | `#8000` | 2822 | 12 | AsSuRed ... Hi! My Frends ... — Mm&lt;M of Sage 14.Apr.XX twr 00:37 |
| `music/track0F.m` | `track0F` | `m` | `#8000` | 5049 | 20 | Laxity ... Hi my fan's ;) ... — Mm&lt;M of Sage 12.May.XX twr 21:52 |
| `music/track10.m` | `track10` | `m` | `#8000` | 2836 | 12 | Blow master. catch your Body'aga — C-Jeff/gbg:gift>body>wrecker>smk |
| `music/track11.m` | `track11` | `m` | `#8000` | 7420 | 29 | .feel. c.Robbie Williams .>ascii — &lt;-j3ff&lt;gbg:ascii'o3.copy:1o.3.o3 |
| `music/track12.m` | `track12` | `m` | `#8000` | 2312 | 10 | Last time  ...no copy... — &lt;j\_Flexo/green bit group/xxl 7B2 |
| `music/track13.m` | `track13` | `m` | `#C900` | 3443 | 14 | Hexinya mins by Fatal Snipe#00 — PT3 Compilation by Dr.Lion/RSM |
| `music/track14.m` | `track14` | `m` | `#8000` | 3859 | 16 | "the awakening...".nocopy — key-jee//triebkraft//o4.feb.2ooi |
| `music/track15.m` | `track15` | `m` | `#8000` | 2838 | 12 | Song from Benny Hill's show — Mast/FtL 9.01.99 |
| `music/track16.m` | `track16` | `m` | `#8000` | 7064 | 28 | Insomnia — Mast/FtL 15.04.99 |
| `music/track17.m` | `track17` | `m` | `#8000` | 11397 | 45 | pheelone — fatal snipe add c-jeff |
| `music/track18.m` | `track18` | `m` | `#8000` | 8340 | 33 | Autumn is calling... — Megus/Brainwave. September, 2001 |
| `music/track19.m` | `track19` | `m` | `#8000` | 3261 | 13 | AWAKE BY JOE/DIGITAL REALITY ... — 1997 AD! |
| `music/track1A.m` | `track1A` | `m` | `#8000` | 4248 | 17 | Matrix vol.1 by Fatal Snipe#00 |
| `screen/wallpap3.scr` | `wallpap3` | `s` | `#7263` | 6912 | 27 |  |
| `screen/wallpap0.scr` | `wallpap0` | `s` | `#7263` | 6912 | 27 |  |
| `screen/wallpap1.scr` | `wallpap1` | `s` | `#7263` | 6912 | 27 |  |
| `screen/wallpap2.scr` | `wallpap2` | `s` | `#7263` | 6912 | 27 |  |
| `music/track1B.m` | `track1B` | `m` | `#2020` | 5376 | 21 | SPEED...FOR...LIFE — (c) 2004 Voxel.triumph |
| `music/track1C.m` | `track1C` | `m` | `#2020` | 3840 | 15 | NUMB CARZ/SONG 01 — (c)2004 Voxel.triumph |
| `music/track1D.m` | `track1D` | `m` | `#2020` | 1536 | 6 | LITLE POP — (c)2005 Voxel.triumph |
| `music/track1E.m` | `track1E` | `m` | `#2020` | 3072 | 12 | FINAL FANTASY 3 — (c)2005 Voxel\_triumph |
| `music/track1F.m` | `track1F` | `m` | `#2020` | 3328 | 13 | ALL DAYS — (c)2005 Voxel.3umf |

- В архиве были и пять статей (`ubufrle`, `zahvat0` + `.add`, `recenzia`, `scene0`, `gs_progr`) — ранние варианты статей из `text/`: например, `recenzia` там 5622 байта, без послесловия Cooper'а. Их заменили поздние варианты; совпадал побайтно только `zahvat0.add`.
- Мелодии называются `trackXX` (в №01 — `musicXX`), их 32, как и в №01 (`ModNumb EQU 32` в `mMAIN!.H`), все другие. Заголовки и авторы записаны в самих модулях PT3.
- Фоновые картинки `wallpap0`–`wallpap3` — новые, с картинками №01 не совпадают.
- `PT3Play!.C` и `FntNabor.C` побайтно совпадают с файлами №01.

## Статьи

Порядок первых 18 строк — порядок файлов на диске, где лежал этот набор статей; последние пять найдены на другом рабочем диске.

Название — заголовок статьи в меню (не длиннее 20 символов, как в оболочке). Названия со звёздочкой (\*) — оригинальные, из таблицы `TxtDATA` в `mWinData.H` оболочки №2; остальные составлены по заголовкам статей.

| Файл | Имя TR-DOS | Тип | START | LENGTH | Секторов | Название | Статья |
|---|---|---|---|---|---|---|---|
| `text/ubufrle.txt` | `ubufrle` | `t` | `#7478` | 18923 | 74 | Unbuffered RLE \* | Алгоритм сжатия Unbuffered RLE — Дмитрий Сахань, ред. Dr.Lion/RSM |
| `text/recenzia.txt` | `recenzia` | `t` | `#7478` | 7225 | 29 | 3Bit #01 рецензия \* | Рецензия на 3Bit #01 — scalesmann (scl^mc) |
| `text/forever.txt` | `forever` | `t` | `#7478` | 4159 | 17 | Forever HEX | Forever HEX — Voxel/Triumph |
| `text/Scorp.txt` | `Scorp` | `t` | `#7478` | 14786 | 58 | Интервью: Scorpion | Интервью со Scorpion'ом — Cooper/RSM |
| `text/Titus.txt` | `Titus` | `t` | `#7478` | 7920 | 31 | Интервью: Titus | Интервью с Titus (ex-Mortal Kombat Hackers Group) — Kyv/Triumph |
| `text/blast.spr` | `blast` | `s` | `#7270` | 7033 | 28 |  | спрайты к `blast.txt` (24 спрайта) |
| `text/blast.txt` | `blast` | `t` | `#7478` | 3172 | 13 | Balloon Blast | Balloon Blast — Splinter/3NC |
| `text/Spextr05.txt` | `Spextr05` | `t` | `#7478` | 11111 | 44 | NedoSpeXtream'05 | NedoSpeXtream'05, или Party, которого не было — S<0rp!0n |
| `text/dihalt06.txt` | `dihalt06` | `t` | `#7478` | 5013 | 20 | DiHalt'06 | Отчёт о DiHalt'06 — krb [dl corp] |
| `text/kazah.txt` | `kazah` | `t` | `#7478` | 6596 | 26 | Каза][станский трип | Каза][станский трип — Ice Di/3UMF |
| `text/zahvat0.add` | `zahvat0` | `a` | `#6464` | 15324 | 60 |  | дополнительный текст к `zahvat0.txt` |
| `text/zahvat0.txt` | `zahvat0` | `t` | `#7478` | 24120 | 95 | Захват звука на ZX \* | Захват звука: оптимизация — GriV |
| `text/rsm.$pr` | `rsm` | `$` | `#7270` | 9189 | 36 |  | спрайты к `rsm.txt` (52 спрайта) |
| `text/rsm.txt` | `rsm` | `t` | `#7478` | 10114 | 40 | История группы | История группы — Cooper/RSM |
| `text/gshmem.txt` | `gshmem` | `t` | `#7478` | 9533 | 38 | Драйвер памяти GS | Драйвер памяти для Speccy с поддержкой памяти GS |
| `text/scene0.txt` | `scene0` | `t` | `#7478` | 5512 | 22 | Взгляд со стороны \* | Почему мы не понимаем друг друга — scalesmann (scl^mc) |
| `text/gs_progr.txt` | `gs_progr` | `t` | `#7478` | 24580 | 97 | GS Direct coding \* | General Sound изнутри — psb |
| `text/ayscen.txt` | `ayscen` | `t` | `#7478` | 4781 | 19 | Ay Scene | Ay Scene — Newart |
| `text/real_unr.txt` | `real_unr` | `t` | `#7478` | 6965 | 28 | Real vs Unreal | Real vs Unreal — Cooper^RSM |
| `text/atoy06f.t` | `atoy06f` | `t` | `#813D` | 11867 | 47 | AToy 2005 | AToy 2005 — riskej/simbols |
| `text/fuckscen.txt` | `fuckscen` | `t` | `#7478` | 6299 | 25 | Fuck you, scene! | Fuck you, scene! — Cooper/RSM |
| `text/jpegeng.C` | `jpegeng` | `C` | `#0008` | 36499 | 143 | Jpeg-декодер | Jpeg-декодер — S&lt;0rp!0n/RSM |
| `text/cc6_vega.C` | `cc6_vega` | `C` | `#03A3` | 10170 | 40 | Интервью: Vega, Frog | Интервью с Vega и Frog (Chaos Constructions 2006) — Вячеслав Калинин/Newart |
| `text/cc6_info.C` | `cc6_info` | `C` | `#0F6C` | 13399 | 53 | CC'06: информация | cc`06 официальная информация — Оргкомитет |
| `text/sb.C0u` | `sb` | `C` | `#7530` | 7091 | 28 | Интервью: К.Каган | Интервью с Кириллом Каганом (художник, сценарист); автор не указан |
| `text/ziutek~1.C0u` | `ziutek~1` | `C` | `#7530` | 2928 | 12 | Интервью: Ziutek | Интервью с Ziutek^ESI — Diver^4d; текст в CP1251 |

Особенности:

- `zahvat0.add` — дополнительный текст: тип `a`, оболочка грузит его на страницу `#14` и переходит к нему кодом `#03` (FORMATS.md, раздел 4.1). В №01 таких файлов нет.
- У спрайтов `rsm` тип TR-DOS `$`, а не `s`; START `"pr"` даёт на PC имя `rsm.$pr`. Оболочка ищет спрайты с типом `s`, так что этот файл, видимо, ещё не переименовали (**[гипотеза]**).
- `atoy06f.t` записан со START `#813D`, как статьи в `assets/e-zine1/unpublished/`, а не со START `"xt"`; поэтому на PC его расширение `.t`.
- В `TxtDATA` оболочки статья `scene0` («Почему мы не понимаем друг друга») названа «Взгляд со стороны». Так же озаглавлен ранний черновик рецензии `recenzia`; возможно, названия перепутаны (**[гипотеза]**). Названия сохранены как в оригинале.
- Последние пять статей (`.C`) — тексты без разметки Text Maker и без завершающего `#00`. `jpegeng`, `cc6_vega`, `cc6_info` уже оформлены как статьи (заголовок, подпись, линия, строки до 42 символов, конец строки — CR), хотя в `jpegeng` есть строки до 64 символов, а `cc6_info` — до 45. `sb` и `ziutek~1` — сырые тексты с CRLF: в `sb` строки до 38 символов, в `ziutek~1` абзацы не разбиты на строки, а сам текст в CP1251 (пришёл с PC и не перекодирован).

## Интро

| Файл | Имя TR-DOS | Тип | START | LENGTH | Секторов |
|---|---|---|---|---|---|
| `intro/3B2C.C` | `3B2C` | `C` | `#6000` | 37607 | 147 |

Готовое интро второго номера, исходников нет. Грузится на `#6000` и запускается оттуда же; нужен Spectrum 128K. Устройство (по дизассемблированию загрузчика и распакованным блокам):

- Загрузчик на `#6000` очищает экраны, раскладывает блоки по страницам памяти и вызывает их. Блоки сжаты самораспаковщиками Hrust 1 (сигнатура `HR` в заголовке распаковщика).
- Первая часть — эффекты под мелодию «dreame.dance» (Voxel/Triumph, 2006) с плеером PT3.
- В конце первой части блок второй части («Decrunch part 2») копируется на `#6000` и распаковывается поверх загрузчика. Вторая часть — эффект «Rubber Bar», мелодия «Kick Da Break» (Fatal Snipe, 2002) и бегущая строка с титрами.

Титры называют состав журнала: «3bit#2 — Electronic Disk Zine from RSM + 3umf Groups»; cooper — главный редактор, dr.Lion — главный кодер, scorpion — код интро и статьи, ice'Di — логотип интро, kyv — музыка и статьи.

Как интро связано с оболочкой (запускалась ли оболочка после него) — неизвестно: вторая часть ждёт нажатия пробела (**[гипотеза]**: дальше управление уходит к загрузчику журнала).
