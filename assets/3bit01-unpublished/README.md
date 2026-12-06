# Статьи, не вошедшие в номер

Тексты в формате Text Maker, найденные на рабочем диске разработчиков журнала (`E_ZINE.TRD`). В «3BiT» №01 они не вошли. Формат текстов и спрайтов описан в [tools/FORMATS.md](../../tools/FORMATS.md), раздел 4.1. На диске это кодовые файлы (`C`), спрайты лежат в файлах с типом `$`.

Файлы `*.C` и `*.$` — сырые данные с диска, без изменений (CP866, переводы строк CRLF). Файлы `*.html` — страницы статей: текст так, как его показала бы листалка №01 (шрифты, цвета, спрайты), и он же в UTF-8; `index.html` — оглавление папки: меню слева, статья справа. Их пишет та же утилита, что и `extract.py` для статей образа (правила — FORMATS.md, раздел 4.1):

```
python tools/scripts/textmaker.py assets/3bit01-unpublished/CONVERT.C assets/3bit01-unpublished/im3.C assets/3bit01-unpublished/512.C
python tools/scripts/textmaker.py assets/3bit01-unpublished/coding.C --sprites assets/2005-release/3bitdata.hrp/text/coding.spr
```

| Файл | TR-DOS | Спрайты | Содержание |
|---|---|---|---|
| `CONVERT.C` | `CONVERT.C`, START `#813D`, 8620 байт | `CONVERT.$` (5 спрайтов) | (C) PIcon. Как перевести картинку с PC на ZX Spectrum с помощью Photoshop |
| `im3.C` | `im3.C`, START `#813D`, 3730 байт | — | «Перехват прерываний 1-го рода», Dr.Lion/RSM, 19.02.2000 |
| `512.C` | `512.C`, START `#813D`, 3947 байт | — | (C) V.M.G., Харьков. Доработка: графический режим 512×192 точек, со схемой |
| `coding.C` | `coding.C`, START `#813D`, 5292 байта | `coding.spr` из номера | «Рисование окна с рамкой в цвете», (c) Иван Рощин, Cooper/RSM/P7S. Ранняя версия первой части `coding.txt` из №01 |

У `coding.C` на диске есть файл спрайтов `CODING.$`. Он побайтно совпадает с `assets/2005-release/3bitdata.hrp/text/coding.spr`, поэтому отдельно не хранится.
