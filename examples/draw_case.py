"""Build original bilingual A3 reference drawings using reportlab and local TTF fonts."""
import argparse
from pathlib import Path
from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

INK, GRAY, HAIR = "#1E2B36", "#4D606D", "#96A6AA"
OAK, END, EDGE = "#E8CCAA", "#C29D77", "#F5E3CB"
BLUE, RUST, WHITE = "#264B69", "#A44025", "#FFFFFF"
PALE = "#EFF3F5"


def line(x, y, a, b, w=.2, color=INK, dash=()):
    c.setStrokeColor(HexColor(color))
    c.setLineWidth(w)
    c.setDash(list(dash))
    c.line(x, y, a, b)
    c.setDash([])


def poly(pts, fill, w=.32, stroke=INK):
    p = c.beginPath()
    p.moveTo(*pts[0])
    for xy in pts[1:]:
        p.lineTo(*xy)
    p.close()
    c.setLineWidth(w)
    c.setFillColor(HexColor(fill))
    c.setStrokeColor(HexColor(stroke))
    c.drawPath(p, fill=1, stroke=int(w > 0))


def box(x, y, w, h, fill, pen=.32):
    poly([(x, y), (x+w, y), (x+w, y+h), (x, y+h)], fill, pen)


def txt(x, y, value, size=10, bold=False, color=INK, align="L", angle=0):
    c.saveState()
    c.translate(x, y)
    c.rotate(angle)
    c.setFillColor(HexColor(color))
    c.setFont("Bold" if bold else "Body", size/mm)
    draw = {"L": c.drawString, "R": c.drawRightString, "C": c.drawCentredString}
    draw[align](0, 0, str(value))
    c.restoreState()


def dim(points, at, edge, values, vertical=False, broken=False):
    def xy(a, b):
        return (b, a) if vertical else (a, b)

    start, end = points[0], points[-1]
    if broken:
        line(*xy(start-1, at), *xy(145, at))
        line(*xy(155, at), *xy(end+1, at))
    else:
        line(*xy(start-1, at), *xy(end+1, at))
    for pos in points:
        line(*xy(pos, edge), *xy(pos, at + (2 if at > edge else -2)), .15, GRAY)
        if not (broken and pos == 174):
            x, y = xy(pos, at)
            line(x-1.1, y-1.1, x+1.1, y+1.1, .4)
    for left, right, value in zip(points, points[1:], values):
        txt(*xy((left+right)/2, at+(-1.6 if vertical else 1.6)),
            value, 10.5, True, align="C", angle=90 if vertical else 0)


def sheet(page, title, fixed):
    c.scale(mm, mm)
    c.setLineJoin(1)
    txt(15, 283, "LUMOS", 18, True)
    txt(52, 283, title, 14, True)
    txt(347, 283, "02    /    AFTER    ·    ПОСЛЕ" if fixed else "01    /    BEFORE    ·    ДО",
        10, True, BLUE if fixed else RUST, "R")
    txt(405, 282, f"A-0{page}", 21, True, align="R")
    line(15, 277, 405, 277, .48)
    line(252, 29, 252, 270, .16, HAIR)
    line(15, 22, 405, 22, .35)
    txt(15, 12, "C-01     /     1800 × 600 × 2100 mm", 11, True)
    txt(145, 12, "Учебный пример   /   Training sample", 10, color=GRAY)
    txt(310, 12, "A3     /     1:10     /     100%", 10, True)
    txt(405, 12, f"0{page}   /   02", 11, True, align="R")


