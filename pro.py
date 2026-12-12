#!/usr/bin/env python3
"""tuto pro : vidéo tutorielle TikTok (1080x1920) riche, 100 % locale.
Voix Piper (homme « tom » pour le Chef, femme « siwis » pour les étudiantes), illustrations 3D,
photos du livre, ingrédients qui tombent dans le bol, sous-titres TikTok, musique et bruitages.

Usage : pro.py recette.json -o sortie.mp4 [--apercu 3,10,20]
"""
import argparse, glob, html, json, os, re, shutil, subprocess, sys, tempfile, wave, io
import numpy as np, soundfile as sf

H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import illus
from tuto import parle, render  # nombres en lettres, rendu Chromium -> MP4

E = html.escape
SR = 22050
NOMS = {"chef": "Chef Bradong", "etudiante1": "Shelsea", "etudiante2": "Reine"}
# prononciation : le texte affiché garde l'orthographe, la voix lit la version phonétique
PRONONCE = {"Shelsea": "Chelsea", "IFPCAM-SHG": "I F P CAM", "IFPCAM": "I F P CAM"}

# ---------- icônes d'ingrédients ----------
EMO = lambda n: f'<img src="emoji/{n}.png"/>'


def BAG(label, col="#c0392b"):
    return f'<div class="bag" style="--b:{col}"><span>{E(label)}</span></div>'


def TIN(label):
    return f'<div class="tin"><span>{E(label)}</span></div>'


def BOT(label):
    return f'<div class="bott"><i></i><span>{E(label)}</span></div>'


ICON = {
    "farine": BAG("FARINE"), "sucre": BAG("SUCRE", "#2f63b8"), "sucre_glace": BAG("SUCRE GLACE", "#8e44ad"),
    "maizena": BAG("MAÏZENA", "#e67e22"), "levure": BAG("LEVURE", "#16a085"), "amande": BAG("POUDRE D'AMANDE", "#a0643a"),
    "lait_poudre": TIN("LAIT EN POUDRE"), "arome": BOT("VANILLE"), "huile": BOT("HUILE"), "cacao": BAG("CACAO", "#5a3517"),
    "beurre": EMO("butter"), "oeuf": EMO("egg"), "jaune": EMO("egg"), "lait": EMO("glass_of_milk"), "sel": EMO("salt"),
    "eau": EMO("droplet"), "chocolat": EMO("chocolate_bar"), "citron": EMO("lemon"), "mangue": EMO("mango"),
    "ananas": EMO("pineapple"), "fraise": EMO("strawberry"), "kiwi": EMO("kiwi_fruit"), "banane": EMO("banana"),
    "coco": EMO("coconut"), "miel": EMO("honey_pot"), "glace": EMO("ice"), "creme": EMO("custard"),
}


def icon(k):
    return ICON.get(k) or (EMO(k) if os.path.exists(f"{H}/emoji/{k}.png") else BAG(k.upper()))


# ---------- voix ----------
_V = {}


def voice(name):
    if name not in _V:
        from piper import PiperVoice
        m = glob.glob(f"/opt/voix/vits-piper-fr_FR-{name}/*.onnx")[0]
        _V[name] = PiperVoice.load(m, config_path=m + ".json")
    return _V[name]


def say(qui, texte):
    from piper import SynthesisConfig
    t = texte
    for a, b in PRONONCE.items():
        t = t.replace(a, b)
    t = parle(t)
    v = voice("tom-medium" if qui == "chef" else "siwis-medium")
    cfg = SynthesisConfig(length_scale=0.95 if qui == "chef" else 0.97, noise_scale=0.6, noise_w_scale=0.75)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        v.synthesize_wav(t, w, syn_config=cfg)
    buf.seek(0); a, sr = sf.read(buf, dtype="float32")
    if qui == "etudiante2":  # Reine : voix un peu plus aiguë pour la distinguer de Shelsea
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", "-af",
                              f"asetrate={int(sr * 1.06)},aresample={sr},atempo={1 / 1.06:.4f}", "-f", "f32le", "-"],
                             input=a.tobytes(), capture_output=True, check=True).stdout
        a = np.frombuffer(raw, np.float32).copy()
    return a, sr


