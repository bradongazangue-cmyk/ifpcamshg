"""Génère les fiches JSON des recettes 2 à 24 du Tome 3 (textes fidèles au livre)."""
import json, os, shutil

OUT = os.path.dirname(os.path.abspath(__file__))
IMG = "/tmp/pdfimg/im-{:03d}.jpg"
S1, S2 = "etudiante1", "etudiante2"  # Shelsea (en haut), Reine (en bas)


def C(t, **k):
    return {"qui": "chef", "texte": t, **k}


def E1(t):
    return {"qui": S1, "texte": t}


def E2(t):
    return {"qui": S2, "texte": t}


def R(num, slug, nom, article, img, infos, ingr, etapes, points, conservation, mise=None, fin_eleve=None):
    sc = [{"type": "titre", "image": "images/photo.jpg", "titre": nom,
           "voix": [C(f"Bonjour et bienvenue à l'IFPCAM-SHG ! Je suis le Chef Bradong. Aujourd'hui, avec Shelsea et Reine, on réalise {article} du Tome 3.")]}]
    sc.append({"type": "ingredients", "titre": "Mise en place : on pèse tout", "acteur": S1, "action": "pèse les ingrédients", "ingredients": ingr,
               "voix": [C("Mise en place : on pèse tout au gramme près avant de commencer. Shelsea, c'est prêt ?"), E1(mise or "Oui Chef, tout est pesé !")]})
    for i, e in enumerate(etapes, 1):
        typ, titre, action, texte = e[:4]
        p = e[4] if len(e) > 4 else {}
        extra = p.pop("voix", [])
        who = p.pop("acteur", S1 if i % 2 else S2)
        sc.append({"type": typ, "etape": i, "titre": titre, "acteur": who, "action": action, "min": p.pop("min", 6),
                   "voix": [C(f"Étape {i} : {texte}")] + extra, **p})
    sc.append({"type": "conseils", "titre": "Points critiques et conservation", "image": "images/photo.jpg",
               "points": [["⚠️", x] for x in points] + [["📦", "Conservation : " + conservation]],
               "voix": [C(f"Le point critique à retenir : {points[0]} Conservation : {conservation} À vous de jouer !"),
                        E2(fin_eleve or "À bientôt pour la prochaine recette !")]})
    d = os.path.join(OUT, f"{num:02d}-{slug}")
    os.makedirs(os.path.join(d, "images"), exist_ok=True)
    shutil.copy(IMG.format(img), os.path.join(d, "images", "photo.jpg"))
    if not os.path.exists(os.path.join(d, "people")):
        os.symlink("/opt/tuto/work/people", os.path.join(d, "people"))
    json.dump({"livre": "Tome 3", "numero": num, "nom": nom, "infos": infos, "scenes": sc}, open(os.path.join(d, "recette.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return d


ALL = []
A = ALL.append

A(R(2, "sables-classiques", "Sablés classiques", "les sablés classiques", 4,
    ["25 sablés", "Préparation 15 min", "Repos 30 min", "Cuisson 12–15 min"],
    [["Farine", "250 g"], ["Beurre froid en dés", "100 g"], ["Sucre", "70 g"], ["Jaunes d'œufs", "2 (40 g)"], ["Levure chimique", "10 g"], ["Sel", "1 pincée"], ["Arôme au choix", "5 g"], ["Lait, si besoin", "20–30 g"]],
    [("tamiser", "Tamiser farine, levure et sel", "tamise", "on tamise la farine, la levure et le sel, puis on ajoute le beurre froid en dés."),
     ("sabler", "Sabler du bout des doigts", "sable la pâte", "on sable du bout des doigts jusqu'à obtenir une texture de sable fin.", {"voix": [E2("Chef, c'est comme du sable fin maintenant !")]}),
     ("ajout", "Sucre, puis jaunes battus avec l'arôme", "ajoute les jaunes", "on ajoute le sucre, puis les jaunes battus avec l'arôme. On rassemble sans pétrir, avec un peu de lait si la pâte s'effrite.", {"nombre": 2, "arome": "Arôme"}),
     ("repos_froid", "Filmer, 30 min au froid", "filme la pâte", "on filme et on réserve 30 minutes au froid.", {"duree": "30 min"}),
     ("etaler", "Étaler à 5 mm, détailler, piquer", "étale et détaille", "on étale à 5 mm, on détaille, on pique et on dispose sur la plaque.", {"epaisseur": "5 mm", "diametre": "", "min": 8}),
     ("four", "Cuire à 175 °C, 12 à 15 min", "enfourne", "cuisson à 175 °C, 12 à 15 minutes.", {"temperature": 175, "minutes": 15, "min": 8})],
    ["Cette pâte contient peu de beurre : elle est sèche par nature. Ajoutez le lait cuillère par cuillère."],
    "2 semaines en boîte hermétique."))

A(R(3, "pate-sablee-sucree", "Pâte sablée sucrée", "la pâte sablée sucrée, notre pâte à tarte,", 5,
    ["1 tarte de 26 cm ou 12 tartelettes", "Préparation 15 min", "Repos 2 h", "Cuisson à blanc 15–20 min"],
    [["Farine", "250 g"], ["Beurre froid", "160 g"], ["Sucre glace", "95 g"], ["Poudre d'amande", "45 g"], ["Œuf entier", "1 (50 g)"], ["Sel", "1 pincée"]],
    [("sabler", "Sabler farine, amande, sucre, sel et beurre", "sable la pâte", "on sable la farine, la poudre d'amande, le sucre et le sel avec le beurre froid en dés."),
     ("ajout", "Ajouter l'œuf et fraser", "frase la pâte", "on ajoute l'œuf battu et on frase : on écrase la pâte à la paume pour l'homogénéiser, deux fois maximum.", {"nombre": 1}),
     ("repos_froid", "Disque filmé, 2 h au froid", "filme la pâte", "on aplatit en disque, on filme et on réserve 2 heures, idéalement une nuit.", {"duree": "2 h"}),
     ("foncer", "Étaler à 3 mm, foncer, piquer", "fonce le cercle", "on étale à 3 mm, on fonce le cercle beurré, on pique le fond et on réserve 20 minutes au froid.", {"badge": "3 mm"}),
     ("four", "Cuire à blanc à 170 °C, 15–20 min", "enfourne", "cuisson à blanc à 170 °C, 15 à 20 minutes, avec du papier et des billes de cuisson les 10 premières minutes.", {"temperature": 170, "minutes": 20, "min": 9},)],
    ["Une pâte tiède colle et se rétracte à la cuisson : travaillez toujours froid."],
    "pâte crue 3 jours au froid, 2 mois au congélateur ; fond cuit 3 jours au sec."))

A(R(4, "biscuits-merveille", "Biscuits merveille", "les biscuits merveille, des sablés viennois à la poche,", 6,
    ["40 biscuits", "Préparation 20 min", "Cuisson 12–14 min"],
    [["Beurre pommade", "250 g"], ["Sucre glace", "60 g"], ["Farine", "225 g"], ["Maïzena", "75 g"], ["Sel", "1 pincée"], ["Vanille", "5 g"]],
    [("bol_fouet", "Fouetter beurre, sucre glace, sel, vanille", "fouette le beurre", "on fouette le beurre pommade avec le sucre glace, le sel et la vanille pendant 3 minutes, jusqu'à une texture mousseuse.", {"couleur": "#f2c94c", "couleur_fin": "#fff6dc"}),
     ("tamiser", "Tamiser farine et maïzena, incorporer", "incorpore à la maryse", "on tamise la farine et la maïzena, et on incorpore à la maryse sans trop mélanger."),
     ("pocher", "Pocher des rosaces de 4 cm", "poche les rosaces", "on garnit une poche avec une douille cannelée numéro 8 ou 10, et on poche des rosaces, bâtonnets ou coquilles de 4 cm.", {"forme": "rosace", "min": 7, "voix": [E1("Chef, elles gardent bien leur relief !")]}),
     ("repos_froid", "15 min au froid", "met au froid", "on réserve 15 minutes au froid pour garder le relief.", {"duree": "15 min"}),
     ("four", "Cuire à 165 °C, 12 à 14 min", "enfourne", "cuisson à 165 °C, 12 à 14 minutes : les bords doivent à peine blondir.", {"temperature": 165, "minutes": 14})],
    ["Un beurre trop mou fait couler les rosaces, trop dur il rend le pochage impossible. Visez 20 °C."],
    "2 semaines en boîte hermétique."))

A(R(5, "biscuits-au-beurre", "Biscuits au beurre", "les biscuits au beurre, aussi pâte à tartelettes,", 7,
    ["60 biscuits ou 30 fonds", "Préparation 20 min", "Repos 1 h", "Cuisson 12–15 min"],
    [["Farine", "450 g"], ["Beurre pommade", "250 g"], ["Sucre", "100 g"], ["Lait en poudre", "50 g"], ["Œufs entiers", "3 (150 g)"], ["Sel", "2 g"]],
    [("bol_fouet", "Crémer beurre, sucre et sel", "crème le beurre", "on crème le beurre, le sucre et le sel."),
     ("ajout", "Ajouter les œufs un par un", "ajoute les œufs", "on ajoute les œufs un par un, en mélangeant entre chaque ajout.", {"nombre": 3}),
     ("tamiser", "Farine + lait en poudre, en boule", "rassemble en boule", "on incorpore la farine tamisée avec le lait en poudre, et on rassemble en boule."),
     ("repos_froid", "Filmer, 1 h au froid", "filme la pâte", "on filme et on réserve une heure au froid.", {"duree": "1 h"}),
     ("etaler", "Étaler à 4 mm, détailler ou foncer", "étale et détaille", "on étale à 4 mm, puis on détaille en biscuits ou on fonce des moules à tartelettes.", {"epaisseur": "4 mm", "diametre": "", "min": 8}),
     ("four", "Cuire à 170 °C : 12 ou 15 min", "enfourne", "cuisson à 170 °C : 12 minutes pour les biscuits, 15 minutes à blanc pour les fonds.", {"temperature": 170, "minutes": 12})],
    ["Ne pas trop travailler la pâte après la farine : elle deviendrait dure."],
    "2 semaines pour les biscuits, 3 jours pour les fonds."))

A(R(6, "tartelettes-fruits", "Tartelettes crème pâtissière et fruits", "les tartelettes à la crème pâtissière et aux fruits", 8,
    ["12 tartelettes de 8 cm", "Assemblage 20 min"],
    [["Fonds cuits (fiche 3 ou 5)", "12"], ["Crème pâtissière (fiche 7)", "500 g"], ["Fruits frais", "400 g"], ["Nappage ou confiture d'abricot", "100 g"]],
    [("bol_fouet", "Lisser la crème pâtissière froide", "lisse la crème", "on lisse la crème pâtissière froide au fouet.", {"couleur": "#f7e08a", "couleur_fin": "#fbeaa8"}),
     ("pocher", "Pocher la crème jusqu'à 2 mm du bord", "poche la crème", "on poche la crème dans les fonds jusqu'à 2 mm du bord.", {"forme": "fond", "min": 7}),
     ("tartelettes", "Disposer les fruits taillés", "dispose les fruits", "on dispose les fruits taillés régulièrement : dés, éventails ou lamelles.", {"min": 8, "voix": [E1("La mangue en rose, ça rend très bien, Chef !")]}),
     ("dorer", "Napper au pinceau", "nappe les fruits", "on nappe au pinceau pour faire briller et protéger les fruits.", {"badge": "Napper"})],
    ["Garnir au dernier moment pour que le fond reste croustillant. Un voile de chocolat blanc fondu au pinceau l'imperméabilise."],
    "24 h au réfrigérateur.", mise="Oui Chef, les fonds, la crème et les fruits sont prêts !"))

A(R(7, "creme-patissiere", "Crème pâtissière", "la crème pâtissière, la crème mère de l'atelier,", 9,
    ["700 g environ", "Préparation 15 min", "Refroidissement 1 h minimum"],
    [["Lait", "500 g"], ["Jaunes d'œufs", "2 (40 g)"], ["Sucre semoule", "50 à 80 g"], ["Farine", "50 g"], ["Maïzena", "30 g"], ["Vanille", "1 gousse"], ["Sel", "1 pincée"]],
    [("casserole", "Lait à frémissement + vanille, ½ sucre, sel", "chauffe le lait", "on porte le lait à frémissement avec la vanille, la moitié du sucre et le sel.", {"fouet": False}),
     ("bol_fouet", "Blanchir les jaunes, ajouter les poudres", "blanchit les jaunes", "on blanchit les jaunes avec le reste du sucre, puis on ajoute la farine et la maïzena tamisées, sans faire mousser.", {"couleur": "#f5a623", "couleur_fin": "#f9dc8a"}),
     ("verser", "Verser ⅓ du lait chaud, reverser", "verse le lait", "on verse un tiers du lait chaud sur le mélange en fouettant, puis on reverse le tout dans la casserole.", {"couleur": "#fff3cf"}),
     ("casserole", "Cuire en fouettant, bouillir 1 à 2 min", "fouette sans arrêt", "cuisson sur feu moyen en fouettant sans arrêt. On laisse bouillir 1 à 2 minutes après les premiers bouillons.", {"couleur": "#fbeea8", "couleur_fin": "#f5d86a", "min": 8, "voix": [E2("Chef, ça épaissit d'un coup !"), C("C'est normal, l'amidon cuit. Continue de fouetter !")]}),
     ("repos_froid", "Débarrasser, filmer au contact", "filme au contact", "on débarrasse aussitôt dans un plat froid et on filme au contact.", {"duree": "Vite !"}),
     ("bain_glace", "Refroidir rapidement", "refroidit la crème", "on refroidit rapidement : plat posé sur de la glace, puis réfrigérateur.", {"temperature": "0–4°C", "couleur": "#f5d86a"}),
     ("bol_fouet", "Lisser au fouet avant usage", "lisse la crème", "avant usage, on lisse au fouet.", {"couleur": "#f5d86a", "couleur_fin": "#f8e49a"})],
    ["Une crème qui n'a pas bouilli reste goût farine et se liquéfie. Laissée tiède, c'est un risque sanitaire."],
    "24 h entre 0 et 4 °C, jamais à température ambiante."))

A(R(8, "cake-renverse-fruits", "Cake renversé aux fruits", "le cake renversé aux fruits", 11,
    ["1 moule de 22 cm, 8 parts", "Préparation 20 min", "Cuisson 35–40 min"],
    [["Œufs", "3 (150 g)"], ["Sucre semoule", "100 g"], ["Huile végétale", "100 g"], ["Farine", "100 g"], ["Levure chimique", "10 g"], ["Lait", "50 g"], ["Fruits en tranches", "300 g"], ["Caramel : sucre + eau", "100 g + 30 g"]],
    [("casserole", "Caramel au fond du moule", "fait le caramel", "le caramel : on cuit le sucre et l'eau jusqu'à une coloration ambrée, et on verse aussitôt au fond du moule.", {"couleur": "#f6e7c1", "couleur_fin": "#b5651d", "fouet": False}),
     ("verser", "Fruits en rosace sur le caramel", "dispose les fruits", "on dispose les fruits en rosace serrée sur le caramel.", {"fruits": True, "couleur": "#b5651d"}),
     ("bol_fouet", "Fouetter œufs et sucre 3 min", "fouette les œufs", "on fouette les œufs et le sucre 3 minutes, jusqu'à blanchiment.", {"couleur": "#f5b942", "couleur_fin": "#fbe7a8"}),
     ("ajout", "Huile en filet, puis lait", "verse l'huile", "on ajoute l'huile en filet, puis le lait.", {"nombre": 2, "couleur_ajout": "#f7d35c"}),
     ("tamiser", "Farine + levure, à la maryse", "incorpore à la maryse", "on incorpore la farine tamisée avec la levure, à la maryse."),
     ("verser", "Verser sur les fruits, 170 °C 35–40 min", "verse la pâte", "on verse sur les fruits et on cuit à 170 °C, 35 à 40 minutes : la lame d'un couteau doit ressortir sèche.", {"fruits": True}),
     ("photo", "Attendre 5 min et retourner", "démoule", "on attend 5 minutes, puis on retourne sur le plat de service.", {"image": "images/photo.jpg", "voix": [E1("Waouh, le caramel brille sur les fruits !")]})],
    ["Démouler tiède : froid, le caramel durcit et les fruits restent collés au moule."],
    "3 jours sous cloche."))

A(R(9, "cake-classique", "Cake classique", "le cake classique", 12,
    ["1 moule à cake de 24 cm", "Préparation 15 min", "Cuisson 40–45 min"],
    [["Œufs", "3 (150 g)"], ["Sucre", "100 g"], ["Farine", "100 g"], ["Beurre fondu ou margarine", "100 g"], ["Levure chimique", "10 g"], ["Arôme, zestes", "au choix"]],
    [("bol_fouet", "Blanchir œufs et sucre", "blanchit les œufs", "on blanchit les œufs et le sucre au fouet.", {"couleur": "#f5b942", "couleur_fin": "#fbe7a8"}),
     ("tamiser", "Ajouter farine + levure tamisées", "ajoute la farine", "on ajoute la farine tamisée avec la levure."),
     ("ajout", "Matière grasse fondue tiède + arôme", "ajoute le beurre", "on incorpore la matière grasse fondue tiède et l'arôme.", {"nombre": 2, "couleur_ajout": "#f7d35c", "arome": "Zeste"}),
     ("verser", "Remplir le moule aux ¾", "remplit le moule", "on verse dans le moule aux trois quarts.", {"moule": "cake"}),
     ("four", "Après 10 min, fendre le dessus", "fend le cake", "après 10 minutes de cuisson à 170 °C, on fend le dessus avec une lame beurrée.", {"temperature": 170, "minutes": 10}),
     ("four", "Poursuivre 30 à 35 min", "surveille la cuisson", "on poursuit la cuisson 30 à 35 minutes.", {"temperature": 170, "minutes": 35})],
    ["Ne pas trop mélanger après l'ajout de farine, sinon la mie devient élastique."],
    "5 jours filmé."))

A(R(10, "gateau-eponge", "Gâteau éponge", "le gâteau éponge, notre base sans matière grasse,", 13,
    ["1 moule de 22 cm", "Préparation 15 min", "Cuisson 25–30 min"],
    [["Œufs", "3 (150 g)"], ["Sucre", "100 g"], ["Farine", "175 g"], ["Levure chimique", "10 g"], ["Lait ou eau tiède", "60 g"]],
    [("bol_fouet", "Fouetter 5 min : triple volume, ruban", "fouette au batteur", "on fouette les œufs et le sucre 5 minutes au batteur, jusqu'à ce que le mélange triple de volume et forme un ruban.", {"couleur": "#f5b942", "couleur_fin": "#fff3cf", "min": 7, "voix": [E1("Chef, ça fait bien le ruban !")]}),
     ("ajout", "Liquide tiède en filet", "verse le lait", "on ajoute le liquide tiède en filet.", {"nombre": 2, "couleur_ajout": "#ffffff"}),
     ("tamiser", "Farine + levure, en soulevant la masse", "incorpore délicatement", "on incorpore délicatement la farine tamisée avec la levure, à la maryse, en soulevant la masse."),
     ("verser", "Cuire aussitôt à 170 °C, 25–30 min", "verse et enfourne", "on cuit aussitôt à 170 °C, 25 à 30 minutes."),
     ("photo", "Démouler sur grille", "démoule", "on démoule sur grille. C'est la base de nos gâteaux d'anniversaire, à imbiber de sirop.", {"image": "images/photo.jpg"})],
    ["Incorporer la farine délicatement : si on casse la mousse, le gâteau ne monte pas."],
    "2 jours filmé, 1 mois au congélateur."))

A(R(11, "cake-au-yaourt", "Cake au yaourt", "le cake au yaourt", 14,
    ["1 moule à cake de 26 cm", "Préparation 15 min", "Cuisson 40–45 min"],
    [["Œufs", "3 (150 g)"], ["Sucre", "100 g"], ["Matière grasse fondue", "100 g"], ["Yaourt nature", "60 g"], ["Farine", "200 g"], ["Levure chimique", "10 g"]],
    [("bol_fouet", "Fouetter œufs et sucre", "fouette les œufs", "on fouette les œufs et le sucre.", {"couleur": "#f5b942", "couleur_fin": "#fbe7a8"}),
     ("ajout", "Yaourt, puis matière grasse fondue", "ajoute le yaourt", "on ajoute le yaourt, puis la matière grasse fondue.", {"nombre": 2, "couleur_ajout": "#ffffff"}),
     ("tamiser", "Farine + levure tamisées", "incorpore la farine", "on incorpore la farine et la levure tamisées."),
     ("verser", "Cuire à 170 °C, 40 à 45 min", "verse et enfourne", "on verse dans le moule et on cuit à 170 °C, 40 à 45 minutes.", {"moule": "cake", "voix": [E2("Et la version marbrée, Chef ?"), C("Un tiers de la pâte avec 15 g de cacao et 15 g de lait, puis on alterne les deux pâtes dans le moule.")]})],
    ["Ne pas trop mélanger après la farine pour garder une mie légère."],
    "5 jours filmé."))

A(R(12, "madeleines", "Madeleines en barquettes", "les madeleines en barquettes", 15,
    ["30 barquettes", "Préparation 15 min", "Repos 2 h", "Cuisson 10–12 min"],
    [["Œufs", "4 (200 g)"], ["Sucre", "90 g"], ["Lait", "60 g"], ["Beurre fondu", "90 g"], ["Farine", "200 g"], ["Levure chimique", "10 à 12 g"], ["Zeste ou vanille", "au choix"]],
    [("bol_fouet", "Fouetter œufs et sucre", "fouette les œufs", "on fouette les œufs et le sucre jusqu'à léger blanchiment.", {"couleur": "#f5b942", "couleur_fin": "#fbe7a8"}),
     ("tamiser", "Lait, puis farine + levure", "ajoute la farine", "on ajoute le lait, puis la farine et la levure tamisées."),
     ("ajout", "Beurre fondu tiède + arôme", "ajoute le beurre", "on incorpore le beurre fondu tiède et l'arôme.", {"nombre": 2, "couleur_ajout": "#f7d35c", "arome": "Citron"}),
     ("repos_froid", "Filmer, 2 h au réfrigérateur", "filme la pâte", "on filme et on réserve au moins 2 heures au réfrigérateur.", {"duree": "2 h"}),
     ("pocher", "Remplir les moules aux ⅔", "remplit les moules", "on remplit les moules beurrés aux deux tiers, à la poche.", {"forme": "barquette", "min": 7}),
     ("four", "220 °C 4 min, puis 180 °C 6–8 min", "enfourne", "on enfourne à 210 ou 220 °C pendant 4 minutes, puis on baisse à 180 °C pour 6 à 8 minutes.", {"temperature": 220, "minutes": 12, "voix": [E1("Chef, la bosse apparaît !")]})],
    ["La bosse vient du choc thermique entre une pâte très froide et un four très chaud. Ne sautez pas le repos."],
    "4 jours en boîte hermétique."))

A(R(13, "cupcakes", "Cupcakes « debout »", "les cupcakes qui tiennent debout", 16,
    ["18 cupcakes", "Préparation 15 min", "Cuisson 18–20 min"],
    [["Œufs", "3 (150 g)"], ["Sucre", "80 g"], ["Huile", "80 g"], ["Eau", "50 g"], ["Lait en poudre", "10 g"], ["Farine", "250 g"], ["Levure chimique", "12 g"], ["Arôme", "5 g"]],
    [("bol_fouet", "Fouetter œufs et sucre", "fouette les œufs", "on fouette les œufs et le sucre.", {"couleur": "#f5b942", "couleur_fin": "#fbe7a8"}),
     ("ajout", "Huile, eau et arôme", "ajoute les liquides", "on ajoute l'huile, l'eau et l'arôme.", {"nombre": 2, "couleur_ajout": "#f7d35c", "arome": "Arôme"}),
     ("tamiser", "Farine, lait en poudre, levure", "incorpore les poudres", "on incorpore la farine, le lait en poudre et la levure tamisés, sans trop mélanger."),
     ("pocher", "Remplir les caissettes aux ⅔", "remplit les caissettes", "on remplit les caissettes aux deux tiers, à la poche.", {"forme": "caissette", "min": 7}),
     ("four", "Cuire à 180 °C, 18 à 20 min", "enfourne", "cuisson à 180 °C, 18 à 20 minutes.", {"temperature": 180, "minutes": 20}),
     ("pocher", "Refroidir sur grille, puis décorer", "décore", "on laisse refroidir complètement sur grille avant de décorer : rosace de chantilly stabilisée ou de crème au beurre, douille cannelée.", {"forme": "rosace", "couleur": "#ffffff", "min": 7})],
    ["Pour un dessus bombé, la pâte doit être épaisse et le four bien chaud dès l'enfournement."],
    "3 jours sans décor, 24 h au froid une fois décorés."))

A(R(14, "beignets-souffles", "Beignets soufflés", "les beignets soufflés, notre produit phare,", 17,
    ["80 à 90 beignets de 35 g", "Préparation 25 min", "Repos 20 min", "Friture 5–6 min"],
    [["Farine", "1 kg"], ["Œufs", "10 (500 g)"], ["Beurre pommade", "200 g"], ["Yaourt nature", "200 g"], ["Sucre", "200 g"], ["Levure chimique", "25 g"], ["Sel", "8 g"], ["Huile de friture", "3 L"]],
    [("tamiser", "Tamiser farine, levure, sel + sucre", "tamise", "on tamise la farine, la levure et le sel dans un grand cul-de-poule, et on ajoute le sucre."),
     ("bol_fouet", "Fouetter œufs, yaourt et arôme", "fouette les œufs", "on fouette les œufs avec le yaourt et l'arôme.", {"couleur": "#f5b942", "couleur_fin": "#fbecc0"}),
     ("petrir", "Mélanger, vitesse lente", "lance le robot", "on verse le mélange liquide au centre de la farine, et on mélange à la main ou au robot, crochet, vitesse lente.", {"vitesse": "vitesse lente"}),
     ("petrir", "Ajouter le beurre, pétrir 3 à 4 min", "pétrit", "on ajoute le beurre pommade et on pétrit 3 à 4 minutes, jusqu'à une pâte souple qui se détache des parois.", {"vitesse": "3 à 4 min"}),
     ("pousse", "Couvrir, 20 min de repos", "couvre la pâte", "on couvre et on laisse reposer 20 minutes.", {"duree": "20 min"}),
     ("bouler", "Bouler des pièces de 35 g", "boule les beignets", "on boule des pièces de 35 g, ou on prélève à la main mouillée pour la forme traditionnelle.", {"poids": "35 g", "min": 7}),
     ("friture", "Frire à 170 °C, 5 à 6 min", "surveille la friture", "on frit à 170 °C, 5 à 6 minutes, en retournant pour une coloration uniforme.", {"temperature": 170, "min": 8, "voix": [E1("Chef, on en met combien par bain ?"), C("Six à huit maximum, et toujours avec le thermomètre !")]}),
     ("bouler", "Égoutter, rouler dans le sucre", "roule dans le sucre", "on égoutte et on roule dans le sucre, facultatif, encore tièdes.", {"sucre": True, "couleur": "#c47a22", "min": 7})],
    ["Huile trop chaude : extérieur coloré et cœur cru. Trop froide : le beignet boit l'huile. Testez et coupez toujours un premier beignet."],
    "à consommer le jour même, 24 h maximum sous cloche."))

A(R(15, "boules-de-neige", "Beignets « boules de neige »", "les beignets boules de neige, pour accompagner les glaces,", 18,
    ["25 boules de 18 g", "Préparation 15 min", "Friture 3–4 min"],
    [["Farine", "200 g"], ["Œufs", "3 (150 g)"], ["Sucre", "80 g"], ["Beurre pommade", "80 g"], ["Levure chimique", "10 g"], ["Arôme", "5 g"], ["Sucre glace (finition)", "100 g"]],
    [("bol_fouet", "Crémer beurre et sucre", "crème le beurre", "on crème le beurre et le sucre."),
     ("ajout", "Œufs un par un, puis l'arôme", "ajoute les œufs", "on ajoute les œufs un par un, puis l'arôme.", {"nombre": 3, "arome": "Arôme"}),
     ("tamiser", "Farine + levure : pâte souple", "incorpore la farine", "on incorpore la farine et la levure tamisées. La pâte doit être souple mais pas collante."),
     ("bouler", "Petites boules de 18 g", "façonne les boules", "on façonne de petites boules de 18 g entre les mains légèrement huilées.", {"poids": "18 g", "taille": 28, "min": 7}),
     ("friture", "Frire à 165 °C, 3 à 4 min", "surveille la friture", "on frit à 165 °C, 3 à 4 minutes.", {"temperature": 165, "taille": 26, "min": 7}),
     ("bouler", "Rouler dans le sucre glace", "roule dans le sucre glace", "on égoutte, puis on roule généreusement dans le sucre glace une fois tièdes. Trois boules par coupe de glace !", {"sucre": True, "couleur": "#c47a22", "taille": 28, "min": 7})],
    ["Des boules trop grosses restent crues au centre : pesez les premières pour calibrer la main."],
    "le jour même."))

A(R(16, "gaufres-sablees", "Gaufres sablées", "les gaufres sablées, bien croustillantes,", 19,
    ["12 gaufres", "Préparation 15 min", "Repos 30 min", "Cuisson 4–5 min"],
    [["Farine", "250 g"], ["Levure chimique", "7 g"], ["Sucre glace", "40 g"], ["Sucre semoule", "20 g"], ["Lait en poudre", "35 g"], ["Œufs", "2 (100 g)"], ["Lait", "500 g"], ["Beurre fondu", "125 g"]],
    [("tamiser", "Tamiser les poudres + les deux sucres", "tamise", "on tamise la farine, la levure, le lait en poudre et le sel, puis on ajoute les deux sucres."),
     ("bol_fouet", "Puits : œufs + ½ lait, fouetter", "fouette du centre", "on creuse un puits, on ajoute les œufs et la moitié du lait, et on fouette du centre vers l'extérieur jusqu'à une pâte lisse et épaisse.", {"couleur": "#f3e0b0", "couleur_fin": "#f7e4a8"}),
     ("ajout", "Reste du lait, puis beurre fondu", "détend la pâte", "on détend avec le reste du lait, puis on ajoute le beurre fondu tiède.", {"nombre": 2, "couleur_ajout": "#ffffff"}),
     ("pousse", "Repos 30 min", "couvre la pâte", "on laisse reposer 30 minutes.", {"duree": "30 min"}),
     ("gaufrier", "Gaufrier chaud et graissé, 4–5 min", "cuit les gaufres", "on cuit dans le gaufrier bien chaud et graissé, 4 à 5 minutes, jusqu'à une coloration dorée.", {"min": 7}),
     ("photo", "Sur grille, jamais empilées", "dresse les gaufres", "on pose les gaufres sur grille, jamais empilées, pour garder le croustillant. Service : sucre glace, chocolat fondu, confiture ou chantilly.", {"image": "images/photo.jpg"})],
    ["Une pâte sans grumeaux et un vrai temps de repos : c'est le secret des pâtes liquides."],
    "à servir minute, sur grille."))

A(R(17, "gaufres-moelleuses", "Gaufres moelleuses", "les gaufres moelleuses à la levure boulangère", 20,
    ["10 gaufres", "Préparation 20 min", "Pousse 1 h", "Cuisson 5–6 min"],
    [["Farine", "250 g"], ["Beurre fondu", "125 g"], ["Levure boulangère sèche", "10 g"], ["Sucre", "5 g"], ["Sel", "5 g"], ["Lait tiède (30 °C)", "450 g"], ["Œufs (blancs en neige)", "2"]],
    [("ajout", "Levure + sucre dans 100 g de lait tiède", "délaie la levure", "on délaie la levure et le sucre dans 100 g de lait tiède, et on attend 10 minutes qu'une mousse apparaisse.", {"nombre": 2, "couleur_ajout": "#e8d5a8", "couleur": "#fff8e6", "couleur_fin": "#f5ead0"}),
     ("bol_fouet", "Farine + sel, puis liquides, jaunes, beurre", "fouette la pâte", "on mélange la farine et le sel, puis on ajoute le lait levé, le reste du lait, les jaunes et le beurre fondu. On fouette jusqu'à une pâte lisse.", {"couleur": "#f3e0b0", "couleur_fin": "#f5df9a"}),
     ("pousse", "Pousse 1 h : la pâte double", "couvre la pâte", "on couvre et on laisse pousser une heure à température ambiante : la pâte doit doubler.", {"duree": "1 h"}),
     ("bol_fouet", "Monter les blancs, incorporer", "monte les blancs", "on monte les blancs en neige ferme et on les incorpore délicatement à la maryse.", {"couleur": "#ffffff", "couleur_fin": "#f8f8f8"}),
     ("gaufrier", "Cuire aussitôt, 5 à 6 min", "cuit les gaufres", "on cuit aussitôt dans le gaufrier chaud, 5 à 6 minutes.", {"min": 7})],
    ["Le sel ne doit jamais toucher directement la levure, il la tue : mélangez-le d'abord à la farine."],
    "à servir minute."))

A(R(18, "crepes", "Crêpes", "les crêpes", 21,
    ["15 crêpes de 24 cm", "Préparation 10 min", "Repos 1 h", "Cuisson 1 min par face"],
    [["Farine", "250 g"], ["Lait ou eau", "600 g"], ["Œufs", "3 (150 g)"], ["Huile", "20 à 40 g"], ["Sel", "1 pincée"], ["Sucre + arôme (sucrées)", "30 g + 5 g"]],
    [("tamiser", "Tamiser farine + sel, creuser un puits", "tamise", "on tamise la farine avec le sel, et le sucre pour des crêpes sucrées, puis on creuse un puits."),
     ("bol_fouet", "Œufs + ⅓ du liquide, fouetter", "fouette du centre", "on ajoute les œufs et un tiers du liquide, et on fouette du centre vers l'extérieur jusqu'à une pâte lisse et épaisse.", {"couleur": "#f3e0b0", "couleur_fin": "#f7e4a8"}),
     ("ajout", "Reste du liquide, puis l'huile", "verse le lait", "on verse le reste du liquide progressivement, puis l'huile.", {"nombre": 3, "couleur_ajout": "#ffffff"}),
     ("pousse", "Filtrer si grumeaux, repos 1 h", "filtre la pâte", "on filtre au chinois s'il reste des grumeaux, et on laisse reposer une heure.", {"duree": "1 h"}),
     ("poele", "Poêle chaude graissée, une louche", "verse une louche", "on graisse légèrement une poêle chaude, on verse une louche et on répartit en tournant la poêle.", {"min": 7}),
     ("poele", "1 min, retourner, 30 s à 1 min", "retourne la crêpe", "on cuit une minute, on retourne, et on cuit encore 30 secondes à une minute.", {"min": 7, "voix": [E2("Chef, la retourner en l'air, c'est permis ?"), C("Si tu es sûre de toi, oui !")]})],
    ["À l'eau, la crêpe est plus fine et croustillante ; au lait, plus souple et dorée. C'est un choix de coût de revient."],
    "48 h filmées au réfrigérateur."))

A(R(19, "pate-a-croissants", "Pâte à croissants", "la pâte à croissants, notre pâte levée feuilletée,", 23,
    ["30 croissants de 60 g", "Préparation 1 h 30", "Repos 3 h", "Pousse 1 h 30–2 h", "Cuisson 15–18 min"],
    [["Farine T45 de force", "1 kg"], ["Eau ou lait froid", "300 g"], ["Œufs", "3 (150 g)"], ["Beurre (détrempe)", "80 g"], ["Levure sèche", "10 g"], ["Sucre", "100 g"], ["Sel", "20 g"], ["Beurre de tourage", "500 g"]],
    [("petrir", "Détrempe : pétrir 5 + 5 min", "pétrit la détrempe", "la détrempe. Farine, sucre et sel, la levure d'un côté, les œufs et le liquide froid. On pétrit 5 minutes en vitesse lente, puis avec le beurre 5 minutes en vitesse moyenne.", {"vitesse": "lente puis moyenne", "min": 7}),
     ("repos_froid", "Rectangle filmé, 2 h au froid", "filme la détrempe", "on aplatit en rectangle, on filme et on réserve 2 heures au réfrigérateur, ou une nuit.", {"duree": "2 h"}),
     ("etaler", "Beurre de tourage : carré de 20 cm", "tape le beurre", "le beurre de tourage : on tape le beurre froid entre deux feuilles de papier pour former un carré de 20 cm, souple mais froid.", {"detailler": False, "epaisseur": "20 cm", "min": 6}),
     ("tourage", "Enchâssage : beurre enfermé", "enferme le beurre", "l'enchâssage : on étale la détrempe deux fois plus longue que le beurre, on pose le beurre au centre, on referme et on soude les bords.", {"tour": "Enchâssage"}),
     ("tourage", "Tour double, 30 min au froid", "donne le tour double", "premier tour double : on étale en longueur et on plie en portefeuille. On filme, 30 minutes au froid.", {"tour": "Tour double"}),
     ("tourage", "Tour simple, 30 min au froid", "donne le tour simple", "tour simple : on étale à nouveau et on plie en trois. On filme, 30 minutes au froid.", {"tour": "Tour simple"}),
     ("croissant", "Triangles 10 × 25 cm, rouler", "façonne les croissants", "façonnage : on étale à 4 mm, on taille des triangles de 10 cm de base sur 25 cm de haut, on incise la base et on roule sans serrer, pointe dessous.", {"min": 7}),
     ("pousse", "Pousse 1 h 30 à 2 h, 28 °C max", "surveille la pousse", "la pousse : 1 h 30 à 2 heures, à 28 °C maximum. Les croissants doublent et tremblent quand on secoue la plaque.", {"duree": "1 h 30", "couleur": "#e0b064"}),
     ("four", "Dorer, cuire à 180 °C, 15–18 min", "dore et enfourne", "on dore délicatement et on cuit à 180 °C, 15 à 18 minutes.", {"temperature": 180, "minutes": 18, "voix": [E1("Ça sent la boulangerie, Chef !")]})],
    ["Au-delà de 28 °C pendant la pousse, le beurre fond et le feuilletage disparaît. Si le beurre ramollit pendant les tours, remettez aussitôt au froid."],
    "pâte façonnée crue 1 mois au congélateur ; croissants cuits, le jour même."))

A(R(20, "pains-burger", "Pâte à pains burger", "la pâte à pains burger, les buns,", 26,
    ["30 buns de 90 g", "Préparation 30 min", "Pointage 1 h", "Apprêt 45 min–1 h", "Cuisson 15–18 min"],
    [["Farine", "1,5 kg"], ["Œufs", "5 (250 g)"], ["Lait", "500 g"], ["Lait en poudre", "100 g"], ["Eau", "100 g"], ["Levure boulangère", "25 g"], ["Sucre", "100 g"], ["Beurre pommade", "150 g"]],
    [("tamiser", "Farine, lait en poudre, sucre, sel", "mélange les poudres", "on mélange la farine, le lait en poudre, le sucre et le sel, et on ajoute la levure séparément."),
     ("petrir", "Œufs, lait, eau : 5 min lente, 8 min moyenne", "pétrit la pâte", "on ajoute les œufs, le lait et l'eau. On pétrit 5 minutes en vitesse lente, puis 8 minutes en vitesse moyenne.", {"vitesse": "5 min lente + 8 min moyenne"}),
     ("petrir", "Incorporer le beurre : voile fin", "ajoute le beurre", "on incorpore le beurre pommade et on pétrit jusqu'à ce que la pâte se décolle et forme un voile fin quand on l'étire.", {"vitesse": "voile fin", "voix": [E1("Regardez Chef, la pâte fait un voile !")]}),
     ("pousse", "Pointage : 1 h, la pâte double", "couvre la pâte", "le pointage : on couvre et on laisse lever une heure, jusqu'à doubler.", {"duree": "1 h"}),
     ("bouler", "Dégazer, diviser en 90 g, bouler", "boule les pâtons", "on dégaze, on divise en pâtons de 90 g et on boule serré.", {"poids": "90 g", "nombre": 12, "taille": 38, "min": 7}),
     ("bouler", "Plaque en quinconce, aplatir", "aplatit les buns", "on dispose sur plaque en quinconce et on aplatit légèrement.", {"nombre": 8, "taille": 42}),
     ("pousse", "Apprêt : 45 min à 1 h sous un linge", "couvre les buns", "l'apprêt : on laisse pousser 45 minutes à une heure sous un linge.", {"duree": "45 min"}),
     ("four", "Dorer, sésame, 180 °C 15–18 min", "dore et enfourne", "on dore, on parsème de sésame, et on cuit à 180 °C, 15 à 18 minutes.", {"temperature": 180, "minutes": 18})],
    ["Un boulage lâche donne des buns plats : faites tourner le pâton sous la paume en creux jusqu'à une surface tendue et lisse."],
    "2 jours en sac fermé, 1 mois au congélateur."))

A(R(21, "glace-italienne", "Glace italienne", "la glace italienne, à la machine à glace souple,", 28,
    ["3,5 L de mix, 45 à 50 cornets", "Préparation 20 min", "Maturation 4 h"],
    [["Eau potable", "2 L"], ["Lait en poudre", "250 g"], ["Sucre", "500 g"], ["Stabilisateur", "dosage fabricant"], ["Chantilly", "500 g"], ["Arôme + colorant", "au choix"]],
    [("tamiser", "Mélanger à sec sucre, lait en poudre, stabilisateur", "mélange à sec", "on mélange à sec le sucre, le lait en poudre et le stabilisateur. Ce mélange à sec évite les grumeaux."),
     ("casserole", "Eau à 40–45 °C, poudres en pluie", "mixe les poudres", "on chauffe l'eau entre 40 et 45 °C, et on verse les poudres en pluie en mixant au mixeur plongeant.", {"temperature": "45°C"}),
     ("casserole", "Pasteuriser à 85 °C, 1 min", "pasteurise", "on porte à 85 °C pendant une minute : c'est la pasteurisation.", {"temperature": "85°C", "voix": [E2("C'est obligatoire, Chef ?"), C("Oui, c'est l'hygiène qui protège nos clients !")]}),
     ("bain_glace", "Refroidir sous 10 °C", "refroidit le mix", "on refroidit rapidement sous 10 °C dans un bain d'eau glacée.", {"temperature": "< 10°C", "couleur": "#fff3e0"}),
     ("bol_fouet", "Arôme, colorant, chantilly : mixer 1 min", "ajoute la chantilly", "on ajoute l'arôme et le colorant, puis la chantilly, et on mixe une minute.", {"couleur": "#fff3e0", "couleur_fin": "#f7c6d9"}),
     ("repos_froid", "Maturer 4 h entre 0 et 4 °C", "met à maturer", "on laisse maturer 4 heures au réfrigérateur : le stabilisateur s'hydrate et la glace sera plus onctueuse.", {"duree": "4 h"}),
     ("glace", "Turbiner dans la machine", "sert les cornets", "on verse dans la cuve de la machine et on turbine selon le mode d'emploi.", {"min": 7})],
    ["Un mix non pasteurisé ou laissé tiède est un risque sanitaire majeur. Le stabilisateur se dose selon la fiche du fabricant."],
    "mix maturé 48 h au froid ; nettoyage complet de la machine chaque jour."))

A(R(22, "creme-glacee-anglaise", "Crème glacée à l'anglaise", "la crème glacée à l'anglaise", 30,
    ["600 g, 10 boules", "Préparation 20 min", "Maturation 4 h", "Turbinage 20–30 min"],
    [["Jaunes d'œufs", "2 (40 g)"], ["Lait", "200 g"], ["Crème liquide 35 %", "200 g"], ["Sucre", "50 à 100 g"], ["Vanille", "1 gousse"]],
    [("casserole", "Chauffer lait, crème et vanille", "chauffe le lait", "on chauffe le lait et la crème avec la vanille.", {"fouet": False}),
     ("bol_fouet", "Blanchir les jaunes avec le sucre", "blanchit les jaunes", "on blanchit les jaunes avec le sucre.", {"couleur": "#f5a623", "couleur_fin": "#f9dc8a"}),
     ("verser", "Un peu de liquide chaud, reverser", "verse le lait chaud", "on verse un peu de liquide chaud sur les jaunes, on mélange et on reverse dans la casserole.", {"couleur": "#fff3cf"}),
     ("casserole", "Cuire à la nappe, 83–85 °C", "cuit à la nappe", "on cuit à la nappe, sans bouillir, entre 83 et 85 °C, en remuant à la spatule. La crème nappe la spatule et le doigt y laisse une trace nette.", {"temperature": "85°C", "couleur": "#fbeea8", "min": 8}),
     ("bain_glace", "Filtrer, refroidir au bain glacé", "refroidit la crème", "on filtre et on refroidit aussitôt dans un bain glacé.", {"temperature": "< 10°C", "couleur": "#fbeea8"}),
     ("repos_froid", "Maturer 4 h", "met à maturer", "on laisse maturer 4 heures au réfrigérateur.", {"duree": "4 h"}),
     ("glace", "Turbiner 20–30 min, stocker à –18 °C", "turbine la glace", "on turbine en sorbetière 20 à 30 minutes, puis on stocke à moins 18 °C.", {"couleur": "#fbeea8", "min": 7})],
    ["Au-delà de 85 °C, les jaunes coagulent et la crème tourne : gardez le thermomètre dans la casserole."],
    "1 semaine à moins 18 °C."))

A(R(23, "tuile-dentelle", "Tuile dentelle de décoration", "la tuile dentelle de décoration", 31,
    ["8 à 10 tuiles de 10 cm", "Préparation 5 min", "Cuisson 2–3 min"],
    [["Eau", "90 g"], ["Huile végétale", "30 g"], ["Maïzena ou farine", "10 g"], ["Colorant alimentaire", "quelques gouttes"]],
    [("bol_fouet", "Fouetter tous les ingrédients", "fouette le mélange", "on fouette tous les ingrédients jusqu'à une pâte très liquide et homogène.", {"couleur": "#f7c6d9", "couleur_fin": "#f29cbf"}),
     ("poele", "Poêle antiadhésive, feu moyen, sans gras", "chauffe la poêle", "on chauffe une petite poêle antiadhésive à feu moyen, sans matière grasse.", {"couleur": "#454b52"}),
     ("bol_fouet", "Refouetter, une petite louche de 20 g", "verse une louche", "on fouette le mélange juste avant chaque louche, car il se sépare, et on verse une petite louche d'environ 20 g.", {"couleur": "#f29cbf", "couleur_fin": "#f29cbf"}),
     ("poele", "Cuire 2–3 min : la dentelle se forme", "surveille la dentelle", "on laisse cuire 2 à 3 minutes : l'eau s'évapore et la dentelle se forme. On attend que les bulles cessent.", {"mode": "tuile", "couleur": "#f29cbf", "min": 7, "voix": [E1("Chef, regardez la dentelle !")]}),
     ("photo", "Retirer à la spatule, papier absorbant", "retire la tuile", "on retire avec une spatule et on dépose sur papier absorbant. Parfait pour décorer coupes glacées et entremets.", {"image": "images/photo.jpg"})],
    ["Retirée trop tôt, la tuile reste molle. Poêle trop chaude : la dentelle brûle avant que l'eau s'évapore."],
    "2 jours en boîte hermétique, à l'abri de l'humidité."))

A(R(24, "nouilles-fraiches", "Pâte à nouilles fraîches", "la pâte à nouilles fraîches", 32,
    ["400 g, 4 portions", "Préparation 20 min", "Repos 30 min", "Cuisson 2–3 min"],
    [["Farine (ou semoule fine)", "250 g"], ["Œufs entiers", "2 (100 g)"], ["Jaune d'œuf", "1 (20 g)"], ["Sel", "1 pincée"]],
    [("fontaine", "Fontaine : œufs, jaune, sel au centre", "fait la fontaine", "on dispose la farine en fontaine, et on ajoute les œufs, le jaune et le sel au centre."),
     ("fontaine", "Battre à la fourchette", "bat les œufs", "on bat les œufs à la fourchette en ramenant peu à peu la farine."),
     ("petrir", "Pétrir 8 à 10 min", "pétrit la pâte", "on pétrit 8 à 10 minutes, jusqu'à une pâte lisse, ferme et élastique.", {"vitesse": "8 à 10 min", "couleur": "#f2d48a"}),
     ("repos_froid", "Filmer, 30 min à température ambiante", "filme la pâte", "on filme et on laisse reposer 30 minutes à température ambiante.", {"duree": "30 min"}),
     ("etaler", "Étaler très finement : 1 mm", "étale la pâte", "on étale très finement, 1 mm, au rouleau ou au laminoir, en farinant légèrement.", {"detailler": False, "epaisseur": "1 mm"}),
     ("decouper", "Rouler, lanières de 3 à 5 mm", "taille les lanières", "on roule la feuille sur elle-même, on découpe des lanières de 3 à 5 mm, et on déroule en nids.", {"min": 7}),
     ("casserole", "Eau bouillante salée, 2 à 3 min", "cuit les nouilles", "on cuit 2 à 3 minutes dans une grande quantité d'eau bouillante salée, 10 g de sel par litre.", {"nouilles": True, "fouet": False, "couleur": "#dff0fb"})],
    ["Une pâte qui colle manque de farine ; une pâte qui se fend manque d'œuf. Corrigez par petites touches."],
    "24 h au réfrigérateur, ou séchées 24 h puis 1 mois au sec.", fin_eleve="Bon appétit, et à bientôt !"))

print("\n".join(ALL))
