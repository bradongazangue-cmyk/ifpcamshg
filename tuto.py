#!/usr/bin/env python3
"""tuto : fabrique une vidéo tutorielle de pâtisserie à partir d'une fiche recette JSON.
100 % local et gratuit : voix Kokoro (voixoff), animations HTML/SVG rendues par Chromium, montage ffmpeg.

Usage : tuto recette.json -o sortie.mp4 [--fps 25] [--apercu]   (--apercu = quelques images PNG seulement)
"""
import argparse, json, os, shutil, subprocess, sys, tempfile, html
import numpy as np, soundfile as sf

H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import illus

E = html.escape
SR = 24000
VOIX = {"chef": ("im_nicola", 1.0), "etudiante1": ("ff_siwis", 1.0), "etudiante2": ("ff_siwis", 1.08)}
NOMS = {"chef": "Chef Bradong", "etudiante1": "Shelsea", "etudiante2": "Reine"}
TAGS = {"chef": "Chef Bradong AZANGUE NDONFACK", "etudiante1": "Shelsea", "etudiante2": "Reine"}
FIN = {"type": "fin", "titre": "Formation complète en pâtisserie", "tel": "698 836 905",
       "lieu": "Douala, Ndogbong, 50 mètres après Baba Hôtel",
       "voix": [{"qui": "chef", "texte": "Pour une formation complète en pâtisserie, rejoignez l'IFPCAM-SHG, l'École des Maîtres ! Appelez le 698 836 905. Nous sommes à Douala, Ndogbong, 50 mètres après Baba Hôtel.",
                 "dit": "Pour une formation complète en pâtisserie, rejoignez l'I F P CAM, l'École des Maîtres ! Appelez le six cent quatre-vingt-dix-huit, huit cent trente-six, neuf cent cinq. Nous sommes à Douala, quartier Ndogbong, cinquante mètres après Baba Hôtel."}],
       "apres": 2.5}
CHROME = os.environ.get("TUTO_CHROME", "/opt/pw-browsers/chromium-1243/chrome-linux64/chrome")


import re
U = ["zéro", "un", "deux", "trois", "quatre", "cinq", "six", "sept", "huit", "neuf", "dix", "onze", "douze", "treize", "quatorze", "quinze", "seize"]
D = {20: "vingt", 30: "trente", 40: "quarante", 50: "cinquante", 60: "soixante"}


def nb(n):
    """Nombre entier en toutes lettres (français, < 1 000 000)."""
    if n < 17: return U[n]
    if n < 20: return "dix-" + U[n - 10]
    if n < 70:
        d, u = divmod(n, 10); d *= 10
        return D[d] + ("" if u == 0 else " et un" if u == 1 else "-" + U[u])
    if n < 80: return "soixante" + (" et onze" if n == 71 else "-" + nb(n - 60))
    if n < 100: return "quatre-vingt" + ("s" if n == 80 else "-" + nb(n - 80))
    if n < 1000:
        c, r = divmod(n, 100)
        h = "cent" if c == 1 else U[c] + " cent" + ("s" if r == 0 else "")
        return h + ("" if r == 0 else " " + nb(r))
    m, r = divmod(n, 1000)
    return ("mille" if m == 1 else nb(m) + " mille") + ("" if r == 0 else " " + nb(r))


def parle(t):
    """Texte affiché -> texte prononcé (unités et nombres en toutes lettres)."""
    t = t.replace("IFPCAM-SHG", "I F P CAM").replace("Chef Bradong", "chef Bradong").replace("c. à soupe", "cuillère à soupe").replace("c. à café", "cuillère à café")
    t = t.replace("°C", " degrés").replace("Ø", "").replace("×", "fois").replace("n°", "numéro ").replace("%", " pour cent").replace("–", " à ").replace("⅓", "un tiers")
    unit = {"kg": "kilo", "g": "gramme", "mm": "millimètre", "cm": "centimètre", "min": "minute", "h": "heure", "L": "litre", "cl": "centilitre", "s": "seconde"}
    fem = {"min", "h", "s"}
    def u(m):
        ent, dec, un = m.group(1), m.group(2), m.group(3)
        n = int(ent)
        num = ("une" if n == 1 and un in fem and not dec else nb(n)) + (" virgule " + nb(int(dec)) if dec else "")
        return num + " " + unit[un] + ("s" if n > 1 or dec else "")
    t = re.sub(r"(\d+)(?:,(\d+))?\s?(kg|mm|cm|min|cl|g|h|L|s)\b", u, t)
    t = re.sub(r"(\d+),(\d+)", lambda m: nb(int(m.group(1))) + " virgule " + nb(int(m.group(2))), t)
    t = re.sub(r"\d+", lambda m: nb(int(m.group(0))), t)
    return t


