#!/usr/bin/env python3
"""
LAN-LOK Graphics Extractor
Renders named graphical elements from lanlokre.bas to SVG files,
using the original QB SCREEN 12 pixel coordinates as SVG coordinates.

Usage:
  python tools/extract_graphics.py --list
  python tools/extract_graphics.py <element_name> [options]

Options:
  --out FILE   Output SVG file (default: <element_name>.svg)
  --dx N       drawX origin for position-independent elements (default: 5)
  --dy N       drawY origin for position-independent elements (default: 5)
  --margin N   Padding around tight-bounding-box elements (default: 5)

QB SCREEN 12 canvas: 640 x 480 pixels, EGA 16-colour palette.
Text cells: 8 px wide x 16 px tall (80 cols x 30 rows).
"""

import argparse
import collections
import math
import os
import sys

# ---------------------------------------------------------------------------
# EGA 16-colour palette  (index -> (R, G, B))
# ---------------------------------------------------------------------------

_EGA = [
    (0,   0,   0),    #  0 Black
    (0,   0,   170),  #  1 Dark Blue
    (0,   170, 0),    #  2 Dark Green
    (0,   170, 170),  #  3 Cyan
    (170, 0,   0),    #  4 Dark Red
    (170, 0,   170),  #  5 Dark Magenta
    (170, 85,  0),    #  6 Brown
    (170, 170, 170),  #  7 Light Gray
    (85,  85,  85),   #  8 Dark Gray
    (85,  85,  255),  #  9 Light Blue
    (85,  255, 85),   # 10 Light Green
    (85,  255, 255),  # 11 Light Cyan
    (255, 85,  85),   # 12 Light Red
    (255, 85,  255),  # 13 Light Magenta
    (255, 255, 85),   # 14 Yellow
    (255, 255, 255),  # 15 White
]

def _rgb(c):
    r, g, b = _EGA[int(c) & 15]
    return f"#{r:02x}{g:02x}{b:02x}"

# ---------------------------------------------------------------------------
# QB Canvas  -- records drawing operations and renders to SVG
# ---------------------------------------------------------------------------

