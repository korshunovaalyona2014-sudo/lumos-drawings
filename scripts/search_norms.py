"""Поиск по локальной коллекции. Номера страниц PDF, не печатная пагинация."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import unicodedata

ROOT = Path(__file__).resolve().parents[1] / "references" / "norms"

def norm(s):
    s = unicodedata.normalize("NFKC", s).lower().replace("ё","е")
    s = re.sub(r"[\u00ad\x02]", "", s)
    return " ".join(s.split())

def pages(path):
    if path.suffix.lower() == ".txt":
        for i, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
            yield f"строка {i}", line
    else:
        try:
            import pypdfium2 as pdf
        except ImportError:
            raise SystemExit("Для поиска по PDF нужен pypdfium2. Установите зависимости из requirements.txt.")
        with pdf.PdfDocument(path) as doc:
            for i, page in enumerate(doc, 1):
                text = page.get_textpage()
                try:
                    content = text.get_text_bounded()
                finally:
                    text.close()
                    page.close()
                yield f"PDF с. {i}", content

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", nargs="?")
    parser.add_argument("--doc", default="", help="Часть обозначения из каталога")
    parser.add_argument("--limit", type=int, default=8)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--list", action="store_true", help="Показать каталог без поиска")
    mode.add_argument("--verify", action="store_true", help="Проверить файлы по SHA-256")
    mode.add_argument("--file", type=Path, help="Свой PDF или TXT вне каталога")
    parser.add_argument("--dir", type=Path, help="Внешняя папка с документами из каталога")
    args = parser.parse_args()
    query = norm(args.query or "")
    if args.list or args.verify:
        if args.query is not None:
            parser.error("В этом режиме поисковая фраза не используется")
    elif not query:
        parser.error("Нужна фраза, --list или --verify")
    if args.limit < 1:
        parser.error("--limit должен быть положительным")
    if args.file and (args.doc or args.dir):
        parser.error("--file нельзя сочетать с --doc или --dir")

    files = []
    skipped = 0
    if args.file:
        if not args.file.is_file() or args.file.suffix.lower() not in (".pdf", ".txt"):
            parser.error("Укажите доступный PDF или TXT")
        files.append((args.file.name, args.file))
    else:
        entries = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
        entries = [e for e in entries if norm(args.doc) in norm(e["id"])]
        if not entries:
            parser.error("Нет совпадений в каталоге")
        folder = (args.dir or ROOT).resolve()
        for item in entries:
            name = item["id"]
            if args.list:
                print(name, item["topic"], item["file"], sep=" · ")
                continue
            path = (folder / item["file"]).resolve()
            if path.parent != folder:
                parser.error("Файл вне указанной папки")
            if not path.is_file():
                reason = "нет файла"
            elif hashlib.sha256(path.read_bytes()).hexdigest() != item["sha256"]:
                reason = "другая копия, для самостоятельного поиска используйте --file"
            else:
                files.append((name, path))
                continue
            skipped += 1
            print(f"{name} · пропущен · {reason}", file=sys.stderr)
        if args.list:
            return 0
        if args.verify:
            print(f"Контрольные суммы совпадают у {len(files)} из {len(entries)}")
            return int(bool(skipped))
        if not files:
            parser.error("Нет проверенных файлов. Укажите --file или --dir")

    hits = 0
    for name, path in files:
        for loc, content in pages(path):
            line = norm(content)
            i = line.find(query)
            if i < 0:
                continue
            print(f"{name} · {loc} · {line[max(0, i-40):i+len(query)+110]}")
            hits += 1
            if hits >= args.limit:
                return 0
    if not hits:
        print("Совпадений нет. Проверьте раздел визуально, возможны ошибки распознавания.")
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"Поиск не выполнен: {exc}", file=sys.stderr)
        sys.exit(2)
