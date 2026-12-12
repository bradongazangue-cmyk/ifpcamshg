"""Bibliothèque d'illustrations animées (SVG + CSS) pour les tutos de pâtisserie.
Chaque fonction reçoit le dictionnaire de la scène et renvoie du HTML.
Les animations CSS sont pilotées image par image par le moteur (seek)."""
import html

E = html.escape


def _bowl(content="#f4d27a", content2=None, extra=""):
    c2 = content2 or content
    return f"""
<svg viewBox="0 0 800 560" class="ill">
  <ellipse cx="400" cy="500" rx="260" ry="26" fill="#0002"/>
  <path d="M130 250 Q140 470 400 480 Q660 470 670 250 Z" fill="url(#steel)" stroke="#9aa3ad" stroke-width="4"/>
  <ellipse cx="400" cy="250" rx="270" ry="58" fill="#dfe4ea" stroke="#9aa3ad" stroke-width="4"/>
  <ellipse cx="400" cy="262" rx="225" ry="40" class="pate" style="--c1:{content};--c2:{c2}"/>
  {extra}
  <defs><linearGradient id="steel" x1="0" x2="1"><stop offset="0" stop-color="#c9d0d8"/><stop offset=".5" stop-color="#f4f6f8"/><stop offset="1" stop-color="#aab3bd"/></linearGradient></defs>
</svg>"""


WHISK = """<g class="whisk"><g transform="translate(400 250)">
  <rect x="-9" y="-330" width="18" height="150" rx="9" fill="#7a4b2a"/>
  <path d="M0 -185 C-70 -120 -60 0 0 10 C60 0 70 -120 0 -185" fill="none" stroke="#b9c1ca" stroke-width="6"/>
  <path d="M0 -185 C-35 -120 -30 0 0 10 C30 0 35 -120 0 -185" fill="none" stroke="#b9c1ca" stroke-width="6"/>
  <path d="M0 -185 L0 10" stroke="#b9c1ca" stroke-width="6"/></g></g>"""

SPATULA = """<g class="spatula"><g transform="translate(400 250)">
  <rect x="-8" y="-330" width="16" height="230" rx="8" fill="#e8553d"/>
  <path d="M-38 -110 Q0 -125 38 -110 L30 0 Q0 15 -30 0 Z" fill="#f07a64"/></g></g>"""


def bol_fouet(s):
    tool = SPATULA if s.get("outil") == "maryse" else WHISK
    return _bowl(s.get("couleur", "#f2c94c"), s.get("couleur_fin", "#fbeec1"), tool)


def ajout(s):
    n = int(s.get("nombre", 3))
    col = s.get("couleur_ajout", "#f5a623")
    drops = "".join(f'<circle cx="{330 + i * 70}" cy="-60" r="30" fill="{col}" stroke="#d9861a" stroke-width="3" class="drop" style="animation-delay:{0.6 + i * 1.1}s"/>' for i in range(n))
    bottle = ""
    if s.get("arome"):
        bottle = f"""<g class="bottle" style="animation-delay:{0.8 + n * 1.1}s"><rect x="560" y="20" width="60" height="120" rx="14" fill="#8b5a2b"/>
        <rect x="575" y="0" width="30" height="30" fill="#5a3a1a"/><text x="590" y="95" font-size="22" text-anchor="middle" fill="#fff" font-family="Poppins">{E(s['arome'])}</text></g>"""
    return _bowl(s.get("couleur", "#fbeec1"), s.get("couleur_fin", "#f7dc8f"), drops + bottle + SPATULA)


def tamiser(s):
    parts = "".join(f'<circle cx="{300 + (i * 37) % 200}" cy="200" r="{3 + i % 3}" fill="#fff" stroke="#e5ded0" class="flour" style="animation-delay:{(i * 0.13) % 1.3:.2f}s"/>' for i in range(40))
    return f"""
<svg viewBox="0 0 800 560" class="ill">
  <ellipse cx="400" cy="520" rx="240" ry="22" fill="#0002"/>
  <path d="M160 330 Q170 500 400 508 Q630 500 640 330 Z" fill="url(#steel)" stroke="#9aa3ad" stroke-width="4"/>
  <ellipse cx="400" cy="330" rx="250" ry="52" fill="#dfe4ea" stroke="#9aa3ad" stroke-width="4"/>
  <ellipse cx="400" cy="342" rx="205" ry="36" fill="#f7e6b0"/>
  <circle cx="400" cy="360" r="10" fill="#f3e3c3" class="ball"/>
  {parts}
  <g class="sieve"><ellipse cx="400" cy="150" rx="150" ry="40" fill="#eef1f4" stroke="#8d969f" stroke-width="6"/>
  <ellipse cx="400" cy="150" rx="135" ry="32" fill="url(#mesh)"/><ellipse cx="400" cy="145" rx="120" ry="20" fill="#fffaf0"/>
  <rect x="545" y="140" width="190" height="16" rx="8" fill="#8d969f"/></g>
  <defs><pattern id="mesh" width="8" height="8" patternUnits="userSpaceOnUse"><path d="M0 0L8 8M8 0L0 8" stroke="#b3bac2" stroke-width="1"/></pattern>
  <linearGradient id="steel" x1="0" x2="1"><stop offset="0" stop-color="#c9d0d8"/><stop offset=".5" stop-color="#f4f6f8"/><stop offset="1" stop-color="#aab3bd"/></linearGradient></defs>
</svg>"""


