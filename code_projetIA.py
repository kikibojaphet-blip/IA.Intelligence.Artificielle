TAILLE_GRILLE = 6
OBSTACLES = [(2, 2), (3, 2), (3, 3)]

robots = {
    "R1": {
        "capacite": 10,
        "pos": (1, 0),
        "depot": (5, 4),
        "charge": 0,
        "portes": [],
    },

    "R2": {
        "capacite": 8,
        "pos": (4, 0),
        "depot": (5, 5),
        "charge": 0,
        "portes": [],
    },
}


materiaux = {
    "M1": {"nature": "Bois", "poids": 4, "pos": (1, 3), "etat": "au stock"},
    "M2": {"nature": "Acier", "poids": 6, "pos": (1, 5), "etat": "au stock"},
    "M3": {"nature": "Plastique", "poids": 3, "pos": (4, 1), "etat": "au stock"},
    "M4": {"nature": "Aluminium", "poids": 5, "pos": (4, 4), "etat": "au stock"},
}


def case_valide(pos):
    r, c = pos
    if r < 0 or r >= TAILLE_GRILLE or c < 0 or c >= TAILLE_GRILLE:
        return False
    if pos in OBSTACLES:
        return False
    return True

def deplacer(nom_robot, direction):
    mouvements = {
        "haut": (-1, 0),
        "bas": (1, 0),
        "gauche": (0, -1),
        "droite": (0, 1),
    }
    if direction not in mouvements:
        print("Direction invalide.")
        return False

    r, c = robots[nom_robot]["pos"]
    dr, dc= mouvements[direction]
    nouvelle_pos = (r + dr, c + dc)

    if not case_valide(nouvelle_pos):
        print(f"Déplacement impossible pour {nom_robot} vers {nouvelle_pos}.")
        return False

    robots[nom_robot]["pos"] = nouvelle_pos

    for nom_mat in robots[nom_robot]["portes"]:
        materiaux[nom_mat]["pos"] = nouvelle_pos

    return True

def charger(nom_robot, nom_mat):
    robot = robots[nom_robot]
    mat = materiaux[nom_mat]

    if robot["pos"] != mat["pos"]:
        print(f"{nom_robot} n'est pas sur {nom_mat}.")
        return False
    if mat["etat"] != "au stock":
        print(f"{nom_mat} n'est plus au stock.")
        return False
    if robot["charge"] + mat["poids"] > robot["capacite"]:
        print(f"{nom_robot} n'a pas assez de capacité pour {nom_mat}.")
        return False

    robot["charge"] += mat["poids"]
    robot["portes"].append(nom_mat)
    mat["etat"] = "transporté"
    return True

def decharger(nom_robot):
    robot = robots[nom_robot]

    if robot["pos"] != robot["depot"]:
        print(f"{nom_robot} n'est pas sur son dépôt.")
        return False
    if len(robot["portes"]) == 0:
        print(f"{nom_robot} ne transporte rien.")
        return False

    for nom_mat in robot["portes"]:
        materiaux[nom_mat]["etat"] = "livré"
        materiaux[nom_mat]["pos"] = robot["depot"]

    robot["portes"] = []
    robot["charge"] = 0
    return True

def afficher_grille():
    grille = [["." for _ in range(TAILLE_GRILLE)] for _ in range(TAILLE_GRILLE)]

    for r, c in OBSTACLES:
        grille[r][c] = "#"

    for nom_mat, mat in materiaux.items():
        if mat["etat"] == "au stock":
            r, c = mat["pos"]
            grille[r][c] = nom_mat

    for nom_robot, robot in robots.items():
        r, c = robot["pos"]
        grille[r][c] = nom_robot

    print("   0  1  2  3  4  5")
    for i, ligne in enumerate(grille):
        print(f"{i}  " + "  ".join(ligne))
    print()


if __name__ == "__main__":
    afficher_grille()

    deplacer("R1", "droite")
    print("R1 est maintenant en :", robots["R1"]["pos"], "| charge :", robots["R1"]["charge"])

    deplacer("R1", "droite")
    deplacer("R1", "bas")
