# Design Notes — PowerPlan

These notes come from studying the three reference images in `theme/`.
Colours marked **(measured)** were taken by sampling the image pixels (5×5 average).
JPEG compression shifts colours a little, so the final CSS values are cleaned-up versions.
We copy the **style only**. No logos, brand names or placeholder text from the images.

---

## 1. The three reference images

### Image A: `theme/0_4IpyHcVskpuGOvQn.jpg` (glass landing page with sidebar)
- **Background:** pale lavender (`#E0D7F2` measured) with big, saturated, mostly sharp-edged
  **orbs** partly hidden behind the main panel: hot pink on the left (`#FD2780`), magenta core
  (`#CA3DAC`), violet at the top right (`#8F27E4`), teal on the right edge (`#21CFB4`), and an
  orange/yellow sphere bottom right (`#FAC130`).
- **Main glass panel:** one big frosted rectangle (~24px radius) over the orbs. The orbs show
  through it blurred and softened (`#DFD7F5` where nothing is behind). Thin white border, soft shadow.
- **Sidebar:** slim vertical glass strip on the left edge of the panel with small round icon
  buttons. The **active item** is a larger white circle with a soft shadow (Home), and it
  sticks out past the strip.
- **Top bar:** logo + name on the left; a **glass search pill** with a magnifier icon; a **dark
  navy pill** (`#2A284C` measured) and a **light purple pill** on the right.
- **Hero text:** small uppercase eyebrow ("DO MORE WITH US!" style), a big bold two-line navy
  headline, short grey body text.
- **Form:** a glass pill input, a full-width navy pill button under it, a small checkbox row,
  and a row of small round social icons.
- **Right side:** a 3D character surrounded by **floating glossy 3D app icons** (rounded
  squares, slightly tilted) and small `+` sparkle marks.

### Image B: `theme/images (1).jpg` (soft AI-assistant landing)
- **Background:** warm pink/peach blur (`#F2D3F3`, `#F4DDCD` measured), very soft gradient
  blobs with no hard edges.
- **Main panel:** big white-glass rectangle with a rounded top nav strip (links in the centre,
  a "Get Started" style **blue-violet pill** on the right, `#5E5FDC` measured).
- **Headline:** huge, three lines, tight line-height. The **last words use a gradient**
  (violet `#8469CB` → rose `#E0457B`). This is where our `--grad-hero` comes from.
- **Eyebrow chip:** a small pill label above the headline ("New Personal AI Solution" style).
- **CTA:** blue-violet pill button with an arrow.
- **Stats row:** two big numbers ("40K+", "80K+") with a small icon, a thin line above,
  and a two-line caption. We copy this for "24h · 5 priority levels · X% longer".
- **Right side:** a stack of **floating glass cards**: a chat card with a glowing orb, a
  "Task Completed" notification card, a project form card, and two **gradient image tiles**
  (purple/pink "aurora" fills, `#C67DD6`, `#A75572` measured). The cards overlap and use
  different heights.
- **Footer:** a row of partner logos (we will not copy this).

### Image C: `theme/images.jpg` (bento grid on slate)
- **Background:** flat slate grey (`#606A81` measured), page framed by a thin light rounded border.
- **Top nav:** logo left, uppercase small links centre, round icon buttons right.
- **Bento grid:**
  - **Big hero card** (~2/3 width) with a vertical gradient: lilac `#BEA0F6` → periwinkle
    `#8889E1` → blue `#5C75D0` (measured), huge white uppercase headline, small white body,
    an **outlined ghost button** with an arrow box.
  - **Round card** top right: a glass circle holding a 3D shape, with **concentric thin
    rings** around it.
  - **Tall side card** (glass on slate) with a small logo, a bold white headline, an image,
    and a white pill "Learn More" button. A **3D purple torus** overlaps its corner.
  - **Bottom row** of small cards: two **slanted/skewed** cards with iridescent 3D shapes,
    and a medium card with a round arrow icon, text, and a white pill "More" button.
- **3D shapes:** glossy iridescent blob, ribbed sphere, torus ring, small cube, glossy spheres.

---

## 2. Final colour tokens (`static/css/theme.css`)

