# LUMOS Drawings · Optional review workflow

Use this guide to prepare, revise or audit interior drawings and custom furniture sheets in Revit, CAD or PDF. Answer in the user's language. Keep units, decimal notation, sheet identifiers and drafting conventions consistent with the project.

## Establish evidence

1. Identify the design stage, revision, intended reader, sheet index and scope of access. Find the full view behind a screenshot. Record which parts remain unseen. In review-only mode leave all sources untouched.
2. Collect approved decisions, dated plans, measured site dimensions, product data, visuals and the approved sheet sample. Label each value as confirmed, derived or assumed. Perspective cannot establish exact heights. When sources disagree, name both, check finished versus rough faces and state the consequence.
3. For an edit, preserve the original and previous issue. Use the agreed application version and an authorized copy. Keep the title block, typography, tags and numbering. Report any edit limited to an export. Never claim to have edited Revit without access to the project.

## Review each view

- **Survey and plan.** Walk the perimeter from the entrance. Dimension corners, openings, reveals, floor changes and utilities from stable datums. Check both endpoints of angled walls and a diagonal or angle. Distinguish grid lines, unfinished substrates and finished faces. Check access, full door swings, drawers, pull projections and service space against adjacent items.
- **Elevation.** Check orientation with two independent landmarks. Compare returns, wall finishes, ceiling heights, furniture boundaries and outlet levels against plan. Check every tier separately. Match material tags across sheets. Use the project's hinge convention and compare the hinged edge, free edge and arc on plan.
- **Details and sections.** Select cuts where a level, material, junction, opening or service condition changes. Tag location, viewing direction and destination on the parent view. Verify the return reference. Show both sides, support, offsets and access. Use a scale that resolves the smallest relevant joint. Before removing a repeated view, transfer any unique information and update all references.
- **Lighting and plumbing.** Distinguish service points, appliance axes and cutout edges. Check direction of light, diffuser, access, clearances and outlet heights. Require product data and specialist input for technical decisions.
- **Schedules.** Match quantities to plan and avoid counting an item twice across views. Check units, finish keys, continuation headings and actual page destinations in the exported set.

## Check each dimension string

Trace every full row to both bounding faces. Include side gaps, end fillers, toe kicks and head trims. Show suspended items relative to finished floor. A nearby overall dimension cannot complete a truncated row. Mark unknown remainders for site verification. Do not invent a filler to resolve conflicting values.

Keep each subdivision on one baseline. Place partial dimensions closest to the object and overall dimensions farther out. Give tiers with different subdivisions separate full rows. For short segments move the numeral and use a leader. Keep ticks aligned. Local thickness dimensions in details need only span the relevant faces.

Check three things independently. Sum the printed values, match each tick and extension to a physical edge or intended axis, and inspect line continuity. Distinguish module pitch, leaf width, clear opening, nominal size and reference dimensions. Follow applicable conventions for driven and reference dimensions to avoid over-constraining fabrication.

**Example.** An overall width of 2500 mm can read 500 + 1000 + 1000 at module level and 20 + 460 + 20 + 980 + 20 + 980 + 20 for panels and openings. At a height of 2500 mm a rail row of 100 + 1650 + 130 stops at 1880. Carry it another 620 mm to the top. Check the plinth setback separately from its height.

## Editable models and publication

Use associative dimensions on visible references. Check the cut plane and crop. Use reference planes for theoretical axes. Identify manually positioned symbols and dependencies. For a parametric edit, vary the controlling parameter on a test copy or in a rollback transaction, inspect dependants and restore the specified value. Do not overwrite model dimensions with text or change a shared office template for a local fix.

Keep design intent separate from supplier-specific drilling and hardware selection. Include fabrication details only within scope. Reopen edited sources and regenerated PDFs. Review each changed sheet as a whole and at output size, then inspect the tight areas. Verify line weights, leader endpoints, overlapping text, dark fills, grayscale legibility and links. Confirm that a previous sheet and its border have not been placed inside a new one.

Use the [PDF checks](audit.md) for additional evidence. For each issue give a sheet and view, observed fact, consequence, correction and retest. List design decisions and owners separately from graphic fixes. Include unchecked items and scope limitations. Approval remains with the responsible reviewer. See the [complete example](../examples/audit.en.md).

## Standards and local search

Confirm jurisdiction, project date, applicable document type, scope and amendments from an authoritative current source. Record the observed value, edition, clause and applicability. Separate drafting preferences from enforceable requirements. If the source is missing, identify what remains unverified. The [Russian index](norms/catalog.json) is a starting point for Russian projects only. It covers drafting, furniture, accessibility, egress and public buildings.

Run from the skill folder. No documents are downloaded or bundled. TXT files must be UTF-8. PDF search requires selectable text.

```bash
python scripts/search_norms.py --list
python scripts/search_norms.py "clearance" --file local/document.pdf
python scripts/search_norms.py --dir local --doc 2.307 --verify
python scripts/search_norms.py "размерная линия" --dir local --doc 2.307 --limit 5
```

With a directory the tool matches expected filenames and SHA-256 values, reports missing or changed files and skips those copies. Use the single-file mode for other editions. Hashes only identify exact copies. Search returns the first match per PDF page or TXT line. Check printed pagination and scanned pages manually. The bundled Russian index retains original document identifiers.
