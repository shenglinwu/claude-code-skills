import colorsys, sys
PRESETS = {'steel-blue': '#4682B4', 'blue-green': '#0D98BA', 'teal': '#2A9D8F', 'plum': '#9A4A9A', 'amber': '#C27530'}
# Full nice-palette palettes: a base colour plus three side colours that fill the
# orange / grape / mint slots. Orange stays "warning" and mint stays "success".
# A slot is a fill hex or a (fill, ink) pair; without an ink it is derived from the fill.
# Any other name or hex gets the blue-green side colours (BASE_SIDES).
BASE_SIDES = {'orange': ('#FF8C00', '#9B5500'), 'grape': ('#6F2DA8', '#6F2DA8'), 'mint': ('#00AB78', '#007653')}
PALETTES = {
    'galaxy':  ('#324856', {'orange': '#D18237', 'grape': ('#8A5A8C', '#74497A'), 'mint': ('#2E8B6E', '#226B55')}),
    'natural': ('#6C838B', {'orange': ('#C7901E', '#8A6010'), 'grape': '#9E6D70', 'mint': ('#3D8B5A', '#2F6E47')}),
}
def rgb(h): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
def hx(c): return '#%02X%02X%02X' % tuple(round(max(0, min(255, v))) for v in c)
def mix(a, b, t): return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))
def hsl(h, s, l): return tuple(v * 255 for v in colorsys.hls_to_rgb(h, l, s))
def lum(c):
    f = lambda v: (v / 255) / 12.92 if v / 255 <= 0.03928 else ((v / 255 + 0.055) / 1.055) ** 2.4
    r, g, b = map(f, c); return 0.2126 * r + 0.7152 * g + 0.0722 * b
def contrast(a, b): la, lb = sorted((lum(a), lum(b)), reverse=True); return (la + 0.05) / (lb + 0.05)
def base_hex(name): n = name.lower(); return PALETTES[n][0] if n in PALETTES else PRESETS.get(n, name)
def slots(name, bg):
    out = []
    if name.lower() not in PALETTES:
        for slot, (h, ink) in BASE_SIDES.items():
            out.append(f'  --c-{slot}: {h}; --c-{slot}-rgb: {",".join(map(str, rgb(h)))}; --c-{slot}-ink: {ink};')
        return out
    for slot, v in PALETTES[name.lower()][1].items():
        h, fixed = v if isinstance(v, tuple) else (v, None)   # (fill, hand-set ink) or fill only
        ink = rgb(fixed or h)
        while contrast(ink, bg) < 4.5: ink = tuple(c * 0.95 for c in ink)  # readable text on bg
        out.append(f'  --c-{slot}: {h}; --c-{slot}-rgb: {",".join(map(str, rgb(h)))}; --c-{slot}-ink: {hx(ink)};')
    return out
# Hand-set values for named palettes whose nice-palette design fixes them exactly
OVERRIDES = {'galaxy': {'--paper': '#F5F7F8', '--rule': '#DCE1E4'}}
def palette(name):
    base = rgb(base_hex(name))
    H, L, S = colorsys.rgb_to_hls(*(v / 255 for v in base))
    W = (255, 255, 255)
    bg = mix(W, base, 0.12)
    accent = tuple(v * 0.8 for v in base)
    while contrast(accent, bg) < 4.5: accent = tuple(v * 0.95 for v in accent)  # readable text on bg
    ink = hsl(H, min(S, 0.45), 0.10)
    t = {
        '--bg': hx(bg), '--bg-alt': hx(mix(W, base, 0.18)), '--surface': hx(mix(W, base, 0.06)),
        '--accent': hx(accent), '--accent-mid': hx(base), '--accent-light': hx(mix(base, W, 0.35)),
        '--ink': hx(ink), '--text-1': hx(ink),
        '--text-2': hx(hsl(H, min(S, 0.26), 0.31)), '--text-3': hx(hsl(H, min(S, 0.15), 0.50)),
        '--letterbox': hx(mix(W, base, 0.25)),
        '--paper': hx(mix(W, base, 0.045)),          # slide paper: tinted off-white, never pure white
        '--surface-2': hx(mix(W, base, 0.015)),      # light tile surface
        '--rule': hx(mix(W, base, 0.165)),           # 1px frames and row lines
    }
    t.update(OVERRIDES.get(name.lower(), {}))
    field = base                                       # base-colour field: light text must read on it
    while contrast(rgb(t['--paper']), field) < 4.5: field = tuple(v * 0.95 for v in field)
    t['--field'] = hx(field)
    for k, src in (('--accent-rgb', '--accent'), ('--mid-rgb', '--accent-mid'), ('--light-rgb', '--accent-light'), ('--ink-rgb', '--ink'), ('--paper-rgb', '--paper'), ('--field-rgb', '--field')):
        t[k] = ','.join(map(str, rgb(t[src])))
    shell = hx(mix(W, hsl(H, min(S, 0.2), 0.6), 0.55))
    return t, shell
if __name__ == '__main__':
    name = sys.argv[1] if len(sys.argv) > 1 else 'galaxy'
    t, shell = palette(name)
    for k, v in t.items(): print(f'  {k}: {v};')
    print(f'  --shell: {shell};')
    for line in slots(name, rgb(t['--bg'])): print(line)
