#!/usr/bin/env python3
"""tuto pro v2 : TikTok 1080x1920 « ultra pro ».
Nouveautés : caméra virtuelle (zooms, gros plans sur le bol à chaque ingrédient, changements de plan),
mise en avant de celui qui parle (zoom sur l'étudiante, le Chef avance), fonds variés avec les photos
de l'atelier, Chef en fond flouté, montage de l'atelier avant la carte de fin, musique funk, bruitages.

Usage : pro2.py recette.json -o sortie.mp4 [--apercu 3,10,20]
"""
import argparse, json, os, re, shutil, sys, tempfile, math
import numpy as np, soundfile as sf

H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import pro
from pro import E, SCENES, chunks, surligne, say, _say_raw, mix_audio
from tuto import render

NOMS = {"chef": "Chef Bradong", "etudiante1": "Ant", "etudiante2": "Shelsea"}
BGS = ["bg_a13", "bg_a14", "bg_a01", "bg_a00", "bg_a15", "bg_a11", "bg_a12", "bg_a02"]
MONTAGE = [("a01.jpg", "Nos étudiants à l'atelier"), ("a07.jpg", "Une formation reconnue"), ("a09.jpg", "Ils sont fiers de leur parcours"),
           ("a11.jpg", "Avec le Chef Bradong"), ("a05.jpg", "Partenaire : La Pâtissière")]


def camera(s):
    """Images clés de la caméra [t_local, zoom, origine_x %, origine_y %]."""
    d = s["end"] - s["start"]; typ = s["type"]; pops = s.get("pops", [])
    if typ in ("hook", "resultat", "montage", "fin"):
        return [[0, 1.0, 50, 45], [d, 1.08, 50, 45]]
    if typ == "ingredients":
        return [[0, 1.0, 50, 40], [d, 1.05, 50, 40]]
    if typ == "four":
        return [[0, 1.0, 50, 40], [d * 0.45, 1.02, 50, 40], [d * 0.6, 1.05, 50, 45], [d, 1.06, 50, 45]]
    if typ == "conseils":
        return [[0, 1.0, 50, 40], [d, 1.04, 50, 40]]
    k = [[0, 1.0, 50, 42]]
    for p in pops:  # coup de zoom sur le bol à chaque ingrédient qui tombe
        k += [[max(p - 0.5, k[-1][0] + 0.05), 1.0, 50, 42], [p + 0.05, 1.12, 50, 40], [p + 0.75, 1.1, 50, 40], [p + 1.1, 1.0, 50, 42]]
    last = k[-1][0]
    if d - last > 3:  # changement de plan : gros plan lent sur la préparation
        k += [[last + 0.6, 1.0, 50, 42], [last + 0.9, 1.12, 50, 45], [d, 1.16, 50, 46]]
    else:
        k += [[d, 1.04, 50, 42]]
    return k


def sc_montage(s, r):
    n = len(MONTAGE); seg = (s["end"] - s["start"] - 0.6) / n
    out = ""
    for i, (img, txt) in enumerate(MONTAGE):
        out += f"""<div class="mshot" style="animation-delay:{0.3 + i * seg:.2f}s;animation-duration:{seg + 0.4:.2f}s"><img src="atelier/{img}"/>
<div class="mtxt">{E(txt)}</div></div>"""
    return out + '<div class="mband">IFPCAM-SHG · L\'École des Maîtres</div>'


def sc_resultat2(s, r):
    c = f'<div class="credit">{E(s["credit"])}</div>' if s.get("credit") else ""
    return pro.sc_resultat(s, r) + c


_say0 = pro.say
def _say2(qui, texte):
    return _say0(qui, re.sub(r"\bAnt\b", "Ante", texte))
pro.say = _say2
say = _say2


SCENES2 = dict(SCENES, montage=sc_montage, resultat=sc_resultat2)