class QBCanvas:
    """
    Emulates QB SCREEN 12 (640x480, 16-colour EGA).

    LINE, CIRCLE, and PSET are emitted directly as SVG primitives and also
    painted into a pixel buffer so that PAINT (flood-fill) works correctly.
    PAINT runs against the buffer and emits SVG horizontal-span <rect>s.
    Text is emitted as SVG <text> elements using monospace 8x16 cells.
    """

    W = 640
    H = 480

    def __init__(self, bg=0):
        self._bg = int(bg)
        self._buf = bytearray([self._bg] * (self.W * self.H))
        self._svg  = []   # SVG element strings
        self._text = []   # (row, col, s, color) for PNG text rendering

    # -- Buffer helpers ------------------------------------------------------

    def _get(self, x, y):
        x, y = int(x), int(y)
        if 0 <= x < self.W and 0 <= y < self.H:
            return self._buf[y * self.W + x]
        return -1

    def _set(self, x, y, c):
        x, y = int(x), int(y)
        if 0 <= x < self.W and 0 <= y < self.H:
            self._buf[y * self.W + x] = c

    def _hline_buf(self, y, x0, x1, c):
        y = int(y)
        x0, x1 = max(0, int(x0)), min(self.W - 1, int(x1))
        if 0 <= y < self.H and x0 <= x1:
            off = y * self.W
            self._buf[off + x0: off + x1 + 1] = bytes([c] * (x1 - x0 + 1))

    def _bres(self, x1, y1, x2, y2, c):
        dx, dy = abs(x2 - x1), abs(y2 - y1)
        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        err = dx - dy
        while True:
            self._set(x1, y1, c)
            if x1 == x2 and y1 == y2:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy; x1 += sx
            if e2 < dx:
                err += dx; y1 += sy

    # -- Drawing primitives --------------------------------------------------

    def cls(self, color=0):
        self._bg = int(color)
        self._buf = bytearray([self._bg] * (self.W * self.H))
        self._svg.clear()

    def line(self, x1, y1, x2, y2, color, mode=''):
        x1, y1, x2, y2, color = int(x1), int(y1), int(x2), int(y2), int(color)
        c = _rgb(color)
        mode = mode.upper()

        if mode == 'BF':
            lx, rx = min(x1, x2), max(x1, x2)
            ty, by = min(y1, y2), max(y1, y2)
            w, h = rx - lx + 1, by - ty + 1
            self._svg.append(
                f'<rect x="{lx}" y="{ty}" width="{w}" height="{h}" fill="{c}"/>')
            for y in range(ty, by + 1):
                self._hline_buf(y, lx, rx, color)

        elif mode == 'B':
            # Emit as four 1-px-thick filled rects (not a stroked-rect path).
            # This places every edge pixel at an exact integer SVG coordinate so
            # subsequent axis-aligned overdraw operations (e.g. cyan "erase" lines)
            # cover exactly the same pixels with no sub-pixel stroke ambiguity.
            lx, rx = min(x1, x2), max(x1, x2)
            ty, by = min(y1, y2), max(y1, y2)
            w, h = rx - lx + 1, by - ty + 1
            self._svg.append(f'<rect x="{lx}" y="{ty}" width="{w}" height="1" fill="{c}"/>')  # top
            self._svg.append(f'<rect x="{lx}" y="{by}" width="{w}" height="1" fill="{c}"/>')  # bottom
            if h > 2:
                self._svg.append(f'<rect x="{lx}" y="{ty+1}" width="1" height="{h-2}" fill="{c}"/>')  # left
                self._svg.append(f'<rect x="{rx}" y="{ty+1}" width="1" height="{h-2}" fill="{c}"/>')  # right
            self._hline_buf(ty, lx, rx, color)
            self._hline_buf(by, lx, rx, color)
            for y in range(ty + 1, by):
                self._set(lx, y, color); self._set(rx, y, color)

        elif x1 == x2:
            # Vertical axis-aligned line: 1-px-wide filled rect for pixel-exact rendering.
            ty, by = min(y1, y2), max(y1, y2)
            h = by - ty + 1
            self._svg.append(f'<rect x="{x1}" y="{ty}" width="1" height="{h}" fill="{c}"/>')
            for y in range(ty, by + 1):
                self._set(x1, y, color)

        elif y1 == y2:
            # Horizontal axis-aligned line: 1-px-tall filled rect for pixel-exact rendering.
            lx, rx = min(x1, x2), max(x1, x2)
            w = rx - lx + 1
            self._svg.append(f'<rect x="{lx}" y="{y1}" width="{w}" height="1" fill="{c}"/>')
            self._hline_buf(y1, lx, rx, color)

        else:
            # Diagonal line: use SVG <line> (no axis-aligned overdraw concern).
            self._svg.append(
                f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"'
                f' stroke="{c}" stroke-width="1" stroke-linecap="square"/>')
            self._bres(x1, y1, x2, y2, color)

    def circle(self, cx, cy, r, color, start_rad=None, end_rad=None, aspect=1.0):
        cx, cy, r = int(cx), int(cy), float(r)
        color = int(color)
        c = _rgb(color)

        if start_rad is None and end_rad is None:
            if abs(aspect - 1.0) < 1e-6:
                self._svg.append(
                    f'<circle cx="{cx}" cy="{cy}" r="{r:.1f}"'
                    f' fill="none" stroke="{c}" stroke-width="1"/>')
                self._circle_buf(cx, cy, r, color)
            else:
                # Ellipse: aspect >= 1 -> rx=r/aspect, ry=r ; aspect < 1 -> rx=r, ry=r*aspect
                if aspect >= 1.0:
                    erx, ery = r / aspect, r
                else:
                    erx, ery = r, r * aspect
                self._svg.append(
                    f'<ellipse cx="{cx}" cy="{cy}" rx="{erx:.1f}" ry="{ery:.1f}"'
                    f' fill="none" stroke="{c}" stroke-width="1"/>')
                self._ellipse_buf(cx, cy, erx, ery, color)
        else:
            sr = float(start_rad) if start_rad is not None else 0.0
            er = float(end_rad)   if end_rad   is not None else math.tau
            # QB arc: CCW in math convention (y-up) = CCW on screen (y-down) = SVG sweep=0
            span = (er - sr) if er >= sr else (math.tau - (sr - er))
            large = 1 if span > math.pi else 0
            x1s = cx + r * math.cos(sr);  y1s = cy - r * math.sin(sr)
            x2s = cx + r * math.cos(er);  y2s = cy - r * math.sin(er)
            self._svg.append(
                f'<path d="M {x1s:.1f},{y1s:.1f} A {r:.1f},{r:.1f} 0 {large},0'
                f' {x2s:.1f},{y2s:.1f}" fill="none" stroke="{c}" stroke-width="1"/>')
            # Also rasterize arc to pixel buffer so it appears in PNG output
            self._arc_buf(cx, cy, r, color, sr, er)

    def _circle_buf(self, cx, cy, r, c):
        x, y, err = int(r), 0, 0
        while x >= y:
            for px, py in [
                (cx+x, cy+y), (cx-x, cy+y), (cx+x, cy-y), (cx-x, cy-y),
                (cx+y, cy+x), (cx-y, cy+x), (cx+y, cy-x), (cx-y, cy-x),
            ]:
                self._set(px, py, c)
            y += 1
            if err <= 0: err += 2 * y + 1
            if err > 0:  x -= 1; err -= 2 * x + 1

    def _ellipse_buf(self, cx, cy, rx, ry, color):
        """Rasterize axis-aligned ellipse outline to the pixel buffer (Bresenham midpoint)."""
        cx, cy = int(cx), int(cy)
        rx2, ry2 = rx * rx, ry * ry

        def _p4(bx, by):
            self._set(cx + bx, cy + by, color); self._set(cx - bx, cy + by, color)
            self._set(cx + bx, cy - by, color); self._set(cx - bx, cy - by, color)

        x, y = 0, int(ry)
        dx, dy = 2.0 * ry2 * x, 2.0 * rx2 * y
        # Region 1: while slope magnitude < 1
        d1 = ry2 - rx2 * int(ry) + 0.25 * rx2
        while dx < dy:
            _p4(x, y)
            x += 1; dx += 2.0 * ry2
            if d1 < 0:
                d1 += dx + ry2
            else:
                y -= 1; dy -= 2.0 * rx2; d1 += dx - dy + ry2
        # Region 2: while y >= 0
        d2 = ry2 * (x + 0.5) ** 2 + rx2 * (y - 1) ** 2 - rx2 * ry2
        while y >= 0:
            _p4(x, y)
            y -= 1; dy -= 2.0 * rx2
            if d2 > 0:
                d2 += rx2 - dy
            else:
                x += 1; dx += 2.0 * ry2; d2 += dx - dy + rx2

    def _arc_buf(self, cx, cy, r, color, start_rad, end_rad):
        """Rasterize arc pixels to the buffer (midpoint algorithm, angle-filtered)."""
        tau = math.tau
        sr = start_rad % tau
        er = end_rad   % tau
        ir = int(r + 0.5)

        def _in(bx, by):
            a = math.atan2(-(by - cy), bx - cx) % tau
            return (sr <= a <= er) if sr <= er else (a >= sr or a <= er)

        x, y, err = ir, 0, 0
        while x >= y:
            for bx, by in [(cx+x,cy+y),(cx-x,cy+y),(cx+x,cy-y),(cx-x,cy-y),
                           (cx+y,cy+x),(cx-y,cy+x),(cx+y,cy-x),(cx-y,cy-x)]:
                if _in(bx, by):
                    self._set(bx, by, color)
            y += 1
            if err <= 0: err += 2*y+1
            if err > 0:  x -= 1; err -= 2*x+1

    def fill_polygon(self, vertices, color):
        """
        Scanline-rasterize a polygon into both the pixel buffer and SVG.
        Use this instead of drawing an outline then calling PAINT when the
        boundary contains thin diagonals that PAINT can seep through.
        vertices: list of (x, y) tuples in any winding order.
        """
        if not vertices:
            return
        ys  = [int(v[1]) for v in vertices]
        y_min, y_max = min(ys), max(ys)
        n   = len(vertices)
        fc  = _rgb(color)

        for y in range(y_min, y_max + 1):
            xs = []
            for i in range(n):
                ax, ay = float(vertices[i][0]),      float(vertices[i][1])
                bx, by = float(vertices[(i+1)%n][0]), float(vertices[(i+1)%n][1])
                lo, hi = (ay, by) if ay <= by else (by, ay)
                if lo <= y < hi:         # half-open: avoids double-counting shared vertices
                    t = (y - ay) / (by - ay)
                    xs.append(ax + t * (bx - ax))
            # Bottommost row: include any vertex sitting exactly on y_max
            if y == y_max:
                for vx2, vy2 in vertices:
                    if int(vy2) == y_max:
                        xs.append(float(vx2))
            if len(xs) >= 2:
                lx = int(min(xs) + 0.5)
                rx = int(max(xs) + 0.5)
                if rx >= lx:
                    self._hline_buf(y, lx, rx, color)
                    self._svg.append(
                        f'<rect x="{lx}" y="{y}" width="{rx-lx+1}" height="1" fill="{fc}"/>')

    def pset(self, x, y, color):
        x, y, color = int(x), int(y), int(color)
        self._svg.append(
            f'<rect x="{x}" y="{y}" width="1" height="1" fill="{_rgb(color)}"/>')
        self._set(x, y, color)

    def paint(self, x, y, fill_color, border_color):
        """
        QB PAINT: flood-fill from (x,y) with fill_color, stopping at border_color.

        Uses the standard correct scanline algorithm:
          1. From a seed pixel, extend left/right to the true span boundary and fill it.
          2. For each adjacent row, scan within the parent span for fillable entry points.
          3. Each entry point is extended to *its own* true boundary (not clamped to
             the parent span), so shapes that widen away from the seed are fully filled.

        Emits SVG horizontal-span <rect> elements for each filled run.
        """
        x, y, fill_color, border_color = int(x), int(y), int(fill_color), int(border_color)
        if not (0 <= x < self.W and 0 <= y < self.H):
            return
        seed_c = self._get(x, y)
        if seed_c == border_color or seed_c == fill_color:
            return

        W, H, buf, fc, bc = self.W, self.H, self._buf, fill_color, border_color
        filled_spans = []

        def _open(px, py):
            """True if pixel (px,py) is in-bounds and can be filled."""
            return 0 <= px < W and 0 <= py < H and buf[py * W + px] != bc and buf[py * W + px] != fc

        def _fill_span(ry, sx):
            """
            Extend from sx to the full boundary of the fillable run on row ry,
            fill every pixel in that run, record the span, and return (lx, rx).
            Returns None if sx is not fillable.
            """
            if not _open(sx, ry):
                return None
            lx = sx
            while lx > 0 and _open(lx - 1, ry):
                lx -= 1
            rx = sx
            while rx < W - 1 and _open(rx + 1, ry):
                rx += 1
            for i in range(lx, rx + 1):
                buf[ry * W + i] = fc
            filled_spans.append((lx, rx, ry))
            return (lx, rx)

        # Fill the seed span and prime the queue
        s = _fill_span(y, x)
        if s is None:
            return

        queue = collections.deque()
        queue.append((y - 1, s[0], s[1]))
        queue.append((y + 1, s[0], s[1]))

        while queue:
            ry, plx, prx = queue.popleft()
            if not (0 <= ry < H):
                continue
            # Scan the parent x-range for fillable entry points.
            # Each entry is extended to its own true boundary before filling,
            # so the fill correctly covers shapes wider than the parent span.
            sx = plx
            while sx <= prx:
                if _open(sx, ry):
                    s = _fill_span(ry, sx)
                    if s:
                        queue.append((ry - 1, s[0], s[1]))
                        queue.append((ry + 1, s[0], s[1]))
                        sx = s[1] + 1   # skip past the span we just filled
                else:
                    sx += 1

        fc_hex = _rgb(fill_color)
        for (x0, x1, ry) in filled_spans:
            w = x1 - x0 + 1
            self._svg.append(
                f'<rect x="{x0}" y="{ry}" width="{w}" height="1" fill="{fc_hex}"/>')

    def text_at(self, row, col, s, color=15):
        """
        Emit SVG <text> at QB LOCATE(row, col) position.
        Cell size: 8 x 16 px; baseline at row_top + 13 px.
        Also stores the item for PNG text rendering.
        """
        px = (col - 1) * 8
        py = (row - 1) * 16 + 13   # SVG uses baseline
        safe = (s.replace('&', '&amp;')
                 .replace('<', '&lt;')
                 .replace('>', '&gt;')
                 .replace('"', '&quot;'))
        self._svg.append(
            f'<text x="{px}" y="{py}" font-family="monospace" font-size="16"'
            f' fill="{_rgb(color)}">{safe}</text>')
        self._text.append((row, col, s, color))   # for PNG rendering

    # -- SVG output ----------------------------------------------------------

    def to_svg(self, vx=0, vy=0, vw=None, vh=None, title='LAN-LOK',
               transparent=False):
        """
        Render accumulated primitives to an SVG string.
        transparent=True: omit the canvas background <rect> so the SVG has no
        explicit fill behind drawn content (the viewer shows its own background).
        Note: explicit background-colour fills drawn by element functions (e.g.
        a full-canvas BF rect) are part of the element and are not suppressed.
        """
        vw = vw or self.W
        vh = vh or self.H
        bg = _rgb(self._bg)
        lines = [
            '<?xml version="1.0" encoding="UTF-8"?>',
            f'<svg xmlns="http://www.w3.org/2000/svg"'
            f' width="{vw}" height="{vh}"'
            f' viewBox="{vx} {vy} {vw} {vh}">',
            f'  <title>{title}</title>',
        ]
        if not transparent:
            lines.append(f'  <rect x="{vx}" y="{vy}" width="{vw}" height="{vh}" fill="{bg}"/>')
        for p in self._svg:
            lines.append('  ' + p)
        lines.append('</svg>')
        return '\n'.join(lines)

    # -- PNG output ----------------------------------------------------------

    @staticmethod
    def _load_font(size=14):
        """Return a Pillow font for PNG text rendering, falling back gracefully."""
        from PIL import ImageFont
        candidates = []
        if sys.platform == 'win32':
            import os
            fd = os.path.join(os.environ.get('WINDIR', r'C:\Windows'), 'Fonts')
            for n in ('cour.ttf', 'consola.ttf', 'lucon.ttf', 'courbd.ttf'):
                candidates.append(os.path.join(fd, n))
        elif sys.platform == 'darwin':
            candidates = ['/Library/Fonts/Courier New.ttf',
                          '/System/Library/Fonts/Monaco.ttf']
        else:
            import os
            for root in ('/usr/share/fonts', '/usr/local/share/fonts'):
                for dp, _, fns in os.walk(root):
                    for fn in fns:
                        if fn.endswith('.ttf') and ('mono' in fn.lower()
                                                     or 'courier' in fn.lower()):
                            candidates.append(os.path.join(dp, fn))
        for path in candidates:
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
        try:
            return ImageFont.load_default(size=size)
        except TypeError:
            return ImageFont.load_default()

    def to_png(self, vx=0, vy=0, vw=None, vh=None, transparent=False):
        """
        Render to PNG bytes via Pillow (pip install Pillow).

        Graphics are taken from the pixel buffer (exact raster match).
        Text (LOCATE/PRINT) is rendered using the best available monospace font.

        transparent=True: only pixels that are *edge-connected* background colour
        become alpha=0.  Enclosed regions painted with the background colour as an
        erasing technique (e.g. the collar clearing the face circle) remain opaque,
        avoiding false transparent holes inside the sprite.
        """
        try:
            from PIL import Image, ImageDraw
        except ImportError:
            raise RuntimeError(
                'PNG output requires Pillow.  Install it with:  pip install Pillow')

        vw = vw or self.W
        vh = vh or self.H
        bg_idx = self._bg
        buf = self._buf
        W, H = self.W, self.H

        # Always start RGBA so we can adjust alpha later
        r0, g0, b0 = _EGA[bg_idx & 15]
        img = Image.new('RGBA', (vw, vh), (r0, g0, b0, 255))
        pix = img.load()

        # Blit pixel buffer
        for py in range(vh):
            by = vy + py
            if not (0 <= by < H):
                continue
            row_off = by * W
            for px in range(vw):
                bx = vx + px
                if not (0 <= bx < W):
                    continue
                c = buf[row_off + bx]
                r2, g2, b2 = _EGA[c & 15]
                pix[px, py] = (r2, g2, b2, 255)

        # Render text items
        if self._text:
            try:
                font = QBCanvas._load_font(14)
                draw = ImageDraw.Draw(img)
                draw.fontmode = '1'   # bilevel: no anti-aliasing, crisp pixel edges
                # Eliminates gray intermediate pixels that cause dark halos inside
                # closed letter shapes (D, O, etc.) and between adjacent characters.
                for (row, col, s, col_idx) in self._text:
                    tx = (col - 1) * 8 - vx
                    ty = (row - 1) * 16 - vy
                    r2, g2, b2 = _EGA[col_idx & 15]
                    draw.text((tx, ty), s, fill=(r2, g2, b2, 255), font=font)
            except Exception:
                pass    # graceful degradation — graphic content still renders

        # Apply transparency via edge-connected flood fill.
        # Only bg-coloured pixels reachable from the image border go transparent.
        # This preserves enclosed bg areas (e.g. colour used as an erasing tool)
        # so they stay opaque rather than creating false transparent holes.
        if transparent:
            visited = bytearray(vw * vh)
            queue   = collections.deque()

            def _try(px, py):
                if 0 <= px < vw and 0 <= py < vh and not visited[py * vw + px]:
                    # Check the rendered image pixel (not just the pixel buffer) so
                    # that text drawn by Pillow also acts as a flood-fill boundary.
                    # Text pixels have non-background RGB and will stop the fill,
                    # preventing purely-text elements (opening-text) from going fully
                    # transparent when the pixel buffer contains only background colour.
                    pr, pg, pb, _ = pix[px, py]
                    if (pr, pg, pb) == (r0, g0, b0):
                        visited[py * vw + px] = 1
                        queue.append((px, py))

            for px in range(vw):
                _try(px, 0); _try(px, vh - 1)
            for py in range(1, vh - 1):
                _try(0, py); _try(vw - 1, py)

            while queue:
                px, py = queue.popleft()
                pix[px, py] = (0, 0, 0, 0)
                _try(px+1, py); _try(px-1, py)
                _try(px, py+1); _try(px, py-1)
        else:
            img = img.convert('RGB')

        import io as _io
        out_buf = _io.BytesIO()
        img.save(out_buf, format='PNG')
        return out_buf.getvalue()


