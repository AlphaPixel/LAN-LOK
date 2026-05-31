# LAN-LOK Durable Graphical Elements Inventory

## Purpose

This document catalogs every durable graphical element in LAN-LOK — defined as any
graphic whose **final, stable drawn state** is meaningful: the start-state of a screen,
the end-state of a drawing sequence, or a persistent UI component.  Transient animation
frames (flickering, color cycling, scan-line sweeps) are excluded; only the state the
player actually sees and reads is listed.

Intended use: plan a Python rendering tool that walks `lanlokre.bas`, executes the QB
drawing primitives (LINE, CIRCLE, PAINT, PSET) in a virtual canvas, and exports each
named element to a structured vector or raster format (SVG recommended; PNG fallback).

All coordinates are QB SCREEN 12 pixels: **640 × 480**, origin top-left.  EGA 16-color
palette (indices 0-15).  Text is overlaid on the same canvas at 8 × 16 px per cell
(80 columns × 30 rows).

---

## Element Index

| # | Name | Source location | Bounding box (px) | Notes |
|---|------|----------------|-------------------|-------|
| 1 | Opening text screen | startup (before `SCREEN 12`) | 640 × 480 | text-mode only |
| 2 | LAN-LOK drawn logo | `LIntroGfx` (line ~177) | 0–630 × 20–165 | color 4 on color 3 bg |
| 3 | Evil Al figure | `LAlAnim` (line ~1074) | 60 × 65 relative to origin | position-independent |
| 4 | Intro arrow | `LDrawArrow` (line ~284) | 460–520 × 175–270 | final color 4 (dark red) |
| 5 | Computer icon — healthy | `LDrawIcon` (line ~704) | 60 × 65 relative to origin | position-independent |
| 6 | Computer icon — LAN LOCKED | end-state of `LAtkLock` (line ~820) | 60 × 65 | yellow screen + padlock |
| 7 | Computer icon — ERASED | end-state of `LAtkErase` (line ~942) | 60 × 65 | red X over full icon |
| 8 | Computer icon — FORMAT C: | end-state of `LAtkFmt` (line ~984) | 60 × 65 | white cross + green scan |
| 9 | Printer icon — JAMMED | end-state of `LAtkPJam` (line ~859) | 60 × 65 | printer replaces monitor |
| 10 | Main game screen | lines ~381–482 | 640 × 480 | composite of 4 panels + 10 icons |
| 11 | Main game — status panel | lines ~407–430 | 428–638 × 235–477 | right-side status board |
| 12 | Main game — Al panel | lines ~435–458 | 10–420 × 235–350 | left-mid scoreboard |
| 13 | Main game — command panel | lines ~460–479 | 10–420 × 355–470 | left-bottom input area |
| 14 | Rules page | lines ~331–365 | 640 × 480 | text on black + yellow border |
| 15 | Player score table | `Lb207` (line ~1736) | 640 × 480 | multi-column with borders |
| 16 | Victory — congratulations panel | `LVictory` (line ~1286) | 50–590 × 150–400 | cyan rect, yellow border |
| 17 | Victory — network crash diagram | `LVictory` (lines ~1320–1362) | ~80–580 × 170–300 | drawn inside the panel |
| 18 | Loss — SKUA workstation figure | `LLossScreen` (lines ~1395–1416) | 120–520 × 20–420 | large desktop graphic |
| 19 | Loss — bullseye target | `LTargetXhair` (line ~1368) | 100–540 × 20–460 | 3 ring pairs + crosshair |

---

## Detailed Descriptions

---

### 1. Opening Text Screen

**Where:** Startup code before `SCREEN 12` is called (~lines 153–165).  
**Canvas:** Text mode (80 × 25 ANSI terminal — QB default before SCREEN 12).  
**Content:**

| Row | Text | Color |
|-----|------|-------|
| 8   | `               *****  LAN-LOK  *****` | 14 (Yellow) |
| 12  | `          by Mark Chappell and Shane Maloney` | 9 (Light Blue) |
| 16  | `   Developed at Palmer Station, February-March 1991` | 12 (Light Red) |