| Token | Value | Source |
|---|---|---|
| `--bg` | `#ECE6FA` | Image A background (measured `#E0D7F2`, lightened for readability) |
| `--bg-warm` | `#F6E1F0` | Image B pink/peach background |
| `--bg-dark` | `#5F6A80` | Image C slate (measured `#606A81`) |
| `--glass` | `rgba(255,255,255,0.35)` | Glass panels A/B |
| `--glass-strong` | `rgba(255,255,255,0.55)` | Cards on top of the panel |
| `--glass-border` | `rgba(255,255,255,0.65)` | Thin white edge on every glass element |
| `--text` | `#1E1B3A` | Navy headlines (A) |
| `--text-soft` | `#5B5875` | Body text |
| `--navy-btn` | `#22203F` | Navy pill (measured `#2A284C`) |
| `--purple` | `#8B6CFF` | Secondary pill / accents |
| `--violet` | `#6A4CFF` | Gradient start, focus rings |
| `--blue-violet` | `#5E5FDC` | Image B CTA pill (measured) |
| `--pink` | `#FF2E93` | Pink orb (measured `#FD2780`) |
| `--magenta` | `#CA3DAC` | Pink orb core (measured) |
| `--orange` | `#FF8A3D` | Orange orb edge |
| `--yellow` | `#FFC83B` | Yellow orb (measured `#FAC130`) |
| `--teal` | `#21CFB4` | Teal orb (measured) |
| `--grad-hero` | `linear-gradient(90deg, #6A4CFF, #E0457B)` | Image B gradient words |
| `--grad-bento` | `linear-gradient(160deg, #BEA0F6, #8889E1 55%, #5C75D0)` | Image C hero card (measured) |
| `--grad-aurora` | `linear-gradient(135deg, #C67DD6, #8B6CFF 60%, #A75572)` | Image B image tiles |
| `--grad-orb-1` | `radial-gradient(circle at 30% 30%, #FF7AD9, #FF2E93)` | Pink orb |
| `--grad-orb-2` | `radial-gradient(circle at 30% 30%, #FFE066, #FF8A3D)` | Yellow/orange orb |
| `--grad-orb-3` | `radial-gradient(circle at 30% 30%, #B79CFF, #6A4CFF)` | Violet orb |
| `--grad-orb-4` | `radial-gradient(circle at 30% 30%, #7FF5E0, #21CFB4)` | Teal orb |

**Power-source status colours** (used in the timeline, ring and charts):

| Source | Colour |
|---|---|
| Grid | teal `#21CFB4` |
| Solar | yellow → orange `#FFC83B` → `#FF8A3D` |
| Battery | purple → pink `#8B6CFF` → `#FF2E93` |
| Off | slate `#5F6A80` |

---

## 3. Typography
- **Font:** Poppins, saved locally in `static/fonts/` (Regular 400, Medium 500, SemiBold 600,
  Bold 700, ExtraBold 800). Licence file is `static/fonts/OFL.txt`.
  Fallback: `"Segoe UI", system-ui, sans-serif`.
- **Hero headline:** 56–64px, weight 700, line-height 1.05, letter-spacing -0.02em. One word
  in `--grad-hero` (`background-clip: text`).
- **Bento headline (Image C):** 44–52px, weight 800, uppercase, white.
- **Eyebrow:** 12–13px, weight 600, uppercase, letter-spacing 0.08em, `--text`. It can also be
  a small glass chip (Image B).
- **Card title:** 18–20px, weight 600. **Body:** 15–16px, weight 400, `--text-soft`, line-height 1.6.
- **Stats:** number 32–36px weight 700; caption 13px `--text-soft`.

---

## 4. Shape, depth & spacing

| Token | Value | Notes |
|---|---|---|
| `--radius-xl` | `32px` | Main glass panel, big bento cards |
| `--radius-lg` | `24px` | Normal cards |
| `--radius-md` | `16px` | Small cards, floating mini cards |
| `--radius-pill` | `999px` | Buttons, inputs, chips, search |
| `--shadow-glass` | `0 20px 60px rgba(80,50,160,0.18)` | Panels |
| `--shadow-card` | `0 10px 30px rgba(80,50,160,0.14)` | Cards; hover is `0 18px 44px rgba(80,50,160,0.24)` |
| `--shadow-active` | `0 8px 20px rgba(34,32,63,0.18)` | Active sidebar circle |
| Glass blur | `backdrop-filter: blur(24px) saturate(160%)` | Every glass element |
| Spacing scale | 4 / 8 / 12 / 16 / 24 / 32 / 48 px | Card padding 24–32px, grid gap 20–24px |

