"""Illustrations for the app (pure Python, no Streamlit). Real photos in ./images/ override the drawings.
   images/california.jpg  florida.jpg  texas.jpg   (any of jpg, jpeg, png, webp)
   images/road_1.jpg ... road_5.jpg  (1 off-network, 2 rural restricted, 3 rural unrestricted, 4 urban restricted, 5 urban unrestricted)"""
import base64, pathlib

IMG = pathlib.Path(__file__).parent / "images"
_MIME = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp"}

def _hw(y):               # half-width of the perspective road at screen row y (horizon y=100)
    return 14 + (y - 100) / 120 * 176

def _rear_car(f, y, color="#c0392b", truck=False):
    hw = _hw(y); w = hw * (0.30 if not truck else 0.34); x = 200 + f * hw
    h = w * (0.52 if not truck else 0.95)
    top = y - h
    out = f'<rect x="{x-w/2:.1f}" y="{top:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{w*0.12:.1f}" fill="{color}"/>'
    if truck:
        out += f'<rect x="{x-w*0.42:.1f}" y="{top+h*0.12:.1f}" width="{w*0.84:.1f}" height="{h*0.5:.1f}" fill="#ffffff" opacity=".22"/>'
    else:
        out += (f'<rect x="{x-w*0.33:.1f}" y="{top-h*0.42:.1f}" width="{w*0.66:.1f}" height="{h*0.5:.1f}" rx="{w*0.1:.1f}" fill="{color}"/>'
                f'<rect x="{x-w*0.27:.1f}" y="{top-h*0.34:.1f}" width="{w*0.54:.1f}" height="{h*0.36:.1f}" rx="{w*0.06:.1f}" fill="#cfe8f7"/>')
    out += (f'<rect x="{x-w*0.46:.1f}" y="{top+h*0.55:.1f}" width="{w*0.18:.1f}" height="{h*0.16:.1f}" fill="#ff5252"/>'
            f'<rect x="{x+w*0.28:.1f}" y="{top+h*0.55:.1f}" width="{w*0.18:.1f}" height="{h*0.16:.1f}" fill="#ff5252"/>'
            f'<rect x="{x-w*0.44:.1f}" y="{y-h*0.08:.1f}" width="{w*0.16:.1f}" height="{h*0.14:.1f}" fill="#222"/>'
            f'<rect x="{x+w*0.28:.1f}" y="{y-h*0.08:.1f}" width="{w*0.16:.1f}" height="{h*0.14:.1f}" fill="#222"/>')
    return out

def _road(lanes, edge="#fff", bg="#444b55", dashed=True):
    """Perspective road with `lanes` lanes."""
    p = f'<polygon points="{200-14},100 {200+14},100 {200+190},220 {200-190},220" fill="{bg}"/>'
    for i in range(1, lanes):
        f = -1 + 2 * i / lanes
        p += f'<line x1="{200+f*14}" y1="100" x2="{200+f*190}" y2="220" stroke="#fff" stroke-width="2" stroke-dasharray="{"7 7" if dashed else "0"}" opacity=".85"/>'
    p += (f'<line x1="{200-12}" y1="100" x2="{200-176}" y2="220" stroke="{edge}" stroke-width="2.5"/>'
          f'<line x1="{200+12}" y1="100" x2="{200+176}" y2="220" stroke="{edge}" stroke-width="2.5"/>')
    return p

def _sky(top="#7ec8f2", bot="#e6f6ff", h=100):
    return (f'<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bot}"/></linearGradient></defs>'
            f'<rect width="400" height="{h+2}" fill="url(#sky)"/>')

def _cloud(x, y, s=1):
    return (f'<g fill="#fff" opacity=".9" transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="0" rx="22" ry="8"/>'
            f'<ellipse cx="14" cy="-5" rx="14" ry="8"/><ellipse cx="-12" cy="-4" rx="12" ry="7"/></g>')