# ---------------------------------------------------------------------------
# Element drawing functions
# Each function draws one named element onto a QBCanvas.
# Position-independent elements use (dx, dy) as the QB drawX!/drawY! origin.
# ---------------------------------------------------------------------------

# -- Element 1: Opening Text Screen -----------------------------------------

def draw_opening_text(cv, dx=0, dy=0):
    cv.cls(0)
    cv.text_at(8,  15, '               *****  LAN-LOK  *****', 14)
    cv.text_at(12, 15, '          by Mark Chappell and Shane Maloney', 9)
    cv.text_at(16, 14, '   Developed at Palmer Station, February-March 1991', 12)

# -- Element 2: LAN-LOK Drawn Logo -------------------------------------------

def draw_logo(cv, dx=0, dy=0):
    cv.cls(0)
    cv.line(0, 0, 640, 444, 3, 'BF')   # cyan background

    # L
    cv.line(40,30,   30,150,  4)
    cv.line(44,30,   26,150,  4)
    cv.line(38,30,   31,150,  4)
    cv.line(30,150,  80,140,  4)
    cv.line(26,149,  76,137,  4)

    # A
    cv.line(110,135, 140,20,  4)
    cv.line(105,128, 135,24,  4)
    cv.line(107,130, 137,22,  4)
    cv.line(134,20,  160,134, 4)
    cv.line(130,22,  155,136, 4)
    cv.line(120,70,  140,75,  4)
    cv.line(115,74,  145,74,  4)
    cv.line(114,76,  146,76,  4)

    # N
    cv.line(200,20,  190,134, 4)
    cv.line(197,22,  192,136, 4)
    cv.line(204,21,  195,136, 4)
    cv.line(200,20,  240,150, 4)
    cv.line(198,20,  235,140, 4)
    cv.line(197,19,  236,144, 4)
    cv.line(235,145, 240,20,  4)
    cv.line(233,144, 235,23,  4)

    # -
    cv.line(260,80,  290,80,  4)
    cv.line(260,76,  289,82,  4)
    cv.line(259,82,  292,84,  4)

    # L (second)
    cv.line(330,24,  325,140, 4)
    cv.line(326,22,  333,143, 4)
    cv.line(324,138, 390,140, 4)
    cv.line(320,140, 392,135, 4)
    cv.line(319,142, 393,142, 4)

    # O (three ellipses, aspect=1.5/1.4/1.3)
    cv.circle(440, 78, 65, 4, aspect=1.5)
    cv.circle(437, 79, 66, 4, aspect=1.4)
    cv.circle(433, 77, 63, 4, aspect=1.3)

    # K
    cv.line(520,20,  535,143, 4)
    cv.line(522,21,  534,142, 4)
    cv.line(518,23,  530,140, 4)
    cv.line(520,80,  570,24,  4)
    cv.line(518,82,  574,23,  4)
    cv.line(517,85,  570,20,  4)
    cv.line(517,74,  575,144, 4)
    cv.line(516,70,  580,145, 4)
    cv.line(515,72,  583,142, 4)

    # (C)  -- concentric circles (full r=15-18) then arcs (r=8-11, 0.5 to 5.8)
    for r in range(15, 19):
        cv.circle(600, 80, r, 1)
    for r in range(8, 12):
        cv.circle(600, 80, r, 1, start_rad=0.5, end_rad=5.8)

