"""Read-only review of vector PDF sheets. Distances are mm on paper."""
import argparse
import json
import math
from pathlib import Path
import re
import sys

import pdfplumber
from check_chains import MM, check, number, read_edges


def fields(obj, required, optional=()):
    if not isinstance(obj, dict):
        raise ValueError("Expected a JSON object")
    missing = set(required) - obj.keys()
    unknown = obj.keys() - set(required) - set(optional)
    if missing or unknown:
        raise ValueError(f"Missing fields {sorted(missing)}, unknown fields {sorted(unknown)}")


def config(data):
    fields(data, ["pages"], ["margin", "rows", "texts", "size"])
    if type(data["pages"]) is not int or data["pages"] < 1:
        raise ValueError("pages must be a positive integer")
    if number(data.get("margin", 0)) < 0:
        raise ValueError("Negative margin")
    if "size" in data:
        size = data["size"]
        if not isinstance(size, list) or len(size) != 2 or min(map(number, size)) <= 0:
            raise ValueError("size must be [width, height] in paper mm")
    for key in ("rows", "texts"):
        items = data.get(key, [])
        if not isinstance(items, list):
            raise ValueError(f"{key} must be a list")
        for item in items:
            if key == "rows":
                fields(item, ["page", "label", "axis", "at", "start", "end",
                              "values", "scale", "total"], ["band", "ticks"])
                if not isinstance(item["values"], list) or not item["values"]:
                    raise ValueError("values must be a nonempty array")
                if min(map(number, [*item["values"], item["scale"], item["total"]])) <= 0:
                    raise ValueError("Positive values, total and scale required")
                if item["axis"] not in ("H", "V") or type(item.get("ticks", True)) is not bool:
                    raise ValueError("Use H or V and a boolean ticks flag")
                band = item.get("band", [0.5, 6])
                if not isinstance(band, list) or len(band) != 2 or number(band[0]) >= number(band[1]):
                    raise ValueError("band must contain two increasing offsets")
                if abs(math.fsum(item["values"]) - item["total"]) > 1e-5:
                    raise ValueError(f"Reference intervals do not add up for {item['label']}")
                if abs((number(item["end"]) - number(item["start"])) -
                       item["total"] / item["scale"]) > .15:
                    raise ValueError(f"Reference span disagrees with scale for {item['label']}")
                number(item["at"])
            else:
                fields(item, ["page", "label", "box", "expected"])
                if not isinstance(item["expected"], str) or not item["expected"].strip():
                    raise ValueError("Empty expected text")
                if not isinstance(item["box"], list) or len(item["box"]) != 4:
                    raise ValueError("box needs four coordinates")
            if type(item["page"]) is not int or not 1 <= item["page"] <= data["pages"]:
                raise ValueError("Page outside declared set")
            if not isinstance(item["label"], str) or not item["label"].strip():
                raise ValueError("Missing check label")
    return data


def area(chars, box, w, h, vertical=False):
    x, y, a, b = map(number, box)
    if not (0 <= x < a <= w+.01 and 0 <= y < b <= h+.01):
        raise ValueError(f"Text area outside page {box}")
    hits = [(cy if vertical else cx, s) for cx, cy, s in chars
            if x <= cx < a and y <= cy < b]
    return "".join(s for _, s in sorted(hits)).strip()


def inspect_row(page, edges, chars, row):
    out = check(page, edges, row, .15)
    errors = []
    pos = row["at"]
    vert = row["axis"] == "V"
    lo, hi = row.get("band", [.5, 6])
    start = row["start"]
    printed = []
    marks = [start]
    for val in row["values"]:
        end = start + val / row["scale"]
        box = ([pos-hi, start, pos-lo, end] if vert else [start, pos+lo, end, pos+hi])
        text = area(chars, box, page.width*MM, page.height*MM, vert)
        printed.append(float(text.replace(",", ".")) if re.fullmatch(r"\d+(?:[.,]\d+)?", text)
                       else None)
        marks.append(end)
        start = end
    if out["gaps_mm"]:
        errors.append(("line_gap", out["gaps_mm"]))
    if row.get("ticks", True):
        # A slash is a short diagonal line centred at the expected station.
        centres = [((a+c)/2, (b+d)/2) for a, b, c, d in edges
                   if .5 <= abs(c-a) <= 5 and abs(abs(c-a)-abs(d-b)) <= .2]
        missing = [round(m, 3) for m in marks if not any(
            abs(x-(pos if vert else m)) <= .2 and abs(y-(m if vert else pos)) <= .2
            for x, y in centres)]
        if missing:
            errors.append(("missing_tick", missing))
    if None in printed:
        errors.append(("unreadable_value", printed))
    if any(v is not None and abs(v-want) > 1e-5 for v, want in zip(printed, row["values"])):
        errors.append(("wrong_intervals", {"actual": printed, "expected": row["values"]}))
    if None not in printed and abs(math.fsum(printed) - row["total"]) > 1e-5:
        errors.append(("wrong_sum", round(math.fsum(printed) - row["total"], 5)))
    return printed, errors