# ---------- sous-titres ----------
def chunks(qui, texte, t0, t1, maxc=46):
    """Sous-titres TikTok : coupe d'abord aux ponctuations, puis regroupe jusqu'à maxc caractères."""
    segs = [x for x in re.split(r"(?<=[,.!?:;…])\s+", texte) if x]
    parts = []
    for g in segs:
        while len(g) > maxc:  # segment trop long : coupe au mot le plus proche du milieu
            w = g.split(); k = len(w) // 2; parts.append(" ".join(w[:k])); g = " ".join(w[k:])
        if parts and len(parts[-1]) + len(g) + 1 <= maxc and not re.search(r"[.!?]$", parts[-1]):
            parts[-1] += " " + g
        else:
            parts.append(g)
    tot = sum(len(p) for p in parts); out, t = [], t0
    for p in parts:
        d = (t1 - t0) * len(p) / tot
        out.append({"qui": qui, "texte": p, "t0": t, "t1": t + d}); t += d
    return out


def surligne(t):
    t = html.escape(t, quote=False)
    return re.sub(r"(\d+(?:[,–-]\d+)?\s?(?:°C|g|kg|mm|cm|min|h|L)?(?![\w]))", r"<em>\1</em>", t)


# ---------- scènes ----------
def item_times(s, n):
    l = s["lines"][0] if s["lines"] else {"t0": s["start"] + 0.5, "t1": s["start"] + 4}
    a, b = l["t0"] - s["start"] + 0.5, max(l["t1"] - s["start"] - 0.3, l["t0"] - s["start"] + 0.5 + n * 0.8)
    step = max(0.7, min(1.6, (b - a) / max(n, 1)))
    return [a + i * step for i in range(n)]


def sc_hook(s, r):
    return f"""<div class="hookbg"><img src="{E(s['image'])}" class="kb"/></div><div class="hookshade"></div>
<div class="hooktxt"><div class="k zoomin" style="animation-delay:.2s">{E(s.get('kicker', 'RECETTE PRO'))}</div>
<div class="t zoomin" style="animation-delay:.6s">{E(r['nom'])}</div><div class="s slideup" style="animation-delay:1.3s">{E(s.get('sous', ''))}</div></div>
<img class="sparkle" src="emoji/sparkles.png" style="left:80px;top:380px"/><img class="sparkle" src="emoji/sparkles.png" style="right:90px;top:620px;animation-delay:.5s"/>"""


def sc_ingredients(s, r):
    items = s["items"]; ts = item_times(s, len(items))
    cells = "".join(f'<div class="icard popin" style="animation-delay:{t:.2f}s"><div class="ic">{icon(it["e"])}</div><div class="q">{E(it["q"])}</div><div class="n">{E(it["n"])}</div></div>' for it, t in zip(items, ts))
    s["pops"] = ts
    return f'<div class="stitle slideup">🧑‍🍳 La <b>mise en place</b></div><div class="igrid">{cells}</div>'


def bowl_html(s, extra=""):
    tool = s.get("outil", "fouet")
    tool_svg = {"fouet": '<svg viewBox="0 0 120 380"><rect x="52" y="0" width="16" height="170" rx="8" fill="#7a4b2a"/><path d="M60 165 C0 240 10 370 60 375 C110 370 120 240 60 165" fill="none" stroke="#b9c1ca" stroke-width="7"/><path d="M60 165 C30 240 30 370 60 375 C90 370 90 240 60 165" fill="none" stroke="#d5dbe1" stroke-width="7"/><path d="M60 165 L60 375" stroke="#b9c1ca" stroke-width="7"/></svg>',
                "maryse": '<svg viewBox="0 0 120 380"><rect x="52" y="0" width="16" height="250" rx="8" fill="#e8553d"/><path d="M20 240 Q60 225 100 240 L92 360 Q60 380 28 360 Z" fill="#f07a64"/></svg>',
                "mains": '<svg viewBox="0 0 120 380"><ellipse cx="20" cy="300" rx="60" ry="38" fill="#6b3f25"/><ellipse cx="110" cy="300" rx="60" ry="38" fill="#7a4a2c"/></svg>'}.get(tool, "")
    return f"""<div class="bowl"><div class="back"></div><div class="mix" style="--c1:{s.get('couleur', '#f2c94c')};--c2:{s.get('couleur_fin', s.get('couleur', '#f2c94c'))};--d:{s['end'] - s['start']:.1f}s"><div class="swirl"></div></div>
<div class="tool {tool}">{tool_svg}</div>{extra}<div class="front"></div><div class="shadow"></div></div>"""