# -- Element 3: Evil Al figure -----------------------------------------------

def draw_al(cv, dx=0, dy=0):
    d = dx; e = dy
    # Background clear
    cv.line(d-5, e-5, d+55, e+60, 3, 'BF')
    # Face
    cv.circle(d+25, e+30, 20, 0)
    cv.paint(d+25, e+30, 7, 0)
    # Collar area clear + polygon outline
    cv.line(d+3,  e+22, d+45, e,    3, 'BF')
    cv.line(d+22, e-5,  d+26, e-4,  0)
    cv.line(d+26, e-4,  d+45, e+22, 0)
    cv.line(d+22, e-5,  d+10, e+4,  0)
    cv.line(d+10, e+4,  d+19, e+2,  0)
    cv.line(d+19, e+2,  d+21, e+3,  0)
    cv.line(d+3,  e+22, d+21, e+3,  0)
    cv.line(d+3,  e+22, d+45, e+22, 0)
    # Badge
    cv.line(d+6,  e+19, d+44, e+21, 9, 'BF')
    cv.line(d+5,  e+18, d+45, e+22, 0, 'B')
    # Shirt fill
    cv.paint(d+25, e, 2, 0)
    # Antenna diagonal
    cv.line(d+3, e+22, d+24, e+1, 0)
    # LED button
    cv.circle(d+9, e+5, 2, 15)
    cv.paint(d+9, e+5, 15, 15)
    cv.circle(d+9, e+5, 3, 0)
    # Eyes
    cv.circle(d+20, e+29, 2, 0)
    cv.circle(d+30, e+29, 2, 0)
    cv.paint(d+20, e+29, 0, 0)
    cv.paint(d+30, e+29, 0, 0)
    cv.circle(d+20, e+29, 2, 12)
    cv.circle(d+30, e+29, 2, 12)
    cv.pset(d+21, e+28, 15)
    cv.pset(d+31, e+28, 15)
    # Nose
    cv.circle(d+24, e+34, 1, 0)
    cv.circle(d+26, e+34, 1, 0)
    # Mouth
    cv.circle(d+25, e+60, 20, 0, start_rad=1.1, end_rad=2.0)
    cv.circle(d+25, e+60, 19, 0, start_rad=1.1, end_rad=2.0)
    # Body / arms / legs: 73 lines (all color 0)
    L = cv.line
    L(d+21,e+22, d+5,  e+30, 0); L(d+29,e+22, d+44, e+30, 0)
    L(d+18,e+22, d+7,  e+28, 0); L(d+31,e+22, d+45, e+28, 0)
    L(d+15,e+22, d+6,  e+27, 0); L(d+35,e+22, d+46, e+27, 0)
    L(d+12,e+22, d+5,  e+30, 0); L(d+38,e+22, d+43, e+30, 0)
    L(d+10,e+22, d+5,  e+30, 0); L(d+40,e+22, d+44, e+30, 0)
    L(d+7, e+22, d+4,  e+30, 0); L(d+42,e+22, d+47, e+30, 0)
    L(d+5, e+22, d+3,  e+30, 0); L(d+44,e+22, d+47, e+30, 0)
    L(d+5, e+22, d+3,  e+39, 0); L(d+44,e+22, d+46, e+39, 0)
    L(d+4, e+22, d+2,  e+40, 0); L(d+45,e+22, d+48, e+40, 0)
    L(d+10,e+22, d+6,  e+41, 0); L(d+39,e+22, d+44, e+41, 0)
    L(d+8, e+22, d+4,  e+43, 0); L(d+37,e+22, d+45, e+43, 0)
    L(d+25,e+46, d+23, e+57, 0); L(d+22,e+45, d+21, e+58, 0)
    L(d+27,e+46, d+29, e+57, 0); L(d+28,e+44, d+25, e+58, 0)
    L(d+29,e+45, d+27, e+59, 0); L(d+23,e+46, d+23, e+57, 0)
    L(d+22,e+45, d+25, e+58, 0); L(d+21,e+46, d+24, e+57, 0)
    L(d+19,e+44, d+22, e+58, 0); L(d+17,e+45, d+21, e+59, 0)
    L(d+28,e+37, d+42, e+46, 0); L(d+22,e+37, d+8,  e+46, 0)
    L(d+27,e+38, d+42, e+48, 0); L(d+22,e+38, d+8,  e+48, 0)
    L(d+25,e+46, d+25, e+57, 0); L(d+22,e+47, d+21, e+58, 0)
    L(d+27,e+47, d+29, e+57, 0); L(d+28,e+47, d+29, e+58, 0)
    L(d+29,e+47, d+31, e+59, 0); L(d+22,e+47, d+23, e+57, 0)
    L(d+28,e+47, d+27, e+57, 0); L(d+28,e+47, d+30, e+58, 0)
    L(d+29,e+47, d+29, e+59, 0); L(d+18,e+45, d+19, e+58, 0)
    L(d+33,e+45, d+32, e+57, 0); L(d+16,e+44, d+17, e+58, 0)
    L(d+35,e+44, d+34, e+59, 0); L(d+14,e+43, d+15, e+57, 0)
    L(d+37,e+43, d+37, e+57, 0); L(d+12,e+41, d+13, e+58, 0)
    L(d+39,e+41, d+38, e+59, 0); L(d+10,e+39, d+9,  e+58, 0)
    L(d+41,e+39, d+39, e+59, 0); L(d+8, e+27, d+9,  e+56, 0)
    L(d+6, e+25, d+10, e+58, 0); L(d+43,e+27, d+35, e+57, 0)
    L(d+45,e+26, d+37, e+58, 0); L(d+18,e+45, d+23, e+58, 0)
    L(d+33,e+45, d+26, e+57, 0); L(d+16,e+44, d+21, e+58, 0)
    L(d+35,e+44, d+30, e+59, 0); L(d+14,e+43, d+19, e+57, 0)
    L(d+37,e+43, d+32, e+57, 0); L(d+12,e+41, d+18, e+58, 0)
    L(d+39,e+41, d+33, e+59, 0); L(d+10,e+39, d+15, e+58, 0)
    L(d+41,e+39, d+34, e+59, 0); L(d+8, e+27, d+11, e+56, 0)
    L(d+6, e+25, d+12, e+58, 0); L(d+43,e+27, d+34, e+57, 0)
    L(d+45,e+26, d+35, e+58, 0)

