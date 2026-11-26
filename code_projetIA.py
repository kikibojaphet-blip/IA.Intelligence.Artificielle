TAILLE_GRILLE = 6 #taille de la grille : 6x6, de 0 à 5
OBSTACLES = [(2, 2), (3, 2), (3, 3)] #cases qui sont bloquées

#dictionnaire qui contient les robots R1 et R2
#pour chacun on garde : capacité max, position actuelle, dépôt, charge actuelle et matériaux portés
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


#dictionnaire qui contient les matériaux M1, M2, M3 et M4
#chacun avec sa nature, poids, position, état ("au stock" au début)
materiaux = {
    "M1": {"nature": "Bois", "poids": 4, "pos": (1, 3), "etat": "au stock"},
    "M2": {"nature": "Acier", "poids": 6, "pos": (1, 5), "etat": "au stock"},
    "M3": {"nature": "Plastique", "poids": 3, "pos": (4, 1), "etat": "au stock"},
    "M4": {"nature": "Aluminium", "poids": 5, "pos": (4, 4), "etat": "au stock"},
}


#fonction case_valide
#vérifie si la case est dans la grille ET n'est pas un obstacle
#fonction utile avant de déplacer un robot vers une nouvelle case
#conditions :
#r et c entre 0 et 5 > est bien dans la grille
#si la case est dans OBSTACLES alors case non valide
def case_valide(pos):
    r, c = pos
    if r < 0 or r >= TAILLE_GRILLE or c < 0 or c >= TAILLE_GRILLE:
        return False
    if pos in OBSTACLES:
        return False
    return True

#fonction qui déplace un robot dans une case
#prend en paramètres : le robot et la direction (haut,bas,gauche,droite)
#mouvements permet de savoir quel changement de r et c correspond à la direction haut,bas,gauche ou droite
#si la direction n'est pas dans mouvement alors direction invalide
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

#on calcule nouvelle_pos à partir de la position actuelle du robot    dr, dc = mouvements[direction]
    r, c = robots[nom_robot]["pos"] 
    dr, dc= mouvements[direction]
    nouvelle_pos = (r + dr, c + dc)

#si cette nouvelle pos n'est pas une case valide (on peut vérifier ça grâce à la fonction case_valide codée au dessus)
#alors on retourne déplacement impossible et on arrête en return False
    if not case_valide(nouvelle_pos):
        print(f"Déplacement impossible pour {nom_robot} vers {nouvelle_pos}.")
        return False

#si c valide on met à jour la nouvelle pos
    robots[nom_robot]["pos"] = nouvelle_pos

    #les matériaux transportés suivent le robot
    #si le robot transporte déjà des matériaux on met aussi à jour leur position pour qu'ils suivent le robot
    for nom_mat in robots[nom_robot]["portes"]:
        materiaux[nom_mat]["pos"] = nouvelle_pos

    return True

#fonction qui charge un matériau si le robot est dessus et a assez de place
#on appelle cette fonction pour un robot et un matériau précis
def charger(nom_robot, nom_mat):
    robot = robots[nom_robot]
    mat = materiaux[nom_mat]

    if robot["pos"] != mat["pos"]: #si le robot n'est pas sur la mm case que le matériau
        print(f"{nom_robot} n'est pas sur {nom_mat}.")
        return False
    if mat["etat"] != "au stock": #si le matériau n'est pas "au stock"
        print(f"{nom_mat} n'est plus au stock.")
        return False
    if robot["charge"] + mat["poids"] > robot["capacite"]: #sir le poids du matériau dépasse la capacité max du robot
        print(f"{nom_robot} n'a pas assez de capacité pour {nom_mat}.")
        return False

#si ces 3 conditions sont vérifiées 
    robot["charge"] += mat["poids"] #on ajoute le poids à la charge
    robot["portes"].append(nom_mat) #on ajoute le nom du matériau dans portes
    mat["etat"] = "transporté" #on change l'état du matériau > "est transporté"
    return True

#fonction qui décharge les matériaux quand le robot est sur son dépôt
def decharger(nom_robot):
    robot = robots[nom_robot]

    if robot["pos"] != robot["depot"]: #si le robot n'est pas arrivé sur son dépot
        print(f"{nom_robot} n'est pas sur son dépôt.")
        return False
    if len(robot["portes"]) == 0: #si le robot transporte au moins un materieau
        print(f"{nom_robot} ne transporte rien.")
        return False

    for nom_mat in robot["portes"]: #pour chaque materiau porté, on met etat=livé et on place sa position sur le depot
        materiaux[nom_mat]["etat"] = "livré"
        materiaux[nom_mat]["pos"] = robot["depot"]

    robot["portes"] = [] #on vide portes
    robot["charge"] = 0 #on remet charge à zéro
    return True

#fonction qui affiche la grille dans le terminal
def afficher_grille():
    #on crée une grille 6x6 remplie de points pour les cases libres
    grille = [["." for _ in range(TAILLE_GRILLE)] for _ in range(TAILLE_GRILLE)]

    for r, c in OBSTACLES: # on place des '#' sur les cases OBSTACLES
        grille[r][c] = "#"

    for nom_mat, mat in materiaux.items(): #on place les noms des materiaux uniquement sils sont encore "au stock"
        if mat["etat"] == "au stock":
            r, c = mat["pos"]
            grille[r][c] = nom_mat

    for nom_robot, robot in robots.items(): #on place les noms des robots à leur position actuelle
        r, c = robot["pos"]
        grille[r][c] = nom_robot

    print("   0  1  2  3  4  5") #on affiche le tout ligne par ligne avec les numéros de lignes et de colonnes
    for i, ligne in enumerate(grille):
        print(f"{i}  " + "  ".join(ligne)) 
    print()


# partie TESTS
afficher_grille()

deplacer("R1", "droite")
print("R1 est maintenant en :", robots["R1"]["pos"], "| charge :", robots["R1"]["charge"])

#exemple de déplacement vers l'obstacle (2, 2) depuis (1, 2)
deplacer("R1", "droite")
deplacer("R1", "bas")  #devrait être refusé car (2, 2) est un obstacle