**Extractor note:** No pixel graphics; output as styled text or omit if only pixel
formats are needed.

---

### 2. LAN-LOK Drawn Logo

**Where:** `LIntroGfx` label (~lines 177–228); re-entered at the start of every game.  
**Canvas:** SCREEN 12, 640 × 480.  
**Background:** Solid cyan (color 3) fill covering 0–640 × 0–444.  
**Foreground color:** 4 (Dark Red) for all letter strokes; 1 (Dark Blue) for copyright.

Letter positions (approximate left-edge X, top Y, right-edge X, bottom Y):

| Glyph | Approx bounds |
|-------|--------------|
| L     | 26–80 × 30–150 |
| A     | 105–160 × 20–136 |
| N     | 190–244 × 19–136 |
| -     | 259–292 × 76–84 |
| L     | 319–393 × 22–143 |
| O     | 373–510 × 13–141 (CIRCLE arcs) |
| K     | 515–583 × 20–145 |
| (C)   | 589–612 × 65–95 (CIRCLE rings r=8–18) |

**Drawing technique:** Each letter is drawn as 3–9 overlapping LINE segments to simulate
stroke weight.  The `O` is three overlapping CIRCLE arcs.  The `(C)` is concentric
CIRCLE rings (r=15–18 outline; r=8–11 arc for the C opening).

---

### 3. Evil Al Figure

**Where:** `LAlAnim` subroutine (~lines 1074–1222); called from intro, main game screen
Al panel, and victory screen.  Position is set by `drawX!` / `drawY!` at call time:

| Occurrence | drawX! | drawY! | Bounding box |
|------------|--------|--------|--------------|
| Intro (post text box 2) | 410 | 50 | 405–465 × 45–110 |
| Main game Al panel | 30 | 263 | 25–85 × 258–323 |
| Victory screen | 300 | 330 | 295–355 × 325–390 |

**The drawn figure (end-state — initial draw before blink loop):**

- **Background wipe:** Cyan (3) BF rectangle from (drawX!-5, drawY!-5) to (drawX!+55, drawY!+60)
- **Face:** Gray (7) filled circle, radius 20, centered at (drawX!+25, drawY!+30); black outline
- **Collar:** Cyan polygon cleared then outlined in black; interior flooded green (2)
- **Collar badge:** Blue (9) horizontal fill (drawX!+6..44, drawY!+19..21); black outline box
- **Antenna LED button:** White (15) filled circle r=2 at (drawX!+9, drawY!+5); black outline r=3
- **Eyes:** Two black filled circles r=2 at (drawX!+20/30, drawY!+29); light-red (12) outline; white (15) highlight pixels
- **Nose:** Two black circles r=1 at (drawX!+24/26, drawY!+34)
- **Mouth:** Two overlapping arcs r=19/20 center (drawX!+25, drawY!+60), angles 1.1–2.0 rad
- **Body / arms / legs:** ~73 black LINE segments forming shirt, outstretched arms, and splayed legs

**Blink animation end-state (after 5 iterations):** Eyes return to open position (light-red
outline circles r=3 at drawX!+14/37, drawY!+35, filled magenta-5); highlights at +19/+29.

**Extractor note:** The figure is exactly 60 × 65 px.  Extract once; stamp at each usage site.

---

### 4. Intro Arrow

**Where:** `LDrawArrow` / `LClrArrow` animation (~lines 284–300); the **final end-state**
left on screen has color **4 (Dark Red)**.  
**Canvas region:** 460–520 × 175–270.  
**Structure:**

- Lower triangle: vertices (520,270), (470,200), (490,270); flood-filled with same color
- Upper triangle: vertices (460,202), (480,198), (460,175); flood-filled with same color

The two triangles form a bent arrow pointing up-right.  The final drawn color is 4.

---

### 5. Computer Icon — Healthy State

**Where:** `LDrawIcon` subroutine (~lines 705–731); called at startup to populate the
game board, and after Al repairs a computer.  
**Relative bounding box:** (drawX!-5, drawY!-5) to (drawX!+55, drawY!+60) — 60 × 65 px.