def axon():
    x, y, u, v, d, h = 271, 122, 34, -4.5, 28, 113

    def pt(i, depth, up):
        return (x+u*i+d*depth, y+v*i+depth*10+up)

    def face(i, j, lo, hi, color):
        poly([pt(i, 0, lo), pt(j, 0, lo), pt(j, 0, hi), pt(i, 0, hi)], color)

    def side(i, lo, hi, color):
        poly([pt(i, 0, lo), pt(i, 1, lo), pt(i, 1, hi), pt(i, 0, hi)], color)

    def deck(i, j, z, color):
        poly([pt(i, 0, z), pt(j, 0, z), pt(j, 1, z), pt(i, 1, z)], color)

    face(.06, 3, 0, 5.4, INK)
    side(3, 0, 5.4, INK)

    face(0, 1, 5.4, h, OAK)
    face(1, 2, 5.4, h, BLUE)
    for i, col in ((1, INK), (2, WHITE)):
        line(*pt(i-.09, 0, 48.5), *pt(i-.09, 0, 59.3), .8, col)
    face(2, 3, 5.4, h, "#AE865F")
    side(2, 5.4, h, END)
    for z in [5.4, 32.3, 59.2, 86.1]:
        deck(2, 3, z+1, EDGE)
        face(2, 3, z, z+1, OAK)
    side(3, 5.4, h, END)
    deck(0, 3, h, EDGE)
    face(2, 2.035, 5.4, h, OAK)
    face(2.965, 3, 5.4, h, OAK)
    face(2, 3, h-1, h, OAK)


def front(fixed):
    sheet(1, "Шкаф  /  Storage cabinet", fixed)
    box(54, 38, 180, 10, INK)
    for i, color in enumerate([OAK, BLUE, OAK]):
        a = 54 + 60*i
        box(a, 48, 60, 200, color, .44)
        if i != 1:
            for k in range(1, 27):
                u = a + k*2.2
                line(u, 48.4, u, 247.6, .08, "#D5B691")
        pen = WHITE if i == 1 else INK
        for z in (49, 247):
            line(a+.5, z, a+53, 148, .22, pen, (2, 1.7))
        box(a+54, 128, 1.2, 20, pen, 0)
        txt(a+26, 174, f"D0{i+1}", 13, True, pen, "C")
        txt(a+26, 167, "M2" if i == 1 else "M1", 10, False, pen, "C")
    line(49, 38, 242, 38, .52)
    dim([54, 114, 174, 234], 258, 248, [600, 600, 600] if fixed else [600, 650, 550],
        broken=not fixed)
    dim([54, 234], 268, 258, [1800])
    dim([38, 48, 248], 43, 54, [100, 2000], True)
    dim([38, 248], 32, 43, [2100], True)
    txt(54, 29, "01    Фасад  /  Elevation      1:10", 11, True)
    txt(234, 29, "План  /  Plan     A-02" if fixed else "План  /  Plan     A-03",
        10, True, BLUE, "R")
    txt(264, 264, "02    Аксонометрия  /  Axonometric", 12, True)
    txt(264, 257, "Правая дверь скрыта   /   Right door omitted     ·     NTS", 9.5, color=GRAY)
    axon()
    line(264, 99, 405, 99, .18, HAIR)
    txt(264, 91, "03    Материалы  /  Finishes", 12, True)
    for i, (color, ru, en) in enumerate([(OAK, "Дуб, шпон", "Oak veneer"),
                                          (BLUE, "Матовая эмаль", "Matt lacquer"),
                                          (INK, "Цоколь, графит", "Graphite plinth")]):
        y = 81 - 10*i
        box(264, y-1, 7, 5, color, 0)
        txt(276, y, f"M{i+1}", 10, True)
        txt(290, y, ru, 10)
        txt(356, y, en, 10, color=GRAY)
    line(264, 55, 405, 55, .18, HAIR)
    txt(264, 47, "D01 - D03     /     3 × 600", 11, True)
    txt(264, 40, "Петли слева. Вершина пунктира у свободной кромки.", 10)
    txt(264, 34, "Left hinges. Dashed lines meet at the free edge.", 10, color=GRAY)
    c.showPage()

