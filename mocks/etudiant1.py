"""Doublure de l'étudiant 1 : environnement et chemins prédéfinis pour l'étudiant 3.

astar() consulte des chemins prédéfinis sans implémenter A*.
"""

from copy import deepcopy


TAILLE_GRILLE = 6
_OBSTACLES_INITIAUX = ((2, 2), (3, 2), (3, 3))
OBSTACLES = list(_OBSTACLES_INITIAUX)

_ROBOTS_INITIAUX = {
    "R1": {"capacite": 10, "pos": (1, 0), "depot": (5, 4), "charge": 0, "portes": []},
    "R2": {"capacite": 8, "pos": (4, 0), "depot": (5, 5), "charge": 0, "portes": []},
}
_MATERIAUX_INITIAUX = {
    "M1": {"nature": "Bois", "poids": 4, "pos": (1, 3), "etat": "au stock"},
    "M2": {"nature": "Acier", "poids": 6, "pos": (1, 5), "etat": "au stock"},
    "M3": {"nature": "Plastique", "poids": 3, "pos": (4, 1), "etat": "au stock"},
    "M4": {"nature": "Aluminium", "poids": 5, "pos": (4, 4), "etat": "au stock"},
}
_MOUVEMENTS = {"haut": (-1, 0), "bas": (1, 0), "gauche": (0, -1), "droite": (0, 1)}

# Trajets du scénario nominal et exemple de contournement d'un obstacle.
_CHEMINS = (
    ((1, 0), (1, 1), (1, 2), (1, 3)),
    ((1, 3), (1, 4), (1, 5)),
    ((1, 5), (1, 4), (2, 4), (3, 4), (4, 4), (5, 4)),
    ((4, 0), (4, 1)),
    ((4, 1), (4, 2), (4, 3), (4, 4)),
    ((4, 4), (4, 5), (5, 5)),
    ((2, 1), (1, 1), (1, 2), (1, 3), (2, 3)),
)

robots = {}
materiaux = {}


def reinitialiser():
    """Rétablit l'état initial en conservant les références aux dictionnaires."""
    OBSTACLES[:] = _OBSTACLES_INITIAUX
    robots.clear()
    robots.update(deepcopy(_ROBOTS_INITIAUX))
    materiaux.clear()
    materiaux.update(deepcopy(_MATERIAUX_INITIAUX))


def case_valide(pos):
    """Vérifie les limites de la grille et l'absence d'obstacle."""
    r, c = pos
    return 0 <= r < TAILLE_GRILLE and 0 <= c < TAILLE_GRILLE and pos not in OBSTACLES


def deplacer(nom_robot, direction):
    """Déplace le robot d'une case. Le SMA gère les conflits entre robots."""
    if direction not in _MOUVEMENTS:
        return False
    robot = robots[nom_robot]
    r, c = robot["pos"]
    dr, dc = _MOUVEMENTS[direction]
    destination = (r + dr, c + dc)
    if not case_valide(destination):
        return False
    robot["pos"] = destination
    for nom_mat in robot["portes"]:
        materiaux[nom_mat]["pos"] = destination
    return True


def charger(nom_robot, nom_mat):
    """Charge un matériau. Le module de décision vérifie son affectation."""
    robot, mat = robots[nom_robot], materiaux[nom_mat]
    if robot["pos"] != mat["pos"] or mat["etat"] != "au stock":
        return False
    if robot["charge"] + mat["poids"] > robot["capacite"]:
        return False
    robot["charge"] += mat["poids"]
    robot["portes"].append(nom_mat)
    mat["etat"] = "transporté"
    return True


def decharger(nom_robot):
    """Décharge les matériaux au dépôt du robot."""
    robot = robots[nom_robot]
    if robot["pos"] != robot["depot"] or not robot["portes"]:
        return False
    for nom_mat in robot["portes"]:
        materiaux[nom_mat]["etat"] = "livré"
        materiaux[nom_mat]["pos"] = robot["depot"]
    robot["portes"].clear()
    robot["charge"] = 0
    return True


def afficher_grille():
    """Affiche les obstacles, les dépôts, les matériaux en stock et les robots."""
    grille = [["." for _ in range(TAILLE_GRILLE)] for _ in range(TAILLE_GRILLE)]
    for r, c in OBSTACLES:
        grille[r][c] = "#"
    for nom, robot in robots.items():
        r, c = robot["depot"]
        grille[r][c] = "D" + nom[1:]
    for nom, mat in materiaux.items():
        if mat["etat"] == "au stock":
            r, c = mat["pos"]
            grille[r][c] = nom
    for nom, robot in robots.items():
        r, c = robot["pos"]
        grille[r][c] = nom
    print("     " + " ".join(f"{c:>2}" for c in range(TAILLE_GRILLE)))
    for r, ligne in enumerate(grille):
        print(f"{r:>2}   " + " ".join(f"{case:>2}" for case in ligne))


def astar(depart, but, taille, obstacles):
    """Renvoie un trajet prédéfini ou sa partie restante. Signale les cas non prévus."""
    obstacles = set(obstacles)
    for r, c in (depart, but):
        if not (0 <= r < taille and 0 <= c < taille) or (r, c) in obstacles:
            return None
    if depart == but:
        return [depart]
    if taille != TAILLE_GRILLE or obstacles != set(_OBSTACLES_INITIAUX):
        raise NotImplementedError("Carte non prévue par la doublure / 测试替身未覆盖此地图")
    for chemin in _CHEMINS:
        if chemin[-1] == but and depart in chemin:
            return list(chemin[chemin.index(depart):])
    raise NotImplementedError("Trajet non prévu par la doublure / 测试替身未覆盖此路线")


reinitialiser()


if __name__ == "__main__":
    afficher_grille()
    print("Chemin prédéfini / 预设路径 :", astar((1, 0), (1, 3), TAILLE_GRILLE, OBSTACLES))
