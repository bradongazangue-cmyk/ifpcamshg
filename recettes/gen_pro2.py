"""Convertit les fiches du Tome 3 (gen_tome3.py) au format pro v2 (pro2.py) : /opt/tuto/pro2/NN-slug/recette.json"""
import json, os, re, shutil
H = os.path.dirname(os.path.abspath(__file__)); OUT = "/opt/tuto/pro2"
IMG = "/tmp/pdfimg/im-{:03d}.jpg"
S1, S2 = "etudiante1", "etudiante2"  # Ant (photo du haut), Shelsea (photo du bas)
N1, N2 = "Ant", "Shelsea"
PROPRES = {1, 4, 5, 6, 7, 9, 10, 11, 14, 16, 19, 20, 23, 24}
CREDITS = {2: "Elumineau, CC BY-SA 4.0", 3: "Thomon, CC BY-SA 4.0", 8: "Kimberly Vardeman, CC BY 2.0", 12: "Bernard Leprêtre, CC BY-SA 2.5",
           13: "Jessica Fiess-Hill, CC BY 2.0", 15: "Afrolems, CC BY-SA 4.0", 17: "Valereee, CC0", 18: "Minette Lontsie, CC BY-SA 4.0",
           21: "Willis Lam, CC BY-SA 2.0", 22: "Mitchellhobbs, CC BY-SA 4.0"}
C = lambda t, **k: {"qui": "chef", "texte": t, **k}
E1 = lambda t: {"qui": S1, "texte": t}
E2 = lambda t: {"qui": S2, "texte": t}


def ikey(n):
    n = n.lower()
    for k, ws in [("sucre_glace", ["sucre glace"]), ("lait_poudre", ["lait en poudre"]), ("pie", ["fonds cuits", "tartelettes de"]),
                  ("custard", ["crème pâtissière", "chantilly", "crème liquide"]), ("honey_pot", ["nappage", "caramel", "confiture"]),
                  ("farine", ["farine", "semoule"]), ("maizena", ["maïzena"]), ("levure", ["levure"]), ("amande", ["amande"]),
                  ("jaune", ["jaune"]), ("oeuf", ["œuf"]), ("beurre", ["beurre", "margarine", "matière grasse"]), ("sucre", ["sucre"]),
                  ("sel", ["sel"]), ("huile", ["huile"]), ("arome", ["arôme", "vanille", "zeste", "colorant"]), ("lait", ["lait", "yaourt"]),
                  ("eau", ["eau"]), ("strawberry", ["fruit"]), ("stabil", ["stabilisateur"])]:
        if any(w in n for w in ws): return k
    return "sparkles"


MOTS = {"sucre_glace": ["sucre glace"], "lait_poudre": ["lait en poudre"], "farine": ["farine"], "maizena": ["maïzena"], "levure": ["levure"],
        "amande": ["amande"], "jaune": ["jaune"], "oeuf": ["œuf"], "beurre": ["beurre"], "sucre": ["sucre"], "sel": ["sel"], "huile": ["huile"],
        "arome": ["arôme", "vanille", "zeste"], "lait": ["lait", "yaourt"], "eau": [" eau"], "strawberry": ["fruit"], "custard": ["crème liquide", "chantilly"]}
CLEAN = lambda s: re.sub(r"\s*\([^)]*\)", "", s).strip()
HOOKS = ["{Nom}, version pro ! Restez jusqu'au bout : je vous montre tout, étape par étape.",
         "Voici le secret pour réussir {art} à chaque fois. Suivez-moi !",
         "Aujourd'hui à l'IFPCAM-SHG : {art}. La vraie méthode de pâtissier, étape par étape !"]
REPL = ["Je m'en occupe, Chef !", "C'est parti !", "Regardez bien la texture !", "Comme ça, Chef ?", "Facile quand on connaît la technique !", "Ça sent déjà bon !"]
WOW = [("Waouh, Chef ! C'est magnifique !", "Et voilà le travail ! Bravo les filles."), ("Chef, on dirait celles d'une boutique !", "C'est ça, la méthode IFPCAM-SHG !"),
       ("Je peux goûter, Chef ?", "Bien sûr ! Vous l'avez mérité.")]
RTYPE = {"four": "Ça sent déjà bon !", "friture": "Attention, ça chauffe !", "froid": "Je m'en occupe, Chef !", "pousse": "Elle a bien gonflé, Chef !", "glace": "Hmm, c'est bien onctueux !"}
REPL = ["C'est parti, Chef !", "Regardez bien la texture !", "Comme ça, Chef ?", "Facile quand on connaît la technique !"]
ASTUCE = {"repos_froid": "le froid raffermit le beurre : la pâte se travaille sans coller.",
          "four": "chaque four est différent : surveillez la coloration les dernières minutes.",
          "pousse": "couvrez la pâte et gardez-la au tiède, à l'abri des courants d'air.",
          "friture": "vérifiez la température de l'huile au thermomètre : trop chaude, l'intérieur reste cru.",
          "pocher": "tenez la poche bien verticale et serrez régulièrement.",
          "etaler": "farinez légèrement le plan de travail, jamais trop."}