def falling(s, items):
    ts = item_times(s, len(items)); s["pops"] = [t + 0.75 for t in ts]; out = ""
    for k, (it, t) in enumerate(zip(items, ts)):
        x0 = [-260, 260, -120, 200, -220, 140][k % 6]
        out += f'<div class="item fall" style="left:440px;top:180px;--x0:{x0}px;--x1:{x0 // 6}px;animation-delay:{t:.2f}s"><div class="ic">{icon(it["e"])}</div></div>'
        out += f'<div class="chip chipin" style="left:{[110, 560, 140, 590, 120, 570][k % 6]}px;top:{[60, 130, 200, 60, 130, 200][k % 6]}px;animation-delay:{t + 0.6:.2f}s">+ <b>{E(it["q"])}</b> {E(it["n"])}</div>'
        out += f'<div class="splash" style="animation-delay:{t + 0.8:.2f}s"></div>'
    return out


def stitle(s):
    return f'<div class="stitle slideup">{E(s["titre"])}</div>'


def tip(s):
    if not s.get("astuce"): return ""
    d = max(2.0, (s["end"] - s["start"]) * 0.55)
    return f'<div class="tip slideup" style="animation-delay:{d:.1f}s"><img src="emoji/light_bulb.png"/><b>Astuce du Chef :</b> {E(s["astuce"])}</div>'


def sc_bol(s, r):
    return stitle(s) + f'<div class="zone">{falling(s, s.get("items", []))}{bowl_html(s)}</div>' + tip(s)


def sc_tamis(s, r):
    sieve = '<svg viewBox="0 0 800 300" style="position:absolute;left:140px;top:-40px;width:800px;height:300px;z-index:7" class="sieveshake"><ellipse cx="300" cy="150" rx="190" ry="50" fill="#eef1f4" stroke="#8d969f" stroke-width="8"/><ellipse cx="300" cy="150" rx="170" ry="40" fill="#fffaf0"/><rect x="480" y="140" width="250" height="22" rx="11" fill="#8d969f"/></svg>'
    flour = "".join(f'<i class="flour" style="left:{300 + (k * 41) % 300}px;animation-delay:{(k * 0.11) % 1.2:.2f}s"></i>' for k in range(40))
    return stitle(s) + f'<div class="zone">{falling(s, s.get("items", []))}{bowl_html({**s, "outil": s.get("outil", "maryse")}, sieve + flour)}</div>' + tip(s)


def sc_svg(fn):
    def f(s, r):
        return stitle(s) + f'<div class="zone"><div class="svgwrap">{fn(s)}</div>{falling(s, s.get("items", []))}</div>' + tip(s)
    return f


def sc_froid(s, r):
    deco = '<img class="pop" src="emoji/snowflake.png" style="position:absolute;right:80px;top:0;width:140px;animation-delay:.8s"/><img class="pop" src="emoji/alarm_clock.png" style="position:absolute;left:70px;top:20px;width:130px;animation-delay:1.2s"/>'
    return stitle(s) + f'<div class="zone"><div class="svgwrap">{illus.repos_froid(s)}</div>{deco}</div>' + tip(s)


def sc_four(s, r):
    gals = "".join(f'<div class="gal" style="left:{60 + i * 125}px"></div>' for i in range(4))
    return stitle(s) + f"""<div class="zone"><div class="oven"><div class="panel"><div class="knob"></div><div class="knob"></div><div class="temp">{E(str(s['temperature']))}°C</div></div>
<div class="win"><div class="rack"></div>{gals}</div></div>
<div class="thermo pop" style="animation-delay:.8s"><img src="emoji/thermometer.png"/><div class="t">{E(str(s['temperature']))} °C</div></div>
<div class="timer pop" style="animation-delay:1.4s"><img src="emoji/stopwatch.png"/><div class="t" data-count="{s['minutes']}" data-count-start="1.8" data-count-dur="5" data-suffix=" min">0 min</div></div></div>""" + tip(s)


def sc_resultat(s, r):
    return f"""<div class="stitle slideup">{E(s.get('titre', 'Le résultat'))}</div><div class="frame zoomin"><img src="{E(s['image'])}" class="kb"/></div>
<div class="stamp pop" style="animation-delay:1.2s">{E(s.get('stamp', 'RÉSULTAT PRO ✨'))}</div>
<img class="sparkle" src="emoji/sparkles.png" style="left:30px;top:300px"/><img class="sparkle" src="emoji/glowing_star.png" style="right:30px;top:900px;animation-delay:.6s"/>"""


