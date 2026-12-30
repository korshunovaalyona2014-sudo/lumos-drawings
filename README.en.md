# LUMOS Drawings

[PDF guide in Russian](docs/LUMOS-Drawings-Guide-RU.pdf)

[Русский](README.md) · [English skill guide](references/workflow.en.md) · [Sample audit](examples/audit.en.md)

A bilingual Codex skill for architects and interior designers reviewing custom furniture drawings. It covers sheet layout, dimensions, door swings, schedules and coordination between plans, elevations, sections and PDFs.

![Before and after. The overall width stays at 1800 mm while bay labels and hinge directions change.](examples/comparison.png)

## Try a complete review

Open the two A3 sheets in the [original](examples/before.pdf) and [corrected](examples/after.pdf) sets. Both totals read 1800 mm. The first version shows 650 and 550 where two bays should each be 600. The centre door also swings the wrong way. The [issue register](examples/audit.en.md) explains the five findings, their consequences and the repeat check.

## Install

Download the repository ZIP, extract it and rename the folder containing SKILL.md to `lumos-drawings`. Place it in the project's `.agents/skills/` or your personal `~/.agents/skills/` folder. Keep any existing local version safe. Start a new Codex session and try one of these prompts.

> $lumos-drawings Review examples/before.pdf against three equal 600 mm bays, all hinges on the left. Identify each issue by sheet and view. Leave the sources unchanged.

> $lumos-drawings Compare these plans and elevations with the door schedule. Check handing, access and finish tags. List missing inputs separately.

> $lumos-drawings Correct the dimensions in a copy of the Revit project, re-export the affected sheets and check the new PDF.

The instructions work without Python. Model changes require separate authorized Revit or CAD access. This package contains no Revit add-in or MCP server.

## Optional local checks

Use a Python 3.10+ environment and run these commands from the skill folder. The sample PDFs are included.

```bash
python -m pip install -r requirements.txt
python scripts/audit_pdf.py examples/after.pdf examples/cabinet.json
python scripts/audit_pdf.py examples/before.pdf examples/cabinet.json
```

Expect 10 dimension rows, four text regions and zero automatic findings after correction. The original returns four findings and exit code 1. Comparing the swing arcs with the elevation requires a visual review. For a different PDF start with `python scripts/audit_pdf.py drawing.pdf`. Add your own [review profile](references/audit.md) for dimension labels and callouts.

- [Operating guide](references/workflow.en.md) covers design stages, evidence, dimensioning and release checks.
- [Local search](scripts/search_norms.py) supports PDF and UTF-8 TXT. The 19-entry Russian catalog contains metadata only. Use sources applicable to your jurisdiction.
- [Sample generator](examples/draw_case.py) uses optional ReportLab 4.4.9 and two local Cyrillic TTF fonts licensed for embedding. Run `python examples/draw_case.py regular.ttf bold.ttf local/sheets` with real font paths and a fresh destination.
- Run the regression suite with `python -B -m unittest discover -s tests -v`.

Keep project files and private reference libraries outside the repository. The examples are original teaching drawings intended for review practice. No reuse license is attached.
