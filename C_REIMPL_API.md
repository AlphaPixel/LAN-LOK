# LAN-LOK C Re-implementation API

## Summary

LAN-LOK uses a small set of QuickBASIC capabilities that have no direct equivalent in
standard C. A C re-implementation needs a thin platform-abstraction library — `ll_` —
that wraps a graphics/audio back-end (SDL2 is the natural choice) and exposes the same
semantics the original BASIC relied on.

### What standard C already covers

- Arithmetic, loops, conditionals, functions — direct translation
- Integer and float math (`<math.h>`)
- String operations (with the caveat that BASIC strings are 1-indexed, not 0-indexed)
- `rand()` / `srand()` (with a thin wrapper for QB `RND` semantics — see below)

### What the `ll_` library must provide

| Area | QB construct | Why standard C lacks it |
|------|-------------|------------------------|
| Graphics | `SCREEN 12`, `LINE`, `CIRCLE`, `PAINT`, `PSET` | No standard 2-D graphics |
| Text-on-graphics | `LOCATE`, `PRINT`, `COLOR`, `TAB` | ANSI terminal has no pixel canvas |
| Audio | `SOUND freq, dur` | No standard blocking beeper |
| Input | `INKEY$` | No standard non-blocking keystroke poll |
| Timing | `TIMER`, `_DELAY` | `clock()` resolution is implementation-defined; `_DELAY` has no portable equivalent |
| File I/O | QB `OPEN / INPUT# / PRINT#` | POSIX `fopen` covers it structurally, but QB uses 1-based file numbers and its own float-text format |
| String utilities | `MID$`, `LEFT$` | C strings are 0-indexed; these are 1-indexed |

### Display model

QB `SCREEN 12` = 640 x 480 pixels, 16-color EGA palette, text grid 80 columns x 30 rows
(each cell 8 x 16 px). `LOCATE row, col` positions the text cursor (1-based). `COLOR fg`
sets foreground; background is always black in this game. `PRINT` writes at the cursor and
advances it. Graphics (`LINE`, `CIRCLE`, `PAINT`, `PSET`) draw directly on the pixel canvas;
text and graphics share the same surface.

### Audio model

`SOUND freq, dur` is **blocking**: it plays a square wave at `freq` Hz for `dur` timer
ticks (1 tick = 1/18.2 second ≈ 0.05495 s) and does not return until playback finishes.
A C implementation should emulate this blocking behaviour (or document clearly if it
relaxes it).

### Timing model

`TIMER` returns elapsed seconds since midnight as a single-precision float. `_DELAY sec`
blocks for `sec` wall-clock seconds with sufficient precision for human-perceptible delays
(the shortest in the game is ~0.066 s).

### RNG model

QB `RND(1)` returns a uniform float in [0, 1). QB `RANDOMIZE TIMER` seeds the generator.
The game calls `RND(1)` (with argument 1 = "advance and return next value"). A wrapper
around the platform RNG is sufficient.

---

## Constants and Enumerations

```c
/*
 * EGA 16-color palette indices.
 * These are the color argument values accepted by ll_color(), ll_line(),
 * ll_circle(), ll_paint(), and ll_pset().
 */
#define LL_BLACK          0
#define LL_DARK_BLUE      1
#define LL_DARK_GREEN     2
#define LL_CYAN           3
#define LL_DARK_RED       4
#define LL_DARK_MAGENTA   5
#define LL_BROWN          6
#define LL_LIGHT_GRAY     7
#define LL_DARK_GRAY      8
#define LL_LIGHT_BLUE     9
#define LL_LIGHT_GREEN   10
#define LL_LIGHT_CYAN    11
#define LL_LIGHT_RED     12
#define LL_LIGHT_MAGENTA 13
#define LL_YELLOW        14
#define LL_WHITE         15

/*
 * LINE drawing mode -- mirrors QB's B / BF suffix.
 *   LL_LINE_PLAIN : draw a line segment between (x1,y1) and (x2,y2)
 *   LL_LINE_B     : draw a box outline (rectangle) with those corners
 *   LL_LINE_BF    : draw a filled box (rectangle) with those corners
 */
typedef enum {
    LL_LINE_PLAIN = 0,
    LL_LINE_B     = 1,
    LL_LINE_BF    = 2
} LLLineMode;

/*
 * Sentinel value for ll_circle() start_rad / end_rad to request a full circle.
 * QB omits the start/end angle arguments for a full circle; use LL_CIRCLE_FULL
 * for both parameters to get the same effect.
 * Requires <math.h> (NAN).
 */
#define LL_CIRCLE_FULL  (NAN)

/*
 * Screen dimensions for QB SCREEN 12.
 */
#define LL_SCREEN_W  640
#define LL_SCREEN_H  480
#define LL_TEXT_COLS  80
#define LL_TEXT_ROWS  30
```