def repos_froid(s):
    return f"""
<svg viewBox="0 0 800 560" class="ill">
  <g class="slideL"><ellipse cx="230" cy="470" rx="150" ry="20" fill="#0002"/>
  <ellipse cx="230" cy="400" rx="140" ry="80" fill="#f3e0b5"/>
  <ellipse cx="230" cy="400" rx="150" ry="90" fill="#cfe8ff55" stroke="#ffffffcc" stroke-width="6" class="film"/>
  <path d="M120 360 Q200 320 300 350" stroke="#fff" stroke-width="8" fill="none" opacity=".8" class="film"/></g>
  <g class="pop" style="animation-delay:1.6s"><rect x="470" y="90" width="230" height="380" rx="24" fill="#e8f3fb" stroke="#7fb3d5" stroke-width="6"/>
  <line x1="470" y1="210" x2="700" y2="210" stroke="#7fb3d5" stroke-width="6"/><rect x="670" y="130" width="12" height="50" rx="6" fill="#7fb3d5"/>
  <rect x="670" y="240" width="12" height="70" rx="6" fill="#7fb3d5"/>
  <text x="585" y="175" text-anchor="middle" font-size="60" fill="#3d8ec9">❄</text>
  <circle cx="585" cy="345" r="80" fill="#fff" stroke="#3d8ec9" stroke-width="6"/>
  <line x1="585" y1="345" x2="585" y2="285" stroke="#3d8ec9" stroke-width="8" stroke-linecap="round" class="hand" style="transform-origin:585px 345px"/>
  <text x="585" y="410" text-anchor="middle" font-size="30" font-family="Poppins" font-weight="700" fill="#2d6a96">{E(s.get('duree', '1 h'))}</text></g>
</svg>"""


def etaler(s):
    if s.get("detailler") is False:
        s = {**s, "diametre": ""}
    circles = "" if s.get("detailler") is False else "".join(f'<g class="cut" style="animation-delay:{3.2 + i * 0.45:.2f}s"><circle cx="{230 + (i % 4) * 115}" cy="{250 + (i // 4) * 110}" r="44" fill="none" stroke="#b07a3c" stroke-width="5" stroke-dasharray="8 5"/></g>' for i in range(8))
    return f"""
<svg viewBox="0 0 800 560" class="ill">
  <rect x="80" y="140" width="640" height="340" rx="10" fill="#fdfaf3" stroke="#e2d6bd" stroke-width="3"/>
  <rect x="150" y="185" width="500" height="250" rx="40" fill="#f2d9a0" class="flatten"/>
  <rect x="120" y="170" width="560" height="280" rx="8" fill="#ffffff66" stroke="#e2d6bd" stroke-width="2"/>
  {circles}
  <g class="roll"><rect x="80" y="230" width="640" height="56" rx="28" fill="#d9a066" stroke="#a8743f" stroke-width="4"/>
  <rect x="20" y="245" width="70" height="26" rx="13" fill="#a8743f"/><rect x="710" y="245" width="70" height="26" rx="13" fill="#a8743f"/></g>
  <g class="pop" style="animation-delay:1.2s"><rect x="560" y="60" width="200" height="60" rx="30" fill="#2d2a26"/>
  <text x="660" y="100" text-anchor="middle" font-size="30" font-family="Poppins" font-weight="700" fill="#ffd27a">{E(s.get('epaisseur', '8 mm'))}</text></g>
  <g class="cutter" style="animation-delay:3s;{'display:none' if s.get('detailler') is False else ''}"><circle cx="0" cy="0" r="50" fill="none" stroke="#9aa3ad" stroke-width="10"/>
  <text x="0" y="-62" text-anchor="middle" font-size="26" font-family="Poppins" font-weight="700" fill="#555">{E(s.get('diametre', 'Ø 6 cm'))}</text></g>
</svg>"""


