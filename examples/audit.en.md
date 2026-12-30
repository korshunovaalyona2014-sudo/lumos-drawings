# C-01 · Cabinet drawing review

[Before](before.pdf) · [After](after.pdf) · [Review profile](cabinet.json) · [Русский](audit.ru.md)

**Decision.** Return revision 01 for correction. Revision 02 resolves all five issues and can serve as a design drawing example. Fabrication still requires site dimensions, clearance checks and shop drawings.

![Comparison of bay labels, dimension graphics and the middle hinge](comparison.png)

## Scope and design brief

Both sheets of each revision, A3, main views at 1:10. The exercise calls for an 1800 × 600 × 2100 mm cabinet with three equal 600 mm bays. All hinges are on the left as seen from the room. The 100 mm plinth is recessed by 50 mm. The right door is deliberately hidden in the axonometric view to show the shelves.

## Issue register

| ID and priority | Evidence in revision 01 | Consequence | Verification in revision 02 |
| --- | --- | --- | --- |
| 01 · before approval | A-01, elevation 01. The printed bays 600 + 650 + 550 add up to 1800 but disagree with the joint positions and plan on A-02. | The second partition could be placed 50 mm off its intended position. | Both views read 600 + 600 + 600. Joints align. |
| 02 · before approval | A-02, plan 01. D02 swings about the right edge. Its elevation shows a right pull and specifies left hinges. | At 90° the open leaves of D02 and D03 occupy the same line. | D02 now swings from the left. All three pivots agree with the corresponding free edges. |
| 03 · graphics | A-01, bay row at Y = 258 mm. The line is missing between X = 145 and 155 mm on paper. | One continuous row looks like two independent strings. | Continuous line from X = 54 to 234 mm. |
| 04 · graphics | A-01, same row. The slash at X = 174 mm is missing. | The second interval has an ambiguous endpoint. | Four ticks at X = 54, 114, 174 and 234 mm. |
| 05 · navigation | A-01, below elevation. The plan callout points to absent sheet A-03. | Readers may assume a sheet is missing. | Both references A-01 → A-02 and A-02 → A-01 resolve. |

## Checks across sheets

- **A-01.** Three door leaves with M1 and M2 finishes. M3 identifies the plinth. The schedule and axonometric view agree. Height is 100 + 2000 = 2100 mm.
- **A-02.** The depth chain includes 600 mm for the cabinet including the fronts and 600 mm for the swing allowance. Section A-A reads 100 + 4 × 500 = 2100 mm. The 500 mm pitch includes material thickness. The offset label below the section was checked visually at 50 mm.
- **Evidence.** Each run checked 10 rows and four text regions. Four automatic findings in revision 01, zero in revision 02. Issue 02 required comparing the two views visually. Both pairs of rendered PDF sheets were reviewed. No physical print or RVT was tested.

## Open items

| Decision | Owner | Due |
| --- | --- | --- |
| What clearance remains with projecting pulls and adjacent furniture? | Interior designer and surveyor | Before layout approval |
| What gaps, supports and restraints suit the chosen materials and door weights? | Fabricator | Before production |

The training brief omits these inputs. The drawings do not establish cut sizes or regulatory compliance.
