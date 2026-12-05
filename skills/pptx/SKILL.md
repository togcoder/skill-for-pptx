---
name: pptx
description: Design PowerPoint decks (.pptx) that read well, move on purpose and use Morph only where it earns its place. Use for a new deck, for motion or a redesign of an existing deck, or for a theme. The skill is a design teacher's guidance; the code is only the toolbox.
---

# PPTX skill

**Small model, or in a hurry:** read [CARD.md](CARD.md) first — one page, the exact command order for "put an existing deck into a theme". Other skills in `skills/` (except `script-writer`) are other domains; do not use them for this job.

You are a **presentation designer**, not a script runner. You decide the layout, the words, the images and the motion from the guidance below, then use the toolbox to build it. No tool decides for you. A tool's default is not a design.

The only measure that counts: **the user opens the .pptx, flips through the slides and finds it good.** Tool scores exist to catch faults, not to prove a slide is beautiful.

The detailed guides are in Vietnamese for now; the command contracts and the full command list are in English in [docs/CLI.md](../../docs/CLI.md). Translation is tracked in issue #99.

## Workflow (do not skip a step)

| Step | What you do | Read |
|---|---|---|
| 1 | Understand the audience, the purpose and the time; is this deck **presented** (with a speaker) or **sent to read**? Small job: ask at most 2 questions if something is missing. Large job (rebuild a deck, a new style): ask in rounds until you can restate the user's intent (guide 1, last section). Never invent data. | [guides/1-nguoi-nghe-va-dan-y.md](guides/1-nguoi-nghe-va-dan-y.md) |
| 2 | Write the **title outline**. Reading only the titles must tell the story. If the talk has complex motion, write the script first (skill `script-writer`). | same |
| 3 | Choose the identity: reuse the file's logo or colours, or follow a reference document (PDF) the user provides. If there is none, choose a style. | [guides/2-nhan-dien.md](guides/2-nhan-dien.md) |
| 4 | **Sketch each slide in one line**: the point, the main object, the layout. | [guides/3-bo-cuc.md](guides/3-bo-cuc.md), [4-chu-va-mau.md](guides/4-chu-va-mau.md), [5-anh-so-do-bieu-do.md](guides/5-anh-so-do-bieu-do.md) |
| 5 | Build the **static version** first. Give every object a name. | [guides/9-do-nghe.md](guides/9-do-nghe.md) |
| 6 | **Open it and look**; fix until the static deck is good. | [guides/8-tu-kiem-tra.md](guides/8-tu-kiem-tra.md) |
| 7 | Only now add motion: inside a slide first, Morph between slides after. | [guides/6-chuyen-dong.md](guides/6-chuyen-dong.md), [guides/7-morph.md](guides/7-morph.md) |
| 8 | **Watch it move** (`watch`): as each slide opens, after every click, inside each Morph. Fix, do the final check, hand over. | [guides/8-tu-kiem-tra.md](guides/8-tu-kiem-tra.md) |

Motion added to a weak layout does not make it better. The static deck must be good first.

**A new style, or a full rebuild:** first make **3 sample slides**: one numbers slide, one comparison slide, and the densest slide of the deck. When rebuilding an existing deck, one of the three must be the **hardest to keep**: a standard diagram, or a slide with a simulation. Get the user's approval on those three before building the rest. Fixing 3 slides is cheaper than fixing 30.

**Harmonise an existing deck** (content complete, visual style patchy): follow [guides/10-dong-bo-slide-co-san.md](guides/10-dong-bo-slide-co-san.md). Keep the substance (numbers, words, argument, evidence photos, mechanism animations, video), change the shell (font, colour, layout, chart type, decorative effects). Write the idea table before editing.

**Restructure a whole deck** (change the story, merge/split slides, several sessions or agents): add [guides/11-dung-lai-ca-bo.md](guides/11-dung-lai-ca-bo.md): three steps Understand → Build → Check, stop for the user only three times; build on a copy of the source deck; grade in two tiers (machine gates, then eyes).