---

## Function Prototypes

### System / Lifecycle

```c
/*
 * ll_init -- Initialize the display, audio, and input subsystems.
 * Must be called before any other ll_* function.
 * Returns 0 on success, non-zero on failure.
 * Equivalent to: program startup + QB SCREEN 12 initial mode set.
 */
int ll_init(void);

/*
 * ll_quit -- Tear down all subsystems and release resources.
 * Call once at normal program exit.
 */
void ll_quit(void);

/*
 * ll_end -- Terminate the program immediately (QB END statement).
 * May flush file buffers and call ll_quit() before exiting.
 * Does not return.
 */
void ll_end(void);

/*
 * ll_screen -- Re-initialize the display in the given QB screen mode.
 * In this game only mode 12 (640x480 16-color) is used.
 * Calling ll_screen(12) while already in mode 12 clears the screen --
 * the game uses this intentionally as a flash/clear effect.
 */
void ll_screen(int mode);

/*
 * ll_cls -- Clear the screen to the given color index (usually LL_BLACK = 0).
 * QB: CLS 0
 */
void ll_cls(int color);
```

### Time and RNG

```c
/*
 * ll_timer -- Return elapsed seconds since midnight as a single-precision float.
 * Equivalent to QB TIMER.
 * Precision must be sufficient to measure sub-second intervals (~10 ms or better).
 */
float ll_timer(void);

/*
 * ll_delay -- Block for the specified number of wall-clock seconds.
 * Equivalent to QB64 _DELAY.
 * Used throughout the game for animation pauses (shortest: ~0.066 s).
 */
void ll_delay(double seconds);

/*
 * ll_randomize -- Seed the RNG from the current time.
 * Equivalent to QB RANDOMIZE TIMER.
 * Call once at startup (game calls it during ENTRY initialization).
 */
void ll_randomize(void);

/*
 * ll_rnd -- Return a uniform pseudo-random float in [0.0, 1.0).
 * Equivalent to QB RND(1) (advance generator and return next value).
 */
float ll_rnd(void);
```

### Text Output

```c
/*
 * ll_color -- Set the foreground color for subsequent PRINT calls.
 * Equivalent to QB COLOR fg  (one-argument form only -- game never sets background).
 * color must be an EGA palette index 0-15.
 */
void ll_color(int fg);

/*
 * ll_locate -- Move the text cursor to the given 1-based (row, col) position.
 * Equivalent to QB LOCATE row, col  (two-argument form only).
 * row in [1, LL_TEXT_ROWS], col in [1, LL_TEXT_COLS].
 */
void ll_locate(int row, int col);

/*
 * ll_tab -- Move the text cursor to the given 1-based column on the current row.
 * Equivalent to QB TAB(col) used inside a PRINT statement.
 */
void ll_tab(int col);

/*
 * ll_print -- Print a string followed by a newline, advancing the text cursor.
 * Equivalent to QB PRINT "s"  (with implicit newline).
 */
void ll_print(const char *s);

/*
 * ll_print_semi -- Print a string WITHOUT a trailing newline.
 * Equivalent to QB PRINT "s";  (semicolon suppresses newline/advance).
 */
void ll_print_semi(const char *s);

/*
 * ll_print_float -- Print a float value followed by a newline.
 * Equivalent to QB PRINT v  where v is a single-precision float.
 * QB formats: leading space for positive, '-' for negative, trailing space.
 */
void ll_print_float(float v);

/*
 * ll_print_float_semi -- Print a float value WITHOUT a trailing newline.
 * Equivalent to QB PRINT v;
 */
void ll_print_float_semi(float v);

/*
 * ll_print_int -- Print an integer value followed by a newline.
 * Equivalent to QB PRINT v%  where v% is an integer.
 */
void ll_print_int(int v);

/*
 * ll_print_int_semi -- Print an integer value WITHOUT a trailing newline.
 * Equivalent to QB PRINT v%;
 */
void ll_print_int_semi(int v);
```

### Graphics Primitives

