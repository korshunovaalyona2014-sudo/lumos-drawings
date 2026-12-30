# LUMOS Drawings

A Codex skill for creating architectural and interior drawings from measured surveys, CAD/BIM files, sketches and design briefs. Request a single drawing or a coordinated set with plans, elevations, sections, details and schedules.

[Русский](README.md) · [Authoring workflow](references/create.en.md) · [17-sheet workshop PDF](examples/studio.pdf) · [Editable SVG sheets](examples/studio-svg) · [Illustrated guide in Russian](docs/LUMOS-Drawings-Guide-RU.pdf)

[![Workshop cutaway and sheet list](examples/studio.png)](examples/studio.pdf)

## Install

Download the repository ZIP, extract it and rename the folder containing SKILL.md to `lumos-drawings`. Place it in `.agents/skills/` under your project or `~/.agents/skills/` for all projects. Open a new Codex session and select `$lumos-drawings`. Attach the current sources, brief and an example sheet.

> $lumos-drawings Create a drawing set for the attached apartment. Derive demolition and proposed plans from one survey. Separate furniture tags from setting-out dimensions. Draw flooring, ceilings, lighting controls, outlets, plumbing points and keyed wall elevations. Generate schedules, editable sources and an indexed PDF.

> $lumos-drawings Use a copy of the Revit project. Coordinate grids and levels with the structural reference, create floor and roof plans, elevations and two sections through the stair and entrance. Place the views on the office sheets and export the set.

Native RVT or DWG delivery requires authorized access to compatible software. A Revit bridge is not bundled. Engineering calculations and unconfirmed site dimensions remain outside the scope of the example.

## Try it locally

The [workshop example](references/generator.md) creates an A3 PDF and editable SVG sheets from [dimensions in millimetres](examples/studio.json). Change a partition and see how quantities update. The Python script is specific to the example layout. Adapt [the drawing primitives](scripts/drawing.py) or use your own project tools for a different geometry.

## Optional checks

See the [review workflow](references/workflow.en.md) and [worked review example](examples/audit.en.md). Install the dependencies in requirements.txt and run `python -B -m unittest discover -s tests -v`. Keep private projects outside this public repository.
