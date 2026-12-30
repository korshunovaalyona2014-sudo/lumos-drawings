# Проверка векторного PDF / Vector PDF review

[Русский пример](../examples/audit.ru.md) · [English case](../examples/audit.en.md) · [JSON](../examples/cabinet.json)

```bash
python scripts/audit_pdf.py examples/after.pdf
python scripts/audit_pdf.py examples/after.pdf examples/cabinet.json --json
python scripts/audit_pdf.py examples/before.pdf examples/cabinet.json
```

## Русский

Без профиля скрипт ищет отсутствие текстовых или прямолинейных объектов, выход символов за лист и неподдерживаемую геометрию. Ноль замечаний в режиме `preflight` ничего не говорит о размерах.

Для проверки размеров сделай копию профиля. Укажи фактическое количество страниц, формат и поля. Выбери на листе нужные ряды. Координаты бери от граней изделия и положения линии, проектные интервалы из независимо проверенного источника. Координаты бумаги отсчитывай в миллиметрах от нижнего левого угла. Для снимка шириной W и высотой H в пикселях при формате w × h мм пересчитай точку как x × w / W и (1 − y / H) × h. Убедись, что снят целый лист.

Профиль примера подходит только для приложенных листов. Смещённые за пределы сегмента числа и повёрнутые подписи с другим направлением чтения проверяй визуально. Для чисел, прочитанных вручную, доступен [отдельный режим](pdf-check.md).

## English

Without a profile the script looks for missing text or straight line objects, glyphs outside the sheet and unsupported geometry. Preflight alone does not check dimensions.

Copy the sample profile for your drawing. Select each row and take its bounds from the object faces. Obtain reference values independently of the printed numbers. Paper coordinates are millimetres from the bottom left. For a full sheet image W × H pixels on w × h mm, convert pixel positions using x × w / W and (1 − y / H) × h. The supplied profile fits only the sample sheets.

## Поля / Fields

| JSON | Смысл | Meaning |
| --- | --- | --- |
| pages, size, margin | Количество страниц, [ширина, высота] и поле текста в мм | Page count, optional common [width, height] and text margin in mm |
| page, label | Номер страницы с 1 и имя проверки | One-based page and check name |
| axis, at, start, end | H задаёт Y и крайние X, V задаёт X и крайние Y по возрастанию | H uses Y and increasing X limits. V uses X and increasing Y limits |
| values, total, scale | Эталонные интервалы и габарит в мм изделия, знаменатель масштаба | Reference intervals, total in model mm and scale denominator |
| band | Полоса чисел от линии. По умолчанию от 0,5 до 6 мм вверх для H и влево для V | Label band relative to baseline. Default 0.5 to 6 mm above H or left of V |
| ticks | Поиск коротких диагональных засечек. Отключить через false для стрелок | Check slash marks. Set false for arrowheads |
| texts | Одна строка в box [x1, y1, x2, y2], сравнивается с expected без пробелов | One horizontal line per box [x1, y1, x2, y2], expected ignores whitespace |

## Результат / Results

0 = заданные проверки пройдены / requested checks passed. 1 = замечания или пропуски проверки / findings or incomplete coverage. 2 = ошибка данных или запуска / invalid inputs or execution failure. With `--json`, read `issues` and compare the number of returned rows with the request. Page 0 denotes the whole file.

Проверяются прямые с допуском 0,15 мм и центры засечек с допуском 0,2 мм на бумаге. Нужна одна числовая подпись на интервал. Векторная подложка может скрыть разрыв. Маски, текст в кривых и сканы требуют отдельного просмотра. Пропущенные проверки нельзя считать пройденными.

The tolerance is 0.15 mm for line gaps and 0.2 mm for slash centres. Use one plain number per interval, left-to-right or bottom-to-top. Overlapping geometry may hide gaps. Raster content, masks, dashed stroke patterns, text outlines and offset labels need manual review. Scale checks compare the supplied span and denominator. They cannot establish actual model geometry or view agreement.

For manually transcribed dimensions run `python scripts/check_chains.py drawing.pdf rows.json`. Supply a JSON array as in [rows.json](../examples/rows.json). Omit values, total and scale together for a continuity-only check. The tool compares supplied values and line spans without extracting printed labels. It accepts `--tol` in paper mm up to 0.5.