---

## 5. Components seen → how we build them

| Component | Seen in | CSS idea |
|---|---|---|
| Background orbs | A (sharp), B (soft) | 4–5 `position:fixed` circles, 300–600px, orb gradients, `filter: blur(0–40px)`, 20s float |
| Main glass panel | A, B | One `.glass-panel` holding sidebar + top bar + page content |
| Slim icon sidebar | A | Vertical glass strip, 44px round buttons, active = 64px white circle that sticks out |
| Top bar | A, B, C | Logo left, glass search pill, navy pill + purple pill on the right |
| Pill buttons | A, B, C | `.btn-navy`, `.btn-purple`, `.btn-ghost` (glass + white border), optional arrow box |
| Glass pill input | A | Translucent white, inner white border, soft grey placeholder |
| Eyebrow / chip | A, B | Uppercase small text, or a small glass pill |
| Gradient headline word | B | `.grad-text` with `--grad-hero` |
| Stats row | B | Flex row, thin top border lines, big number + caption |
| Floating glass cards | A (icons), B (chat/task cards) | Small `.mini-card` with emoji + text, absolutely placed, 6s bob animation |
| Bento grid | C | CSS grid: hero card spans 2 cols, tall side card spans 2 rows, small cards fill the rest |
| Gradient cards | B, C | `--grad-bento` and `--grad-aurora` fills with white text |
| Round card + rings | C | Circle glass card with 2–3 thin concentric `border` rings |
| 3D shapes | A, C | Pure CSS: glossy sphere (radial gradient + white highlight), torus (thick `border` circle with gradient + shadow), cube; our own battery, sun and plug made with CSS/SVG |
| Sparkles | A, B | Small `+` marks around the hero |
| Slate panel variant | C | `.panel-dark` with `--bg-dark` for the Under-the-Hood page |

---

## 6. Image → PowerPlan page map

| PowerPlan page | Main inspiration | What we take |
|---|---|---|
| `base.html` (layout) | A | Orbs, big glass panel, slim icon sidebar (Home, House, Schedule, Dashboard, History, Under the Hood), top bar with search + navy and purple pills |
| `landing.html` | A + B | Eyebrow "BEAT LOAD-SHEDDING", big headline with gradient word "load-shedding", glass pill input "Enter battery size (Wh)" + navy "Plan My Day" button, stats row (B), CSS battery/sun/sphere composition with floating mini cards ("🔋 Battery 78%", "⚡ Next cut 2:00 PM", "❄️ AC paused to save power") |
| `house.html` | B (stacked cards) | Rooms as glass cards, appliances as small glass cards with emoji, watts and priority chip; undo pill |
| `schedule.html` | C (round card + rings) | 24-segment SVG clock ring inside a round glass card with concentric rings; glass pill inputs for settings; "Next cut in…" chip |
| `dashboard.html` | C (bento) | Big gradient hero card (battery %), timeline card, chart card, warnings card, appliance cards, startup-queue card in a bento grid |
| `compare.html` | B + C | Two side-by-side glass columns (Normal vs Smart), gradient headline result, charts in glass cards |
| `history.html` | B | One big day card with ◀ Previous / Next ▶ pills, glass date search pill |
| `under_the_hood.html` | C (slate variant) | Dark slate bento grid, each card showing one data structure as boxes and arrows with a Big-O chip |

---

## 7. Motion
- Orbs: 20s slow float loop (translate + slight scale).
- Floating mini cards and 3D shapes: 6s bob (`translateY` ±10px).
- Cards on hover: `translateY(-4px)` + stronger shadow, 200ms ease.
- Page sections: fade + slide up on load (CSS `@keyframes`, staggered delays).
- `@media (prefers-reduced-motion: reduce)` turns all animations off.

## 8. Responsive
- Desktop first. Check at 1366×768 and 1920×1080.
- Main panel max-width ~1280px, centred, with an outer margin of 24–40px.
- Below 900px: the bento grid becomes one column, the sidebar becomes a bottom bar, the hero stacks.

## 9. Offline assets (Phase 0 status)
- `static/js/chart.min.js`: Chart.js **v4.4.1** UMD build (downloaded ✅).
- `static/fonts/Poppins-*.ttf`: 5 weights + `OFL.txt` licence (downloaded ✅).
- No CDN links are used at runtime.