def audit(pdf_path, spec=None):
    """Report observable evidence, never infer design or fabrication approval."""
    spec = {} if spec is None else config(spec)
    issues, sheets, results = [], [], []

    def flag(page, code, label, evidence):
        issues.append(dict(page=page, code=code, label=label, evidence=evidence))

    with pdfplumber.open(pdf_path) as doc:
        count = len(doc.pages)
        if not count:
            raise ValueError("Empty PDF")
        if count != spec.get("pages", count):
            flag(0, "page_count", "PDF", [count, spec["pages"]])
        for i, page in enumerate(doc.pages, 1):
            w, h = page.width*MM, page.height*MM
            sheets.append(dict(page=i, size=[round(w, 2), round(h, 2)]))
            if page.rotation or float(page.page_obj.attrs.get("UserUnit", 1)) != 1 or (
                    page.cropbox and page.cropbox != page.mediabox) or any(
                    abs(v) > .001 for v in page.page_obj.mediabox[:2]):
                flag(i, "unsupported_geometry", "PDF", "Check rotation, units, origin or crop")
                page.close()
                continue
            if "size" in spec and any(abs(a-b) > .3 for a, b in zip([w, h], spec["size"])):
                flag(i, "page_size", "PDF", [round(w, 2), round(h, 2)])
                page.close()
                continue
            m = spec.get("margin", 0)
            if 2*m >= min(w, h):
                raise ValueError("Margin leaves no drawing area")
            chars = []
            overflow = []
            for ch in page.chars:
                if not ch["text"].strip():
                    continue
                x, y, a, b = [ch[k]*MM for k in ("x0", "y0", "x1", "y1")]
                chars.append(((x+a)/2, (y+b)/2, ch["text"]))
                if min(x, y, w-a, h-b) < m-.05:
                    overflow.append([round(x, 2), round(y, 2)])
            if not chars:
                flag(i, "no_text", "PDF", "Review text visually")
            if overflow:
                flag(i, "text_margin", "PDF", {"glyphs": len(overflow), "first_xy": overflow[0]})
            if not page.lines:
                flag(i, "no_lines", "PDF", "No straight line objects")
            for t in spec.get("texts", []):
                if t["page"] == i:
                    value = area(chars, t["box"], w, h)
                    if "".join(t["expected"].split()) != "".join(value.split()):
                        flag(i, "text_mismatch", t["label"], dict(actual=value, expected=t["expected"]))
            rows = [r for r in spec.get("rows", []) if r["page"] == i]
            if rows and page.lines:
                edges = read_edges(page)
                for row in rows:
                    printed, errors = inspect_row(page, edges, chars, row)
                    results.append(dict(page=i, label=row["label"], printed=printed))
                    for code, detail in errors:
                        flag(i, code, row["label"], detail)
            page.close()
    return dict(mode="profile" if spec else "preflight", sheets=sheets, rows=results,
                issues=issues, manual_review_required=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("profile", type=Path, nargs="?", help="Optional reference JSON")
    parser.add_argument("--json", action="store_true", help="Print structured results")
    args = parser.parse_args()
    profile = None
    if args.profile:
        profile = json.loads(args.profile.read_text(encoding="utf-8-sig"))
        if profile is None:
            parser.error("Expected a JSON object")
    report = audit(args.pdf, profile)
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(f"{report['mode']} | pages {len(report['sheets'])} | rows {len(report['rows'])} "
              f"| findings {len(report['issues'])}")
        for issue in report["issues"]:
            print("p.{page} | {label} | {code} | {evidence}".format(**issue))
        print("Manual review required for view agreement, hardware, clearances and print.")
    return int(bool(report["issues"]))


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"Audit incomplete | {exc}", file=sys.stderr)
        sys.exit(2)
