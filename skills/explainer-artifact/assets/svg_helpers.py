"""SVG helpers for explainer pages: box, arrow, curve, entity dot, text, figure, sankey, legend.
Import with `from svg_helpers import *`. Classes used (bx own/inh/res/new/gone, nd sk-*, lk sk-*, ar, ent, t b/s) are styled in explainer.css."""
import html
n_svg = [0]


def esc(s):
    return html.escape(s, quote=False)


def svg(w, h, body, label):
    n_svg[0] += 1
    i = n_svg[0]
    defs = (f'<defs><marker id="a{i}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
            f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="currentColor"/></marker></defs>')
    body = body.replace("ARROW", f"a{i}")
    return (f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}" xmlns="http://www.w3.org/2000/svg">'
            f'{defs}{body}</svg>')


def box(x, y, w, h, title, sub="", kind="own", sub2=""):
    out = f'<rect class="bx {kind}" x="{x}" y="{y}" width="{w}" height="{h}" rx="7"/>'
    out += f'<text class="t b" x="{x + w / 2}" y="{y + 17}" text-anchor="middle">{esc(title)}</text>'
    if sub:
        out += f'<text class="t s" x="{x + w / 2}" y="{y + 33}" text-anchor="middle">{esc(sub)}</text>'
    if sub2:
        out += f'<text class="t s" x="{x + w / 2}" y="{y + 47}" text-anchor="middle">{esc(sub2)}</text>'
    return out


def arr(x1, y1, x2, y2, label="", dash=False, dx=0, dy=-5, anchor="middle"):
    d = ' stroke-dasharray="5 4"' if dash else ""
    out = (f'<line class="ar" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"{d} marker-end="url(#ARROW)"/>')
    if label:
        out += (f'<text class="t s" x="{(x1 + x2) / 2 + dx}" y="{(y1 + y2) / 2 + dy}" '
                f'text-anchor="{anchor}">{esc(label)}</text>')
    return out


def curve(path, label="", lx=0, ly=0, dash=False):
    d = ' stroke-dasharray="5 4"' if dash else ""
    out = f'<path class="ar" d="{path}" fill="none"{d} marker-end="url(#ARROW)"/>'
    if label:
        out += f'<text class="t s" x="{lx}" y="{ly}" text-anchor="middle">{esc(label)}</text>'
    return out


def ent(x, y, label="e"):
    return (f'<circle class="ent" cx="{x}" cy="{y}" r="9"/>'
            f'<text class="t s" x="{x}" y="{y + 3.5}" text-anchor="middle">{esc(label)}</text>')


def txt(x, y, s, cls="t s", anchor="middle"):
    return f'<text class="{cls}" x="{x}" y="{y}" text-anchor="{anchor}">{esc(s)}</text>'


def fig(svg_html, caption, result=""):
    r = f'<p class="res">{result}</p>' if result else ""
    return f'<figure>{svg_html}<figcaption>{caption}</figcaption>{r}</figure>'



SK_BOTTOM = 0


def sankey(w, h, nodes, links, xs, label_w=0):
    """nodes: id -> dict(col, label, value, cls, lab) ; links: (src, tgt, value). Linear scale, top aligned."""
    mt, gap, nw = 24, 28, 16
    cols = {}
    for k, n in nodes.items():
        cols.setdefault(n["col"], []).append(k)
    scale = min((h - mt - 8 - gap * (len(v) - 1)) / sum(nodes[k]["value"] for k in v) for v in cols.values())
    pos = {}
    src_of = {}
    for a, b, _ in links:
        src_of.setdefault(b, a)
    for c in sorted(cols):
        y = mt
        for k in cols[c]:
            hh = max(nodes[k]["value"] * scale, 6)
            if c > 0 and k in src_of and src_of[k] in pos:
                y = max(y, pos[src_of[k]][1])
            pos[k] = [xs[c], y, hh, 0, 0]
            y += hh + gap
    out = ""
    global SK_BOTTOM
    SK_BOTTOM = max(p[1] + p[2] for p in pos.values())
    for src, tgt, val in links:
        sx, sy, sh, so, _ = pos[src]
        tx, ty, th, _, ti = pos[tgt]
        t = max(val * scale, 2)
        x0, x1 = sx + nw, tx
        y0, y1 = sy + so, ty + ti
        pos[src][3] += t
        pos[tgt][4] += t
        xm = (x0 + x1) / 2
        out += (f'<path class="lk {nodes[tgt]["cls"]}" d="M{x0},{y0} C{xm},{y0} {xm},{y1} {x1},{y1} L{x1},{y1 + t} '
                f'C{xm},{y1 + t} {xm},{y0 + t} {x0},{y0 + t} Z"/>')
    for k, n in nodes.items():
        x, y, hh = pos[k][:3]
        out += f'<rect class="nd {n["cls"]}" x="{x}" y="{y}" width="{nw}" height="{hh}" rx="2"/>'
        lab = f'{n["value"]:,}  {n["label"]}'
        if n["lab"] == "right":
            out += txt(x + nw + 8, y + hh / 2 + 4, lab, "t s", "start")
        elif n["lab"] == "left":
            out += txt(x - 8, y + hh / 2 + 4, lab, "t s", "end")
        else:
            out += txt(x, y - 6, lab, "t s", "start")
    return out


def legend(items, x, y, base="nd"):
    out = ""
    for i, (cls, label) in enumerate(items):
        xx = x + i * 190
        out += f'<rect class="{base} {cls}" x="{xx}" y="{y}" width="14" height="14" rx="3"/>' + txt(xx + 20, y + 11, label, "t s", "start")
    return out
