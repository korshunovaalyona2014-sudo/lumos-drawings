"""Create a tiny vector fixture with a continuous or interrupted horizontal line."""
import argparse
from pathlib import Path


def build_pdf(gap=False, blank=False):
    lines = [(20, 40, 50, 40), (52 if gap else 50, 40, 120, 40), (20, 10, 20, 90)]
    commands = ["0.5 w"]
    for x, y, x2, y2 in lines:
        pts = tuple(v * 72 / 25.4 for v in (x, y, x2, y2))
        commands.append("%.5f %.5f m %.5f %.5f l S" % pts)
    stream = b"" if blank else "\n".join(commands).encode("ascii")
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Count 1 /Kids [3 0 R] >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 450 300] /Resources << >> /Contents 4 0 R >>",
        b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream",
    ]
    buf = bytearray(b"%PDF-1.4\n")
    offsets = []
    for i, body in enumerate(objects, 1):
        offsets.append(len(buf))
        buf.extend(b"%d 0 obj\n" % i + body + b"\nendobj\n")
    start = len(buf)
    buf.extend(b"xref\n0 5\n0000000000 65535 f \n")
    for pos in offsets:
        buf.extend(b"%010d 00000 n \n" % pos)
    buf.extend(b"trailer\n<< /Size 5 /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % start)
    return bytes(buf)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--gap", action="store_true")
    args = parser.parse_args()
    with args.out.open("xb") as f:
        f.write(build_pdf(args.gap))