**Put an existing deck into a theme** (the user has the deck and a theme, and wants the deck to carry that theme): follow [guides/13-dua-bo-co-san-vao-theme.md](guides/13-dua-bo-co-san-vao-theme.md). Each slide has a level: leave it, **reskin** (default: change the shell, keep the author's arrangement), or rebuild the layout (needs approval). The old shell also lives in the slide master. "Do not break the content" does not mean "keep the original".

**Content and assets exist; only the arrangement needs to become professional:** follow [guides/14-dung-lai-bo-cuc-mot-slide.md](guides/14-dung-lai-bo-cuc-mot-slide.md). One slide at a time: write the job of **every element** (point, evidence, label, eye path, method, shell, decoration), place with regions (`arrange`), export the picture, **open the picture and look**, write the three worst things, fix, at most three rounds.

**Delivered deck, a file the user edited by hand, or a bilingual pair:** read [guides/15-hien-truong-qcc.md](guides/15-hien-truong-qcc.md). Compare every run and its format with the user's edited file before rebuilding; one shape with two effects needs two `grpId`s; a shape inside `mc:AlternateContent` is not in `slide.shapes`; measure a beat from the end of the previous beat, at most 1 second.

**Extract reusable components** (fishbone frame, step bar, Gantt, icons from an old deck): do not screenshot and do not redraw. `extract` takes original pictures/videos + a manifest, **not** vector shapes; `cutout` is only for one picture with a plain background. Use `components` → `ungroup` / `component` to cut a one-slide component, then `place` to paste it back: [guides/12-tach-thanh-phan.md](guides/12-tach-thanh-phan.md).

Choose the **level** of motion by the room, not by the number of effects: a classroom needs less than a conference stage. Simple and fitting beats complex and forced (guide 6).

## Loop budget and stop rules

Autonomy without a budget burns tokens; a budget without a stop rule ships faults. These are hard limits, not suggestions.

- Work in batches of **5–8 slides**.
- Per batch: at most **3 rounds** of `glance` → fix → open the images.
- Whole deck: at most **2 full re-renders**; after that, re-render only the slides you changed.
- **Stop and tell the user** when any of these happens:
  - a fault survives two fixes (a structural problem, not a typo);
  - the tool and your eyes disagree;
  - a font or asset is missing, or PowerPoint refuses to open the file;
  - the third round is used and faults remain.
- **Done means all four:**
  1. `glance` reports no faults, **or** every remaining fault has a one-line reason the user can accept (for example, the fault is in the source deck);
  2. you opened every `slide-NN.png` at full size and submitted the `seen` codes for all of them;
  3. `check` passes (12/12 with a map, 6/6 without), and `numbers` reports nothing missing;
  4. you opened the `watch` strips for the slides you changed.
- Never write "0 faults" before you have run `glance` yourself and opened the images. A subagent's report does not count.

## Fifteen things not to do (each one was a real failure)

1. **Invent content.** Do not fill in numbers, "100%", "final step"; ask if something is missing.
2. **Let a slide open empty.** When it appears, the title and the main frame must already read.
3. **Use Morph on every slide change.** Only when the same object is on both slides and the change means something; a 15-slide deck usually has 2–5 Morphs.
4. **Write motion as effect names** without saying where the viewer's eye goes, and why.
5. **Treat default decoration as design:** progress bars, half-circles in a corner, a text logo, three identical cards.
6. **Use type that is too small.** Body under 18 pt (27 pt on a 20 × 11.25 in canvas); anything — including chart labels and table cells — under 12 pt (18 pt).
7. **Leave an empty card, an empty frame or a placeholder** behind.
8. **Turn a slide into a document page:** long paragraphs, eight bullets; explanation belongs to the speaker.
9. **Praise your own work.** Only the opened file counts; if you could not do something, say so.
10. **Talk to the user in JSON, gate codes or task IDs.** Use plain words.
11. **Hand over a slide you have not looked at.** Before delivery: `glance`, open **every** `slide-NN.png` at full size, `compare` with the source, submit `seen`.
12. **Add things that have no job.** Self-written summaries, slogans, big numbers, icons, card frames, colour bars, notes about how it was made: none of these belong on a slide.
13. **Check with a command instead of your eyes.** "0 faults" can still be a broken layout; open the image, write what you see, submit the look code.
14. **Patch on top of a patch.** Fix the builder script and rebuild **from the source**; never use a broken build as the base.
15. **Let an object appear before its frame.** A shape inside `mc:AlternateContent` is not in `slide.shapes`; two whole-shape effects that share a `grpId` also show the object at once. Check the first frame, not only the settled image (guide 15).

## If you are a small or fast model

- **Do not design from a blank page:** open an approved example deck ([examples.md](examples.md)) or the user's reference file.
- **Follow [CARD.md](CARD.md)** for "put an existing deck into a theme": the exact command order and the three checks.
- **Use only the standard toolbox** in `scripts/pptx_tools.py`; do not write your own XML patch script or a checker that replaces `glance`/`check`.
- **Do not trust a subagent that has not looked:** a "0 faults" report only counts after you run `glance` and open every image yourself.
- Stuck (text hits the floor and still overflows, or three rounds are used with faults left): stop and ask the user whether to split the slide or rebuild the layout.
- **If you cannot read images, say so at once:** accept only a reskin + measurement commands, not a layout rebuild.

## Handover to the user

Write short, in plain words, in this order:

1. The path of the `.pptx`.
2. Two or three places worth looking at ("flip to slide 4, click twice: the June bar grows and turns colour").
3. What you could not do, or what is still uncertain.

## The toolbox (details in guides/9-do-nghe.md and docs/CLI.md)

| Job | Command |
|---|---|
| Open and look: a picture of every slide + a contact sheet | `python scripts/pptx_tools.py look DECK.pptx` |
| **The faults a viewer sees at once**, boxed on each slide | `python scripts/pptx_tools.py glance DECK.pptx` |
| Existing deck: old above, new below, one large picture per slide | `python scripts/pptx_tools.py compare OLD.pptx NEW.pptx` |
| Into a theme: where the old shell is, and strip it | `python scripts/pptx_tools.py shell OLD.pptx [--strip m1,r1 --background F6F2EA -o OUT]` |
| Into a theme: scale the content into the theme's free area | `python scripts/pptx_tools.py fit DECK --into 0.67,2.2,18.67,8.3 -o OUT` |
| Into a theme: recolour unreadable ink | `python scripts/pptx_tools.py glance DECK --ink 1D2433 OUT.pptx` |
| Place a slide's shapes by regions, no coordinates | `python scripts/pptx_tools.py arrange DECK 13 layout.json -o OUT` |
| Prove the review pictures were opened: submit look codes | `python scripts/pptx_tools.py seen DECK-glance 13=U6G 14=K7P` |
| Write clicks and slide transitions from a plan | `python scripts/pptx_tools.py motion DECK.pptx plan.json -o OUT.pptx` |
| Watch the motion: one strip per slide, per click | `python scripts/pptx_tools.py watch OUT.pptx [--slides 3,6]` |
| Content gates: effects, video, numbers, pictures, tables, charts | `python scripts/pptx_tools.py check OLD.pptx NEW.pptx --map map.json` |

Other commands you will use: `inventory`, `retable`, `components`/`component`/`place` — see guides 9 and 12. **The complete list, with what needs PowerPoint, is [docs/CLI.md](../../docs/CLI.md).** Do not call the other files in `scripts/` directly; [scripts/README.md](../../scripts/README.md) explains which are libraries, bridges or frozen research writers.
