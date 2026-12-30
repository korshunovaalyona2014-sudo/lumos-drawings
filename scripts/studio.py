"""Worked example for a single workshop. Coordinates in mm from SW inside corner."""
import argparse
import json
from pathlib import Path
from drawing import Album, View, INK, GRAY, SOFT, BLUE, RUST, OAK, PALE, WHITE

SHEETS = [
    ("A-00", "Состав проекта", "Ведомость"),
    ("A-01", "Обмерный план", "1:25"),
    ("A-02", "Демонтаж", "1:25"),
    ("A-03", "Монтаж перегородки", "1:25"),
    ("A-04", "Габариты и привязки мебели", "1:25"),
    ("A-05", "План напольных покрытий", "1:25"),
    ("A-06", "Потолок и освещение", "1:25"),
    ("A-07", "Розетки и выключатель", "1:25"),
    ("A-08", "Сантехнические привязки", "1:25"),
    ("A-09", "Развёртки стен", "1:50"),
    ("A-10", "Разрез и фасад", "1:50"),
    ("A-11", "Узел примыкания и фрагмент", "1:5   /   1:10"),
    ("A-04B", "Мебель с марками", "1:25"),
    ("A-05B", "План плинтусов", "1:25"),
    ("A-06B", "Группы управления светом", "1:25"),
    ("A-09M", "Маркировка стен и отделка", "1:25"),
    ("A-12", "Ведомости", "Таблицы"),
]


ORDER = [0,1,2,3,12,4,5,13,6,14,7,8,15,9,10,11,16]


def axon(a, data, ox, oy, scale):
    """Cutaway of the room using the plan and elevation parameters."""
    w, h, z = data['width'], data['depth'], data['height']
    px, length, th = data['partition']
    t = data['wall']

    def pt(x, y, height):
        return ox+(x-y)*scale, oy+((x+y)*.43+height)*scale

    def block(x,y,base,u,v,r,top,face,side):
        def draw(verts,col):
            a.poly([pt(*p) for p in verts], col, .23)
        b = base+r
        draw([(x,y,base),(x+u,y,base),(x+u,y,b),(x,y,b)],face)
        draw([(x,y,base),(x,y+v,base),(x,y+v,b),(x,y,b)],side)
        draw([(x,y,b),(x+u,y,b),(x+u,y+v,b),(x,y+v,b)],top)

    block(0,0,-130,w,h,130,"#F1E9DD","#A79884","#D4C1AA")
    for x in range(600,w,600):
        a.line(*pt(x,0,0),*pt(x,h,0),.09,SOFT)
    for y in range(600,h,600):
        a.line(*pt(0,y,0),*pt(w,y,0),.09,SOFT)
    wallface = "#E8E7E1"
    sill, head = data['sill'], data['head']
    cursor = w
    block(w,0,0,t,h+t,z,INK,GRAY,"#C0C4C1")
    for x,width in reversed(data['windows']):
        block(x+width,h,0,cursor-x-width,t,z,INK,wallface,GRAY)
        block(x,h,0,width,t,sill,GRAY,wallface,GRAY)
        block(x,h,sill,width,20,head-sill,BLUE,"#C6DADE",GRAY)
        block(x+width/2-20,h-5,sill,40,40,head-sill,BLUE,GRAY,GRAY)
        block(x,h,head,width,t,z-head,INK,wallface,GRAY)
        cursor=x
    block(0,h,0,cursor,t,z,INK,wallface,GRAY)
    block(w-600,0,0,600,length,900,OAK,PALE,BLUE)
    sx, sy = data['sink']
    block(sx-200,sy-240,900,400,480,12,WHITE,INK,INK)
    block(px,0,0,th,length,data['ceiling'],INK,GRAY,"#DBDFDD")
    x,y,u,v = data['table']
    for pos in (x+.25*u,x+.75*u):
        for yy in (y-270,y+v+270):
            block(pos-205,yy-195,0,410,390,440,BLUE,GRAY,INK)
    for xx in (x+70,x+u-120):
        for yy in (y+70,y+v-120):
            block(xx,yy,0,50,50,720,INK,GRAY,INK)
    block(x,y,720,u,v,30,OAK,"#A28B71","#C3AD90")