def tts(lines, tmp):
    from kokoro_onnx import Kokoro
    K = Kokoro("/opt/voixoff/models/kokoro-v1.0.onnx", "/opt/voixoff/models/voices-v1.0.bin")
    out = []
    for i, (who, text) in enumerate(lines):
        v, sp = VOIX.get(who, VOIX["chef"])
        a, sr = K.create(text.get("dit") or parle(text["texte"]), voice=v, speed=sp, lang="fr-fr")
        assert sr == SR
        out.append(a.astype(np.float32))
    return out


def decoupe(qui, texte, t0, t1, maxc=85):
    """Coupe un long sous-titre en morceaux affichés l'un après l'autre (temps proportionnel)."""
    parts, cur = [], ""
    for w in re.split(r"(?<=[,:;.!?])\s+", texte):
        if cur and len(cur) + len(w) > maxc: parts.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    if cur: parts.append(cur)
    tot = sum(len(x) for x in parts); out, t = [], t0
    for x in parts:
        d = (t1 - t0) * len(x) / tot
        out.append({"qui": qui, "texte": x, "t0": t, "t1": t + d}); t += d
    return out


def build(recette, base):
    """Calcule le minutage, la piste voix et le HTML."""
    scenes = recette["scenes"]
    all_lines = [(l["qui"], l) for s in scenes for l in s["voix"]]
    audios = tts(all_lines, None)
    t, k, track, timeline = 0.0, 0, [], []
    for s in scenes:
        s["start"] = t
        t += s.get("avant", 0.6)
        s["lines"] = []
        for l in s["voix"]:
            a = audios[k]; k += 1
            d = len(a) / SR
            s["lines"] += decoupe(l["qui"], l["texte"], t, t + d)
            track.append((t, a))
            t += d + l.get("pause", 0.35)
        t = max(t + s.get("apres", 0.7), s["start"] + s.get("min", 0))
        s["end"] = t
    total = t + 0.5
    pcm = np.zeros(int(total * SR) + SR, np.float32)
    for t0, a in track:
        i = int(t0 * SR); pcm[i:i + len(a)] += a
    return scenes, total, pcm