CSS2 = """
.scene .cam{position:absolute;inset:0;transform-origin:50% 42%}
.scene .bgph{position:absolute;left:0;right:0;top:0;height:760px;object-fit:cover;opacity:.55}
.scene .bgveil{position:absolute;left:0;right:0;top:0;height:760px;background:linear-gradient(#fbf4e8cc,#fbf4e866 60%,#f7f4f0)}
.floatchef{position:absolute;right:-120px;top:240px;height:900px;opacity:.13;filter:blur(1px) grayscale(.2);animation:drift 12s ease-in-out infinite alternate}
@keyframes drift{from{transform:translate(0,0) rotate(-2deg)}to{transform:translate(-60px,30px) rotate(2deg)}}
.mshot{position:absolute;inset:0;opacity:0;animation-name:mshot;animation-timing-function:linear}
.mshot img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.mshot .mtxt{position:absolute;left:60px;right:60px;top:1180px;text-align:center;color:#fff;font-weight:700;font-size:62px;line-height:1.1;text-shadow:0 6px 24px #000c;-webkit-text-stroke:2px #1d1a17;paint-order:stroke fill}
@keyframes mshot{0%{opacity:0;transform:scale(1.25)}8%{opacity:1;transform:scale(1.12)}92%{opacity:1;transform:scale(1)}100%{opacity:0;transform:scale(.98)}}
.mband{position:absolute;left:0;right:0;top:300px;text-align:center;z-index:3}
.mband{display:inline-block;left:50%;transform:translateX(-50%);width:max-content;background:#e8553d;color:#fff;font-weight:700;font-size:36px;padding:10px 34px;border-radius:40px;box-shadow:0 10px 24px #0005}
#spot{position:absolute;right:40px;top:1300px;width:420px;height:420px;z-index:35;pointer-events:none;opacity:0;transform-origin:70% 80%}
#spot .ring{position:absolute;left:0;top:0;width:396px;height:396px;border-radius:50%;background:conic-gradient(#ffd27a,#e8553d,#ffd27a);padding:12px;box-shadow:0 30px 60px #0006}
#spot img{width:100%;height:100%;border-radius:50%;object-fit:cover;border:8px solid #fff}
#spot .nm{position:absolute;left:0;right:0;top:-34px;text-align:center}
#spot .nm span{display:inline-block;background:#2d2a26;color:#ffd27a;font-weight:700;font-size:40px;border-radius:40px;padding:8px 34px}
#chefglow{position:absolute;left:-60px;top:1200px;width:560px;height:560px;border-radius:50%;background:radial-gradient(#ffd27acc,#ffd27a00 70%);z-index:19;opacity:0}
.credit{position:absolute;right:40px;top:1060px;font-size:22px;color:#fff;background:#0008;padding:4px 14px;border-radius:12px;z-index:9}
.cap{z-index:50 !important}
.flash{position:absolute;inset:0;background:#fff;z-index:60;opacity:0;pointer-events:none}
"""


def build(rec):
    sc = rec["scenes"]
    if not any(x["type"] == "montage" for x in sc) and not rec.get("sans_montage"):
        sc.append({"type": "montage", "min": 7.5, "voix": [{"qui": "chef", "texte": rec.get("montage_voix",
                   f"Comme {NOMS['etudiante1']}, et {NOMS['etudiante2']}, venez apprendre la pâtisserie avec nous, à l'atelier !")}]})
    if not any(x["type"] == "fin" for x in sc):
        sc.append(json.loads(json.dumps(pro.FIN)))
    t, track = 0.0, []
    for s in sc:
        s["start"] = t; t += s.get("avant", 0.45); s["lines"] = []; s["spk"] = []
        for l in s["voix"]:
            a, sr = _say_raw(l["qui"], l["dit"]) if l.get("dit") else say(l["qui"], l["texte"])
            d = len(a) / sr
            s["lines"] += chunks(l["qui"], l["texte"], t, t + d); s["spk"].append({"qui": l["qui"], "t0": t, "t1": t + d})
            track.append((t, a, sr)); t += d + l.get("pause", 0.28)
        t = max(t + s.get("apres", 0.55), s["start"] + s.get("min", 0)); s["end"] = t
    # temps des ingrédients (pour les coups de zoom et les bruitages) : calculés par les fonctions de scène
    return sc, t + 0.3, track


