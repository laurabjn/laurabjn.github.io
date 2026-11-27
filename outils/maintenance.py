"""Active ou désactive la page « site en maintenance » (maintenance.html).

    python outils/maintenance.py on     toutes les pages renvoient vers maintenance.html
    python outils/maintenance.py off    le site redevient normal
    python outils/maintenance.py etat   indique si la maintenance est active

« on » ajoute en haut de chaque page une ligne qui redirige le visiteur vers
maintenance.html ; « off » la retire. Les pages légales restent accessibles.
Le script modifie seulement les fichiers : il faut ensuite publier (commit + push).

GitHub Pages ne sait pas répondre « service indisponible » (code 503) : pour Google,
les pages restent en ligne. Gardez donc la maintenance courte (quelques heures).
Si une page est régénérée (build-content.py, build-projects.py) pendant la
maintenance, la redirection disparaît de cette page : relancez « on ».
"""
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
EXCLUES = {"maintenance.html", "mentions-legales.html", "conditions-generales.html"}
ANCRE = '<meta charset="utf-8">\n'
LIGNE = '<script data-maintenance>location.replace("/maintenance.html");</script>\n'


def pages():
    for chemin in sorted(RACINE.rglob("*.html")):
        relatif = chemin.relative_to(RACINE)
        if relatif.parts[0] in {"outils", ".git"} or relatif.as_posix() in EXCLUES:
            continue
        yield chemin, relatif.as_posix()


def lire(chemin):
    # newline="" : garde les fins de ligne du fichier (CRLF ou LF) telles quelles
    with open(chemin, encoding="utf-8", newline="") as f:
        return f.read()


def ecrire(chemin, texte):
    with open(chemin, "w", encoding="utf-8", newline="") as f:
        f.write(texte)


def activer():
    modifiees = 0
    for chemin, nom in pages():
        texte = lire(chemin)
        if "data-maintenance" in texte:
            continue
        fin = "\r\n" if ANCRE.rstrip("\n") + "\r\n" in texte else "\n"
        ancre = ANCRE.rstrip("\n") + fin
        if ancre not in texte:
            sys.exit(f"Ancre {ANCRE.strip()} introuvable dans {nom} : rien n'a été modifié pour cette page.")
        ecrire(chemin, texte.replace(ancre, ancre + LIGNE.rstrip("\n") + fin, 1))
        modifiees += 1
    print(f"Maintenance activée : redirection ajoutée à {modifiees} page(s).")


def desactiver():
    modifiees = 0
    for chemin, _ in pages():
        texte = lire(chemin)
        if "data-maintenance" not in texte:
            continue
        lignes = texte.splitlines(keepends=True)
        ecrire(chemin, "".join(l for l in lignes if "<script data-maintenance>" not in l))
        modifiees += 1
    print(f"Maintenance désactivée : redirection retirée de {modifiees} page(s).")


def etat():
    toutes = list(pages())
    actives = [nom for chemin, nom in toutes if "data-maintenance" in lire(chemin)]
    if not actives:
        print("Maintenance inactive : le site s'affiche normalement.")
    elif len(actives) == len(toutes):
        print(f"Maintenance active sur les {len(toutes)} pages.")
    else:
        manquantes = sorted({nom for _, nom in toutes} - set(actives))
        print(f"Maintenance active sur {len(actives)} page(s) sur {len(toutes)}. Sans redirection : {', '.join(manquantes)}")
        print("Relancez « on » pour les inclure.")


if __name__ == "__main__":
    actions = {"on": activer, "off": desactiver, "etat": etat}
    if len(sys.argv) != 2 or sys.argv[1] not in actions:
        sys.exit(__doc__)
    actions[sys.argv[1]]()