def create(data, dest, regular, bold):
    w, h, z, t = (data[k] for k in ("width", "depth", "height", "wall"))
    door, dw, dh = data["door"]
    win, sill, head = data["windows"], data["sill"], data["head"]
    old, oldlen = data["old_wall"]
    px, length, th = data["partition"]
    ceil = data["ceiling"]
    sx, sy = data["sink"]
    tx, ty, tw, td = data["table"]
    lamps, sockets = data["lights"], data["outlets"]
    sw, swy = data["switch"]
    if not (6800 <= w <= 7200 and 4500 <= h <= 4800 and 0 < t <= 200 and
            0 < sill < head < ceil < z <= 3300 and 0 < dh < ceil and
            0 < dw < h and 0 < door < door+dw < old < px < px+th < w-600 and 0 < length < h and
            0 < oldlen < h and sx == w-300 and 300 < sy < length-300 and
            0 < tx < tx+tw < px and length < ty < ty+td < h):
        raise ValueError("Geometry outside this example's layout. Adapt the views before plotting.")
    if not win or any(a <= 0 or b <= 0 or a+b >= w for a, b in win) or any(
            x+b >= y for (x, b), (y, _) in zip(win, win[1:])):
        raise ValueError("Invalid window order, overlap or extent")
    if len({b for _, b in win}) != 1 or any(y != 0 for x, y in sockets) or swy != 0:
        raise ValueError("Example assumes a single window type and south-wall electrical points")
    if not all(0 < x < w and 0 < y < h for x, y in lamps) or not lamps:
        raise ValueError("Light outside the plan")
    points = [sw] + [x for x, _ in sockets]
    if len(set(points)) != len(points) or any(
            not (0 < x < door or door+dw < x < px or px+th < x < w-600) for x in points):
        raise ValueError("Check south wall points at openings, partition and sink")
    a = Album(dest, regular, bold, data["title"])
    text, line, box = a.label, a.line, a.box
    area = (w*h-length*th)/1e6
    edges = [0] + [e for x, b in win for e in (x, x+b)] + [w]

    def title(i):
        code, name, scale = SHEETS[i]
        a.begin(code, name)
        text(12, 283, "LUMOS", 16, True)
        text(50, 283, name, 15, True)
        text(323, 283, scale, 11, True, BLUE, "R")
        text(407, 282, code, 19, True, align="R")
        line(12, 277, 408, 277, .48)
        line(12, 16, 408, 16, .38)
        text(12, 7, data["title"]+"    /    Эскизный проект", 10, True)
        text(154, 7, "Учебный пример     /     мм     /     A3", 9.5, False, GRAY)
        text(345, 7, "Ред. "+data["revision"], 10, True)
        text(408, 7, f"{ORDER.index(i)+1:02}   /   {len(SHEETS)}", 10, True, align="R")

    def notes(items):
        a.group("notes")
        line(342, 25, 342, 269, .18, SOFT)
        for k, (heading, *lines) in enumerate(items):
            y = 257-k*52
            line(349, y+7, 408, y+7, .22, SOFT)
            text(349, y, heading, 10.5, True, BLUE)
            for j, s in enumerate(lines):
                text(349, y-10-j*6, s, 9.5)

    def shell(v, i):
        # Outer walls stop at openings. Geometry is shared by all plans.
        v.box(-t, -t, t, h+2*t, INK)
        v.box(w, -t, t, h+2*t, INK)
        v.box(0, -t, door, t, INK)
        v.box(door+dw, -t, w-door-dw, t, INK)
        for j in range(0, len(edges), 2):
            v.box(edges[j], h, edges[j+1]-edges[j], t, INK)
        for x, b in win:
            v.box(x, h+t*.4, b, t*.2, PALE)
            v.line(x+b/2, h, x+b/2, h+t, .5)
        v.line(door, 0, door, dw, .44, BLUE)
        v.arc(door, 0, dw, 0, 90, .22, BLUE)
        if i <= 2:
            v.box(old, 0, th, oldlen, "#F3C6B3" if i == 2 else INK, .28, RUST if i == 2 else INK)
            if i == 2:
                for k in range(0, oldlen-th+1, th):
                    v.line(old, k, old+th, k+th, .3, RUST)
        else:
            v.box(px, 0, th, length, BLUE if i == 3 else INK)

    def equipment(v, muted=False):
        col, fill = (SOFT, WHITE) if muted else (INK, OAK)
        v.box(tx, ty, tw, td, fill, .25, col)
        for side in (-1, 1):
            yy = ty-270 if side < 0 else ty+td+270
            for xx in (tx+tw*.25, tx+tw*.75):
                v.box(xx-205, yy-195, 410, 390, WHITE, .2, col)
                v.line(xx-205, yy+195*side, xx+205, yy+195*side, .6, col)
        v.box(w-600, 0, 600, length, fill, .25, col)
        v.box(sx-200, sy-240, 400, 480, WHITE, .28, col)
        v.arc(sx, sy, 35, 0, 360, .2, col)
        v.line(sx+240, sy, sx+100, sy, .5, col)
        if not muted:
            v.text(tx+tw/2, ty+td/2, "F1", 11, True, INK, "C")
            v.text(sx, 380, "F2", 10, True, INK, "C")

    def lights(v):
        for x, y in lamps:
            v.arc(x, y, 95, 0, 360, .32, BLUE)
            v.line(x-66, y-66, x+66, y+66, .22, BLUE)
            v.line(x-66, y+66, x+66, y-66, .22, BLUE)
            v.text(x+155, y+60, "L1", 9, True, BLUE)

    def elevation(v, width, north=False, south=False, east=False):
        v.box(0, 0, width, z, PALE, .4)
        if north:
            for x, b in win:
                v.box(x, sill, b, head-sill, WHITE, .42)
                v.box(x+60, sill+60, b-120, head-sill-120, "#D6E6EB")
                v.line(x+b/2, sill, x+b/2, head, .7)
                v.text(x+b/4, (sill+head)/2, "W1", 9, True, INK, "C")
        if south:
            x = w-door-dw
            v.box(x, 0, dw, dh, OAK, .45)
            v.text(x+dw/2, dh/2, "D1", 9, True, INK, "C")
            v.box(w-px-th, 0, th, ceil, INK)
            for xx, yy in sockets:
                v.box(w-xx-40, 260, 80, 80, WHITE, .3)
            v.box(w-sw-40, 860, 80, 80, WHITE, .3)
        if east:
            v.box(h-length, 0, length, 900, OAK)
            v.line(h-sy, 900, h-sy, 1250, .45)
            v.line(h-sy, 1250, h-sy+180, 1250, .45)
            v.text(h-length/2, 400, "F2", 10, True, INK, "C")
        v.line(0, ceil, width, ceil, .36, BLUE)
        v.line(-120, 0, width+120, 0, .6)
        v.dim([0, width], -400, 0)
        v.dim([0, ceil], -500, 0, True)
        v.dim([0, z], -900, -500, True)

    title(0)
    text(16, 241, data["title"], 36, True)
    text(16, 226, "Архитектура и интерьер    /    Один уровень", 13, False, BLUE)
    axon(a, data, 100, 54, .017)
    text(16, 30, "Общий вид со снятыми стенами    /    Без масштаба", 11, True)
    for j, idx in enumerate(ORDER):
        code, name, scale = SHEETS[idx]
        y = 254-13.2*j
        line(252, y+7, 405, y+7, .16, SOFT)
        text(252, y, code, 10.5, True, BLUE)
        text(275, y, name, 10.5)
        text(405, y, f"{j+1:02}", 10.5, True, align="R")
        a.c.linkRect("", code, (252, y-3, 405, y+6), relative=1, thickness=0)
    a.end()

    for i in ORDER[1:13]:
        title(i)
        v = View(a, 32, 53, 25)
        if i in (5, 6):
            v.box(0, 0, w, h, "#F3EBDF" if i==5 else PALE, 0)
            if i == 5:
                for x in range(600, w, 600):
                    v.line(x, 0, x, h, .12, SOFT)
                for y in range(600, h, 600):
                    v.line(0, y, w, y, .12, SOFT)
        shell(v, i)
        a.group("dimensions")
        if i not in (12,13,14,15):
            v.dim([0, w], -675, -425)
        if i <= 2:
            v.dim([0, door, door+dw, old, old+th, w], -425, -t)
        elif i not in (7,12,13,14,15):
            v.dim([0, door, door+dw, px, px+th, w], -425, -t)
        if i not in (12,13,14,15):
            v.dim([0, h], -505, -t, True)
        if i in (1, 2, 3, 5):
            v.dim(edges, h+425, h+t)
        a.group("annotations")
        if i == 12:
            equipment(v)
            for x in (tx+tw/4,tx+3*tw/4):
                for yy in (ty-270,ty+td+270):
                    v.text(x, yy-38, "F3", 9, True, INK, "C")
            v.text(sx,sy+80,"B1",9,True,BLUE,"C")
            notes([("01   Помещение", "01   Мастерская", f"Площадь {area:.2f} м²."),
                   ("02   Позиции", "F1   Стол, 1 шт.", "F2   Линия, 1 шт.", "F3   Стул, 4 шт.", "B1   Мойка, 1 шт."),
                   ("03   Смежные виды","Привязки на A-04.", "Мойка на A-08.", "Ведомость A-12.")])
            v.text(1250,2200,"01",13,True,BLUE,"C")
        elif i == 13:
            runs = [(0,0,door,0),(door+dw,0,px,0),(px,0,px,length),
                    (px,length,px+th,length),(px+th,length,px+th,0),
                    (px+th,0,w-600,0),(w,length,w,h),(w,h,0,h),(0,h,0,0)]
            for seg in runs:
                v.line(*seg, 1.2, RUST)
            equipment(v, True)
            v.text(240,2350,"PL1",11,True,RUST)
            v.text(2300,260,"У1  /  A-11",10,True,RUST)
            total=sum(abs(x-u)+abs(y-b) for x,y,u,b in runs)
            notes([("01   PL1","Цветная линия.", "Плинтус 80 × 12.", f"Длина {total/1000:.2f} м."),
                   ("02   Прерывания","Без проёма D1", "и за линией F2.", "Запас не учтён."),
                   ("03   Примыкание","Узел У1 на A-11.", "Отметка по чистому", "полу.")])
        elif i == 14:
            equipment(v, True)
            v.box(sw-60,0,120,120,RUST,0)
            v.text(sw+120,190,"S1  /  G1",10,True,RUST)
            for y in sorted(set(y for x,y in lamps)):
                xs = [x for x,b in lamps if b == y]
                v.line(min(xs+[sw]),y,max(xs+[sw]),y,.26,RUST,(3,1))
            v.line(sw,0,sw,max(y for x,y in lamps),.32,RUST,(3,1))
            lights(v)
            notes([("01   Группа G1","S1   Одна клавиша.",f"L1   {len(lamps)} светильников."),
                   ("02   Линия связи","Условная связь", "клавиши и света.", "Трассу определяет", "проект ЭОМ."),
                   ("03   Привязки","Приборы на A-06.", "Выключатель на A-07.")])
        elif i == 15:
            for x,y,k,dx,dy in [(w/2,h-400,1,0,1),(w-400,h/2+300,2,1,0),
                                (w/2,400,3,0,-1),(400,h/2,4,-1,0)]:
                v.arc(x, y, 150)
                v.text(x, y-35, str(k), 11, True, INK, "C")
                a.poly([v.pt(x+dx*r+dy*s,y+dy*r-dx*s)
                        for r,s in [(180,-70),(300,0),(180,70)]],BLUE,0)
            for x,y in [(1750,h-260),(w-260,1200),(2650,180),(245,950),(px-220,1300),(px+260,1300)]:
                v.text(x,y,"WA",10,True,BLUE,"C")
            notes([("01   Марки стен","Направление к стене.", "Виды 1–4 на A-09."),
                   ("02   WA","Матовая окраска",f"от пола до +{ceil}.", "Включая торец P1."),
                   ("03   Обход","1   Север", "2   Восток", "3   Юг", "4   Запад")])
        elif i in (1, 2):
            v.dim([0, oldlen, h], old+480, old+th, True)
            v.text(w*.64, h*.61, "01    /    Мастерская", 14, True, INK, "C")
            v.text(w*.64, h*.61-210, f"{(w*h-th*oldlen)/1e6:.2f} м²", 11, False, GRAY, "C")
            v.text(door+dw/2, -140, "D1", 10, True, BLUE, "C")
            for x, b in win:
                v.text(x+b/2, h-190, "W1", 10, True, BLUE, "C")
            notes([("01   Исходные данные", "Учебный обмер.", f"Высота {z} мм.", f"Толщина стен {t} мм."),
                   ("02   Проёмы", f"D1   Высота {dh}", f"W1   Низ {sill}", f"Верх {head}", "Размеры в проёме."),
                   ("03   Условные знаки", "Штриховка — демонтаж." if i==2 else "Тёмное — стены.", "Дуга — ход двери."),
                   ("04   Перегородка", f"{oldlen} × {th}, h = {ceil}", "Снять до основания." if i==2 else "См. демонтаж A-02.")])
        elif i == 3:
            v.dim([0, length, h], px+th+475, px+th, True)
            v.text(px-180, length/2, "P1", 10, True, BLUE, "C")
            v.line(0, 4050, w, 4050, .24, RUST, (5, 2))
            for x in (350, w-350):
                v.line(x, 4050, x, 4340, .4, RUST)
                v.line(x-50, 4250, x, 4340, .35, RUST)
                v.line(x+50, 4250, x, 4340, .35, RUST)
                v.text(x, 4410, "1", 11, True, RUST, "C")
            notes([("01   Новая стена", "P1   Показана синим.", f"Толщина {th} мм.", f"Высота {ceil} мм."),
                   ("02   Карта A-09M", "1   Север", "2   Восток", "3   Юг", "4   Запад"),
                   ("03   Разрез 1-1", "Взгляд на север.", "См. A-10."),
                   ("04   Основание", "Размеры от чистовых", "граней. Ноль высот", "по чистому полу.")])
        elif i == 4:
            equipment(v)
            v.dim([0, tx, tx+tw, w], h+425, h+t)
            v.dim([0, ty, ty+td, h], tx-350, tx, True)
            v.dim([px+th, w-600, w], length+340, length)
            v.text(1100, 1800, "01", 15, True, INK, "C")
            notes([("01   Расстановка", "F1   Рабочий стол", f"{tw} × {td} × 750", "F3   Четыре стула."),
                   ("02   Мокрая зона", "F2   Рабочая линия", f"{length} × 600 × 900", "Мойка на A-08."),
                   ("03   Проход", "Между P1 и F2", f"{w-600-px-th} мм.", "Вылет фасадов", "проверить по изделию.")])
        elif i == 5:
            v.text(3000, 3150, "FL1     /     ±0,000", 13, True, INK, "C")
            v.text(2900, 330, "У1    /    A-11", 10, True, RUST)
            v.line(2890, 310, 2600, 0, .32, RUST)
            v.dim(list(range(0, w, 600))+[w], 1850, 1800)
            notes([("01   FL1", "Плитка, модуль 600", "с учётом шва.", f"Площадь {area:.2f} м²", "без запаса."),
                   ("02   Старт раскладки", "Юго-западный угол.", "У P1 резать по месту.", "Порог вне расчёта."),
                   ("03   Отделка", "Плинтус на A-05B.", "Стены на A-09M.")])
        elif i == 6:
            lights(v)
            xs = sorted(set(x for x, _ in lamps))
            ys = sorted(set(y for _, y in lamps))
            v.dim([0]+xs+[w], h+425, h+t)
            v.dim([0]+ys+[h], w+365, w+t, True)
            for x in xs:
                v.line(x, max(y for a1,y in lamps if a1==x)+100, x, h, .14, GRAY, (2,1))
            for y in ys:
                v.line(max(x for x,b in lamps if b==y)+100, y, w, y, .14, GRAY, (2,1))
            v.text(3000, 2350, f"CL1   /   +{ceil/1000:.3f}".replace(".",","), 12, True, INK, "C")
            notes([("01   Потолок CL1","Единая плоскость.",f"Понижение {z-ceil} мм."),
                   ("02   Свет L1", f"Накладной, {len(lamps)} шт.", "Привязки по осям.", "Модель уточняется."),
                   ("03   Координация", "Проверить с ОВ", "до заказа света.", "Управление на A-06B.")])
        elif i == 7:
            equipment(v, True)
            lights(v)
            for x,y in sockets:
                v.arc(x, y+90, 90, 0, 360, .42, RUST)
                v.line(x-40,y+90,x+40,y+90,.38,RUST)
                v.text(x, 270, "E1", 10, True, RUST, "C")
            v.box(sw-60, 0, 120, 120, RUST, 0)
            v.text(sw, 240, "S1", 10, True, RUST, "C")
            pts=sorted([sw]+[x for x,y in sockets])
            v.dim([0]+pts+[w], -425, -t)
            for xx in pts:
                v.line(xx, -t, xx, 0, .18, WHITE)
            notes([("01   E1",f"Розетки, {len(sockets)} шт.","Ось +300 мм."),
                   ("02   S1","Ось +900 мм.", "Одна группа L1.", "См. также A-06B."),
                   ("03   Задание ЭОМ", "Точки на южной стене.", "Кабельные трассы", "определяет инженер.")])
        else:
            equipment(v, True)
            v.dim([0, sy, h], w+365, w+t, True)
            v.dim([px+th, sx, w], length+400, length)
            v.line(sx-570, sy, w+t, sy, .24, BLUE, (2,1))
            v.line(sx, sy-500, sx, length+380, .24, BLUE, (2,1))
            v.text(sx-850, sy+160, "B1", 11, True, BLUE)
            v.text(sx-850, sy-310, "A-11", 10, True, BLUE)
            notes([("01   B1", "Центр чаши мойки.", f"От южной стены {sy}.", f"От восточной {w-sx}."),
                   ("02   Координация ВК", "Показана ось прибора.", "Высоты подключений", "и вырез подтвердить", "по паспорту мойки."),
                   ("03   Вид на стену", "Развёртка 2 на A-09.", "Фрагмент на A-11.")])
        a.end()

    title(9)
    for num, (left, bottom, width, name) in enumerate([(32,165,w,"Север"),(240,165,h,"Восток"),
                                                       (32,49,w,"Юг"),(240,49,h,"Запад")],1):
        v = View(a, left, bottom, 50)
        elevation(v, width, num==1, num==3, num==2)
        text(left, bottom+78, f"0{num}    {name}     /     WA", 11, True, BLUE)
    text(32, 24, "Метки стен на A-09M.  Вид из помещения.  Привязки электрики на A-07.  Верх линии F2 на +0,900.", 10)
    a.end()
    title(10)
    v = View(a, 35, 155, 50)
    elevation(v, w, north=True)
    for x in (-t, w):
        v.box(x, 0, t, z, INK)
    for zz in (-150, z):
        v.box(-t, zz, w+2*t, 150, INK)
    v.dim([0, sill, head, z], w+720, w+t, True)
    v.dim(edges, z+660, z+150)
    text(35, 254, "01    Разрез 1-1    /    A-03", 12, True)
    v = View(a, 35, 42, 50)
    v.box(-t, 0, w+2*t, z+150, PALE)
    v.box(door, 0, dw, dh, OAK)
    v.text(door+dw/2, dh/2, "D1", 10, True, INK, "C")
    v.line(-500, 0, w+500, 0, .55)
    v.dim([-t, door, door+dw, w+t], -500, 0)
    v.dim([0, dh, z+150], -t-550, -t, True)
    text(35, 123, "02    Южный фасад    /    Фрагмент этажа", 12, True)
    for j,(head1,body1) in enumerate([
        ("1-1     /     Север", "Положение окон см. на A-01. Отметки от чистого пола."),
        ("Плоскость потолка", f"CL1    +{ceil} мм. Размещение светильников на A-06."),
        ("D1     /     Вход", "Открывание внутрь. Ширина дана по проёму."),
        ("Границы фрагмента","Показан один этаж. Толщина плит 150 мм принята для примера.")]):
        yy = 242-j*54
        line(228, yy+9, 405, yy+9, .18, SOFT)
        text(228, yy, head1, 12, True, BLUE)
        text(228, yy-12, body1, 10.5)
    a.end()
    title(11)
    text(32, 253, "01    У1     /     Пол у южной стены     /     A-05     /     1:5", 12, True)
    v = View(a, 85, 117, 5)
    v.box(-t, -150, t, 670, "#DBDCD7")
    for k in range(-130, 320, 32):
        v.line(-t, k, 0, k+t, .12, SOFT)
    v.box(0, -150, 460, 135, "#CCCAC3")
    v.box(6, -15, 454, 15, OAK)
    v.box(0, 0, 12, 80, INK)
    v.dim([0,80], 110, 12, True)
    for j,(x,y,yl,word) in enumerate([(-60,380,211,"WA    Окраска"),(10,55,164,"Плинтус 80"),
                                         (265,-7,132,"FL1    Слой 15"),(245,-85,94,"Основание")]):
        line(*v.pt(x,y),181,yl,.21,BLUE)
        line(181,yl,216,yl,.21,BLUE)
        text(181,yl+2,word,9.5,True)
    text(32, 56, "Эскизный стык. Зазор 6 мм перекрыт плинтусом глубиной 12 мм.", 10)
    text(32, 47, "Состав пола и толщины подтвердить по выбранной системе.", 10)
    text(235, 253, "02    Мойка B1     /     A-08     /     1:10", 12, True)
    v = View(a, 269, 89, 10)
    v.box(0,0,600,900,OAK)
    v.box(0,860,600,40,INK)
    v.box(100,710,400,190,WHITE)
    v.line(540,900,540,1250,.65)
    v.line(540,1250,400,1250,.65)
    v.line(600,0,600,1450,.6)
    v.line(300,600,300,1420,.2,BLUE,(3,1))
    v.dim([0,300,600],1420,1300)
    v.dim([0,900],-180,0,True)
    text(337, 211, "Восточная стена", 10, True, BLUE)
    text(337, 172, "F2    Верх +0,900", 10, True)
    text(235, 56, "Привязка дана до центра чаши. Габариты прибора условные.", 10)
    text(235, 47, "Проверить сифон и доступ к выводам до заказа.", 10)
    a.end()
    title(16)
    rows = [
        ("D1","Дверной проём",f"{dw} × {dh}", "1 шт.", "A-01 / A-10"),
        ("W1","Оконный проём", f"{win[0][1]} × {head-sill}",f"{len(win)} шт.","A-01 / A-10"),
        ("P1","Перегородка", f"{length} × {th} × {ceil}", "1 шт.", "A-03"),
        ("FL1","Пол", "Модуль 600",f"{area:.2f} м²", "A-05 / A-11"),
        ("WA","Стены", "Окраска до потолка","По обмеру", "A-09M / A-09"),
        ("CL1","Потолок", f"Низ +{ceil}", f"{area:.2f} м²","A-06"),
        ("L1","Светильник", "Накладной", f"{len(lamps)} шт.", "A-06 / A-06B"),
        ("S1","Выключатель", "Ось +900", "1 шт.", "A-07"),
        ("E1","Розетка", "Ось +300", f"{len(sockets)} шт.", "A-07"),
        ("B1","Мойка", "По паспорту", "1 шт.", "A-08 / A-11"),
        ("F1","Рабочий стол", f"{tw} × {td} × 750", "1 шт.", "A-04"),
        ("F2","Линия с мойкой", f"{length} × 600 × 900", "1 шт.", "A-04 / A-11"),
        ("F3","Стул", "410 × 390 в плане", "4 шт.", "A-04B"),
        ("PL1","Плинтус", "80 × 12", f"{total/1000:.2f} м", "A-05B / A-11")]
    for j,row in enumerate([("Марка","Элемент","Размеры, мм","Количество","Листы")]+rows):
        yy=252-15*j
        line(15,yy-5,405,yy-5,.3 if j==0 else .13,INK if j==0 else SOFT)
        for k,(x,s) in enumerate(zip((16,60,158,260,345),row)):
            text(x,yy,s,11,j==0 or k==0,BLUE if k==0 else INK)
    text(16, 29, "Площади по внутреннему контуру за вычетом P1. Запас, подрезка и порог не включены. Проёмы даны до подбора блоков.", 10)
    a.end()
    a.save()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("project", type=Path)
    ap.add_argument("output", type=Path)
    ap.add_argument("regular", help="Path to a Cyrillic TTF font licensed for embedding")
    ap.add_argument("bold", help="Path to a Cyrillic bold TTF font licensed for embedding")
    opts = ap.parse_args()
    create(json.loads(opts.project.read_text(encoding="utf-8-sig")), opts.output, opts.regular, opts.bold)