```c
/*
 * ll_line -- Draw a line, box outline, or filled box.
 * Equivalent to QB LINE (x1,y1)-(x2,y2), color [, mode]
 *   mode = LL_LINE_PLAIN : line segment
 *   mode = LL_LINE_B     : box outline
 *   mode = LL_LINE_BF    : filled box (solid rectangle)
 * Coordinates are pixel positions in [0, LL_SCREEN_W-1] x [0, LL_SCREEN_H-1].
 * color is an EGA palette index 0-15.
 */
void ll_line(int x1, int y1, int x2, int y2, int color, LLLineMode mode);

/*
 * ll_circle -- Draw a circle or arc.
 * Equivalent to QB CIRCLE (cx,cy), r, color [, start_rad, end_rad]
 *   cx, cy    : center in pixels
 *   r         : radius in pixels (float to match QB's FP argument)
 *   color     : EGA palette index 0-15
 *   start_rad : arc start angle in radians; pass LL_CIRCLE_FULL for a full circle
 *   end_rad   : arc end angle in radians;   pass LL_CIRCLE_FULL for a full circle
 * When both start_rad and end_rad are LL_CIRCLE_FULL, draws a complete circle.
 * Arc angles follow QB convention: 0 = 3 o'clock, increasing counterclockwise.
 */
void ll_circle(int cx, int cy, float r, int color, float start_rad, float end_rad);

/*
 * ll_paint -- Flood-fill a bounded region.
 * Equivalent to QB PAINT (x, y), fill_color, border_color
 *   x, y         : seed pixel coordinates (interior of the region to fill)
 *   fill_color   : EGA palette index to fill with
 *   border_color : EGA palette index that marks the boundary to stop at
 * Uses a 4-connected (cardinal-direction) flood-fill algorithm.
 */
void ll_paint(int x, int y, int fill_color, int border_color);

/*
 * ll_pset -- Set a single pixel to the given color.
 * Equivalent to QB PSET (x, y), color
 */
void ll_pset(int x, int y, int color);
```

### Sound

```c
/*
 * ll_sound -- Play a square-wave beep and block until it finishes.
 * Equivalent to QB SOUND freq, duration
 *   freq_hz        : frequency in Hz (typically 100-3000 in this game)
 *   duration_ticks : duration in QB timer ticks (1 tick = 1/18.2 sec ~= 0.05495 s)
 * This call MUST block for the specified duration before returning, because
 * the game uses SOUND as a timing mechanism (e.g. SOUND 100, 12 ~ 0.66 s pause).
 * A freq_hz of 0 (or <= 37) should produce silence for the specified duration.
 */
void ll_sound(float freq_hz, float duration_ticks);
```

### Keyboard Input

```c
/*
 * ll_inkey -- Poll the keyboard without blocking.
 * Equivalent to QB INKEY$
 * Return value conventions (matching QB):
 *   ""        (empty string / NULL)   : no key available
 *   1-byte string                     : regular ASCII key (e.g. "\x1b" = ESC)
 *   2-byte string "\x00" + scan_code  : extended/special key (arrow keys, F-keys, etc.)
 * The returned pointer is valid until the next call to ll_inkey().
 * The caller must NOT free it.
 * Returns NULL or "" (implementation may choose) when no key is pending.
 */
const char *ll_inkey(void);
```

### File I/O

*The game uses QB sequential file I/O with 1-based file numbers and a simple
float-per-line / string-per-line format for the player history file (`players`).*

```c
/*
 * ll_open_input -- Open a file for reading (QB OPEN path FOR INPUT AS #filenum).
 * filenum : 1-based file number (1-8 typical in QB; game uses #1)
 * Returns 0 on success, a QB-compatible error code on failure
 * (e.g. 53 = File not found, matching QB ERR value for ON ERROR GOTO handling).
 */
int ll_open_input(const char *path, int filenum);

/*
 * ll_open_output -- Open a file for writing, truncating if it exists
 * (QB OPEN path FOR OUTPUT AS #filenum).
 * Returns 0 on success, non-zero on failure.
 */
int ll_open_output(const char *path, int filenum);

/*
 * ll_close -- Close a previously opened file (QB CLOSE #filenum).
 * Flushes any buffered output.
 */
void ll_close(int filenum);

/*
 * ll_eof -- Return non-zero if the file position is at end-of-file (QB EOF(filenum)).
 */
int ll_eof(int filenum);

/*
 * ll_input_float -- Read one float value from a sequential input file (QB INPUT #n, var).
 * Returns 0 on success, non-zero on read error or EOF.
 */
int ll_input_float(int filenum, float *val);

/*
 * ll_input_string -- Read one string value from a sequential input file (QB INPUT #n, s$).
 * The string is read up to the next comma or newline (QB INPUT# semantics).
 * buf     : destination buffer
 * maxlen  : maximum bytes to write (including NUL terminator)
 * Returns 0 on success, non-zero on read error or EOF.
 */
int ll_input_string(int filenum, char *buf, int maxlen);

/*
 * ll_print_file_float -- Write a float to an output file followed by a newline
 * (QB PRINT #n, v).
 * Format must round-trip cleanly through ll_input_float().
 */
void ll_print_file_float(int filenum, float val);

/*
 * ll_print_file_string -- Write a string to an output file followed by a newline
 * (QB PRINT #n, s$).
 */
void ll_print_file_string(int filenum, const char *s);
```