def sc_conseils(s, r):
    ic = ["warning", "light_bulb", "package", "check_mark_button"]
    cards = "".join(f'<div class="tcard popin" style="animation-delay:{0.6 + i * 1.6:.1f}s"><img src="emoji/{ic[i % 4] if not isinstance(p, list) else p[0]}.png"/>{E(p if not isinstance(p, list) else p[1])}</div>' for i, p in enumerate(s["points"]))
    return f'<div class="stitle slideup">⚠️ Les <b>points critiques</b></div><div class="tips">{cards}</div>'


SCENES = {"hook": sc_hook, "ingredients": sc_ingredients, "bol": sc_bol, "tamis": sc_tamis, "froid": sc_froid, "four": sc_four,
          "resultat": sc_resultat, "conseils": sc_conseils, "etaler": sc_svg(illus.etaler), "dorer": sc_svg(illus.dorer)}
for k in illus.LIB:
    SCENES.setdefault(k, sc_svg(illus.LIB[k]))

FIN = {"type": "fin", "voix": [{"qui": "chef", "texte": "Pour une formation complète en pâtisserie, rejoignez l'IFPCAM-SHG, l'École des Maîtres ! Appelez le 698 836 905. Nous sommes à Douala, Ndogbong, 50 mètres après Baba Hôtel.",
                                "dit": "Pour une formation complète en pâtisserie, rejoignez l'I F P CAM, l'École des Maîtres ! Appelez le six cent quatre-vingt-dix-huit, huit cent trente-six, neuf cent cinq. Nous sommes à Douala, quartier Ndogbong, cinquante mètres après Baba Hôtel."}], "apres": 2.5}


def build(rec):
    sc = rec["scenes"]
    if not any(x["type"] == "fin" for x in sc):
        sc.append(json.loads(json.dumps(FIN)))
    t, track = 0.0, []
    for s in sc:
        s["start"] = t; t += s.get("avant", 0.5); s["lines"] = []
        for l in s["voix"]:
            if l.get("dit"):
                from tuto import parle as _p
                a, sr = say(l["qui"], l["dit"]) if False else _say_raw(l["qui"], l["dit"])
            else:
                a, sr = say(l["qui"], l["texte"])
            d = len(a) / sr
            s["lines"] += chunks(l["qui"], l["texte"], t, t + d)
            track.append((t, a, sr)); t += d + l.get("pause", 0.3)
        t = max(t + s.get("apres", 0.6), s["start"] + s.get("min", 0)); s["end"] = t
    return sc, t + 0.3, track


def _say_raw(qui, dit):
    """Texte déjà phonétique (champ « dit ») : pas de conversion."""
    from piper import SynthesisConfig
    v = voice("tom-medium" if qui == "chef" else "siwis-medium")
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        v.synthesize_wav(dit, w, syn_config=SynthesisConfig(length_scale=0.95, noise_scale=0.6, noise_w_scale=0.75))
    buf.seek(0); a, sr = sf.read(buf, dtype="float32"); return a, sr