def page(recette, scenes, total, vertical=False):
    r = recette
    noms = {**NOMS, **r.get("noms", {})}; tags = {**TAGS, **r.get("tags", {})}
    steps = [s for s in scenes if s.get("etape")]
    nsteps = len(steps)
    stage = []
    for i, s in enumerate(scenes):
        if s["type"] in ("titre", "fin"):
            continue
        fn = illus.LIB[s["type"]]
        stage.append(f'<div class="scene" id="sc{i}">{fn(s)}</div>')
    title = scenes[0]
    fin = next((x for x in scenes if x["type"] == "fin"), {})
    chips = "".join(f'<div class="chip">{E(c)}</div>' for c in r["infos"])
    data = [{"start": s["start"], "end": s["end"], "type": s["type"], "etape": s.get("etape"), "titre": s.get("titre", ""),
             "acteur": s.get("acteur"), "action": s.get("action", ""), "lines": s["lines"]} for s in scenes]
    return f"""<!doctype html><html class="{'v' if vertical else ''}"><head><meta charset="utf-8"><link rel="stylesheet" href="style.css"></head><body>
<div class="pattern"></div>
<div class="top"><div class="brand">IFPCAM-SHG <span>·</span> L'École des Maîtres</div><div class="rtitle">{E(r['livre'])} · Recette n°{r['numero']} — {E(r['nom'])}</div></div>
<img class="chef" id="chef" src="people/chef.png"/>
<div class="tag chef-tag">{E(tags["chef"])} <b>· formateur</b></div>
<div class="stu" id="stu1"><img class="ph" src="people/etudiante1_portrait.jpg"/><div class="tag lab" style="position:static">{E(tags["etudiante1"])} <b>· étudiante</b></div><span class="act" id="act1"></span></div>
<div class="stu" id="stu2"><img class="ph" src="people/etudiante2_portrait.jpg"/><div class="tag lab" style="position:static">{E(tags["etudiante2"])} <b>· étudiante</b></div><span class="act" id="act2"></span></div>
<div class="stage">{''.join(stage)}</div>
<div class="banner"><div class="num" id="num">★</div><div class="cap" id="cap"></div></div>
<div class="sub" id="sub"></div>
<div class="dots">{''.join(f'<div class="dot" id="d{j + 1}"></div>' for j in range(nsteps))}</div>
<div class="titlecard" id="title"><div class="tl"><div class="kicker">{E(r['livre'])} · Recette n°{r['numero']}</div>
<div class="big">{E(r['nom'])}</div><div class="chips">{chips}</div>
<div class="byline"><img src="people/chef_portrait.jpg"/><div>Avec {E(tags['chef'])},<br/>{E(tags['etudiante1'])} et {E(tags['etudiante2'])}<br/><b style="color:#ffd27a">IFPCAM-SHG · Douala</b></div></div></div>
<div class="tr"><img src="{E(title['image'])}" class="kenburns" id="titleimg"/></div></div>
<div class="fincard" id="fin"><img src="logo.png" class="finlogo"/><div class="fr">
<div class="kicker">Pour une formation complète en pâtisserie</div><div class="big2">IFPCAM-SHG</div><div class="sch">« L'École des Maîtres »</div>
<div class="fline">📞 <b>{E(fin.get('tel',''))}</b></div><div class="fline">📍 {E(fin.get('lieu',''))}</div></div></div>
<img class="logo" src="logo.png"/>
<script>
const S={json.dumps(data, ensure_ascii=False)}, N={nsteps}, NOMS={json.dumps(noms, ensure_ascii=False)};
const anims=new Map();
document.querySelectorAll('.scene').forEach(el=>anims.set(el.id, el.getAnimations({{subtree:true}})));
const tAnims=document.getElementById('title').getAnimations({{subtree:true}});
const fAnims=document.getElementById('fin').getAnimations({{subtree:true}});
function ease(x){{return x<0?0:x>1?1:x*x*(3-2*x)}}
window.seek=function(t){{
  let cur=0; S.forEach((s,i)=>{{ if(t>=s.start) cur=i; }});
  const s=S[cur];
  // titre
  const tc=document.getElementById('title');
  if(s.type==='titre'){{ tc.style.opacity=1-ease((t-(s.end-0.5))/0.5); tAnims.forEach(a=>{{a.currentTime=(t-s.start)*1000}}); }} else tc.style.opacity=0;
  const fc=document.getElementById('fin'); if(s.type==='fin'){{ fc.style.opacity=ease((t-s.start)/0.6); fAnims.forEach(a=>{{a.currentTime=(t-s.start)*1000}}); }} else fc.style.opacity=0;
  // scènes
  S.forEach((x,i)=>{{ const el=document.getElementById('sc'+i); if(!el) return;
    const vis=(i===cur)?ease((t-x.start)/0.45):0; el.style.opacity=vis;
    if(i===cur) anims.get(el.id).forEach(a=>{{a.currentTime=Math.max(0,(t-x.start))*1000}}); }});
  // bandeau
  document.getElementById('num').textContent = s.etape? s.etape : '★';
  document.getElementById('cap').textContent = s.titre;
  for(let j=1;j<=N;j++){{ const d=document.getElementById('d'+j); d.className='dot'+(s.etape===j?' on':(s.etape>j||(!s.etape&&cur>0&&S[cur].type==='conseils')?' done':'')); }}
  // sous-titres + qui parle
  let speaking=null, txt='';
  s.lines.forEach(l=>{{ if(t>=l.t0-0.1 && t<=l.t1+0.3){{ speaking=l.qui; txt=l.texte; }} }});
  if(!txt){{ const prev=s.lines.filter(l=>l.t1<t); if(prev.length && t-prev[prev.length-1].t1<0.6) txt=prev[prev.length-1].texte; }}
  const sub=document.getElementById('sub');
  sub.innerHTML = txt? '<span class="who">'+NOMS[speaking||'chef']+' : </span>'+txt : '';
  // chef : respiration + léger balancement quand il parle
  const chef=document.getElementById('chef');
  const talk = speaking==='chef'? Math.sin(t*9)*0.006+Math.sin(t*3.1)*0.8 : 0;
  chef.style.transform=`scale(${{1+Math.sin(t*1.7)*0.006}}) rotate(${{talk}}deg)`;
  // étudiantes : mise en avant quand elles agissent ou parlent
  ['etudiante1','etudiante2'].forEach((w,k)=>{{
    const el=document.getElementById('stu'+(k+1)), act=document.getElementById('act'+(k+1));
    const on = s.acteur===w || speaking===w;
    const pulse = speaking===w? 1+Math.abs(Math.sin(t*8))*0.03 : 1;
    el.style.transform=`scale(${{(on?1.08:0.9)*pulse}})`; el.style.opacity=on?1:0.55;
    act.textContent = s.acteur===w && s.action ? s.action : ''; act.style.display = act.textContent?'block':'none';
  }});
  // compteurs
  const lt=t-s.start;
  document.querySelectorAll('#sc'+cur+' [data-count]').forEach(e=>{{
    const n=+e.dataset.count, st=+e.dataset.countStart, du=+e.dataset.countDur;
    e.textContent=Math.round(n*Math.min(1,Math.max(0,(lt-st)/du)))+(e.dataset.suffix||'');
  }});
}};
</script></body></html>"""


