# PowerPoint Director Guide v4 (`DIRECTOR_GUIDE_V4`)

> **Core Principle (`D011`):** Written craft & decision discipline lead; code is only the toolbox. Every `.pptx` deliverable must remain **native, offline, and editable** when numbers change (`D009`), and no automated score replaces a human opening the deck in PowerPoint (`D001`).

---

## 1. The Representation Decision Matrix (When Static vs. Click/Morph vs. Motion Clip)

Choose representation **per scene** based on cognitive task and audience context—never apply one animation style uniformly across a deck.

| Scene / Cognitive Job | Recommended Mode | Why (Empirical Rule) | Mandatory Invariant / Trade-Off |
| :--- | :--- | :--- | :--- |
| **Async / Self-Read Handout** (PDF/email, no live speaker) | **Static (0% click-hidden)** | Click-hidden text vanishes or stacks awkwardly on static export; readers need self-contained sentences & visible denominators. | `0%` hidden shapes; every qualifier and denominator printed on canvas. |
| **Reference Comparison / Multi-Metric Table / Bilingual Audit** | **Static** | Static small multiples & tables outperform animation for side-by-side lookup and precision reading. | Clean alignment, explicit units, high-contrast headers, zero decorative motion. |
| **Scale Shift, Decomposition, or Weighted-Average Rebalance** (e.g. `1 -> 10,000` cases, Simpson's Paradox, budget split) | **Native Morph (`p159:morph`) + Click-Paced Text Reveal** | Object constancy (`!!token` matching) visually proves **conservation of sample/area/mass**—viewers see that no data were swapped or hidden before reading the conclusion. | Every Morph slide MUST share `>= 1` named `!!token` with its predecessor. Anchor lines/rulers (`!!vach-60`, axis ticks) MUST keep `0.00 in` coordinate drift. |
| **Live Decision Room / Classroom Inquiry** (Socratic pause) | **Visual First -> Click 1 Reveals Verdict/Explanation** | Showing the geometric proof for 3–5 seconds before revealing the text lets the audience *discover* the insight instead of being lectured. | Use `p:cTn[@nodeType='clickEffect']` with a **unique `grpId` per shape**; never hide essential data axes behind clicks. |
| **Live Non-Linear Q&A (90s Spine + 7-min Cross-Exam)** | **Offline Internal Hyperlinks (`ppaction://hlinksldjump`)** | Lets the presenter jump directly to any subgroup, sensitivity check, or single-case evidence and return cleanly with zero internet or macros. | Verify `0` broken slide relationships; keep a compact persistent navigation dock (`<= 0.45 in` high) at the bottom edge. |
| **Continuous Nonlinear Kinematics / Wave / Fluid Dynamics** (e.g. Geneva intermittent drive, orbital mechanics, turbulence) | **Bounded Embedded Motion Clip (Animated GIF/MP4) + Native Editable Callouts** | Native stepped Morph linearly interpolates trajectories, causing geometric chord error (e.g., `5.25°` peak error on a 5-step Geneva wheel). | **Honest Trade-Off:** Keep the clip inside a bounded visual frame (`<= 60%` slide area) while titles, metrics, and takeaways stay `100%` native editable shapes. Never replace an entire slide with a baked video/image (`D009`). |

---

## 2. Visual-First Proof Geometry (Choose Structure Before Writing Copy)

Before writing bullet points, map the mathematical structure of the truth to a **native vector visual proof** that explains the mechanism even if all explanatory text is muted:

1. **Part-to-Whole / Proportional Mix Paradox:** Use **Conservation-of-Area Mosaic Blocks** (width = sample volume, height = rate; area = exact count) OR **Archimedes Center-of-Mass Fulcrum Levers** (circle area = subgroup volume resting atop a horizontal rate beam; fulcrum triangle underneath = exact weighted average).
2. **Threshold / Bottleneck Breakdown (e.g. SLA 60 min):** Use a **Proportional Segmented Bar** crossed by a **stationary reference line** (`!!vach-60`) whose x-coordinate never drifts across slides.
3. **Distribution / Regime Shift / Trade-Off:** Use native vector **slope charts, paired benchmark bars, or Pareto scatter plots** with explicit axis ticks, units, and direct data labels—avoid 3D pie charts, generic 3-column icon cards, or walls of bullets.
4. **Polarity & Visual Hierarchy:**
   - Default to crisp **editorial daylight** (`#F7F4EE` / `#F8FAFC` canvas, `#16202A` ink, 1 primary + 1 contrast accent).
   - Reserve **dark forensic canvas** (`#0B1120`) strictly for high-tension opening/epilogue moments, flipping to daylight for dense analytical comparison.
   - Maintain **one focal message per slide** (`<= 45–65 words` for live talks; `<= 115 words` for self-read handouts).

---

## 3. Truth-First & Anti-Cheat Contract (Zero Tolerance for Silent Corruption)

1. **Bind Every Number to Its Entity & Unit:** State exact numerators/denominators alongside percentages (`4,050/4,500 = 90%`) and preserve units (`phút`, `%`, `mg/dL`, `Wh/kg`, `$`) consistently. Never drop units or swap entity values.
2. **Strict Zero vs. Unknown Separation (`D005`):**
   - Measured zero (`0`) is explicitly labeled as zero (`"0 phút — không phải chờ"`).
   - Missing data (`None`) or zero denominator (`0/0`) MUST be rendered as `"?"` / `"chưa xác định"` / `"N/A (n=0)"`—**never** coerce missing values to `0` or compute a fake total around a missing component.
3. **Visible Qualifiers On-Canvas (Never Notes-Only):** Every scope boundary—single-case limits (`"1 hồ sơ minh họa"`), hypothetical weighting (`"tình huống giả định 50/50"`), non-causal warning (`"chưa chứng minh nguyên nhân"`), or observational caveats—MUST appear visibly on the slide canvas at `>= 10 pt`, never hidden exclusively in Speaker Notes.
4. **No Silent Text Truncation (Overflow Guard):** Never silently drop bullets or lines to fit a template slot. If content exceeds slot capacity, **promote to a wider layout or split into 2 slides**.
5. **Data-Driven Conclusions (Zero Stale Headlines):** Compute winner, reversal, tie, and unknown headlines directly from the underlying numeric data—never hardcode conclusion text that could become false when numbers update.
6. **Zero Visual Cheats:**
   - Never float dark/white text in a transparent textbox over a colored bar (embed text directly inside the bar's `text_frame` so fill-to-text contrast is guaranteed `>= 4.5:1`).
   - Keep all visible text `>= 10 pt` (`8 pt` absolute floor for compact axis ticks/dock pills).
   - Keep every shape strictly within the 16:9 canvas (`0.35 in <= x`, `x + w <= 12.98 in`, `0.25 in <= y`, `y + h <= 7.25 in` on `13.333 × 7.5 in`)—especially dynamic labels near high-rate right edges (`>= 90%`), which must flip left dynamically.

---

## 4. Mandatory First-Pass Self-Check Checklist (Run Before Delivery)

Before finalizing any `.pptx`:
- [ ] **Truth & Scope Audit:** Every required number, denominator, unit, unknown/zero distinction, and scope qualifier appears visibly on the slide canvas (zero stale claims, zero causal overclaims).
- [ ] **Geometry & Bounds:** `0` shapes outside `[0, 13.333] × [0, 7.5]`; `0` colliding labels (check right-edge clamping and long localized labels +35% width).
- [ ] **Contrast & Readability:** `0` textboxes with contrast `< 4.5:1` (hard floor `2.5:1`), `0` micro-fonts `< 8 pt`, explicit white run colors on dark table headers.
- [ ] **Motion & Interactivity Hygiene:** Every `p159:morph` slide shares `>= 1` matching `!!token` with the prior slide; stationary reference anchors drift `0.00 in`; every `clickEffect` uses a unique `grpId`; `0` broken `hlinksldjump` targets; `0` click-hidden shapes in Self-Read decks.
- [ ] **Visual Render Inspection:** Render slides to PNG contact sheets and visually inspect every slide for overlaps, wrapping, truncation, and hierarchy before declaring completion.