def dorer(s):
    gal = "".join(f'<g transform="translate({190 + i * 140} 300)"><circle r="58" fill="#f2d9a0" stroke="#d9b16a" stroke-width="4"/><circle r="58" class="glaze" style="animation-delay:{0.5 + i * 0.35:.2f}s"/>'
                  + "".join(f'<line x1="{-40 + k * 20}" y1="-40" x2="{-40 + k * 20 + 30}" y2="40" class="rayure" style="animation-delay:{4 + i * 0.3 + k * 0.08:.2f}s"/>' for k in range(4))
                  + "".join(f'<line x1="{40 - k * 20}" y1="-40" x2="{10 - k * 20}" y2="40" class="rayure" style="animation-delay:{4.4 + i * 0.3 + k * 0.08:.2f}s"/>' for k in range(4))
                  + "</g>" for i in range(4))
    return f"""
<svg viewBox="0 0 800 560" class="ill">
  <rect x="80" y="200" width="640" height="210" rx="16" fill="#3b3b3b"/><rect x="95" y="215" width="610" height="180" rx="10" fill="#fbf6ea"/>
  {gal}
  <g class="brush"><rect x="-8" y="-150" width="16" height="120" rx="8" fill="#7a4b2a"/><path d="M-22 -35 L22 -35 L16 10 L-16 10 Z" fill="#f5c542"/></g>
  <g class="fork" style="animation-delay:3.8s"><rect x="-6" y="-170" width="12" height="110" rx="6" fill="#9aa3ad"/>
  <path d="M-24 -62 L24 -62 L24 -50 L-24 -50 Z M-24 -55 L-24 0 M-8 -55 L-8 0 M8 -55 L8 0 M24 -55 L24 0" stroke="#9aa3ad" stroke-width="6" fill="#9aa3ad"/></g>
  <g class="pop" style="animation-delay:.3s"><rect x="250" y="70" width="300" height="64" rx="32" fill="#2d2a26"/>
  <text x="400" y="113" text-anchor="middle" font-size="30" font-family="Poppins" font-weight="700" fill="#ffd27a">{E(s.get('badge', 'Dorer 2 fois'))}</text></g>
</svg>"""


def four(s):
    t = E(str(s.get("temperature", 170)))
    return f"""
<svg viewBox="0 0 800 560" class="ill">
  <rect x="110" y="70" width="460" height="420" rx="28" fill="#2f3337"/>
  <rect x="140" y="100" width="400" height="60" rx="12" fill="#1d2023"/>
  <circle cx="190" cy="130" r="18" fill="#c7ccd1"/><circle cx="250" cy="130" r="18" fill="#c7ccd1"/>
  <text x="440" y="142" text-anchor="middle" font-size="34" font-family="Poppins" font-weight="700" fill="#ff7a3c">{t}°C</text>
  <rect x="150" y="185" width="380" height="270" rx="18" fill="#3a1f0f" class="glow"/>
  <rect x="175" y="360" width="330" height="10" fill="#777"/>
  {''.join(f'<ellipse cx="{215 + i * 85}" cy="345" rx="36" ry="16" class="bake"/>' for i in range(4))}
  <g class="pop" style="animation-delay:.6s"><rect x="595" y="120" width="70" height="300" rx="35" fill="#fff" stroke="#c9c9c9" stroke-width="5"/>
  <rect x="618" y="150" width="24" height="240" rx="12" fill="#eee"/><rect x="618" y="390" width="24" height="0" rx="12" fill="#e53935" class="mercury"/>
  <circle cx="630" cy="410" r="30" fill="#e53935"/></g>
  <g class="pop" style="animation-delay:1.2s"><rect x="560" y="440" width="220" height="80" rx="40" fill="#2d2a26"/>
  <text x="670" y="494" text-anchor="middle" font-size="40" font-family="Poppins" font-weight="700" fill="#ffd27a" data-count="{int(s.get('minutes', 18))}" data-count-start="1.5" data-count-dur="{float(s.get('count_dur', 6))}" data-suffix=" min">0 min</text></g>
</svg>"""


def photo(s):
    return f'<div class="photo-wrap"><img src="{E(s["image"])}" class="kenburns"/></div>'


def ingredients(s):
    items = s["ingredients"]
    cells = "".join(f'<div class="ing pop" style="animation-delay:{0.4 + i * 0.45:.2f}s"><div class="ing-q">{E(q)}</div><div class="ing-n">{E(n)}</div></div>' for i, (n, q) in enumerate(items))
    return f'<div class="ing-grid">{cells}</div>'


def conseils(s):
    rows = "".join(f'<div class="tip pop" style="animation-delay:{0.5 + i * 1.2:.1f}s"><span class="tip-i">{E(ic)}</span><span>{E(t)}</span></div>' for i, (ic, t) in enumerate(s["points"]))
    return f'<div class="tips"><img src="{E(s["image"])}" class="tips-img kenburns"/><div class="tips-list">{rows}</div></div>'


LIB = {k: v for k, v in globals().items() if callable(v) and not k.startswith("_") and k != "E"}


# ---------- Bibliothèque étendue (recettes 2 à 24) ----------
DEFS = """<defs><linearGradient id="steel" x1="0" x2="1"><stop offset="0" stop-color="#c9d0d8"/><stop offset=".5" stop-color="#f4f6f8"/><stop offset="1" stop-color="#aab3bd"/></linearGradient>
<linearGradient id="oil" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f7c948"/><stop offset="1" stop-color="#c98a12"/></linearGradient></defs>"""