COUL = {"chocolat": "#7b4a2a", "cacao": "#7b4a2a", "caramel": "#c8843a"}


def R(num, slug, nom, article, img, infos, ingr, etapes, points, conservation, mise=None, fin_eleve=None):
    art = article.split(",")[0].strip()
    cles = []
    for n, q in ingr:
        cles.append((ikey(n), q, CLEAN(n)))
    items = [{"e": k, "q": q, "n": n} for k, q, n in cles[:9]]
    sc = [{"type": "hook", "image": "images/photo.jpg", "kicker": "RECETTE PRO · TOME 3", "sous": " · ".join(infos[:1] + infos[-1:]), "min": 6,
           "voix": [C(HOOKS[num % 3].format(Nom=nom, art=art))]},
          {"type": "ingredients", "acteur": S1, "action": "pèse tout", "items": items,
           "voix": [C(f"Je suis le Chef Bradong, avec {N1}, et {N2}. Pour {CLEAN(infos[0])}, il nous faut : " + ", ".join(CLEAN(n).split(",")[0].lower() for _, _, n in cles[:9]) + "."),
                    E1(mise or "Chef, tout est pesé au gramme près !"), C("Parfait ! Une balance précise, c'est la base de la pâtisserie.")]}]
    vu = set()
    for i, e in enumerate(etapes, 1):
        typ, titre, action, texte = e[:4]
        p = dict(e[4]) if len(e) > 4 else {}
        extra = p.pop("voix", []); who = p.pop("acteur", S1 if i % 2 else S2)
        s = {"etape": i, "titre": titre, "acteur": who, "action": action, "min": p.pop("min", 6)}
        nt = {"bol_fouet": "bol", "ajout": "bol", "tamiser": "tamis", "repos_froid": "froid", "photo": "photo"}.get(typ, typ)
        if nt in ("bol", "tamis"):
            low = " " + (titre + " " + texte).lower()
            its = []
            for k, q, n in cles:
                if k in MOTS and any(w in low for w in MOTS[k]) and k not in [x["e"] for x in its]:
                    its.append({"e": k, "q": q, "n": n.lower()})
            s["items"] = its[:4]
            p.pop("nombre", None); p.pop("arome", None)
            for w, c in COUL.items():
                if w in low: p.setdefault("couleur", c)
            if nt == "tamis": s["outil"] = "maryse"
        if nt == "four":
            m = re.findall(r"(\d+)\s*°C", titre + " " + texte); mins = re.findall(r"(\d+)\s*min", titre + " " + texte)
            p.setdefault("temperature", int(m[0]) if m else 180); p.setdefault("minutes", int(mins[-1]) if mins else 15); s["min"] = max(s["min"], 8)
        if typ in ASTUCE and typ not in vu:
            s["astuce"] = ASTUCE[typ]; vu.add(typ)
        if not extra and i % 2 == 0:
            extra = [{"qui": who, "texte": RTYPE.get(nt, REPL[(num + i) % len(REPL)])}]
        s.update(p); s["type"] = nt
        s["voix"] = [C(f"Étape {i} : {texte}")] + extra
        sc.append(s)
    w = WOW[num % 3]
    res = {"type": "resultat", "image": "images/photo.jpg", "min": 6, "voix": [E2(w[0]), C(w[1])]}
    if num in PROPRES:
        res.update(titre="Le résultat de nos étudiants", stamp="RÉALISÉ À L'IFPCAM-SHG ✨")
    else:
        res.update(titre="Le résultat attendu", stamp="RÉSULTAT PRO ✨", credit="Photo : " + CREDITS.get(num, ""))
    sc.append(res)
    pts = [["warning", x] for x in points[:2]] + [["package", "Conservation : " + conservation]]
    sc.append({"type": "conseils", "points": pts, "voix": [C(f"À retenir : {points[0][0].lower() + points[0][1:]} Conservation : {conservation} À vous de jouer !"),
                                                          E2(fin_eleve or "À bientôt pour la prochaine recette !")]})
    d = os.path.join(OUT, f"{num:02d}-{slug}"); os.makedirs(os.path.join(d, "images"), exist_ok=True)
    shutil.copy(IMG.format(img), os.path.join(d, "images", "photo.jpg"))
    if not os.path.exists(os.path.join(d, "people")): os.symlink("/opt/tuto/work/people", os.path.join(d, "people"))
    json.dump({"livre": "Tome 3", "numero": num, "nom": nom, "infos": infos, "scenes": sc}, open(os.path.join(d, "recette.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return d


src = open(os.path.join(H, "gen_tome3.py"), encoding="utf-8").read()
body = src[src.index("ALL = []"):]
body = body[:body.index("\nif __name__")] if "\nif __name__" in body else body
exec(body, globals())
print(len(ALL), "fiches")