# -- Element 4: Intro Arrow --------------------------------------------------

def draw_arrow(cv, dx=0, dy=0):
    cv.line(0, 0, 640, 444, 3, 'BF')   # background (as it would appear in intro)
    color = 4   # final end-state color after animation
    cv.line(520,270, 470,200, color)
    cv.line(520,270, 490,270, color)
    cv.line(470,200, 490,270, color)
    cv.paint(500, 265, color, color)
    cv.line(460,202, 480,198, color)
    cv.line(460,175, 460,202, color)
    cv.line(460,175, 480,198, color)
    cv.paint(463, 185, color, color)

# -- Shared: draw a single computer icon ------------------------------------

def _draw_icon(cv, dx, dy, screen_color=9):
    d, e = dx, dy
    cv.line(d+1,  e-4,  d+49, e+34, 7, 'BF')   # monitor body fill
    cv.line(d,    e-5,  d+50, e+35, 0, 'B')     # monitor outline
    cv.line(d-5,  e+41, d+55, e+60, 0, 'B')     # base outline
    cv.line(d-4,  e+42, d+54, e+59, 7, 'BF')    # base fill
    cv.line(d+4,  e+28, d+12, e+31, 0, 'B')     # keyboard slot
    cv.line(d-1,  e+47, d+9,  e+51, 0, 'B')     # drive bay outline
    cv.line(d+15, e+35, d+35, e+41, 0, 'B')     # drive frame outline
    cv.line(d+16, e+36, d+34, e+40, 7, 'BF')    # drive frame fill
    cv.line(d+47, e+48, d+50, e+51, 0, 'BF')    # power light box
    cv.pset(d+45, e+49, 10)                      # power indicator (green)
    cv.line(d+20, e+44, d+42, e+57, 8, 'BF')    # drive area fill
    cv.line(d+19, e+43, d+43, e+58, 0, 'B')     # drive area outline
    cv.line(d+23, e+47, d+39, e+48, 0, 'BF')    # drive slot 1
    cv.line(d+26, e+51, d+36, e+52, 0, 'BF')    # drive slot 2
    cv.line(d+6,  e,    d+44, e+24, screen_color, 'BF')  # screen fill
    cv.line(d+41, e+28, d+44, e+31, 0, 'BF')    # screen indicator box
    cv.pset(d+39, e+30, 14)                      # screen indicator (yellow)
    cv.line(d+6,  e,    d+44, e+24, 0, 'B')     # screen outline

# -- Element 5: Computer icon (healthy) -------------------------------------

def draw_computer_icon(cv, dx=5, dy=5):
    cv.line(dx-10, dy-10, dx+65, dy+70, 3, 'BF')   # cyan background patch
    _draw_icon(cv, dx, dy, screen_color=9)

# -- Element 6: Computer icon (LAN LOCKED) ----------------------------------

def draw_locked(cv, dx=5, dy=5):
    cv.line(dx-10, dy-10, dx+65, dy+70, 3, 'BF')
    _draw_icon(cv, dx, dy, screen_color=9)
    d, e = dx, dy
    # Yellow screen (end-state after flash)
    cv.line(d+6,  e,    d+44, e+24, 14, 'BF')
    # Padlock icon in magenta (13)
    cv.line(d+21, e+4,  d+30, e+14, 13, 'B')     # padlock body
    cv.line(d+21, e+8,  d+26, e+14, 0,  'B')     # shackle left half hidden
    cv.line(d+26, e+14, d+26, e+18, 13)           # shackle stem
    cv.pset(d+26, e+21, 13)                        # shackle dot

# -- Element 7: Computer icon (ERASED) --------------------------------------

def draw_erased(cv, dx=5, dy=5):
    cv.line(dx-10, dy-10, dx+65, dy+70, 3, 'BF')
    _draw_icon(cv, dx, dy, screen_color=9)
    d, e = dx, dy
    # Black out screen area (end-state)
    cv.line(d+6, e, d+44, e+24, 0, 'BF')
    # Red X drawn as two filled parallelograms using scanline polygon fill.
    # The original QB code used thin diagonal outlines + PAINT, but diagonal
    # Bresenham boundaries are not 4-connected-closed so PAINT leaks through
    # the gaps into the surrounding canvas area.
    # Arm 1: upper-left to lower-right  (d,e-5)-(d-5,e)-(d+50,e+60)-(d+55,e+55)
    cv.fill_polygon([(d, e-5), (d-5, e), (d+50, e+60), (d+55, e+55)], 4)
    # Arm 2: upper-right to lower-left  (d+50,e-5)-(d+55,e)-(d,e+60)-(d-5,e+55)
    cv.fill_polygon([(d+50, e-5), (d+55, e), (d, e+60), (d-5, e+55)], 4)

# -- Element 8: Computer icon (FORMAT C:) -----------------------------------

def draw_formatted(cv, dx=5, dy=5):
    cv.line(dx-10, dy-10, dx+65, dy+70, 3, 'BF')
    _draw_icon(cv, dx, dy, screen_color=9)
    d, e = dx, dy
    # White cross bars
    cv.line(d+15, e,    d+35, e+58, 15, 'BF')   # vertical white bar
    cv.line(d,    e+10, d+50, e+30, 15, 'BF')   # horizontal white bar
    # Green format-scan (representative heights; original: 59 - RND*8)
    for col in range(-4, 55):
        fmt_bar_h = 55   # representative fixed height (original: 59 - RND*8)
        cv.line(d+col, e+59, d+col, e+fmt_bar_h, 2)
    # Floppy-disk indicator marks
    cv.line(d+13, e+13, d+13, e+25, 0)
    cv.line(d+13, e+13, d+19, e+19, 0, 'B')
    cv.line(d+15, e+19, d+18, e+25, 0)
    cv.pset(d+21, e+25, 0)
    cv.line(d+26, e+13, d+26, e+25, 0)
    cv.pset(d+29, e+25, 0)
    cv.line(d+33, e+13, d+33, e+25, 0)
    cv.line(d+33, e+13, d+39, e+19, 0, 'B')
    cv.pset(d+38, e+25, 0)
    cv.line(d+20, e+31, d+27, e+42, 0, 'B')
    cv.line(d+27, e+34, d+27, e+39, 15)
    cv.pset(d+31, e+35, 0)
    cv.pset(d+31, e+38, 0)

# -- Element 9: Printer icon (JAMMED) ----------------------------------------

def draw_printer_jammed(cv, dx=5, dy=5):
    cv.line(dx-10, dy-10, dx+65, dy+70, 3, 'BF')
    d, e = dx, dy
    # Printer body
    cv.line(d-5,  e-5,  d+55, e+60, 3,  'BF')   # cyan body
    cv.line(d+3,  e-4,  d+55, e+18, 0,  'B')    # housing frame
    cv.line(d+4,  e-3,  d+54, e+17, 7,  'BF')   # gray top cover
    cv.line(d-5,  e-3,  d-1,  e+12, 0,  'BF')   # paper feed slot
    cv.line(d-4,  e-2,  d-2,  e+11, 8,  'BF')   # slot depth
    cv.line(d-1,  e,    d+3,  e+9,  0,  'B')    # paper guide
    cv.line(d+6,  e,    d+51, e+3,  0,  'BF')   # output slot
    # Paper stack (frames 1-5 + jam) and chaos scrawl
    # Frame 1
    cv.line(d+8,  e+2,  d+49, e+12, 0,  'B')
    cv.line(d+9,  e+2,  d+48, e+11, 15, 'BF')
    # Frame 2
    cv.line(d+8,  e+12, d+49, e+22, 0,  'B')
    cv.line(d+9,  e+12, d+48, e+21, 15, 'BF')
    # Frame 3
    cv.line(d+8,  e+23, d+49, e+30, 0,  'B')
    cv.line(d+9,  e+22, d+48, e+29, 15, 'BF')
    # Frame 4
    cv.line(d+8,  e+30, d+49, e+36, 0,  'B')
    cv.line(d+9,  e+30, d+48, e+35, 15, 'BF')
    # Frame 5 jammed (representative jam height = 50)
    jam_h = 50
    cv.line(d+8,  e+36, d+49, e+jam_h+1, 0,  'B')
    cv.line(d+9,  e+36, d+48, e+jam_h,   15, 'BF')
    # Chaos scrawl: 8 representative lines (original: 30 random)
    import random; rng = random.Random(42)
    for _ in range(8):
        plen = int(rng.random() * 35 + 10)
        cy2  = int(rng.random() * 20 + 3)
        cv.line(d+10, e+cy2, d+plen, e+cy2, 0)