def _badge(txt, x=400, y=70, d=0.3):
    if not txt:
        return ""
    w = max(220, 26 * len(txt) + 60)
    return f'<g class="pop" style="animation-delay:{d}s"><rect x="{x - w / 2}" y="{y}" width="{w}" height="64" rx="32" fill="#2d2a26"/><text x="{x}" y="{y + 43}" text-anchor="middle" font-size="30" font-family="Poppins" font-weight="700" fill="#ffd27a">{E(txt)}</text></g>'


def _svg(body, s):
    return f'<svg viewBox="0 0 800 560" class="ill">{DEFS}{body}{_badge(s.get("badge"))}</svg>'


def _thermo(temp, x=650, y=150, d=0.6):
    return f"""<g class="pop" style="animation-delay:{d}s"><rect x="{x}" y="{y}" width="64" height="260" rx="32" fill="#fff" stroke="#c9c9c9" stroke-width="5"/>
  <rect x="{x + 21}" y="{y + 25}" width="22" height="210" rx="11" fill="#eee"/><rect x="{x + 21}" y="{y + 235}" width="22" height="0" rx="11" fill="#e53935" class="merc2" style="--h:170px"/>
  <circle cx="{x + 32}" cy="{y + 250}" r="28" fill="#e53935"/><text x="{x + 32}" y="{y - 14}" text-anchor="middle" font-size="30" font-family="Poppins" font-weight="700" fill="#e53935">{E(str(temp))}</text></g>"""


def sabler(s):
    crumbs = "".join(f'<circle cx="{290 + (i * 47) % 220}" cy="{255 + (i * 13) % 20}" r="{7 + i % 5}" fill="{"#f6e3b0" if i % 3 else "#fff3cf"}" class="crumb" style="animation-delay:{(i * 0.07) % 0.6:.2f}s"/>' for i in range(34))
    hands = '<g class="hands"><ellipse cx="340" cy="190" rx="55" ry="34" fill="#7a4a2c"/><ellipse cx="460" cy="190" rx="55" ry="34" fill="#6b3f25"/></g>'
    return _svg(f"""<ellipse cx="400" cy="500" rx="260" ry="26" fill="#0002"/>
  <path d="M130 250 Q140 470 400 480 Q660 470 670 250 Z" fill="url(#steel)" stroke="#9aa3ad" stroke-width="4"/>
  <ellipse cx="400" cy="250" rx="270" ry="58" fill="#dfe4ea" stroke="#9aa3ad" stroke-width="4"/>
  <ellipse cx="400" cy="262" rx="225" ry="40" fill="#f3e0b0"/>{crumbs}{hands}""", s)


def foncer(s):
    holes = "".join(f'<circle cx="{330 + (i % 4) * 45}" cy="{260 + (i // 4) * 40}" r="5" fill="#a87a3f" class="pop" style="animation-delay:{2 + i * 0.12:.2f}s"/>' for i in range(12))
    return _svg(f"""<ellipse cx="400" cy="460" rx="250" ry="40" fill="#0002"/>
  <ellipse cx="400" cy="300" rx="240" ry="140" fill="#b9c1ca"/><ellipse cx="400" cy="290" rx="230" ry="130" fill="#f2d9a0" class="lay"/>
  <ellipse cx="400" cy="300" rx="190" ry="100" fill="#ecc98a"/>{holes}
  <g class="fork2" style="animation-delay:1.8s"><rect x="-6" y="-150" width="12" height="100" rx="6" fill="#9aa3ad"/><path d="M-20 -55 L20 -55 M-20 -55 L-20 0 M-7 -55 L-7 0 M7 -55 L7 0 M20 -55 L20 0" stroke="#9aa3ad" stroke-width="6"/></g>""", s)