def page(rec, sc):
    nsteps = sum(1 for s in sc if s.get("etape"))
    body = []
    for i, s in enumerate(sc):
        if s["type"] == "fin": continue
        body.append(f'<div class="scene" id="sc{i}">{SCENES[s["type"]](s, rec)}</div>')
    data = [{"start": s["start"], "end": s["end"], "type": s["type"], "etape": s.get("etape"), "acteur": s.get("acteur"),
             "action": s.get("action", ""), "lines": [{**l, "html": surligne(l["texte"])} for l in s["lines"]]} for s in sc]
    return f"""<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="anim.css"><link rel="stylesheet" href="pro.css"><style>
.flour{{position:absolute;top:150px;width:8px;height:8px;border-radius:50%;background:#fff;box-shadow:0 0 2px #cbbfa8;animation:flour 1.2s linear infinite}}
@keyframes flour{{from{{transform:translateY(0);opacity:1}}to{{transform:translateY(160px);opacity:0}}}}
.sieveshake{{animation:sv .3s ease-in-out infinite alternate}}@keyframes sv{{from{{transform:translateX(-20px)}}to{{transform:translateX(20px)}}}}
</style></head><body>
<div class="wall"></div><div class="counter"></div>
{''.join(body)}
<div class="vignette"></div>
<img class="logo" src="logo.png"/>
<div class="rname" id="rname">{E(rec['nom'])}<small>{E(rec['livre'])} · Recette n°{rec['numero']} · IFPCAM-SHG</small></div>
<div class="stepbig" id="stepbig"></div>
<div class="prog"><i id="prog"></i></div>
<img class="chef" id="chef" src="people/chef.png"/><div class="chefname" id="chefname">Chef Bradong <b>AZANGUE NDONFACK</b></div>
<div class="stu" id="stu1"><img class="ph" src="people/etudiante1_portrait.jpg"/><div class="nm">Shelsea</div><span class="ac" id="ac1"></span></div>
<div class="stu" id="stu2"><img class="ph" src="people/etudiante2_portrait.jpg"/><div class="nm">Reine</div><span class="ac" id="ac2"></span></div>
<div class="cap" id="cap"></div>
<div class="fin" id="fin"><img class="lg" src="logo.png"/><div class="k">POUR UNE FORMATION COMPLÈTE EN PÂTISSERIE</div><div class="b">IFPCAM-SHG</div>
<div class="sc">« L'École des Maîtres »</div><div class="tel">📞 698 836 905</div><div class="loc">📍 Douala, Ndogbong<br/>50 mètres après Baba Hôtel</div></div>
<script>
const S={json.dumps(data, ensure_ascii=False)}, N={nsteps}, NOMS={json.dumps(NOMS, ensure_ascii=False)}, T={sc[-1]['end']:.2f};
const A=new Map(); document.querySelectorAll('.scene').forEach(el=>A.set(el.id, el.getAnimations({{subtree:true}})));
const F=document.getElementById('fin'), FA=F.getAnimations({{subtree:true}});
const ease=x=>x<0?0:x>1?1:x*x*(3-2*x);
window.seek=function(t){{
  let cur=0; S.forEach((s,i)=>{{ if(t>=s.start) cur=i; }}); const s=S[cur], lt=t-s.start;
  S.forEach((x,i)=>{{ const el=document.getElementById('sc'+i); if(!el) return;
    if(i===cur){{ const e=ease(lt/0.4); el.style.opacity=1; el.style.transform=i>0?`translateX(${{(1-e)*100}}%)`:'none';
      A.get(el.id).forEach(a=>{{a.currentTime=Math.max(0,lt)*1000}}); }}
    else if(i===cur-1 && lt<0.4){{ el.style.opacity=1; el.style.transform=`translateX(${{-ease(lt/0.4)*100}}%)`; }}
    else el.style.opacity=0; }});
  const fin = s.type==='fin'; F.style.opacity = fin? ease(lt/0.5):0; if(fin) FA.forEach(a=>{{a.currentTime=lt*1000}});
  const hook = s.type==='hook';
  ['rname','stepbig','chef','chefname','stu1','stu2'].forEach(id=>document.getElementById(id).style.visibility=(fin||hook)?'hidden':'visible');
  const sb=document.getElementById('stepbig'); sb.textContent = s.etape? `ÉTAPE ${{s.etape}}/${{N}}` : ({{ingredients:'MISE EN PLACE',resultat:'RÉSULTAT',conseils:'À RETENIR'}}[s.type]||''); sb.style.display=sb.textContent?'block':'none';
  document.getElementById('prog').style.width=(100*t/T)+'%';
  let sp=null, h='';
  s.lines.forEach(l=>{{ if(t>=l.t0-0.05 && t<=l.t1+0.25){{ sp=l.qui; h=l.html; }} }});
  document.getElementById('cap').innerHTML = h? (sp!=='chef'?'<span class="who">'+NOMS[sp]+'</span><br/>':'')+h : '';
  document.getElementById('cap').style.top = (fin||hook)? '1560px' : '1100px';
  const chef=document.getElementById('chef'); const talk=sp==='chef';
  chef.style.transform=`scale(${{1+Math.sin(t*1.7)*0.008+(talk?Math.abs(Math.sin(t*7))*0.012:0)}}) rotate(${{talk?Math.sin(t*3.1)*1.2:0}}deg)`;
  ['etudiante1','etudiante2'].forEach((w,k)=>{{ const el=document.getElementById('stu'+(k+1)), ac=document.getElementById('ac'+(k+1));
    const on=s.acteur===w||sp===w; const p=sp===w?1+Math.abs(Math.sin(t*8))*0.04:1;
    el.style.transform=`scale(${{(on?1.1:0.86)*p}})`; el.style.opacity=on?1:0.6; ac.textContent=s.acteur===w&&s.action?s.action:''; ac.style.display=ac.textContent?'block':'none'; }});
  document.querySelectorAll('#sc'+cur+' [data-count]').forEach(e=>{{ const n=+e.dataset.count, st=+e.dataset.countStart, du=+e.dataset.countDur;
    e.textContent=Math.round(n*Math.min(1,Math.max(0,(lt-st)/du)))+(e.dataset.suffix||''); }});
}};
</script></body></html>"""