### String Utilities

*QB strings are 1-indexed. These wrappers translate to 0-indexed C char arrays.*

```c
/*
 * ll_mid -- Extract a substring (QB MID$(src, start, len), 1-indexed).
 *   src     : source string (NUL-terminated)
 *   start   : 1-based start position (1 = first character)
 *   len     : number of characters to extract; if negative or beyond end, clamps
 *   out     : destination buffer (NUL-terminated on return)
 *   out_max : size of out buffer including NUL terminator
 */
void ll_mid(const char *src, int start, int len, char *out, int out_max);

/*
 * ll_left -- Extract the leftmost n characters (QB LEFT$(src, n)).
 *   src     : source string (NUL-terminated)
 *   n       : number of characters (clamped to string length)
 *   out     : destination buffer
 *   out_max : size of out buffer including NUL terminator
 */
void ll_left(const char *src, int n, char *out, int out_max);

/*
 * ll_rtrim -- Return a pointer into src with trailing spaces removed
 * (QB RTRIM$).  The returned string is stored in out (NUL-terminated).
 */
void ll_rtrim(const char *src, char *out, int out_max);

/*
 * ll_str_float -- Convert a float to its QB BASIC string representation
 * (QB STR$(v) -- leading space for positives, '-' for negatives).
 * Result is written into out (NUL-terminated, out_max bytes).
 */
void ll_str_float(float v, char *out, int out_max);

/*
 * ll_val -- Convert a string to a float (QB VAL(s$)).
 * Parses leading whitespace, optional sign, digits, and decimal point.
 * Returns 0.0 on parse failure (matching QB behaviour).
 */
float ll_val(const char *s);

/*
 * ll_input_line -- Read a line of user input from the keyboard into buf
 * (QB INPUT s$ / LINE INPUT s$  -- blocking, echoes characters, ends on Enter).
 * Used for player name entry in Lb786.
 * maxlen : maximum characters accepted (not counting NUL terminator).
 */
void ll_input_line(char *buf, int maxlen);
```

---

## Notes for Implementors

1. **Back-end recommendation:** SDL2 satisfies all requirements -- pixel blitting
   (`ll_line`, `ll_pset`), TTF or bitmap font rendering (`ll_print`), SDL_mixer or
   platform beeper for `ll_sound`, SDL_GetTicks for `ll_timer`, SDL_Delay for
   `ll_delay`, and SDL_PollEvent for `ll_inkey`.

2. **ll_sound blocking:** The game treats SOUND as a timer. If the implementation
   uses a background audio thread, `ll_sound` must still block the calling thread
   for `duration_ticks / 18.2` seconds.

3. **Text cursor vs. graphics:** In QB SCREEN 12 the text cursor lives in the same
   pixel surface as the graphics. `ll_locate` + `ll_print` must composite text
   glyphs directly onto the pixel canvas at the correct pixel offset
   (row-1)*16 px vertical, (col-1)*8 px horizontal).

4. **ll_screen(12) as clear:** The game calls `SCREEN 12` mid-run to flash/clear
   the display. `ll_screen` must clear the entire pixel canvas and reset the text
   cursor to (1,1) when called with mode 12, even if the display is already in that mode.

5. **EGA palette:** Use the canonical EGA RGB triplets for the 16 color indices.
   The exact values are: 0=(0,0,0), 1=(0,0,170), 2=(0,170,0), 3=(0,170,170),
   4=(170,0,0), 5=(170,0,170), 6=(170,85,0), 7=(170,170,170),
   8=(85,85,85), 9=(85,85,255), 10=(85,255,85), 11=(85,255,255),
   12=(255,85,85), 13=(255,85,255), 14=(255,255,85), 15=(255,255,255).

6. **CIRCLE aspect ratio:** QB SCREEN 12 has square pixels (640x480 on a 4:3 monitor
   with appropriate pixel clock). No aspect-ratio correction is needed for `ll_circle`.

7. **PAINT algorithm:** QB PAINT is 4-connected flood fill stopping at any pixel
   whose color equals `border_color`. The seed pixel must be interior to the
   boundary; placing the seed on the boundary produces no fill.

8. **File format for `players`:** The game writes one float per line per stat field,
   using QB's default PRINT# float representation. A plain `fprintf(fp, "%g\n", val)`
   with matching `fscanf` is the simplest compatible implementation.
