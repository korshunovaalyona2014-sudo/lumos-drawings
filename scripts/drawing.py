"""Small A3 drawing backend. Paper millimetres, origin bottom left, SVG and PDF."""
import math
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

INK = "#16262D"
GRAY = "#50626A"
SOFT = "#ADB9BA"
BLUE = "#245D75"
RUST = "#A93F25"
OAK = "#E8CCAB"
PALE = "#EFF3F2"
WHITE = "#FFFFFF"


class Album:
    def __init__(self, path, regular, bold, title):
        self.path = Path(path)
        self.path.mkdir(exist_ok=False, parents=True)
        for tag, font in (("Main", regular), ("Heavy", bold)):
            pdfmetrics.registerFont(TTFont(tag, str(font)))
        self.c = Canvas(str(self.path / "album.pdf"), pagesize=(420*mm, 297*mm), invariant=True)
        self.c.setTitle(title)
        self.c.setAuthor("LUMOS")
        self.used = set()

    def begin(self, code, name):
        if not code.isascii() or not code.replace("-", "").isalnum() or code in self.used:
            raise ValueError(f"Invalid or duplicate sheet code {code}")
        self.used.add(code)
        self.code = code
        self.c.bookmarkPage(code)
        self.c.addOutlineEntry(code + "   " + name, code)
        self.c.scale(mm, mm)
        self.c.setLineJoin(1)
        self.svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" '
                    'viewBox="0 0 420 297" stroke-linejoin="round">']
        self.group("drawing")

    def group(self, name):
        if len(self.svg) > 1:
            self.svg.append("</g>")
        self.svg.append(f'<g id="{name}">')

    def end(self):
        self.svg.extend(["</g>", "</svg>"])
        (self.path / (self.code+".svg")).write_text("\n".join(self.svg), encoding="utf-8")
        self.c.showPage()

    def save(self):
        self.c.save()

    def line(self, x, y, a, b, pen=.2, col=INK, dash=()):
        c = self.c
        c.setStrokeColor(HexColor(col))
        c.setLineWidth(pen)
        c.setDash(list(dash))
        c.line(x, y, a, b)
        c.setDash([])
        style = ' stroke-dasharray="' + ' '.join(map(str, dash)) + '"' if dash else ""
        self.svg.append(f'<line x1="{x}" y1="{297-y}" x2="{a}" y2="{297-b}" '
                        f'stroke="{col}" stroke-width="{pen}"{style}/>')

    def poly(self, points, fill, pen=.24, col=INK):
        c = self.c
        c.setFillColor(HexColor(fill))
        c.setStrokeColor(HexColor(col))
        c.setLineWidth(pen)
        path = c.beginPath()
        path.moveTo(*points[0])
        for pair in points[1:]:
            path.lineTo(*pair)
        path.close()
        c.drawPath(path, fill=1, stroke=int(pen > 0))
        data = " ".join(f"{x:.4f},{297-y:.4f}" for x, y in points)
        self.svg.append(f'<polygon points="{data}" fill="{fill}" stroke="{col}" stroke-width="{pen}"/>')

    def box(self, x, y, w, h, fill=WHITE, pen=.24, col=INK):
        self.poly([(x, y), (x+w, y), (x+w, y+h), (x, y+h)], fill, pen, col)

    def label(self, x, y, value, size=10, bold=False, col=INK, align="L", angle=0):
        s = str(value)
        c = self.c
        c.saveState()
        c.translate(x, y)
        c.rotate(angle)
        c.setFont("Heavy" if bold else "Main", size/mm)
        c.setFillColor(HexColor(col))
        {"L": c.drawString, "R": c.drawRightString, "C": c.drawCentredString}[align](0, 0, s)
        c.restoreState()
        anchor = {"L": "start", "C": "middle", "R": "end"}[align]
        weight = "bold" if bold else "normal"
        self.svg.append(f'<text transform="translate({x},{297-y}) rotate({-angle})" '
                        f'font-family="Arial,DejaVu Sans,sans-serif" font-size="{size/mm}" '
                        f'font-weight="{weight}" text-anchor="{anchor}" fill="{col}">{escape(s)}</text>')

    def dim(self, marks, offset, edge, scale, vertical=False):
        """Generate the printed values from coordinates, never from display strings."""
        def pt(u, v):
            return (v, u) if vertical else (u, v)
        self.line(*pt(marks[0]-1, offset), *pt(marks[-1]+1, offset))
        for t in marks:
            self.line(*pt(t, edge), *pt(t, offset+(2 if edge < offset else -2)), .13, GRAY)
            x, y = pt(t, offset)
            self.line(x-1, y-1, x+1, y+1, .34)
        for a, b in zip(marks, marks[1:]):
            if b <= a:
                raise ValueError("Non-increasing dimension string")
            val = round((b-a)*scale, 3)
            x, y = pt((a+b)/2, offset+(-1.5 if vertical else 1.5))
            if not vertical and b-a < 8:
                self.line(x, offset, x+7, offset+3.6, .16)
                self.line(x+7, offset+3.6, x+16, offset+3.6, .16)
                x, y = x+11.5, offset+4.4
            self.label(x, y, f"{val:g}", 10, True, align="C", angle=90 if vertical else 0)


class View:
    """Map real model coordinates in mm onto a sheet at 1:scale."""
    def __init__(self, album, x, y, scale):
        self.a, self.x, self.y, self.s = album, x, y, scale
        if scale <= 0:
            raise ValueError("A positive scale is required")

    def pt(self, x, y):
        return self.x+x/self.s, self.y+y/self.s

    def line(self, x, y, a, b, *args):
        self.a.line(*self.pt(x, y), *self.pt(a, b), *args)

    def box(self, x, y, w, h, *args):
        self.a.box(*self.pt(x, y), w/self.s, h/self.s, *args)

    def text(self, x, y, *args):
        self.a.label(*self.pt(x, y), *args)

    def dim(self, vals, offset, edge, v=False):
        axis, cross = (self.y, self.x) if v else (self.x, self.y)
        self.a.dim([axis+n/self.s for n in vals], cross+offset/self.s, cross+edge/self.s, self.s, v)

    def arc(self, x, y, r, a=0, b=360, pen=.25, col=INK):
        def pt(deg):
            t = math.radians(deg)
            return self.pt(x + r*math.cos(t), y + r*math.sin(t))
        l, bot = self.pt(x-r, y-r)
        u, top = self.pt(x+r, y+r)
        self.a.c.setLineWidth(pen)
        self.a.c.setStrokeColor(HexColor(col))
        self.a.c.arc(l, bot, u, top, a, b-a)
        n = max(24, int(abs(b-a)/3))
        pts = [pt(a+(b-a)*j/n) for j in range(n+1)]
        data = " ".join(f"{px:.4f},{297-py:.4f}" for px, py in pts)
        self.a.svg.append(f'<polyline points="{data}" fill="none" stroke="{col}" stroke-width="{pen}"/>')