def second(fixed):
    sheet(2, "План и разрез  /  Plan and section", fixed)
    box(54, 179, 180, 60, EDGE, .4)
    for i, col in enumerate([OAK, BLUE, OAK]):
        a = 54 + 60*i
        box(a+2, 181, 56, 56, WHITE, .24)
        box(a, 179, 60, 2, col)
        txt(a+30, 207, f"D0{i+1}", 12, True, align="C")
        right = i == 1 and not fixed
        pivot = a+60 if right else a
        line(pivot, 179, pivot, 119, .55, BLUE)
        c.setLineWidth(.25)
        c.setDash([2, 1])
        c.arc(pivot-60, 119, pivot+60, 239, 180 if right else 270, 90)
        c.setDash([])
        c.setFillColor(HexColor(BLUE))
        c.circle(pivot, 179, 1.15, fill=1, stroke=0)
    dim([54, 114, 174, 234], 249, 239, [600]*3)
    dim([54, 234], 259, 249, [1800])
    dim([119, 179, 239], 42, 54, [600, 600], True)
    line(54, 119, 234, 119, .15, GRAY, (1, 2))
    for y, k in ((244, -1), (112, 1)):
        line(198, y, 198, y+k*10, .45)
        line(198, y, 190, y, .3)
        poly([(190, y), (193, y-1), (193, y+1)], INK, 0)
        txt(187, y-1.3, "A", 10, True, align="R")
    txt(54, 101, "01    План  /  Plan      1:10", 11, True)
    txt(234, 101, "Фасад  /  Elevation     A-01", 10, True, BLUE, "R")
    line(54, 94, 234, 94, .18, HAIR)
    txt(54, 85, "Открывание  /  Swing", 11, True)
    txt(54, 77, "Размер 600 задаёт шаг модулей и резерв под открывание на 90°.", 10)
    txt(54, 71, "600 is the bay pitch and the nominal allowance for a 90° swing.", 10, color=GRAY)
    txt(54, 60, "Точка обозначает петли. Учитывать выступ ручек при проверке прохода.", 10)
    txt(54, 54, "Dots mark hinges. Include pull projections in the final clearance check.", 10, color=GRAY)
    txt(54, 40, "Габариты уточнить по обмеру. Размеры для раскроя определяет изготовитель.", 10, True)
    txt(54, 34, "Verify site dimensions. The fabricator determines cutting sizes.", 10, color=GRAY)
    # Vertical cut through the right-hand cabinet.
    box(303, 38, 55, 10, INK)
    box(298, 48, 2, 200, END)
    box(356, 48, 2, 200, END)
    for z in [48, 96, 146, 196, 246]:
        box(300, z, 56, 2, OAK)
        for k in range(27):
            line(300+k*2, z, 302+k*2, z+2, .12, GRAY)
    line(290, 38, 367, 38, .52)
    dim([298, 358], 259, 248, [600])
    dim([38, 48, 98, 148, 198, 248], 371, 358, [100, 500, 500, 500, 500], True)
    dim([38, 248], 383, 371, [2100], True)
    dim([298, 303], 31, 38, [""])
    line(298, 48, 298, 38, .15, GRAY)
    line(298, 31, 283, 31, .18)
    txt(284, 32.5, "50", 10, True)
    txt(275, 56, "M3", 9, True)
    line(281, 55, 295, 55, .2)
    line(295, 55, 310, 43, .2, GRAY)
    c.setFillColor(HexColor(WHITE))
    c.circle(310, 43, .8, fill=1, stroke=0)
    txt(328, 29, "02    A-A     /     1:10", 11, True)
    c.showPage()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("regular", help="Local Cyrillic TTF with PDF embedding rights")
    parser.add_argument("bold")
    parser.add_argument("folder", type=Path, help="Empty target directory")
    args = parser.parse_args()
    args.folder.mkdir(exist_ok=True, parents=True)
    pdfmetrics.registerFont(TTFont("Body", args.regular))
    pdfmetrics.registerFont(TTFont("Bold", args.bold))
    for ok in (False, True):
        rev = "after" if ok else "before"
        with (args.folder / f"{rev}.pdf").open("xb") as out:
            c = canvas.Canvas(out, pagesize=(420*mm, 297*mm), invariant=True)
            c.setAuthor("LUMOS")
            c.setTitle("C-01  /  " + rev)
            front(ok)
            second(ok)
            c.save()