def _side_car(x, y, color, s=1.0, truck=False):
    if truck:
        return (f'<g transform="translate({x},{y}) scale({s})"><rect x="0" y="-26" width="40" height="22" rx="2" fill="#eceff1" stroke="#b0bec5"/>'
                f'<path d="M40 -22 H56 L62 -12 V-4 H40Z" fill="{color}"/><rect x="45" y="-19" width="10" height="7" fill="#cfe8f7"/>'
                f'<circle cx="12" cy="-3" r="5" fill="#222"/><circle cx="30" cy="-3" r="5" fill="#222"/><circle cx="52" cy="-3" r="5" fill="#222"/></g>')
    return (f'<g transform="translate({x},{y}) scale({s})"><rect x="0" y="-14" width="46" height="12" rx="4" fill="{color}"/>'
            f'<path d="M9 -14 L15 -23 H31 L38 -14Z" fill="{color}"/><path d="M13 -14 L17 -21 H23 V-14Z M25 -14 V-21 H30 L35 -14Z" fill="#cfe8f7"/>'
            f'<circle cx="11" cy="-2" r="5" fill="#222"/><circle cx="35" cy="-2" r="5" fill="#222"/></g>')

# ------------------------------------------------------------------ road scenes (viewBox 400x220)
def road_scene(road_id):
    if road_id == 1:      # off-network: parking lot
        s = _sky("#8fd0f5", "#eaf7ff", 110) + '<rect y="105" width="400" height="115" fill="#59606b"/>'
        s += '<rect x="30" y="52" width="170" height="55" fill="#e0c9a6"/><rect x="30" y="46" width="170" height="8" fill="#a1553b"/>'
        s += '<rect x="46" y="66" width="34" height="30" fill="#9ed2ee"/><rect x="92" y="66" width="34" height="30" fill="#9ed2ee"/><rect x="142" y="72" width="40" height="35" fill="#6b4a2f"/>'
        s += '<rect x="250" y="40" width="5" height="70" fill="#333"/><rect x="238" y="36" width="30" height="8" fill="#333"/><circle cx="253" cy="44" r="4" fill="#fff3a0"/>'
        for i in range(8):
            x = 20 + i * 48; s += f'<line x1="{x}" y1="135" x2="{x-8}" y2="212" stroke="#fff" stroke-width="2.5" opacity=".9"/>'
        cols = ["#c0392b", "#2c6fbb", "#e5e5e5", "#2e8b57", "#222", "#e8a317", "#8e44ad"]
        for i, c in enumerate(cols):
            s += _rear_car(-0.0, 0, c) if False else ""
        for i, c in enumerate(cols):
            x = 52 + i * 48; s += (f'<rect x="{x-17}" y="165" width="34" height="19" rx="4" fill="{c}"/><rect x="{x-12}" y="153" width="24" height="15" rx="4" fill="{c}"/>'
                                   f'<rect x="{x-9}" y="156" width="18" height="10" rx="2" fill="#cfe8f7"/><rect x="{x-15}" y="178" width="8" height="6" fill="#ff5252"/><rect x="{x+7}" y="178" width="8" height="6" fill="#ff5252"/>')
        s += '<circle cx="355" cy="120" r="14" fill="#1565c0"/><text x="355" y="126" font-family="Arial" font-weight="bold" font-size="18" fill="#fff" text-anchor="middle">P</text><rect x="353" y="134" width="4" height="30" fill="#777"/>'
        s += _cloud(300, 28) + _cloud(90, 20, .8)
    elif road_id == 2:    # rural restricted: interstate through hills
        s = _sky("#74c0f0", "#e9f7ff") + '<path d="M0 100 Q60 55 140 85 T290 80 T400 95 V100Z" fill="#7fb069"/><path d="M0 100 Q90 70 200 92 T400 88 V100Z" fill="#5f9a54"/>'
        s += '<rect y="100" width="400" height="120" fill="#6fae5c"/>' + _road(4)
        s += '<rect x="300" y="132" width="3" height="30" fill="#666"/><rect x="284" y="116" width="36" height="22" rx="2" fill="#0b6e3b"/><text x="302" y="131" font-family="Arial" font-size="9" fill="#fff" text-anchor="middle" font-weight="bold">INTERSTATE</text>'
        s += _rear_car(-0.5, 150, "#2c6fbb") + _rear_car(0.52, 128, "#e5e5e5") + _rear_car(0.0, 188, "#e8a317", truck=True) + _rear_car(-0.5, 118, "#c0392b")
        s += _cloud(80, 26) + _cloud(300, 36, .9)
    elif road_id == 3:    # rural unrestricted: two-lane road, farm
        s = _sky("#86cdf4", "#f1fbff") + '<rect y="100" width="400" height="120" fill="#a8cf6a"/><rect y="100" width="400" height="22" fill="#c9b458" opacity=".6"/>'
        s += '<rect x="30" y="70" width="60" height="38" fill="#b03a2e"/><polygon points="24,72 60,48 96,72" fill="#7b241c"/><rect x="48" y="84" width="24" height="24" fill="#f4e4c1"/>'
        s += '<rect x="100" y="60" width="12" height="48" fill="#cfd8dc"/><ellipse cx="106" cy="58" rx="8" ry="6" fill="#cfd8dc"/>'
        s += '<rect x="330" y="82" width="6" height="26" fill="#6d4c41"/><circle cx="333" cy="72" r="18" fill="#3f8f4a"/><circle cx="320" cy="80" r="12" fill="#3f8f4a"/>'
        s += _road(2, bg="#4a4f58")
        for i in range(7):
            y = 110 + i * i * 2.6 + i * 4; x1 = 200 - _hw(y) - 8 - i * 3; s += f'<rect x="{x1}" y="{y-10-i*2}" width="3" height="{10+i*2}" fill="#8d6e63"/>'
        s += _rear_car(-0.45, 170, "#2c6fbb") + _rear_car(0.45, 128, "#c0392b", truck=True)
        s += _cloud(250, 30) + _cloud(60, 22, .8)
    elif road_id == 4:    # urban restricted: freeway + skyline
        s = _sky("#7ab8e8", "#eef6fb")
        for i, (x, h, c) in enumerate([(20, 45, "#6c7a89"), (50, 70, "#5d6d7e"), (82, 52, "#7f8c8d"), (118, 85, "#566573"), (160, 60, "#6c7a89"),
                                        (232, 78, "#5d6d7e"), (268, 50, "#7f8c8d"), (300, 92, "#566573"), (338, 58, "#6c7a89"), (368, 74, "#5d6d7e")]):
            s += f'<rect x="{x}" y="{100-h}" width="28" height="{h}" fill="{c}"/>'
            for r in range(int(h // 12)):
                s += f'<rect x="{x+5}" y="{100-h+5+r*12}" width="5" height="5" fill="#ffe9a8" opacity=".8"/><rect x="{x+16}" y="{100-h+5+r*12}" width="5" height="5" fill="#ffe9a8" opacity=".8"/>'
        s += '<rect y="100" width="400" height="120" fill="#8a9a8f"/>' + _road(6)
        s += '<rect x="150" y="102" width="100" height="16" fill="#0b6e3b" rx="2"/><text x="200" y="114" font-family="Arial" font-size="9" fill="#fff" text-anchor="middle" font-weight="bold">DOWNTOWN  EXIT 24</text><rect x="156" y="118" width="3" height="10" fill="#555"/><rect x="241" y="118" width="3" height="10" fill="#555"/>'
        s += _rear_car(-0.66, 165, "#e5e5e5") + _rear_car(-0.2, 190, "#c0392b") + _rear_car(0.34, 160, "#2c6fbb") + _rear_car(0.67, 208, "#222") + _rear_car(0.0, 158, "#e8a317", truck=True) + _rear_car(-0.33, 142, "#2e8b57")
    else:                 # 5 urban unrestricted: city street
        s = _sky("#9ccdf0", "#eef6fb")
        for side in (-1, 1):
            for i, (c, hh) in enumerate([("#c9b79c", 90), ("#a9b8c9", 120), ("#d6c1c1", 100)]):
                x = 8 + i * 58 if side < 0 else 400 - 8 - (i + 1) * 58 + 4
                s += f'<rect x="{x}" y="{100-hh*0.5}" width="54" height="{hh*0.5+60}" fill="{c}"/>'
                for r in range(4):
                    for q in range(3): s += f'<rect x="{x+7+q*16}" y="{100-hh*0.5+8+r*14}" width="9" height="8" fill="#6aa7d0" opacity=".8"/>'
        s += '<polygon points="186,100 214,100 400,220 0,220" fill="#444b55"/>'
        s += '<polygon points="0,220 186,100 150,100 0,175" fill="#b9b9b9"/><polygon points="400,220 214,100 250,100 400,175" fill="#b9b9b9"/>'
        for i in range(5):
            y = 196 + i * 5 if False else 0
        s += '<line x1="200" y1="100" x2="200" y2="220" stroke="#f1c40f" stroke-width="3" stroke-dasharray="9 7"/>'
        for i in range(6):
            x = 130 + i * 28; s += f'<rect x="{x}" y="196" width="16" height="22" fill="#fff" opacity=".85"/>'
        s += '<rect x="312" y="78" width="4" height="64" fill="#333"/><rect x="304" y="70" width="20" height="30" rx="3" fill="#222"/><circle cx="314" cy="77" r="4" fill="#e53935"/><circle cx="314" cy="86" r="4" fill="#555"/><circle cx="314" cy="95" r="4" fill="#555"/>'
        s += _rear_car(-0.45, 150, "#e8a317") + _rear_car(0.45, 140, "#2c6fbb", truck=True) + _rear_car(-0.45, 120, "#c0392b")
        s += _cloud(210, 26, .9)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 220">{s}</svg>'

# ------------------------------------------------------------------ state banners (viewBox 600x220)
def state_banner(state):
    if state == "California":
        s = ('<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f7b267"/><stop offset=".55" stop-color="#f4845f"/><stop offset="1" stop-color="#7a5c8f"/></linearGradient></defs>'
             '<rect width="600" height="220" fill="url(#g)"/><circle cx="470" cy="120" r="34" fill="#ffe29a" opacity=".95"/>'
             '<path d="M0 150 Q80 120 170 140 T330 135 T600 150 V220 H0Z" fill="#2e4a62" opacity=".85"/><rect y="165" width="600" height="55" fill="#294b6b"/>'
             '<path d="M0 168 H600" stroke="#4d7ea8" stroke-width="2" opacity=".6"/>'
             '<rect x="170" y="62" width="9" height="108" fill="#c0392b"/><rect x="420" y="62" width="9" height="108" fill="#c0392b"/>'
             '<rect x="165" y="95" width="19" height="5" fill="#c0392b"/><rect x="415" y="95" width="19" height="5" fill="#c0392b"/>'
             '<rect x="30" y="150" width="540" height="7" fill="#d9534f"/>'
             '<path d="M30 150 Q100 120 174 66 Q300 150 424 66 Q500 120 570 150" fill="none" stroke="#e8573f" stroke-width="3"/>')
        for x in range(60, 170, 12): s += f'<line x1="{x}" y1="150" x2="{x}" y2="{150-(170-x)*0.3:.0f}" stroke="#e8573f" stroke-width="1"/>'
        for x in range(190, 410, 12): s += f'<line x1="{x}" y1="150" x2="{x}" y2="{66+((x-299)/125)**2*84:.0f}" stroke="#e8573f" stroke-width="1"/>'
        for x in range(436, 560, 12): s += f'<line x1="{x}" y1="150" x2="{x}" y2="{150-(x-436)*-0.0-((560-x)*0.3):.0f}" stroke="#e8573f" stroke-width="1"/>'
        s += '<rect x="64" y="108" width="4" height="62" fill="#3b2a20"/><path d="M66 108 q-26 -6 -30 14 M66 108 q26 -6 30 14 M66 108 q-10 -22 -26 -18 M66 108 q10 -22 26 -18 M66 108 q0 -24 0 -26" stroke="#2f6b3a" stroke-width="5" fill="none" stroke-linecap="round"/>'
    elif state == "Florida":
        s = ('<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4fc3f7"/><stop offset="1" stop-color="#d9f4ff"/></linearGradient></defs>'
             '<rect width="600" height="220" fill="url(#g)"/><circle cx="470" cy="62" r="30" fill="#ffe66d"/>'
             '<rect y="118" width="600" height="60" fill="#1fa7c9"/><path d="M0 128 q30 -6 60 0 t60 0 t60 0 t60 0 t60 0 t60 0 t60 0 t60 0 t60 0 t60 0" fill="none" stroke="#bdeefc" stroke-width="2"/>'
             '<path d="M0 176 Q150 160 300 172 T600 168 V220 H0Z" fill="#f2dfae"/>'
             '<g fill="#fff" opacity=".95"><ellipse cx="120" cy="40" rx="30" ry="10"/><ellipse cx="145" cy="34" rx="18" ry="9"/><ellipse cx="380" cy="50" rx="26" ry="9"/></g>'
             '<polygon points="330,122 330,84 360,122" fill="#fff"/><polygon points="326,122 326,92 308,122" fill="#ffd9a0"/><path d="M304 124 H364 L356 132 H312Z" fill="#8a5a44"/>')
        for x, hgt in [(40, 54), (66, 70), (92, 46)]: s += f'<rect x="{x}" y="{118-hgt}" width="22" height="{hgt}" fill="#f8bbd0"/><rect x="{x+4}" y="{118-hgt+6}" width="14" height="4" fill="#80deea"/>'
        for x, lean in [(190, -1), (520, 1)]:
            s += (f'<path d="M{x} 190 Q{x+lean*14} 150 {x+lean*10} 104" stroke="#7b5a3a" stroke-width="7" fill="none" stroke-linecap="round"/>'
                  f'<g stroke="#2e8b3d" stroke-width="6" fill="none" stroke-linecap="round"><path d="M{x+lean*10} 104 q-30 -12 -44 8"/><path d="M{x+lean*10} 104 q30 -12 44 8"/>'
                  f'<path d="M{x+lean*10} 104 q-22 -30 -42 -22"/><path d="M{x+lean*10} 104 q22 -30 42 -22"/><path d="M{x+lean*10} 104 q0 -34 0 -40"/></g>')
    else:
        s = ('<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f6c453"/><stop offset=".6" stop-color="#ee8f4d"/><stop offset="1" stop-color="#c8553d"/></linearGradient></defs>'
             '<rect width="600" height="220" fill="url(#g)"/><circle cx="130" cy="108" r="40" fill="#ffe9a8" opacity=".9"/>'
             '<polygon points="300,18 308.8,38.6 331.2,40.6 314.2,55.4 319.5,77.3 300,65.5 280.5,77.3 285.8,55.4 268.8,40.6 291.2,38.6" fill="#fff" opacity=".95"/>'
             '<path d="M0 150 L70 118 L120 118 L170 150Z" fill="#a8452f" opacity=".7"/><path d="M360 150 L420 112 L500 112 L560 150Z" fill="#a8452f" opacity=".6"/>'
             '<rect y="148" width="600" height="72" fill="#d9a066"/><path d="M0 170 Q150 158 300 168 T600 164 V220 H0Z" fill="#c78a54"/>'
             '<g stroke="#5b3a29" stroke-width="3"><line x1="470" y1="190" x2="470" y2="120"/><line x1="452" y1="190" x2="470" y2="150"/><line x1="488" y1="190" x2="470" y2="150"/></g>'
             '<g transform="translate(470 112)"><circle r="4" fill="#5b3a29"/><g fill="#eee" stroke="#5b3a29" stroke-width="1.5"><path d="M0 0 L-6 -26 L6 -26Z"/><path d="M0 0 L26 -6 L26 6Z"/><path d="M0 0 L6 26 L-6 26Z"/><path d="M0 0 L-26 6 L-26 -6Z"/></g></g>'
             '<g stroke="#4f7a3c" stroke-width="7" stroke-linecap="round" fill="none"><path d="M60 196 V150 M60 176 q-16 0 -16 -16 M60 168 q16 0 16 -14"/><path d="M250 200 V160 M250 184 q-14 0 -14 -14 M250 176 q14 0 14 -12"/></g>'
             '<g fill="#3b2a20"><rect x="350" y="176" width="40" height="4" rx="2"/><path d="M356 176 L364 156 H378 L384 176Z"/><rect x="360" y="150" width="30" height="4" rx="2" transform="rotate(-18 375 152)"/></g>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 220" preserveAspectRatio="xMidYMid slice">{s}</svg>'

# ------------------------------------------------------------------ HTML helper
def _photo(stem):
    for ext in _MIME:
        p = IMG / f"{stem}{ext}"
        if p.exists(): return p
    return None

def image_html(kind, key, height=180):
    """Return an <img> tag. kind: 'state' (key = state name) or 'road' (key = road id 1-5)."""
    stem = key.lower() if kind == "state" else f"road_{key}"
    photo = _photo(stem)
    if photo is not None:
        uri = f"data:{_MIME[photo.suffix.lower()]};base64," + base64.b64encode(photo.read_bytes()).decode()
    else:
        svg = state_banner(key) if kind == "state" else road_scene(int(key))
        uri = "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()
    return f'<img src="{uri}" style="width:100%;height:{height}px;object-fit:cover;border-radius:10px;display:block">'