**Component breakdown:**

| Component | Relative coords | Color |
|-----------|----------------|-------|
| Monitor body fill | (+1,−4)–(+49,+34) | 7 Gray |
| Monitor outline | (0,−5)–(+50,+35) | 0 Black |
| Base outline | (−5,+41)–(+55,+60) | 0 Black |
| Base fill | (−4,+42)–(+54,+59) | 7 Gray |
| Keyboard slot | (+4,+28)–(+12,+31) | 0 Black |
| Drive bay outline | (−1,+47)–(+9,+51) | 0 Black |
| Drive frame outline | (+15,+35)–(+35,+41) | 0 Black |
| Drive frame fill | (+16,+36)–(+34,+40) | 7 Gray |
| Power light box | (+47,+48)–(+50,+51) | 0 Black BF |
| Power indicator pixel | (+45,+49) | 10 Light Green |
| Drive area fill | (+20,+44)–(+42,+57) | 8 Dark Gray |
| Drive area outline | (+19,+43)–(+43,+58) | 0 Black |
| Drive slot 1 | (+23,+47)–(+39,+48) | 0 Black BF |
| Drive slot 2 | (+26,+51)–(+36,+52) | 0 Black BF |
| Screen fill | (+6,0)–(+44,+24) | `iconScr!` (varies) |
| Screen indicator box | (+41,+28)–(+44,+31) | 0 Black BF |
| Screen indicator pixel | (+39,+30) | 14 Yellow |
| Screen outline | (+6,0)–(+44,+24) | 0 Black |

**Screen fill color** `iconScr!` at startup is set to `9` (Light Blue) for the game board.  
A value of `0` (Black) is used during intro text box 1 layout.  
A value of `1` (Dark Blue) is used for the intro illustration icon.

---

### 6. Computer Icon — LAN LOCKED State

**Where:** End-state of `LAtkLock` (~lines 852–857).  
**Starting from:** Healthy icon, then:

1. Screen area (+6,0)–(+44,+24) flashed black/white four times (animation — excluded)
2. **End-state screen:** Yellow (14) BF fill in screen area
3. **Shrinking rectangle sequence** (19 iterations) ends with a black outline at maximum inset
4. **Padlock icon** drawn in magenta (13) lines:
   - Box outline: (+21,+4)–(+30,+14) color 13, B
   - Left hidden: (+21,+8)–(+26,+14) color 0, B (black = hidden part of shackle)
   - Shackle stem: (+26,+14)–(+26,+18) color 13 line
   - Shackle dot: PSET (+26,+21) color 13

**Visual description:** Yellow screen with a magenta padlock symbol in the upper-center
of the screen area.

---

### 7. Computer Icon — ERASED State

**Where:** End-state of `LAtkErase` (~lines 970–982).  
**Starting from:** Healthy icon, then screen flashed black four times (excluded).  
**End-state:** Black screen + a red (color 4) X drawn diagonally across the **entire**
icon footprint (−5 to +55 × −5 to +60):

- First diagonal arm: (0,−5) → (−5,0) → (+50,+60) → (+55,+55) → (0,−5); PAINT interior
- Second diagonal arm: (+50,−5) → (+55,0) → (0,+60) → (−5,+55) → (+50,−5); PAINT interior

**Visual description:** The entire computer silhouette is covered by a solid red X.

---

### 8. Computer Icon — FORMAT C: State

**Where:** End-state of `LAtkFmt` (~lines 1041–1063).  
**Starting from:** Healthy icon, with animation sequences (excluded).  
**End-state drawn components:**