def page(rec, sc):
    nsteps = sum(1 for s in sc if s.get("etape"))
    body = []
    for i, s in enumerate(sc):
        if s["type"] == "fin": continue
        inner = SCENES2[s["type"]](s, rec)
        bg = ""
        if s["type"] not in ("hook", "montage", "resultat"):
            bg = f'<img class="bgph" src="atelier/{BGS[i % len(BGS)]}.jpg"/><div class="bgveil"></div>'
            if s["type"] in ("ingredients", "conseils", "froid", "four"):
                bg += '<img class="floatchef" src="people/chef.png"/>'
        body.append(f'<div class="scene" id="sc{i}">{bg}<div class="cam" id="cam{i}">{inner}</div></div>')
    data = [{"start": s["start"], "end": s["end"], "type": s["type"], "etape": s.get("etape"), "acteur": s.get("acteur"),
             "action": s.get("action", ""), "cam": camera(s), "spk": s["spk"],
             "lines": [{**l, "html": surligne(l["texte"])} for l in s["lines"]]} for s in sc]
    T = sc[-1]["end"]
    return f"""<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="anim.css"><link rel="stylesheet" href="pro.css"><style>
.flour{{position:absolute;top:150px;width:8px;height:8px;border-radius:50%;background:#fff;box-shadow:0 0 2px #cbbfa8;animation:flour 1.2s linear infinite}}
@keyframes flour{{from{{transform:translateY(0);opacity:1}}to{{transform:translateY(160px);opacity:0}}}}
.sieveshake{{animation:sv .3s ease-in-out infinite alternate}}@keyframes sv{{from{{transform:translateX(-20px)}}to{{transform:translateX(20px)}}}}
{CSS2}</style></head><body>
<div class="wall"></div><div class="counter"></div>
{''.join(body)}
<div class="vignette"></div>
<img class="logo" src="logo.png"/>
<div class="rname" id="rname">{E(rec['nom'])}<small>{E(rec['livre'])} · Recette n°{rec['numero']} · IFPCAM-SHG</small></div>
<div class="stepbig" id="stepbig"></div>
<div class="prog"><i id="prog"></i></div>
<div id="chefglow"></div>
<img class="chef" id="chef" src="people/chef.png"/><div class="chefname" id="chefname">Chef Bradong <b>AZANGUE NDONFACK</b></div>
<div class="stu" id="stu1"><img class="ph" src="people/etudiante1_portrait.jpg"/><div class="nm">{E(NOMS['etudiante1'])}</div><span class="ac" id="ac1"></span></div>
<div class="stu" id="stu2"><img class="ph" src="people/etudiante2_portrait.jpg"/><div class="nm">{E(NOMS['etudiante2'])}</div><span class="ac" id="ac2"></span></div>
<div id="spot"><div class="ring"><img id="spotimg" src="people/etudiante1_portrait.jpg"/></div><div class="nm"><span id="spotnm"></span></div></div>
<div class="cap" id="cap"></div>
<div class="fin" id="fin"><img class="lg" src="logo.png"/><div class="k">POUR UNE FORMATION COMPLÈTE EN PÂTISSERIE</div><div class="b">IFPCAM-SHG</div>
<div class="sc">« L'École des Maîtres »</div><div class="tel">📞 698 836 905</div><div class="loc">📍 Douala, Ndogbong<br/>50 mètres après Baba Hôtel</div></div>
<div class="flash" id="flash"></div>
<script>
const S={json.dumps(data, ensure_ascii=False)}, N={nsteps}, NOMS={json.dumps(NOMS, ensure_ascii=False)}, T={T:.2f};
const A=new Map(); document.querySelectorAll('.scene').forEach(el=>A.set(el.id, el.getAnimations({{subtree:true}})));
const F=document.getElementById('fin'), FA=F.getAnimations({{subtree:true}});
const ease=x=>x<0?0:x>1?1:x*x*(3-2*x);
function cam(k,lt){{ if(lt<=k[0][0]) return k[0]; for(let i=1;i<k.length;i++){{ if(lt<=k[i][0]){{ const a=k[i-1],b=k[i],e=ease((lt-a[0])/Math.max(.001,b[0]-a[0])); return [lt,a[1]+(b[1]-a[1])*e,a[2]+(b[2]-a[2])*e,a[3]+(b[3]-a[3])*e]; }} }} return k[k.length-1]; }}
function amt(iv,t){{ let v=0; iv.forEach(x=>{{ v=Math.max(v, Math.min(ease((t-x.t0+0.15)/0.35), ease((x.t1+0.35-t)/0.35))); }}); return v; }}
window.seek=function(t){{
  let cur=0; S.forEach((s,i)=>{{ if(t>=s.start) cur=i; }}); const s=S[cur], lt=t-s.start, mode=cur%3;
  S.forEach((x,i)=>{{ const el=document.getElementById('sc'+i); if(!el) return;
    if(i===cur){{ const e=ease(lt/0.4); el.style.opacity=1;
      el.style.transform = i===0?'none': mode===0?`translateX(${{(1-e)*100}}%)`: mode===1?`scale(${{1+(1-e)*0.6}})`:`translateY(${{(1-e)*100}}%)`;
      el.style.opacity = mode===1? e : 1;
      A.get(el.id).forEach(a=>{{a.currentTime=Math.max(0,lt)*1000}});
      const c=cam(x.cam,lt), ce=el.querySelector('.zone')||document.getElementById('cam'+i); ce.style.transformOrigin=c[2]+'% '+c[3]+'%'; ce.style.transform='scale('+c[1]+')'; }}
    else if(i===cur-1 && lt<0.4){{ el.style.opacity=1; const e=ease(lt/0.4);
      el.style.transform = mode===0?`translateX(${{-e*100}}%)`: mode===1?`scale(${{1-e*0.15}})`:`translateY(${{-e*30}}%)`; }}
    else el.style.opacity=0; }});
  document.getElementById('flash').style.opacity = (cur>0 && lt<0.25)? (0.25-lt)*1.6 : 0;
  const fin=s.type==='fin', full=(s.type==='hook'||s.type==='montage'); F.style.opacity=fin?ease(lt/0.5):0; if(fin) FA.forEach(a=>{{a.currentTime=lt*1000}});
  ['rname','stepbig','stu1','stu2'].forEach(id=>document.getElementById(id).style.visibility=(fin||full)?'hidden':'visible');
  const sb=document.getElementById('stepbig'); sb.textContent=s.etape?`ÉTAPE ${{s.etape}}/${{N}}`:({{ingredients:'MISE EN PLACE',resultat:'RÉSULTAT',conseils:'À RETENIR'}}[s.type]||''); sb.style.display=sb.textContent?'block':'none';
  document.getElementById('prog').style.width=(100*t/T)+'%';
  let sp=null,h=''; s.lines.forEach(l=>{{ if(t>=l.t0-0.05&&t<=l.t1+0.25){{sp=l.qui;h=l.html;}} }});
  const cp=document.getElementById('cap'); cp.innerHTML=h?(sp!=='chef'?'<span class="who">'+NOMS[sp]+'</span><br/>':'')+h:'';
  cp.style.top=(fin||full)?'1560px':'1100px';
  // le Chef avance quand il parle
  const ca=fin?0:amt(s.spk.filter(x=>x.qui==='chef'),t);
  const chef=document.getElementById('chef'), cn=document.getElementById('chefname');
  const hide = fin || full;
  chef.style.visibility=cn.style.visibility=hide?'hidden':'visible';
  const enter = ease(lt/0.5); // le Chef entre en glissant à chaque scène
  chef.style.transform=`translate(${{(1-enter)*-500 + ca*30}}px,${{-ca*70}}px) scale(${{1+ca*0.16+Math.sin(t*1.7)*0.008+(sp==='chef'?Math.abs(Math.sin(t*7))*0.01:0)}}) rotate(${{sp==='chef'?Math.sin(t*3.1)*1.2:0}}deg)`;
  chef.style.zIndex = ca>0.3? 34 : 20; cn.style.transform=`translateY(${{-ca*70}}px)`;
  const g=document.getElementById('chefglow'); g.style.opacity=ca*0.9; g.style.transform=`translateY(${{-ca*70}}px) scale(${{0.9+ca*0.2}})`;
  // zoom sur l'étudiante qui parle
  let sa=0, who=null; ['etudiante1','etudiante2'].forEach(w=>{{ const v=amt(s.spk.filter(x=>x.qui===w),t); if(v>sa){{sa=v;who=w;}} }});
  const spot=document.getElementById('spot'); spot.style.opacity=sa; spot.style.transform=`scale(${{0.4+0.6*sa}}) translateY(${{(1-sa)*120}}px)`;
  if(who){{ document.getElementById('spotimg').src='people/'+who+'_portrait.jpg'; document.getElementById('spotnm').textContent=NOMS[who]; }}
  ['etudiante1','etudiante2'].forEach((w,k)=>{{ const el=document.getElementById('stu'+(k+1)), ac=document.getElementById('ac'+(k+1));
    const on=s.acteur===w; el.style.transform=`scale(${{on?1.1:0.86}})`; el.style.opacity=(who===w&&sa>0.2)?0:(on?1:0.6);
    ac.textContent=on&&s.action?s.action:''; ac.style.display=ac.textContent?'block':'none'; }});
  document.querySelectorAll('#sc'+cur+' [data-count]').forEach(e=>{{ const n=+e.dataset.count, st=+e.dataset.countStart, du=+e.dataset.countDur;
    e.textContent=Math.round(n*Math.min(1,Math.max(0,(lt-st)/du)))+(e.dataset.suffix||''); }});
}};
</script></body></html>"""


