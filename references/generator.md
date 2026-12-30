# Выпуск учебной мастерской / Generate the example

В каталоге репозитория установи зависимости и запусти пример. Укажи два доступных TTF с кириллицей и правом встраивания. В качестве папки выпуска укажи новый путь. Пример не перезаписывает прежний выпуск.

From the repository root, install the dependencies and choose a new output directory. Supply two embeddable Cyrillic TrueType fonts. The source dimensions are millimetres. Print A3 at actual size.

```powershell
python -m pip install -r requirements.txt
python scripts/studio.py examples/studio.json local/01 C:/Windows/Fonts/arial.ttf C:/Windows/Fonts/arialbd.ttf
```

```sh
python -m pip install -r requirements.txt
fonts=/usr/share/fonts/truetype/dejavu
python scripts/studio.py examples/studio.json local/01 "$fonts/DejaVuSans.ttf" "$fonts/DejaVuSans-Bold.ttf"
```

Получится album.pdf и по одному SVG на лист. В [примере](../examples/studio.json) начало в левом нижнем внутреннем углу. Положительные оси направлены вправо и вверх. Все размеры в мм.

| Поле | Содержание / Meaning |
|---|---|
| width, depth, height, wall | Внутренние размеры, высота до плиты, толщина стены / clear sizes and wall thickness |
| door | Отступ от запада, ширина, высота / offset, width, height |
| windows, sill, head | Пары «отступ, ширина» на севере, уровни низа и верха / opening pairs, sill and head |
| old_wall, partition | Положение по X, длина по Y. Толщина обеих стен берётся из третьего числа partition / X, length, shared thickness |
| ceiling | Низ потолка / ceiling level |
| table | X, Y, ширина, глубина / origin and size |
| lights, switch, outlets, sink | Координаты центров / centre coordinates |

Проверка правки. Скопируй JSON, замени длину перегородки 2300 на 2200 и измени редакцию. Перепечатай в local/02. На A-03 длина станет 2200, на A-05 площадь изменится с 34,33 до 34,34 м². Плинтус станет короче на 100 мм, поскольку в примере укорачивается и линия с мойкой. Сверь A-04, A-05B и A-12. При независимом изменении этих элементов раздели переменные.

The workshop is a worked example with one rectangular room, not a general building importer. Width is limited to 6800–7200 and depth to 4500–4800. Furniture positions, finish modules, layout and notes require review when changing the input. SVG uses installed fonts and dimensions are graphical. Edit the model data and regenerate for coordinated changes.

## Новый чертёж / Start another drawing

Для другой геометрии используй отдельный сценарий с собственными видами. Сохрани следующий файл рядом с drawing.py в scripts. Бумажные координаты идут от левого нижнего угла. View принимает координаты модели и знаменатель масштаба. Для печати из Revit используй [нативный процесс](authoring.md).

```python
from drawing import Album, View, INK

a = Album("local/wall", "C:/Windows/Fonts/arial.ttf",
          "C:/Windows/Fonts/arialbd.ttf", "Фрагмент")
a.begin("AR-01", "План стены")
a.label(25, 266, "AR-01    План стены    1:20    мм", 16, True)
v = View(a, 50, 140, 20)
length, thickness, left, opening = 5400, 200, 1250, 1000
right = left + opening
v.box(0, 0, left, thickness, INK)
v.box(right, 0, length-right, thickness, INK)
v.line(left, 0, left, -opening)
v.arc(left, 0, opening, -90, 0)
v.dim([0, left, right, length], 500, thickness)
v.dim([0, length], 800, 500)
a.end()
a.save()
```

Open album.pdf and AR-01.svg. At 1:20 the 5400 mm wall occupies 270 mm. Replace this sample with geometry from the project. Verify text fit, bounds, orientation, dimensions and clearances in every new sheet. The script does not read or write RVT or DWG.
