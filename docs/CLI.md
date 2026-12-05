# CLI reference — `scripts/pptx_tools.py`

The toolbox is **one command**: `python scripts/pptx_tools.py <command> …`. The other files under
`scripts/` are libraries, bridges or frozen research writers; do not call them from the skill (see
[scripts/README.md](../scripts/README.md)). `python scripts/pptx_tools.py --help` prints the same
contract from the code.

`PowerPoint` below means the command needs **Windows + desktop PowerPoint 16** (COM/pywin32). Every
other command is plain Python and runs on Windows, Linux or macOS.

## See the deck and judge it

| Command | What it does | PowerPoint |
|---|---|---|
| `look DECK [-o DIR]` | Export every slide as PNG and one contact sheet. | yes |
| `glance DECK [--slides 3,6] [--ink HEX OUT.pptx] [-o DIR]` | The faults a viewer sees at once, from PowerPoint's own drawing facts; boxes them on each slide. Exit code 1 while any fault remains. `--ink` recolours unreadable text into a new file. | yes |
| `watch DECK [--slides 3,6] [-o DIR]` | Play the real slide show and photograph each slide as it opens, after every click, and inside each Morph; names clicks that change nothing. | yes |
| `compare OLD NEW [--map MAP.json] [-o DIR]` | One large picture per new slide: old above, new below. | yes (uses `look`) |
| `seen FOLDER N=CODE …` | Prove the review pictures were opened by submitting the three-character look code from each picture's strip. | no |

## Understand an existing deck

| Command | What it does | PowerPoint |
|---|---|---|
| `inventory DECK` | Fonts (theme fonts by name), sizes, colours, fills, and per-slide measurable problems: 3D charts, stretched pictures, shapes off the slide, small text, decorative animation, a slide that opens with only its title. | no |
| `extract DECK [-o DIR]` | Original pictures and videos as files (never screenshots) plus `manifest.json`: per-slide text, notes, chart data, tables, media boxes, transition and effect count. | no |
| `numbers BEFORE AFTER` | Every number of the original — text, tables, charts, notes — that the new deck lost or has fewer times; `2%` and `2` differ. | no |
| `sample DOC.pdf [--pages 5,11] [-o DIR]` | What a reference PDF is made of: real font names (and whether this machine has them), sizes and colours used most, page pictures. | no |

## Put a deck into a theme or fix one slide

| Command | What it does | PowerPoint |
|---|---|---|
| `shell DECK [--strip m1,r1] [--background HEX] [-o OUT]` | Where the old shell lives: master/layout shapes and shapes repeated at the same place on many slides. `--strip` removes them (animated objects stay); stripped text goes to `<out>.shell.json`. | no |
| `fit DECK --into X,Y,W,H [--slides 2-36] [--skip NAME] -o OUT` | Scale each slide's content as one block into the area the theme leaves free; arrangement, ids and animation kept; text never below the floor. | no |
| `arrange DECK SLIDE LAYOUT.json -o OUT` | Place shapes by regions (rows/columns with weights), no coordinates. Pictures and blocks fit their cell unstretched; words take the cell width. | no |
| `retable DECK SLIDE NAME [--fill FFFF00=0062AC] -o OUT` | Restyle a native table in place (a Gantt, a check sheet): text, merges and size kept; borders, fills and type follow the deck. | no |
| `rechart DECK SLIDE NAME --kind column\|bar\|line\|pie -o OUT` | Rebuild a chart (3D included) as a flat native chart from its own numbers, same place and id. | no |
| `cutout IMAGE -o OUT.png` | Take a plain background off a picture (a diagram frame, a logo): soft edges, inner parts kept, faint marks dropped, no fringe. | no |
| `unstretch DECK SLIDE NAME [--box] -o OUT` | Undo a stretched picture: crop it to its frame, or with `--box` resize the frame to the picture. | no |
| `scale DECK SLIDE NAME… --by F -o OUT` | Shrink or grow a set of shapes as one block: places, sizes, font sizes, line widths, table cells and the motion paths inside it; ids and animation kept. | no |

## Reusable components

| Command | What it does | PowerPoint |
|---|---|---|
| `components DECK [--slide N]` | What on a slide could become a component: groups, tables, charts, pictures, full-slide backgrounds. | no |
| `ungroup DECK SLIDE [--all-groups] -o OUT` | Flatten groups into separate, correctly placed shapes. | no |
| `component DECK SLIDE [--name N] [--exclude N] [--freeze] -o OUT.pptx` | One-slide component trimmed to its shapes, theme optionally frozen; `--png` renders a preview. | `--png` only |
| `place COMPONENT DECK --slide N -o OUT` | Put the component back onto a slide; pictures and text stay editable. | no |

## Write and verify motion

| Command | What it does | PowerPoint |
|---|---|---|
| `motion DECK PLAN -o OUT` | Write click reveals and slide transitions from a plan that names shapes, not ids. Plan format is in the module docstring and guide 9. | no |
| `check BEFORE AFTER [--map MAP.json]` | Pass/fail content gates: transitions, effects pointing at deleted shapes, videos kept and full-slide, numbers, pictures cut tighter than the source; with a map, keep-slides keep their effects and every slide keeps its source pictures. | no |

## Rules that apply to every command

- **One entry point.** The skill calls only this CLI. If a task truly needs a module, its guide and the
  REPORT must say why; a second checker is not allowed (D011).
- **Do not patch the result file.** Fix the builder script and rebuild from the source.
- **Exit codes matter.** `glance` exits 1 while faults remain; `check` exits 1 when a gate fails. A
  wrapper that ignores the exit code has not checked anything.
- **Paths.** On Windows, use absolute paths or run from the repository root; PowerPoint COM rejects some
  relative paths. Keep `PYTHONUTF8=1` on Windows.
- **Native vs pure.** A missing PowerPoint is not a reason to fake `look`/`glance`/`watch` with
  LibreOffice; say the command cannot run here (see [VERIFICATION.md](VERIFICATION.md)).
