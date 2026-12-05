# CARD — put an existing deck into a theme (one page for small models)

Use this when the user has a **deck with all its content** and **a theme**, and wants the deck to carry
that theme. Your job is to change the shell and fit the content; **do not redraw the content, do not add
words/numbers/shapes, do not write your own checker**. Full detail: `guides/13-dua-bo-co-san-vao-theme.md`;
self-check: `guides/8-tu-kiem-tra.md`.

## Command order (write it all into one builder script: read the source, write a new file)

1. Find where the old shell lives: `python scripts/pptx_tools.py shell SRC.pptx` — read the line
   "text differs per slide" to get the step-bar words; note the shell codes (m1, r1, …).
2. Strip the old shell: `python scripts/pptx_tools.py shell SRC.pptx --strip m1,m2,r1 --background F6F2EA -o 1_bare.pptx`
   (animated objects stay; stripped text is saved in `1_bare.shell.json`).
3. Replace the title: the old title becomes the theme's title, **keeping the words**; a slide without its
   own title takes the step name from the old step bar. Do not invent a new title.
4. Fit the content (level 1): `python scripts/pptx_tools.py fit 2_titled.pptx --into 0.67,2.2,18.67,8.3 --slides 2-36 -o 3_fit.pptx`
   — slides with full-bleed pictures or simulations stay at level 0 and are not passed to `--slides`.
5. Attach the theme shell: background, step bar, logo, title, footer; shell object names start with `!!`;
   decorative pictures sit **under** the content.
6. Recolour unreadable ink: `python scripts/pptx_tools.py glance 4_shell.pptx --ink 1D2433 5_done.pptx`
   — only unreadable text changes colour, including text in tables/charts; red or blue text that carries
   meaning stays.
7. Old/new pair: `python scripts/pptx_tools.py compare SRC.pptx 5_done.pptx`

## Three checks before delivery (missing one means not checked)

1. `python scripts/pptx_tools.py glance 5_done.pptx` → no faulted slide, **or** every remaining fault has a
   one-line reason (for example, the fault is already in the source deck); open every `faults-NN.png` of
   the faulted slides.
2. Write one line "what I saw" per slide after opening `slide-NN.png` at full size; submit the look code of
   every picture: `python scripts/pptx_tools.py seen <glance-folder> 3=U6G 4=K7P …` (three characters in
   the strip under each picture).
3. `python scripts/pptx_tools.py check SRC.pptx 5_done.pptx --map map.json` → the content gates pass:
   effects, video, numbers, source pictures, tables, charts. Anything lost must be declared as `drop` with
   a reason; never leave it silent.

## Forbidden

- Do not open the result and patch it; fix the builder script and rebuild **from the source**.
- Do not write a checker that replaces `glance`/`check`/`compare`; do not edit a test to make it pass.
- Do not add summaries, slogans, big numbers, icons or notes about how it was made.
- If you cannot read images: **say so at once**; accept only the reskin + measurement commands, not a
  layout rebuild (level 2).
- A slide that needs level 2 (layout rebuild): make 2–3 sample slides with `guides/14` and get the user's
  approval first.