| Component | Coords | Color |
|-----------|--------|-------|
| Vertical white bar | (+15,0)–(+35,+58) | 15 White BF |
| Horizontal white bar | (0,+10)–(+50,+30) | 15 White BF |
| Green column-by-column scan fill | (+loopK,+59)–(+loopK,+fmtBarH!) per loopK −4..54 | 2 Dark Green |
| Floppy-disk marker line A | (+13,+13)–(+13,+25) | 0 Black |
| Floppy-disk marker box | (+13,+13)–(+19,+19) | 0 Black B |
| Floppy-disk marker line B | (+15,+19)–(+18,+25) | 0 Black |
| Floppy dot A | PSET (+21,+25) | 0 Black |
| Floppy-disk marker line C | (+26,+13)–(+26,+25) | 0 Black |
| Floppy dot B | PSET (+29,+25) | 0 Black |
| Floppy-disk marker line D | (+33,+13)–(+33,+25) | 0 Black |
| Floppy-disk marker box 2 | (+33,+13)–(+39,+19) | 0 Black B |
| Floppy dot C | PSET (+38,+25) | 0 Black |
| Disk-sleeve box | (+20,+31)–(+27,+42) | 0 Black B |
| Disk-sleeve write-protect line | (+27,+34)–(+27,+39) | 15 White |
| Disk dot D | PSET (+31,+35) | 0 Black |
| Disk dot E | PSET (+31,+38) | 0 Black |

**Visual description:** White cross bars over the screen area; green vertical fill at the
bottom of the icon (simulating disk-wipe scan); small floppy-disk motif marks in the
upper screen area.

**Extractor note:** The green scan heights are random (`fmtBarH! = 59 - RND*8`) — the
extractor should use a representative fixed height (e.g. 55) for a canonical image.

---

### 9. Printer Icon — JAMMED State

**Where:** End-state of `LAtkPJam` (~lines 871–940).  
**Replaces** the entire computer icon area (same 60 × 65 bounding box).  
**The printer graphic (final jammed state):**

| Component | Coords | Color |
|-----------|--------|-------|
| Body fill | (−5,−5)–(+55,+60) | 3 Cyan BF |
| Housing frame outline | (+3,−4)–(+55,+18) | 0 Black B |
| Top cover fill | (+4,−3)–(+54,+17) | 7 Gray BF |
| Paper feed slot (black) | (−5,−3)–(−1,+12) | 0 Black BF |
| Slot depth | (−4,−2)–(−2,+11) | 8 Dark Gray BF |
| Paper guide (left edge) | (−1,0)–(+3,+9) | 0 Black B |
| Output slot | (+6,0)–(+51,+3) | 0 Black BF |
| Jammed paper pages | 5 overlapping frames y=2..jamH! | 15 White BF + 0 text lines |
| Chaos scrawl lines | 30 random horizontal lines (y random 3..23) | 0 Black |

**Visual description:** A dot-matrix printer with its paper slot visible on the left,
gray top cover, and multiple overlapping pages of white paper jammed and crumpled out
the top — the final frame has random black scrawl marks across the paper area.

**Extractor note:** Paper jam height (`jamH! = RND*23+37`) and chaos scrawl positions
are random.  Use representative values (jamH!=50; scatter 30 lines randomly in y=3..23)
for a canonical image.

---

### 10. Main Game Screen (Composite)

**Where:** Initial draw sequence ~lines 381–482; this is the primary playing field.  
**Canvas:** 640 × 480 SCREEN 12.  
**Background:** Solid Cyan (3) fill, 0–640 × 0–480.

The screen is composed of four sub-elements (each cataloged separately below, items
11–13) plus 10 computer icons and their name labels:

**Computer icon grid:**

| Row | drawY! | Positions (drawX!) | loopK text row |
|-----|--------|-------------------|---------------|
| Top | 16 | 50, 170, 290, 410, 530 | 6 |
| Bottom | 127 | 50, 170, 290, 410, 530 | 13 |

Computer names in order: `lab`, `labstore`, `admin`, `Susi`, `Calvin` (top row),
`rabbit`, `library`, `ratt`, `Tfive`, `Hobbs` (bottom row).

---

### 11. Main Game — Status Panel

**Where:** Lines ~407–430.  
**Bounding box:** (428,235)–(638,477).  
**Structure:**

| Component | Coords | Color |
|-----------|--------|-------|
| Background fill | (428,235)–(638,477) | 0 Black BF |
| Outer border | (430,237)–(636,475) | 14 Yellow B |
| Header separator | (430,256)–(636,256) | 14 Yellow |
| Action buttons border | (433,441)–(634,470) | 14 Yellow B |

