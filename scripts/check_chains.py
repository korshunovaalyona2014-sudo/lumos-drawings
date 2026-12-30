"""Проверка заданных размерных цепочек в векторном PDF. Координаты в мм бумаги."""
import argparse
import json
import math
import sys
from pathlib import Path
import pdfplumber

MM = 25.4 / 72

def number(n):
    if type(n) not in (int, float) or not math.isfinite(n):
        raise ValueError(f"Ожидалось конечное число, получено {n!r}")
    return float(n)

def read_edges(page):
    # pdfplumber exposes y0/y1 from bottom of page and x0/x1 in MediaBox coordinates.
    if page.rotation or float(page.page_obj.attrs.get("UserUnit", 1)) != 1:
        raise ValueError("Для повёрнутых листов или UserUnit != 1 нужна визуальная проверка")
    if page.cropbox and page.cropbox != page.mediabox:
        raise ValueError("CropBox отличается от MediaBox, проверьте видимую область вручную")
    if not page.lines:
        raise ValueError("Нет прямых линий. Проверьте страницу вручную")
    left = page.bbox[0]
    return [((e["x0"]-left)*MM,e["y0"]*MM,(e["x1"]-left)*MM,e["y1"]*MM) for e in page.lines]

def gaps(intervals,start,end,tol):
    cursor=start
    result=[]
    for a,b in sorted(intervals):
        if b<start or a>end:
            continue
        if a>cursor+tol:
            result.append((round(cursor,3),round(a,3)))
        cursor=max(b,cursor)
    if cursor<end-tol:
        result.append((round(cursor,3),round(end,3)))
    return result

def check(page,edges,row,tol):
    axis=row["axis"]
    if axis not in ("H","V"):
        raise ValueError("axis должен быть H или V")
    pos,start,end=map(number,(row["at"],row["start"],row["end"]))
    w,h=page.width*MM,page.height*MM
    along,across=(w,h) if axis=="H" else (h,w)
    if not (0<=pos<=across and 0<=start<end<=along+0.01 and end-start>2*tol):
        raise ValueError("Проверьте начало, конец, положение и формат листа")
    intervals=[]
    for x0,y0,x1,y1 in edges:
        p,q,a,b=(y0,y1,x0,x1) if axis=="H" else (x0,x1,y0,y1)
        if abs(p-q)<0.02 and max(abs(p-pos),abs(q-pos))<=tol:
            intervals.append((a,b))
    lost=gaps(intervals,start,end,tol)
    result={"page":row["page"],"label":row["label"],"gaps_mm":lost,"ok":not lost}
    if "values" in row or "total" in row:
        vals=[number(v) for v in row["values"]]
        total=number(row["total"])
        if not vals or min(vals)<=0 or total<=0:
            raise ValueError("Нужны положительные интервалы и габарит")
        delta=math.fsum(vals)-total
        result["sum_minus_total_mm"]=round(delta,5)
        result["ok"] &= abs(delta)<1e-5
        if "scale" in row:
            scale=number(row["scale"])
            if scale<=0:
                raise ValueError("scale должен быть положительным")
            diff=(end-start)-total/scale
            result["span_minus_expected_paper_mm"]=round(diff,4)
            result["ok"] &= abs(diff)<=tol
    elif "scale" in row:
        raise ValueError("Для проверки масштаба укажите total и values")
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf",type=Path)
    parser.add_argument("spec",type=Path)
    parser.add_argument("--tol",type=float,default=0.15,help="paper mm")
    args=parser.parse_args()
    if not 0<args.tol<=0.5:
        raise ValueError("Допуск должен быть больше 0 и не больше 0,5 мм")
    rows=json.loads(args.spec.read_text(encoding="utf-8-sig"))
    if not isinstance(rows,list) or not rows:
        raise ValueError("Нужен непустой список рядов")
    results=[]
    cache={}
    with pdfplumber.open(args.pdf) as doc:
        for row in rows:
            i=row["page"]
            if type(i)!=int or not 1<=i<=len(doc.pages):
                raise ValueError(f"Нет страницы {i}")
            page=doc.pages[i-1]
            if i not in cache:
                cache[i]=read_edges(page)
            results.append(check(page,cache[i],row,args.tol))
    print(json.dumps(results,ensure_ascii=False,indent=2))
    return 0 if all(r["ok"] for r in results) else 1

if __name__=="__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"Проверка не выполнена: {exc}",file=sys.stderr)
        sys.exit(2)
