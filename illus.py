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
    circles = "".join(f'<g class="cut" style="animation-delay:{3.2 + i * 0.45:.2f}s"><circle cx="{230 + (i % 4) * 115}" cy="{250 + (i // 4) * 110}" r="44" fill="none" stroke="#b07a3c" stroke-width="5" stroke-dasharray="8 5"/></g>' for i in range(8))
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
  <g class="cutter" style="animation-delay:3s"><circle cx="0" cy="0" r="50" fill="none" stroke="#9aa3ad" stroke-width="10"/>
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