**Text content:**

| Row | Col | Text | Color |
|-----|-----|------|-------|
| 16 | 58 | `Network Status Board` | 9 Light Blue |
| 18–27 | 57 | `lab:`, `labstore:`, `admin:`, `Susi:`, `Calvin:`, `rabbit:`, `library:`, `ratt:`, `Tfive:`, `Hobbs:` | 15 White |
| 18–27 | 68 | `O.K.` (10 rows) | 2 Dark Green |
| 29 | 56 | `(playerName$)'s SCORE:` | 12 Light Red |
| 29 | 74 | `0` | 13 Light Magenta |

---

### 12. Main Game — Al Panel

**Where:** Lines ~435–458.  
**Bounding box:** (10,235)–(420,350).  
**Structure:**

| Component | Coords | Color |
|-----------|--------|-------|
| Background fill | (10,235)–(420,350) | 0 Black BF |
| Outer border | (12,237)–(418,348) | 14 Yellow B |

**Al figure** drawn at drawX!=30, drawY!=263 (see element 3).

**Text content:**

| Row | Col | Text | Color |
|-----|-----|------|-------|
| 16 | 15 | `Scoreboard for ` | 14 Yellow |
| 16 | — | `Evil Al` | 2 Dark Green |
| 16 | — | `, Network Narc` | 14 Yellow |
| 18 | 17 | `Printers unjammed:` | 3 Cyan |
| 19 | 17 | `Computers unlocked:` | 3 Cyan |
| 20 | 17 | `Erasures restored:` | 3 Cyan |
| 21 | 17 | `Hard disks reconstructed:` | 3 Cyan |
| 18–21 | 44 | `0` (four counters) | 13 Light Magenta |

---

### 13. Main Game — Command Panel

**Where:** Lines ~460–479.  
**Bounding box:** (10,355)–(420,470).  
**Structure:**

| Component | Coords | Color |
|-----------|--------|-------|
| Background fill | (10,355)–(420,470) | 0 Black BF |
| Outer border | (12,357)–(418,468) | 14 Yellow B |
| Command input box | (30,363)–(399,404) | 3 Cyan B |
| Target display box | (19,445)–(250,465) | 3 Cyan B |
| Time display box | (255,445)–(414,465) | 12 Light Red B |
| Input area separator | (20,410)–(414,436) | 15 White B |

**Text content:**

| Row | Col | Text | Color |
|-----|-----|------|-------|
| 24 | 16 | `ENTER COMMANDS HERE` | 2 Dark Green |
| 25 | 6 | `select, send mail, print, del *.*, format c:` | 9 Light Blue |
| 27 | 4 | `>` | 15 White |
| 29 | 1 | `TARGET COMPUTER:  ` | 2 Dark Green |
| 29 | — | `SKUA` | 14 Yellow |
| 29 | 34 | `TIME TO GO: ` | 12 Light Red |
| 29 | — | `5.00` | 13 Light Magenta |

---

### 14. Rules Page

**Where:** Lines ~331–365 (between intro and game start).  
**Canvas:** CLS 0 (black background), 640 × 480.  
**Border:** `LINE (0,0)-(639,463),14,B` — yellow border around screen.

**Text content summary (colors):**

- Title: `L A N - L O K` — color 9 (Light Blue), row 1
- Body text: color 7 (White) with highlighted words in: 12 (Light Red), 2 (Dark Green),
  15 (White/Bold), 13 (Light Magenta), 14 (Yellow), 9 (Light Blue)
- Covers: game objective, Evil Al, SKUA, SELECT command, four attack types
  (PRINT, SEND MAIL, DEL `*.*`, FORMAT C:), win and lose conditions

---

### 15. Player Score Table

**Where:** `Lb207` subroutine (~lines 1736–1834); shown before the game starts, after
each game ends, and when a new player registers.  
**Canvas:** Black background (whatever the prior CLS left).

**Structure:**