def render(html_path, out_mp4, wav, total, fps, apercu, vertical=False):
    from playwright.sync_api import sync_playwright
    n = int(total * fps)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, args=["--allow-file-access-from-files"])
        pg = b.new_page(viewport={"width": 1080, "height": 1920} if vertical else {"width": 1920, "height": 1080})
        pg.goto("file://" + html_path); pg.wait_for_timeout(800)
        if apercu:
            for k, t in enumerate(apercu):
                pg.evaluate(f"seek({t})"); pg.screenshot(path=f"{out_mp4}_{k:02d}.png")
            b.close(); return
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(fps), "-c:v", "mjpeg", "-i", "-",
                               "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                               "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out_mp4], stdin=subprocess.PIPE)
        for i in range(n):
            pg.evaluate(f"seek({i / fps})")
            ff.stdin.write(pg.screenshot(type="jpeg", quality=90))
            if i % (fps * 10) == 0: print(f"  {i / fps:.0f}/{total:.0f} s", flush=True)
        ff.stdin.close(); ff.wait(); b.close()


def master_audio(pcm, path, music=None):
    raw = os.path.join(os.path.dirname(path), "raw.wav"); sf.write(raw, pcm, SR)
    af = ("highpass=f=80,equalizer=f=3000:t=q:w=1.5:g=2,acompressor=threshold=0.1:ratio=3:attack=8:release=120:makeup=2,"
          "aecho=0.9:0.6:28|47:0.08|0.05,alimiter=limit=0.9")
    if music:
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-stream_loop", "-1", "-i", music, "-filter_complex",
               f"[0:a]{af},aresample=48000[v];[1:a]volume=0.10,aresample=48000[m];[v][m]amix=inputs=2:duration=first:normalize=0[a]",
               "-map", "[a]", path]
    else:
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", af + ",aresample=48000", path]
    subprocess.run(cmd, check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("recette"); ap.add_argument("-o", "--out", default="tuto.mp4")
    ap.add_argument("--fps", type=int, default=25); ap.add_argument("--apercu", help="temps séparés par des virgules")
    ap.add_argument("--musique"); ap.add_argument("--vertical", action="store_true", help="format 9:16 réseaux sociaux")
    a = ap.parse_args()
    rec = json.load(open(a.recette, encoding="utf-8"))
    base = os.path.dirname(os.path.abspath(a.recette))
    work = tempfile.mkdtemp(prefix="tuto_")
    for d in ("fonts",): shutil.copytree(os.path.join(H, d), os.path.join(work, d))
    shutil.copy(os.path.join(H, "style.css"), work); shutil.copy(os.path.join(H, "logo.png"), work)
    if not any(x["type"] == "fin" for x in rec["scenes"]) and not rec.get("sans_fin"):
        rec["scenes"].append(json.loads(json.dumps(FIN)))
    for d in ("people", "images"):
        if os.path.isdir(os.path.join(base, d)): shutil.copytree(os.path.join(base, d), os.path.join(work, d))
    scenes, total, pcm = build(rec, base)
    wav = os.path.join(work, "voix.wav"); master_audio(pcm, wav, a.musique)
    hp = os.path.join(work, "index.html"); open(hp, "w", encoding="utf-8").write(page(rec, scenes, total, a.vertical))
    print(f"Durée : {total:.1f} s, {len(scenes)} scènes")
    out = os.path.abspath(a.out)
    render(hp, out, wav, total, a.fps, [float(x) for x in a.apercu.split(",")] if a.apercu else None, a.vertical)
    json.dump([{k: s[k] for k in ("type", "start", "end")} for s in scenes], open(out + ".minutage.json", "w"), indent=1)
    print(out)


if __name__ == "__main__":
    main()