def mix_audio(track, total, pops, out, musique):
    R = 48000; voice_ = np.zeros(int(total * R) + R, np.float32)
    for t0, a, sr in track:
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", "-ar", str(R), "-f", "f32le", "-"],
                             input=a.astype(np.float32).tobytes(), capture_output=True, check=True).stdout
        b = np.frombuffer(raw, np.float32); i = int(t0 * R); voice_[i:i + len(b)] += b[:len(voice_) - i]
    sfx = np.zeros_like(voice_)
    tt = np.arange(int(0.12 * R)) / R; pop = (np.sin(2 * np.pi * (500 + 900 * tt / 0.12) * tt) * np.exp(-tt * 40) * 0.25).astype(np.float32)
    for p in pops:
        i = int(p * R)
        if 0 <= i < len(sfx) - len(pop): sfx[i:i + len(pop)] += pop
    wd = tempfile.mkdtemp(); sf.write(f"{wd}/v.wav", voice_, R); sf.write(f"{wd}/x.wav", sfx, R)
    vf = ("highpass=f=70,equalizer=f=180:t=q:w=1:g=2,equalizer=f=3200:t=q:w=1.4:g=2.5,acompressor=threshold=0.08:ratio=3:attack=6:release=120:makeup=2.5,"
          "aecho=0.9:0.5:24|41:0.07|0.04,alimiter=limit=0.92")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{wd}/v.wav", "-i", f"{wd}/x.wav", "-stream_loop", "-1", "-i", musique, "-filter_complex",
                    f"[0:a]{vf},asplit[v][vk];[2:a]volume=0.32,aresample={R}[m];[m][vk]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[md];"
                    f"[v][1:a][md]amix=inputs=3:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]", "-map", "[a]", "-t", f"{total:.2f}", out], check=True)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("recette"); ap.add_argument("-o", "--out", default="pro.mp4")
    ap.add_argument("--apercu"); ap.add_argument("--fps", type=int, default=25)
    a = ap.parse_args()
    rec = json.load(open(a.recette, encoding="utf-8")); base = os.path.dirname(os.path.abspath(a.recette))
    work = tempfile.mkdtemp(prefix="pro_")
    for d in ("fonts", "emoji"): shutil.copytree(os.path.join(H, d), os.path.join(work, d))
    for f in ("pro.css", "anim.css", "logo.png"): shutil.copy(os.path.join(H, f), work)
    for d in ("people", "images"):
        if os.path.isdir(os.path.join(base, d)): shutil.copytree(os.path.join(base, d), os.path.join(work, d))
    sc, total, track = build(rec)
    hp = os.path.join(work, "index.html"); open(hp, "w", encoding="utf-8").write(page(rec, sc))
    pops = [s["start"] + p for s in sc for p in s.get("pops", [])]
    wav = os.path.join(work, "audio.wav"); mix_audio(track, total, pops, wav, os.path.join(H, "musique.wav"))
    print(f"Durée : {total:.1f} s, {len(sc)} scènes", flush=True)
    out = os.path.abspath(a.out)
    render(hp, out, wav, total, a.fps, [float(x) for x in a.apercu.split(",")] if a.apercu else None, vertical=True)
    json.dump([{"type": s["type"], "start": round(s["start"], 1), "end": round(s["end"], 1)} for s in sc], open(out + ".minutage.json", "w"))
    shutil.copy(wav, out + ".wav") if a.apercu else None
    print(out)


if __name__ == "__main__":
    main()