def pocher(s):
    forme = s.get("forme", "rosace")
    n = int(s.get("nombre", 8))
    items = ""
    for i in range(n):
        x, y = 190 + (i % 4) * 140, 260 + (i // 4) * 130
        d = 0.8 + i * 0.55
        if forme == "caissette":
            items += f'<g transform="translate({x} {y})"><path d="M-48 -10 L48 -10 L36 50 L-36 50 Z" fill="{s.get("couleur_moule", "#e8553d")}"/><ellipse cx="0" cy="-10" rx="44" ry="14" fill="{s.get("couleur", "#f6e3b0")}" class="fill" style="animation-delay:{d:.2f}s"/></g>'
        elif forme == "barquette":
            items += f'<g transform="translate({x} {y})"><ellipse rx="56" ry="26" fill="#b9c1ca"/><ellipse rx="44" ry="18" fill="{s.get("couleur", "#f6e3b0")}" class="fill" style="animation-delay:{d:.2f}s"/></g>'
        elif forme == "fond":
            items += f'<g transform="translate({x} {y})"><circle r="52" fill="#d9a35c"/><circle r="42" fill="{s.get("couleur", "#fff3c4")}" class="fill" style="animation-delay:{d:.2f}s"/></g>'
        else:
            items += f'<g transform="translate({x} {y})"><g class="fill" style="animation-delay:{d:.2f}s">' + "".join(f'<circle cx="{18 * __import__("math").cos(k * 0.785):.1f}" cy="{18 * __import__("math").sin(k * 0.785):.1f}" r="16" fill="{s.get("couleur", "#f6e3b0")}" stroke="#d8b36a" stroke-width="3"/>' for k in range(8)) + '<circle r="10" fill="#f1d692"/></g></g>'
    return _svg(f"""<rect x="90" y="170" width="620" height="330" rx="16" fill="#3b3b3b"/><rect x="104" y="184" width="592" height="302" rx="10" fill="#fbf6ea"/>{items}
  <g class="bag" style="--n:{n}"><path d="M-70 -230 L70 -230 L14 -40 L-14 -40 Z" fill="#e9eef3" stroke="#9aa3ad" stroke-width="4"/><path d="M-14 -40 L14 -40 L6 -10 L-6 -10 Z" fill="#9aa3ad"/></g>""", s)


def casserole(s):
    c = s.get("couleur", "#fff8e6")
    nids = "".join(f'<ellipse cx="{320 + i * 80}" cy="300" rx="34" ry="14" fill="#f2d48a" class="pop" style="animation-delay:{1 + i * 0.4}s"/>' for i in range(3)) if s.get("nouilles") else ""
    tool = WHISK.replace("translate(400 250)", "translate(400 250)") if s.get("fouet", True) else ""
    return _svg(f"""<rect x="140" y="470" width="420" height="30" rx="8" fill="#2f3337"/>
  {''.join(f'<path d="M{230 + i * 70} 470 q10 -25 0 -45" stroke="#ff7a3c" stroke-width="10" fill="none" class="flame" style="animation-delay:{i * .15}s"/>' for i in range(4))}
  <path d="M170 260 L170 420 Q170 450 200 450 L500 450 Q530 450 530 420 L530 260 Z" fill="#59616b"/>
  <rect x="530" y="270" width="150" height="20" rx="10" fill="#2f3337"/>
  <ellipse cx="350" cy="262" rx="180" ry="30" fill="#7a838d"/><ellipse cx="350" cy="268" rx="165" ry="24" class="pate" style="--c1:{c};--c2:{s.get('couleur_fin', c)}"/>
  {nids}
  {''.join(f'<path d="M{290 + i * 50} 230 q-15 -30 0 -60 q15 -30 0 -60" stroke="#ffffffbb" stroke-width="8" fill="none" class="steam" style="animation-delay:{i * .4}s"/>' for i in range(4))}
  <g transform="translate(-50 0)">{tool}</g>{_thermo(s['temperature']) if s.get('temperature') else ''}""", s)


def verser(s):
    moule = s.get("moule", "rond")
    mold = ('<rect x="380" y="340" width="300" height="130" rx="12" fill="#59616b"/><rect x="394" y="354" width="272" height="110" rx="8" fill="#3c4148"/>' if moule == "cake"
            else '<ellipse cx="530" cy="470" rx="160" ry="34" fill="#3c4148"/><rect x="370" y="360" width="320" height="110" fill="#59616b"/><ellipse cx="530" cy="360" rx="160" ry="34" fill="#7a838d"/><ellipse cx="530" cy="362" rx="148" ry="28" fill="#3c4148"/>')
    fill = ('<rect x="394" y="464" width="272" height="0" fill="{c}" class="rise" style="--h:80px"/>' if moule == "cake"
            else '<ellipse cx="530" cy="372" rx="146" ry="26" fill="{c}" class="fill" style="animation-delay:1.4s"/>').format(c=s.get("couleur", "#f2d48a"))
    fruits = "".join(f'<circle cx="{530 + 90 * __import__("math").cos(k * 0.9):.0f}" cy="{372 + 18 * __import__("math").sin(k * 0.9):.0f}" r="20" fill="#f6b73c" stroke="#e08a1e" stroke-width="3" class="pop" style="animation-delay:{0.3 + k * 0.15:.2f}s"/>' for k in range(7)) if s.get("fruits") else ""
    return _svg(f"""{mold}{fruits}{fill}
  <g class="tilt"><path d="M80 120 Q90 300 250 310 Q410 300 420 120 Z" fill="url(#steel)" stroke="#9aa3ad" stroke-width="4"/><ellipse cx="250" cy="120" rx="170" ry="38" fill="#dfe4ea" stroke="#9aa3ad" stroke-width="4"/></g>
  <path d="M420 200 Q470 260 500 360" stroke="{s.get('couleur', '#f2d48a')}" stroke-width="26" fill="none" stroke-linecap="round" class="stream"/>""", s)


def friture(s):
    n = int(s.get("nombre", 6))
    beignets = "".join(f'<circle cx="{230 + (i % 3) * 120}" cy="{290 + (i // 3) * 70}" r="{s.get("taille", 34)}" class="fry" style="animation-delay:{0.6 + i * 0.25:.2f}s"/>' for i in range(n))
    bub = "".join(f'<circle cx="{200 + (i * 53) % 360}" cy="380" r="{3 + i % 4}" fill="#fff6" class="bubble" style="animation-delay:{(i * .17) % 1.2:.2f}s"/>' for i in range(24))
    return _svg(f"""<rect x="110" y="470" width="480" height="30" rx="8" fill="#2f3337"/>
  {''.join(f'<path d="M{200 + i * 70} 470 q10 -25 0 -45" stroke="#ff7a3c" stroke-width="10" fill="none" class="flame" style="animation-delay:{i * .15}s"/>' for i in range(5))}
  <path d="M140 220 L140 420 Q140 450 170 450 L530 450 Q560 450 560 420 L560 220 Z" fill="#59616b"/>
  <rect x="152" y="250" width="396" height="190" rx="10" fill="url(#oil)"/>{bub}{beignets}
  {_thermo(str(s.get('temperature', 170)) + '°C')}""", s)


def bouler(s):
    n = int(s.get("nombre", 12))
    c = s.get("couleur", "#f3e0b5")
    balls = "".join(f'<circle cx="{170 + (i % 6) * 92}" cy="{240 + (i // 6) * 110}" r="{s.get("taille", 34)}" fill="{c}" stroke="#d9b77a" stroke-width="3" class="pop" style="animation-delay:{0.5 + i * 0.3:.2f}s"/>' for i in range(n))
    sugar = "".join(f'<circle cx="{170 + (i % 6) * 92}" cy="{240 + (i // 6) * 110}" r="{s.get("taille", 34)}" fill="#fff" class="coat" style="animation-delay:{2 + i * 0.25:.2f}s"/>' for i in range(n)) if s.get("sucre") else ""
    return _svg(f"""<rect x="90" y="160" width="620" height="330" rx="16" fill="#3b3b3b"/><rect x="104" y="174" width="592" height="302" rx="10" fill="#fbf6ea"/>{balls}{sugar}
  <text x="400" y="150" text-anchor="middle" font-size="34" font-family="Poppins" font-weight="700" fill="#b5541c" class="pop">{E(s.get('poids', ''))}</text>""", s)


def gaufrier(s):
    grid = "".join(f'<line x1="{250 + i * 50}" y1="230" x2="{250 + i * 50}" y2="430" stroke="#b77a2e" stroke-width="6"/>' for i in range(6)) + "".join(f'<line x1="230" y1="{250 + i * 45}" x2="570" y2="{250 + i * 45}" stroke="#b77a2e" stroke-width="6"/>' for i in range(5))
    return _svg(f"""<rect x="190" y="440" width="420" height="40" rx="14" fill="#2f3337"/>
  <rect x="210" y="210" width="380" height="240" rx="20" fill="#3c4148"/>
  <g class="waffle"><rect x="230" y="230" width="340" height="200" rx="10" class="bake2"/>{grid}</g>
  <g class="lid"><rect x="210" y="190" width="380" height="40" rx="14" fill="#2f3337"/><rect x="590" y="200" width="120" height="18" rx="9" fill="#2f3337"/></g>
  {''.join(f'<path d="M{300 + i * 70} 180 q-15 -30 0 -60 q15 -30 0 -60" stroke="#ffffffbb" stroke-width="8" fill="none" class="steam" style="animation-delay:{i * .4}s"/>' for i in range(4))}""", s)


def poele(s):
    tuile = s.get("mode") == "tuile"
    c = s.get("couleur", "#f4d58a")
    inner = (f'<circle cx="360" cy="300" r="130" fill="{c}" class="lace"/>' + "".join(f'<circle cx="{360 + 100 * __import__("math").cos(k):.0f}" cy="{300 + 100 * __import__("math").sin(k):.0f}" r="{10 + k % 3 * 4}" fill="#2f3337" class="pop" style="animation-delay:{1.5 + k * 0.1:.2f}s"/>' for k in range(16))
             if tuile else f'<g class="crepe"><circle cx="360" cy="300" r="150" fill="{c}" class="spread"/><circle cx="330" cy="280" r="20" fill="#d9a54a" opacity=".5"/><circle cx="400" cy="330" r="14" fill="#d9a54a" opacity=".5"/></g>')
    return _svg(f"""<rect x="110" y="480" width="500" height="26" rx="8" fill="#2f3337"/>
  {''.join(f'<path d="M{250 + i * 60} 478 q10 -22 0 -40" stroke="#ff7a3c" stroke-width="9" fill="none" class="flame" style="animation-delay:{i * .15}s"/>' for i in range(4))}
  <ellipse cx="360" cy="420" rx="200" ry="40" fill="#0002"/>
  <circle cx="360" cy="300" r="180" fill="#2f3337"/><circle cx="360" cy="300" r="165" fill="#454b52"/>
  <rect x="530" y="285" width="230" height="30" rx="15" fill="#2f3337"/>{inner}""", s)


def petrir(s):
    return _svg(f"""<ellipse cx="400" cy="500" rx="200" ry="20" fill="#0002"/>
  <rect x="470" y="90" width="120" height="400" rx="30" fill="#e8553d"/><rect x="250" y="70" width="340" height="110" rx="40" fill="#e8553d"/>
  <path d="M240 300 Q250 470 380 475 Q510 470 520 300 Z" fill="url(#steel)" stroke="#9aa3ad" stroke-width="4"/>
  <ellipse cx="380" cy="300" rx="140" ry="30" fill="#dfe4ea"/>
  <g class="knead"><ellipse cx="380" cy="350" rx="100" ry="60" fill="{s.get('couleur', '#f3e0b5')}"/></g>
  <g class="hook"><path d="M380 180 L380 300 Q380 340 350 330" stroke="#9aa3ad" stroke-width="14" fill="none" stroke-linecap="round"/></g>
  <text x="400" y="545" text-anchor="middle" font-size="28" font-family="Poppins" font-weight="700" fill="#2d6a96">{E(s.get('vitesse', ''))}</text>""", s)


def pousse(s):
    return _svg(f"""<ellipse cx="300" cy="470" rx="220" ry="24" fill="#0002"/>
  <path d="M120 300 Q130 460 300 465 Q470 460 480 300 Z" fill="#e9d9bd" stroke="#c9b48e" stroke-width="4"/>
  <g class="grow"><ellipse cx="300" cy="300" rx="170" ry="60" fill="{s.get('couleur', '#f3e0b5')}"/></g>
  <path d="M100 290 Q300 250 500 290 L500 310 Q300 280 100 310 Z" fill="#c94f3d" class="cloth"/>
  <g class="pop" style="animation-delay:.8s"><circle cx="620" cy="250" r="90" fill="#fff" stroke="#3d8ec9" stroke-width="6"/>
  <line x1="620" y1="250" x2="620" y2="185" stroke="#3d8ec9" stroke-width="8" stroke-linecap="round" class="hand" style="transform-origin:620px 250px"/>
  <text x="620" y="325" text-anchor="middle" font-size="30" font-family="Poppins" font-weight="700" fill="#2d6a96">{E(s.get('duree', '1 h'))}</text></g>
  <text x="300" y="530" text-anchor="middle" font-size="30" font-family="Poppins" font-weight="700" fill="#b5541c" class="pop" style="animation-delay:2s">× 2</text>""", s)


def tourage(s):
    return _svg(f"""<rect x="80" y="380" width="640" height="20" rx="6" fill="#e2d6bd"/>
  <g class="fold1"><rect x="120" y="300" width="560" height="70" rx="8" fill="#f2d9a0" stroke="#d9b16a" stroke-width="3"/><rect x="160" y="322" width="480" height="26" fill="#fbe38a"/></g>
  <g class="fold2"><rect x="120" y="300" width="187" height="70" rx="8" fill="#ecc98a" stroke="#c9a060" stroke-width="3"/></g>
  <g class="fold3"><rect x="493" y="300" width="187" height="70" rx="8" fill="#ecc98a" stroke="#c9a060" stroke-width="3"/></g>
  <g class="pop" style="animation-delay:3s">{''.join(f'<rect x="300" y="{150 + i * 14}" width="200" height="10" fill="{"#f2d9a0" if i % 2 == 0 else "#fbe38a"}"/>' for i in range(9))}</g>
  <g class="pop" style="animation-delay:.3s"><text x="400" y="110" text-anchor="middle" font-size="34" font-family="Poppins" font-weight="700" fill="#2d2a26">{E(s.get('tour', 'Tour'))}</text></g>""", {**s, "badge": s.get("badge")})


def croissant(s):
    return _svg("""<rect x="80" y="160" width="640" height="330" rx="16" fill="#fbf6ea" stroke="#e2d6bd" stroke-width="3"/>
  <g class="tri"><path d="M230 440 L330 440 L280 200 Z" fill="#f2d9a0" stroke="#d9b16a" stroke-width="4"/></g>
  <g transform="translate(540 330)"><g class="pop" style="animation-delay:2.2s"><path d="M-110 20 Q-60 -70 0 -60 Q60 -70 110 20 Q60 -10 0 -5 Q-60 -10 -110 20 Z" fill="#e0a64b" stroke="#b8792c" stroke-width="4"/>
  <path d="M-45 -50 Q-40 -10 -50 5 M0 -60 Q5 -20 0 -5 M45 -50 Q40 -10 50 5" stroke="#b8792c" stroke-width="4" fill="none"/></g></g>
  <text x="390" y="340" text-anchor="middle" font-size="60" fill="#2d2a26" class="pop" style="animation-delay:1.6s">➜</text>""", s)


def glace(s):
    c = s.get("couleur", "#f7c6d9")
    return _svg(f"""<rect x="250" y="60" width="300" height="300" rx="30" fill="#e9eef3" stroke="#9aa3ad" stroke-width="5"/>
  <rect x="290" y="90" width="220" height="90" rx="14" fill="#cfd8e3"/><circle cx="330" cy="135" r="16" fill="#e8553d"/><circle cx="380" cy="135" r="16" fill="#3d8ec9"/>
  <rect x="380" y="360" width="40" height="40" fill="#9aa3ad"/>
  <g class="swirl">{''.join(f'<ellipse cx="400" cy="{455 - i * 22}" rx="{60 - i * 10}" ry="16" fill="{c}" stroke="#ffffff" stroke-width="3" class="pop" style="animation-delay:{1 + i * 0.5}s"/>' for i in range(5))}</g>
  <path d="M340 470 L460 470 L400 560 Z" fill="#d9a35c" stroke="#b07a3c" stroke-width="4"/>""", s)


def bain_glace(s):
    ice = "".join(f'<rect x="{190 + (i * 61) % 420}" y="{300 + (i * 23) % 90}" width="40" height="40" rx="8" fill="#d8efff" stroke="#9cc9e8" stroke-width="3" transform="rotate({(i * 17) % 40 - 20} {210 + (i * 61) % 420} {320 + (i * 23) % 90})"/>' for i in range(14))
    return _svg(f"""<path d="M140 280 Q150 480 400 490 Q650 480 660 280 Z" fill="#bfe3fb" stroke="#7fb3d5" stroke-width="4"/>{ice}
  <path d="M250 200 Q260 360 400 365 Q540 360 550 200 Z" fill="url(#steel)" stroke="#9aa3ad" stroke-width="4"/>
  <ellipse cx="400" cy="200" rx="150" ry="34" fill="#dfe4ea"/><ellipse cx="400" cy="206" rx="132" ry="24" fill="{s.get('couleur', '#fbe6b0')}"/>
  {_thermo(s.get('temperature', '< 10°C'), 670, 140)}""", s)


def fontaine(s):
    return _svg(f"""<rect x="80" y="380" width="640" height="40" rx="8" fill="#e2d6bd"/>
  <path d="M170 380 Q200 230 400 220 Q600 230 630 380 Z" fill="#fbf3e2" stroke="#e8dcc4" stroke-width="3"/>
  <ellipse cx="400" cy="300" rx="110" ry="40" fill="#f6e9cf"/>
  {''.join(f'<circle cx="{350 + i * 50}" cy="-40" r="28" fill="#f5a623" stroke="#d9861a" stroke-width="3" class="drop2" style="animation-delay:{0.6 + i * 0.6}s"/>' for i in range(3))}
  <g class="fork3" style="animation-delay:2.8s"><rect x="-6" y="-150" width="12" height="100" rx="6" fill="#9aa3ad"/><path d="M-20 -55 L20 -55 M-20 -55 L-20 0 M-7 -55 L-7 0 M7 -55 L7 0 M20 -55 L20 0" stroke="#9aa3ad" stroke-width="6"/></g>""", s)


def decouper(s):
    strips = "".join(f'<rect x="{200 + i * 40}" y="220" width="26" height="220" rx="6" fill="#f2d48a" stroke="#d9b16a" stroke-width="2" class="pop" style="animation-delay:{1.5 + i * 0.25:.2f}s"/>' for i in range(10))
    return _svg(f"""<rect x="120" y="180" width="560" height="300" rx="12" fill="#c99a63"/>{strips}
  <g class="knife"><rect x="-10" y="-160" width="20" height="90" rx="8" fill="#2f3337"/><path d="M-14 -75 L14 -75 L10 60 L-10 40 Z" fill="#cfd6dd" stroke="#9aa3ad" stroke-width="3"/></g>""", s)


def tartelettes(s):
    fr = ["#f6b73c", "#ffd84a", "#e8553d", "#8cc63f"]
    ts = "".join(f'<g transform="translate({190 + (i % 4) * 140} {260 + (i // 4) * 140})"><circle r="56" fill="#d9a35c"/><circle r="46" fill="#fff3c4" class="fill" style="animation-delay:{0.4 + i * 0.3:.2f}s"/>'
                 + "".join(f'<circle cx="{22 * __import__("math").cos(k * 1.26):.0f}" cy="{22 * __import__("math").sin(k * 1.26):.0f}" r="14" fill="{fr[(i + k) % 4]}" class="pop" style="animation-delay:{2.6 + i * 0.3 + k * 0.08:.2f}s"/>' for k in range(5))
                 + f'<circle r="46" fill="#fff" opacity="0" class="shine" style="animation-delay:{5 + i * .2:.1f}s"/></g>' for i in range(8))
    return _svg(f'<rect x="90" y="170" width="620" height="330" rx="16" fill="#3b3b3b"/><rect x="104" y="184" width="592" height="302" rx="10" fill="#fbf6ea"/>{ts}', s)


LIB = {k: v for k, v in globals().items() if callable(v) and not k.startswith("_") and k not in ("E",)}