| Component | Coords | Color |
|-----------|--------|-------|
| Outer border | (0,0)–(639,460) | 14 Yellow B |
| Center column divider | (320,0)–(320,392) | 14 Yellow |
| Separator above player list | (0,40)–(640,40) | 14 Yellow |
| Sub-border below player list | (2,392)–(637,420) | 11 Light Cyan B |
| Champion area border | (2,422)–(637,458) | 14 Yellow B |

**Header (rows 1–2, color 3 Cyan):**
```
 #  name      max   |---games---| mean   #  name      max   |---games---| mean
         score  #   won  lost score               score  #   won  lost score
```

**Per-player row columns** (example for left column, colBase!=1):

| Col offset | Content | Color |
|------------|---------|-------|
| colBase! | Slot # | 15 White |
| colBase!+3 | Player name | 10 Light Green |
| colBase!+13 | High score | 9 Light Blue |
| colBase!+19 | Games played | 7 White |
| colBase!+24 | Wins | 13 Light Magenta |
| colBase!+29 | Losses | 12 Light Red |
| colBase!+34 | Average score | 14 Yellow |

**Champion line (row 26, col 10):**
> `Current champion player is` [name in Light Red] `, with a mean score of` [avg in Light Magenta]

---

### 16. Victory — Congratulations Panel

**Where:** `LVictory` subroutine, ~lines 1286–1309.  
**Bounding box:** (50,150)–(590,400).

| Component | Coords | Color |
|-----------|--------|-------|
| Panel fill | (50,150)–(590,400) | 3 Cyan BF |
| Panel border | (48,148)–(592,402) | 14 Yellow B |

**Text content:**

| Row | Col | Text | Color |
|-----|-----|------|-------|
| 2 | 25 | `C O N G R A T U L A T I O N S ! ! !` | 13 Light Magenta |
| 4 | 22 | `You have successfully ` | 15 White |
| 4 | — | `CRASHED ` | 12 Light Red |
| 4 | — | `the network.` | 15 White |
| 6 | 18 | `This victory increases your score by 2000 points.` | 10 Light Green |
| 8 | 29 | `Evil Al ` | 2 Dark Green |
| 8 | — | `is not happy.` | 14 Yellow |

**Al figure** drawn at drawX!=300, drawY!=330 (see element 3), inside the panel.

---

### 17. Victory — Network Crash Diagram

**Where:** `LVictory`, ~lines 1314–1362; drawn on top of the congratulations panel.  
**Approximate canvas area:** x 80–580, y 170–300.  All drawn in color 0 (Black) and 3 (Cyan).

| Sub-element | Description | Coords |
|-------------|-------------|--------|
| Crash rings | 3 concentric circles r=3/5/8 at (299,338) | inside panel |
| Antenna symbol | Triangle/A shape with crossbar | (80,170)–(140,290) |
| Node A | Box + horizontal divider + cyan left/right highlights | (150,170)–(195,290) |
| Node B | Box + horizontal divider + cyan left/right highlights | (210,170)–(255,290) |
| Node C | Box + higher divider + cyan top/bottom highlights | (270,170)–(315,290) |
| Node D | Box outline only | (330,170)–(375,290) |
| L-shaped element | Vertical line + 2 horizontal stubs + dot | (390,170)–(435,290) |
| Node E | Box + horizontal divider + cyan right highlight | (455,170)–(500,290) |
| Post with dot A | Vertical line + small box at bottom | x=527, y=170–290 |
| Post with dot B | Vertical line + small box at bottom | x=550, y=170–290 |

**Visual description:** A schematic network diagram showing the LAN infrastructure
collapsing — computer nodes connected to an antenna, drawn in black lines on the cyan
panel background.

---

### 18. Loss — SKUA Workstation Figure

**Where:** `LLossScreen`, ~lines 1395–1416.  
**Canvas:** SCREEN 12, CLS 0 (black background), then cyan (3) BF fill.  
**Bounding box:** approximately (120,20)–(520,420) — a large desktop workstation.

This is a much larger computer figure than the in-game icons — it depicts the player's
own machine (SKUA), drawn as a full desktop system with:

| Component | Coords | Color |
|-----------|--------|-------|
| Outer case outline | (120,300)–(520,420) | 0 Black B |
| Case fill | (121,301)–(519,419) | 7 Gray BF |
| Screen border | (140,20)–(500,260) | 0 Black B |
| Screen fill | (141,21)–(499,259) | 7 Gray BF |
| Screen-to-body strip | (271,261)–(369,299) | 7 Gray BF |
| Strip border | (270,260)–(370,300) | 0 Black B |
| Display area (monitor) | (160,40)–(480,230) | 0 Black BF |
| Lower body | (280,310)–(440,410) | 0 Black BF |
| Keyboard | (282,312)–(438,408) | 8 Dark Gray BF |
| Drive slot | (300,330)–(410,333) | 0 Black BF |
| Separator 1 | (280,346)–(440,347) | 0 Black B |
| Button area | (330,360)–(380,363) | 0 Black BF |
| Separator 2 | (280,376)–(440,377) | 0 Black B |
| Green LED (main) | (394,385)–(398,388) | 10 Light Green BF |
| Left detail box | (150,340)–(210,365) | 0 Black B |
| Right detail 1 | (460,237)–(480,253) | 0 Black BF |
| Right LED | (450,249)–(454,252) | 10 Light Green BF |
| Left upper detail | (160,237)–(190,250) | 0 Black B |
| Right detail 2 | (480,357)–(500,370) | 0 Black BF |
| Right detail border | (470,350)–(510,377) | 0 Black B |
| Right LED 2 | (474,367)–(477,370) | 10 Light Green BF |

**Text on screen (color 7, Gray):**

| Row | Col | Text |
|-----|-----|------|
| 4 | 23 | `Hi!  My name is SKUA` |
| 6 | 23 | `> format c:` |
| 7 | 23 | `Oh, no......` |
| 9 | 23 | `My mind is going.....` |
| 11 | 23 | `I can feel it......` |
| 13 | 23 | `rrrrgh!!!` |

---

### 19. Loss — Bullseye Target

**Where:** `LTargetXhair` subroutine (~lines 1368–1379); called from `LLossScreen`
with `circR!=12` (Light Red) or `circR!=14` (Yellow).  
**Center:** (320, 240) — screen center.

| Ring / line | Radius or extent | Color |
|-------------|-----------------|-------|
| Outer ring A | 220 | `INT(circR!)` |
| Outer ring B | 221 | `INT(circR!)` |
| Middle ring A | 120 | `INT(circR!)` |
| Middle ring B | 121 | `INT(circR!)` |
| Inner ring A | 40 | `INT(circR!)` |
| Inner ring B | 41 | `INT(circR!)` |
| Vertical crosshair | (320,20)–(320,460) | `INT(circR!)` |
| Horizontal crosshair | (100,240)–(540,240) | `INT(circR!)` |

**Visual description:** A large classic target / bullseye with three double-line
rings (each pair 1 px apart to thicken the ring) and a full-screen crosshair,
drawn at screen center.  Color is either Light Red (during the flash cycle) or
Yellow (final state before the color-flash sequence).

---

## Extractor Tool Notes

1. **Coordinate system:** All coordinates are absolute SCREEN 12 pixels except for
   elements 3, 5–9 which are relative to `(drawX!, drawY!)`.  The extractor should
   accept an origin offset to stamp position-independent elements.

2. **PAINT / flood-fill:** Several elements use `PAINT (x,y), fill, border` to fill
   bounded regions.  The extractor needs a 4-connected flood-fill that stops at any
   pixel matching `border_color`.  PAINT is always applied after the boundary is drawn.

3. **Random-valued elements:** Items 8 (FORMAT C: green scan heights) and 9 (PRINTER
   JAM paper heights and chaos positions) involve `RND`.  Render with representative
   fixed values as noted in each entry.

4. **Output format recommendation:** SVG is preferred for elements composed of lines
   and circles (items 2–9, 17–19).  PNG at 2× scale (1280 × 960) is acceptable for
   the full-screen composite views (items 10, 14, 15, 16).

5. **Color mapping:** Use the canonical EGA RGB triplets (see `C_REIMPL_API.md`,
   Notes for Implementors §5) to convert color indices to RGB.