def mix2(track, total, pops, whoosh, out, musique):
    """Comme pro.mix_audio, avec en plus des « whoosh » aux changements de plan et une musique funk."""
    import subprocess
    R = 48000; v = np.zeros(int(total * R) + R, np.float32)
    for t0, a, sr in track:
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", "-ar", str(R), "-f", "f32le", "-"],
                             input=a.astype(np.float32).tobytes(), capture_output=True, check=True).stdout
        b = np.frombuffer(raw, np.float32); i = int(t0 * R); v[i:i + len(b)] += b[:len(v) - i]
    x = np.zeros_like(v); rng = np.random.default_rng(3)
    tt = np.arange(int(0.12 * R)) / R; pop = (np.sin(2 * np.pi * (500 + 900 * tt / 0.12) * tt) * np.exp(-tt * 40) * 0.25).astype(np.float32)
    n = int(0.45 * R); env = np.sin(np.pi * np.arange(n) / n) ** 2
    from scipy.signal import butter, lfilter
    noise = rng.standard_normal(n)
    wh = np.zeros(n)
    for k in range(0, n, 2048):  # bruit filtré dont la fréquence monte : whoosh
        f = 300 + 3000 * k / n; bb, aa = butter(2, [f / (R / 2), min(0.95, (f * 2.2) / (R / 2))], "band")
        wh[k:k + 2048] = lfilter(bb, aa, noise[k:k + 2048])
    wh = (wh / (np.abs(wh).max() + 1e-9) * env * 0.22).astype(np.float32)
    for p in pops:
        i = int(p * R)
        if 0 <= i < len(x) - len(pop): x[i:i + len(pop)] += pop
    for p in whoosh:
        i = int((p - 0.2) * R)
        if 0 <= i < len(x) - n: x[i:i + n] += wh
    wd = tempfile.mkdtemp(); sf.write(f"{wd}/v.wav", v, R); sf.write(f"{wd}/x.wav", x, R)
    vf = ("highpass=f=80,equalizer=f=200:t=q:w=1:g=2,equalizer=f=3500:t=q:w=1.3:g=3,equalizer=f=9000:t=q:w=1:g=1.5,"
          "acompressor=threshold=0.07:ratio=3.5:attack=5:release=110:makeup=2.6,aecho=0.9:0.5:22|37:0.06|0.035,alimiter=limit=0.92")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{wd}/v.wav", "-i", f"{wd}/x.wav", "-stream_loop", "-1", "-i", musique, "-filter_complex",
                    f"[0:a]{vf},asplit[v][vk];[2:a]volume=0.36,aresample={R}[m];[m][vk]sidechaincompress=threshold=0.03:ratio=7:attack=20:release=350[md];"
                    f"[v][1:a][md]amix=inputs=3:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]", "-map", "[a]", "-t", f"{total:.2f}", out], check=True)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("recette"); ap.add_argument("-o", "--out", default="pro2.mp4")
    ap.add_argument("--apercu"); ap.add_argument("--fps", type=int, default=25)
    a = ap.parse_args()
    rec = json.load(open(a.recette, encoding="utf-8")); base = os.path.dirname(os.path.abspath(a.recette))
    NOMS.update(rec.get("noms", {}))
    pro.NOMS.update(NOMS)
    work = tempfile.mkdtemp(prefix="pro2_")
    for d in ("fonts", "emoji", "atelier"): shutil.copytree(os.path.join(H, d), os.path.join(work, d))
    for f in ("pro.css", "anim.css", "logo.png"): shutil.copy(os.path.join(H, f), work)
    for d in ("people", "images"):
        if os.path.isdir(os.path.join(base, d)): shutil.copytree(os.path.join(base, d), os.path.join(work, d))
    sc, total, track = build(rec)
    html_ = page(rec, sc)  # calcule aussi s["pops"] avant la caméra
    hp = os.path.join(work, "index.html"); open(hp, "w", encoding="utf-8").write(html_)
    pops = [s["start"] + p for s in sc for p in s.get("pops", [])]
    whoosh = [s["start"] for s in sc[1:]]
    wav = os.path.join(work, "audio.wav"); mix2(track, total, pops, whoosh, wav, os.path.join(H, "musique_funk.wav"))
    print(f"Durée : {total:.1f} s, {len(sc)} scènes", flush=True)
    out = os.path.abspath(a.out)
    render(hp, out, wav, total, a.fps, [float(x) for x in a.apercu.split(",")] if a.apercu else None, vertical=True)
    if a.apercu: shutil.copy(wav, out + ".wav")
    json.dump([{"type": s["type"], "start": round(s["start"], 1), "end": round(s["end"], 1)} for s in sc], open(out + ".minutage.json", "w"))
    print(out)


if __name__ == "__main__":
    main()