# -- Element 10: Main game screen (composite) --------------------------------

def draw_game_screen(cv, dx=0, dy=0):
    cv.cls(0)
    cv.line(0, 0, 640, 480, 3, 'BF')   # cyan background

    # 10 computer icons: top row (y=16) and bottom row (y=127)
    comp_names = ['lab','labstore','admin','Susi','Calvin',
                  'rabbit','library','ratt','Tfive','Hobbs']
    rows = [(16, 6), (127, 13)]
    idx = 0
    for (iy, text_row) in rows:
        for ix in range(50, 541, 120):
            _draw_icon(cv, ix, iy, screen_color=9)
            cv.text_at(text_row, ix // 8, comp_names[idx])
            idx += 1

    # Status panel (right)
    cv.line(428,235, 638,477, 0,  'BF')
    cv.line(430,237, 636,475, 14, 'B')
    cv.line(430,256, 636,256, 14)
    cv.line(433,441, 634,470, 14, 'B')
    cv.text_at(16, 58, 'Network Status Board', 9)
    stat_names = ['lab','labstore','admin','Susi','Calvin',
                  'rabbit','library','ratt','Tfive','Hobbs']
    for i, name in enumerate(stat_names):
        cv.text_at(18 + i, 57, f'{name}:', 15)
        cv.text_at(18 + i, 68, 'O.K.', 2)
    cv.text_at(29, 56, "SKUA's SCORE:", 12)
    cv.text_at(29, 74, '0', 13)

    # Al panel (left-mid)
    cv.line(10,235, 420,350, 0,  'BF')
    cv.line(12,237, 418,348, 14, 'B')
    draw_al(cv, 30, 263)
    cv.text_at(16, 15, 'Scoreboard for ', 14)
    cv.text_at(16, 30, 'Evil Al', 2)
    cv.text_at(16, 37, ', Network Narc', 14)
    for i, label in enumerate(['Printers unjammed:','Computers unlocked:',
                                'Erasures restored:','Hard disks reconstructed:']):
        cv.text_at(18 + i, 17, label, 3)
        cv.text_at(18 + i, 44, '0', 13)

    # Command panel (left-bottom)
    cv.line(10,355, 420,470, 0,  'BF')
    cv.line(12,357, 418,468, 14, 'B')
    cv.line(30,363, 399,404, 3,  'B')
    cv.line(19,445, 250,465, 3,  'B')
    cv.line(255,445,414,465, 12, 'B')
    cv.line(20,410, 414,436, 15, 'B')
    cv.text_at(24, 16, 'ENTER COMMANDS HERE', 2)
    cv.text_at(25, 6,  'select, send mail, print, del *.*, format c:', 9)
    cv.text_at(27, 4,  '>', 15)
    cv.text_at(29, 4,  'TARGET COMPUTER:  ', 2)
    cv.text_at(29, 22, 'SKUA', 14)
    cv.text_at(29, 34, 'TIME TO GO: ', 12)
    cv.text_at(29, 46, '5.00', 13)

# -- Element 11: Status panel only ------------------------------------------

def draw_status_panel(cv, dx=0, dy=0):
    cv.cls(3)
    cv.line(428,235, 638,477, 0,  'BF')
    cv.line(430,237, 636,475, 14, 'B')
    cv.line(430,256, 636,256, 14)
    cv.line(433,441, 634,470, 14, 'B')
    cv.text_at(16, 58, 'Network Status Board', 9)
    names = ['lab','labstore','admin','Susi','Calvin',
             'rabbit','library','ratt','Tfive','Hobbs']
    for i, name in enumerate(names):
        cv.text_at(18 + i, 57, f'{name}:', 15)
        cv.text_at(18 + i, 68, 'O.K.', 2)
    cv.text_at(29, 56, "SKUA's SCORE:", 12)
    cv.text_at(29, 74, '0', 13)

# -- Element 12: Al panel only -----------------------------------------------

def draw_al_panel(cv, dx=0, dy=0):
    cv.cls(3)
    cv.line(10,235, 420,350, 0,  'BF')
    cv.line(12,237, 418,348, 14, 'B')
    draw_al(cv, 30, 263)
    cv.text_at(16, 15, 'Scoreboard for ', 14)
    cv.text_at(16, 30, 'Evil Al', 2)
    cv.text_at(16, 37, ', Network Narc', 14)
    for i, label in enumerate(['Printers unjammed:','Computers unlocked:',
                                'Erasures restored:','Hard disks reconstructed:']):
        cv.text_at(18 + i, 17, label, 3)
        cv.text_at(18 + i, 44, '0', 13)

# -- Element 13: Command panel only ------------------------------------------

def draw_command_panel(cv, dx=0, dy=0):
    cv.cls(3)
    cv.line(10,355, 420,470, 0,  'BF')
    cv.line(12,357, 418,468, 14, 'B')
    cv.line(30,363, 399,404, 3,  'B')
    cv.line(19,445, 250,465, 3,  'B')
    cv.line(255,445,414,465, 12, 'B')
    cv.line(20,410, 414,436, 15, 'B')
    cv.text_at(24, 16, 'ENTER COMMANDS HERE', 2)
    cv.text_at(25, 6,  'select, send mail, print, del *.*, format c:', 9)
    cv.text_at(27, 4,  '>', 15)
    cv.text_at(29, 4,  'TARGET COMPUTER:  ', 2)
    cv.text_at(29, 22, 'SKUA', 14)
    cv.text_at(29, 34, 'TIME TO GO: ', 12)
    cv.text_at(29, 46, '5.00', 13)

# -- Element 14: Rules page --------------------------------------------------

def draw_rules(cv, dx=0, dy=0):
    cv.cls(0)
    cv.text_at(1,  1,  '                               L A N - L O K', 9)
    cv.text_at(2,  1,  '    The object of this contest is to try and crash the network by', 7)
    cv.text_at(2,  69, ' disabling ', 12)
    cv.text_at(3,  1,  ' as many of its computers as possible in 5 minutes.  You fight against the', 7)
    cv.text_at(4,  1,  ' efforts of', 7)
    cv.text_at(4,  12, ' Evil Al', 2)
    cv.text_at(4,  20, ', who attempts to restore the machines.  He fixes them in', 7)
    cv.text_at(5,  1,  ' the same order that you wreck them.  You gain points by trashing a computer', 7)
    cv.text_at(6,  1,  ' but you lose points when ', 7)
    cv.text_at(6,  26, 'Al ', 2)
    cv.text_at(6,  29, 'fixes it.  So try to keep ahead of him.', 7)
    cv.text_at(8,  1,  '     There are a total of eleven computers on the Network.  Yours is called ', 7)
    cv.text_at(9,  1,  ' SKUA ', 14)
    cv.text_at(9,  7,  '-- leave it alone!', 13)
    cv.text_at(9,  25, '  The other ten are legitimate targets for attack.', 7)
    cv.text_at(10, 1,  ' Before you attack a computer you must ', 7)
    cv.text_at(10, 39, 'select ', 15)
    cv.text_at(10, 46, "it.  Type `", 7)
    cv.text_at(10, 57, 'select', 13)
    cv.text_at(10, 63, "' and hit", 7)
    cv.text_at(11, 1,  " the ENTER key.  You are then asked the name of the target.  ", 7)
    cv.text_at(11, 62, 'Type it in', 15)
    cv.text_at(12, 1,  ' EXACTLY ', 12)
    cv.text_at(12, 10, 'as it appears on the screen or you will get a nasty error message.', 15)
    cv.text_at(14, 1,  '     When you have selected a target, you can attack it in four ways:', 7)
    cv.text_at(15, 1,  "  (1 and 2)  The easiest methods (i.e. most likely to succeed) are to `", 14)
    cv.text_at(15, 72, 'print', 13)
    cv.text_at(15, 77, "'", 14)
    cv.text_at(16, 1,  "    or `", 14)
    cv.text_at(16, 9,  'send mail', 13)
    cv.text_at(16, 18, "'.  With high probability, these actions lock the target's", 7)
    cv.text_at(17, 1,  '    LAN connection or jam the printer.  ', 7)
    cv.text_at(17, 40, 'Al', 2)
    cv.text_at(17, 42, ' takes 20-30 seconds to fix it.', 7)
    cv.text_at(18, 1,  '  (3)  The third attack mode is to erase a directory with `', 14)
    cv.text_at(18, 59, 'del *.*', 13)
    cv.text_at(18, 66, "'.  This", 7)
    cv.text_at(19, 1,  '    is worth more points and takes longer to fix than a LAN lock, but it is', 7)
    cv.text_at(20, 1,  '    less likely to succeed.', 7)
    cv.text_at(21, 1,  '  (4)  The best (but most difficult) attack mode is to reformat the target\'s', 14)
    cv.text_at(22, 1,  "    hard disk with `", 14)
    cv.text_at(22, 20, 'format c:', 13)
    cv.text_at(22, 29, "'.  This is worth lots of points and takes a", 7)
    cv.text_at(23, 1,  '    long time to fix.  ', 7)
    cv.text_at(23, 23, 'Killing Hobbs is even harder but worth more.', 12)
    cv.text_at(25, 1,  '    You WIN', 14)
    cv.text_at(25, 12, ' by', 7)
    cv.text_at(25, 15, ' (1) reformatting Hobbs when you have more than 400 points;', 2)
    cv.text_at(26, 1,  ' (2) disabling 9 or more of the target computers at once; (3) attaining over  ', 2)
    cv.text_at(27, 1,  ' 1000 points in a single game.', 2)
    cv.text_at(29, 1,  '    You LOSE', 9)
    cv.text_at(29, 13, ' by', 7)
    cv.text_at(29, 16, ' (1) ending with less than 60 points or (2) reformatting ', 2)
    cv.text_at(29, 73, 'SKUA.', 14)
    cv.line(0, 0, 639, 463, 14, 'B')   # yellow border

# -- Element 15: Player score table ------------------------------------------

def draw_score_table(cv, dx=0, dy=0):
    cv.cls(0)
    cv.text_at(1, 1, ' #  name      max   |---games---| mean   #  name      max   |---games---| mean', 3)
    cv.text_at(2, 1, '         score  #   won  lost score               score  #   won  lost score', 3)
    cv.text_at(26, 10, 'Current champion player is ', 2)
    cv.text_at(26, 36, '(name)', 12)
    cv.text_at(26, 42, ', with a mean score of', 2)
    cv.text_at(26, 64, '---', 13)
    # Borders
    cv.line(0,   0,   639, 460, 14, 'B')    # outer yellow border
    cv.line(320, 0,   320, 392, 14)         # center divider
    cv.line(2,   392, 637, 420, 11, 'B')    # cyan sub-border
    cv.line(0,   40,  640, 40,  14)         # header separator
    cv.line(2,   422, 637, 458, 14, 'B')    # champion area border

# -- Element 16: Victory congratulations panel --------------------------------

def draw_victory_panel(cv, dx=0, dy=0):
    cv.cls(0)
    cv.line(50,  150, 590, 400, 3,  'BF')   # cyan panel
    cv.line(48,  148, 592, 402, 14, 'B')    # yellow border
    cv.text_at(2,  25, 'C O N G R A T U L A T I O N S ! ! !', 13)
    cv.text_at(4,  22, 'You have successfully ', 15)
    cv.text_at(4,  43, 'CRASHED ', 12)
    cv.text_at(4,  51, 'the network.', 15)
    cv.text_at(6,  18, 'This victory increases your score by 2000 points.', 10)
    cv.text_at(8,  29, 'Evil Al ', 2)
    cv.text_at(8,  37, 'is not happy.', 14)
    # Al figure at fixed victory position
    draw_al(cv, 300, 330)

# -- Element 17: Victory network crash diagram --------------------------------

def draw_victory_diagram(cv, dx=0, dy=0):
    cv.cls(0)
    cv.line(50, 150, 590, 400, 3, 'BF')    # panel background
    # Crash rings at Al center (299,338)
    cv.circle(299,338, 3, 0)
    cv.circle(285,329, 5, 0)
    cv.circle(267,316, 8, 0)
    # Antenna
    cv.line(80,290, 110,170, 0)
    cv.line(110,170,140,290, 0)
    cv.line(95,230, 125,230, 0)
    # Node A
    cv.line(150,290, 195,170, 0, 'B')
    cv.line(150,230, 195,230, 0)
    cv.line(150,281, 150,231, 3)
    cv.line(195,179, 195,229, 3)
    # Node B
    cv.line(210,290, 255,170, 0, 'B')
    cv.line(210,230, 255,230, 0)
    cv.line(210,281, 210,231, 3)
    cv.line(255,179, 255,229, 3)
    # Node C
    cv.line(270,290, 315,170, 0, 'B')
    cv.line(270,240, 315,240, 0)
    cv.line(271,290, 314,290, 3)
    cv.line(271,170, 314,170, 3)
    # Node D
    cv.line(330,290, 375,170, 0, 'B')
    # L-shaped element
    cv.line(390,290, 390,170, 0)
    cv.line(390,290, 435,290, 0)
    cv.line(435,290, 435,280, 0)
    # Node E
    cv.line(455,290, 500,170, 0, 'B')
    cv.line(455,230, 500,230, 0)
    cv.line(500,289, 500,171, 3)
    # Post A
    cv.line(527,170, 527,275, 0)
    cv.line(526,288, 528,290, 0, 'B')
    # Post B
    cv.line(550,170, 550,275, 0)
    cv.line(549,288, 551,290, 0, 'B')

# -- Element 18: Loss screen SKUA workstation --------------------------------

def draw_skua_figure(cv, dx=0, dy=0):
    cv.cls(0)
    cv.line(0, 0, 640, 480, 3, 'BF')    # cyan background
    # Workstation body
    cv.line(120,300, 520,420, 0, 'B')
    cv.line(121,301, 519,419, 7, 'BF')
    # Monitor
    cv.line(140,20,  500,260, 0, 'B')
    cv.line(141,21,  499,259, 7, 'BF')
    cv.line(271,261, 369,299, 7, 'BF')   # strip between screen and body
    cv.line(270,260, 370,300, 0, 'B')
    cv.line(160,40,  480,230, 0, 'BF')   # display area (black)
    # Body / keyboard / drives
    cv.line(280,310, 440,410, 0, 'BF')
    cv.line(282,312, 438,408, 8, 'BF')
    cv.line(300,330, 410,333, 0, 'BF')   # drive slot
    cv.line(280,346, 440,347, 0, 'B')
    cv.line(330,360, 380,363, 0, 'BF')
    cv.line(280,376, 440,377, 0, 'B')
    cv.line(394,385, 398,388, 10,'BF')   # green LED (main)
    # Side details
    cv.line(150,340, 210,365, 0, 'B')
    cv.line(460,237, 480,253, 0, 'BF')
    cv.line(450,249, 454,252, 10,'BF')
    cv.line(160,237, 190,250, 0, 'B')
    cv.line(480,357, 500,370, 0, 'BF')
    cv.line(470,350, 510,377, 0, 'B')
    cv.line(474,367, 477,370, 10,'BF')
    # Screen text
    cv.text_at(4,  23, 'Hi!  My name is SKUA', 7)
    cv.text_at(6,  23, '> format c:', 7)
    cv.text_at(7,  23, 'Oh, no......', 7)
    cv.text_at(9,  23, 'My mind is going.....', 7)
    cv.text_at(11, 23, 'I can feel it......', 7)
    cv.text_at(13, 23, 'rrrrgh!!!', 7)

# -- Element 19: Bullseye target ---------------------------------------------

def draw_bullseye(cv, dx=0, dy=0):
    cv.cls(0)
    # Draw in yellow (end-state color after animation)
    color = 14
    cv.circle(320,240, 220, color)
    cv.circle(320,240, 221, color)
    cv.circle(320,240, 120, color)
    cv.circle(320,240, 121, color)
    cv.circle(320,240,  40, color)
    cv.circle(320,240,  41, color)
    cv.line(320, 20, 320, 460, color)    # vertical crosshair
    cv.line(100,240, 540, 240, color)    # horizontal crosshair

# ---------------------------------------------------------------------------
# Element registry
# Each entry: name -> (draw_fn, bg_color, (vx,vy,vw,vh) or None for full 640x480,
#                      uses_dx_dy, description)
# ---------------------------------------------------------------------------

ELEMENTS = {
    # name                    fn                   bg   bbox                       pos  description
    'opening-text':          (draw_opening_text,    0,   None,                     False, 'Text-mode title/credits screen'),
    'logo':                  (draw_logo,            0,   (0, 0, 640, 450),         False, 'LAN-LOK drawn letter logo on cyan background'),
    'evil-al':               (draw_al,              3,   None,                     True,  'Evil Al cartoon figure (60x65 px, position-independent)'),
    'intro-arrow':           (draw_arrow,           3,   (455, 170, 70, 105),      False, 'Intro bent arrow (final dark-red color)'),
    'computer-icon':         (draw_computer_icon,   3,   None,                     True,  'Computer terminal icon, healthy state'),
    'locked':                (draw_locked,          3,   None,                     True,  'Computer icon: LAN LOCKED state'),
    'erased':                (draw_erased,          3,   None,                     True,  'Computer icon: ERASED state (red X)'),
    'formatted':             (draw_formatted,       3,   None,                     True,  'Computer icon: FORMAT C: state'),
    'printer-jammed':        (draw_printer_jammed,  3,   None,                     True,  'Printer icon: JAMMED state'),
    'game-screen':           (draw_game_screen,     3,   None,                     False, 'Full main game screen composite'),
    'status-panel':          (draw_status_panel,    3,   (428, 235, 211, 243),     False, 'Network Status Board panel (right side)'),
    'al-panel':              (draw_al_panel,        3,   (10, 235, 411, 116),      False, 'Evil Al scoreboard panel (left-mid)'),
    'command-panel':         (draw_command_panel,   3,   (10, 355, 411, 116),      False, 'Command input panel (left-bottom)'),
    'rules':                 (draw_rules,           0,   None,                     False, 'Rules page (black background, yellow border)'),
    'score-table':           (draw_score_table,     0,   None,                     False, 'Player score table with headers and borders'),
    'victory-panel':         (draw_victory_panel,   0,   (48, 148, 546, 256),      False, 'Victory congratulations panel'),
    'victory-diagram':       (draw_victory_diagram, 0,   (75, 145, 490, 270),      False, 'Network crash diagram drawn inside victory panel'),
    'skua-figure':           (draw_skua_figure,     3,   (120, 15, 400, 415),      False, 'Large SKUA workstation figure (loss screen)'),
    'bullseye':              (draw_bullseye,        0,   None,                     False, 'Bullseye target: 3 ring pairs + crosshair at screen center'),
}

# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def list_elements():
    print('Available elements:\n')
    maxlen = max(len(k) for k in ELEMENTS)
    for name, (_, _, _, pos, desc) in sorted(ELEMENTS.items()):
        marker = ' [dx/dy]' if pos else '        '
        print(f'  {name:<{maxlen}}{marker}  {desc}')
    print('\n[dx/dy] elements accept --dx / --dy to set the drawing origin.')


def _resolve_name(raw):
    """Return canonical element name or raise SystemExit with a useful message."""
    name = raw.lower()
    if name in ELEMENTS:
        return name
    matches = [k for k in ELEMENTS if k.startswith(name)]
    if len(matches) == 1:
        return matches[0]
    if len(matches) > 1:
        print(f'Ambiguous element name "{raw}". Matches: {", ".join(sorted(matches))}')
        sys.exit(1)
    print(f'Unknown element "{raw}". Run with --list to see available elements.')
    sys.exit(1)


def _render_one(name, args):
    """Render a single named element; return the output path written."""
    fn, bg, bbox, uses_pos, _ = ELEMENTS[name]

    cv = QBCanvas(bg=bg)
    dx = args.dx if uses_pos else 0
    dy = args.dy if uses_pos else 0
    fn(cv, dx, dy)

    if bbox:
        vx, vy, vw, vh = bbox
    elif uses_pos:
        margin = 5
        vx = dx - 10 - margin
        vy = dy - 10 - margin
        vw = 75 + 2 * margin
        vh = 80 + 2 * margin
    else:
        vx, vy, vw, vh = 0, 0, 640, 480

    fmt         = args.format.upper()
    transparent = args.transparent
    ext         = '.png' if fmt == 'PNG' else '.svg'

    # Determine output path
    if args.all:
        folder = args.folder or ''
        out = os.path.join(folder, f'{name}{ext}') if folder else f'{name}{ext}'
    else:
        if args.out:
            out = args.out
        elif args.folder:
            out = os.path.join(args.folder, f'{name}{ext}')
        else:
            out = f'{name}{ext}'

    # Create parent directories if needed
    parent = os.path.dirname(out)
    if parent:
        os.makedirs(parent, exist_ok=True)

    if fmt == 'PNG':
        data = cv.to_png(vx=vx, vy=vy, vw=vw, vh=vh, transparent=transparent)
        with open(out, 'wb') as f:
            f.write(data)
        note = ''
    else:
        data = cv.to_svg(vx=vx, vy=vy, vw=vw, vh=vh,
                         title=f'LAN-LOK: {name}', transparent=transparent)
        with open(out, 'w', encoding='utf-8') as f:
            f.write(data)
        note = ''

    alpha_note = ' (transparent bg)' if transparent else ''
    print(f'Wrote {out}  ({vw}x{vh} px, {len(cv._svg)} primitives{alpha_note}){note}')
    return out


def main():
    ap = argparse.ArgumentParser(
        description='Render LAN-LOK graphical elements to PNG or SVG.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            'Examples:\n'
            '  %(prog)s --list\n'
            '  %(prog)s evil-al                          # PNG, opaque\n'
            '  %(prog)s evil-al --transparent            # PNG, transparent background\n'
            '  %(prog)s evil-al --format svg             # SVG\n'
            '  %(prog)s evil-al --folder assets/\n'
            '  %(prog)s evil-al --out sprites/al.png\n'
            '  %(prog)s --all --folder assets/\n'
            '  %(prog)s --all --format svg --folder assets/\n'
            '\n'
            'Note: text (LOCATE/PRINT) is rendered in SVG only; PNG shows\n'
            'graphics primitives only.  Use --format svg for text-heavy elements.\n'
        ))
    ap.add_argument('element',       nargs='?', help='Element name to render (see --list)')
    ap.add_argument('--list',        action='store_true', help='List all elements and exit')
    ap.add_argument('--all',         action='store_true', help='Render every element')
    ap.add_argument('--format',      metavar='FMT', default='PNG',
                    choices=['PNG', 'SVG', 'png', 'svg'],
                    help='Output format: PNG (default) or SVG')
    ap.add_argument('--transparent', action='store_true',
                    help='Omit the canvas background colour: PNG uses alpha=0, '
                         'SVG omits the background <rect>')
    ap.add_argument('--folder',      metavar='DIR',
                    help='Output folder; files are named <folder>/<element>.<ext>')
    ap.add_argument('--out',         metavar='FILE',
                    help='Full output path for a single element (overrides --folder)')
    ap.add_argument('--dx',          type=int, default=5, metavar='N',
                    help='drawX origin for position-independent elements (default: 5)')
    ap.add_argument('--dy',          type=int, default=5, metavar='N',
                    help='drawY origin for position-independent elements (default: 5)')
    args = ap.parse_args()

    if args.list:
        list_elements()
        return 0

    if args.all and args.element:
        ap.error('--all and a named element are mutually exclusive.')

    if args.all and args.out:
        ap.error('--out names a single file and cannot be used with --all; use --folder instead.')

    if args.all:
        for name in sorted(ELEMENTS):
            _render_one(name, args)
        return 0

    if not args.element:
        ap.print_help()
        return 1

    name = _resolve_name(args.element)
    _render_one(name, args)
    return 0


if __name__ == '__main__':
    sys.exit(main())
