from time import sleep

from mocks import etudiant1 as env
from mocks import etudiant2 as services
from sma import coordonner


# ============================================================
# Début du pas : recueillir les positions, les décisions et les intentions des deux robots.
# ============================================================


def lire_positions():
    # Renvoie les positions au début du pas, par exemple {"R1": (1, 0), "R2": (4, 0)}.
    positions_debut = {}
    for nom in env.robots:
        positions_debut[nom] = env.robots[nom]["pos"]
    return positions_debut

def choisir_actions(affectation):
    # Renvoie {nom du robot : décision}. Chaque décision contient action et regle, ainsi que cible pour aller ou materiau pour charger.
    decisions = {}
    for nom in env.robots:
        decision = services.decider(nom, env.robots, env.materiaux, affectation)
        decisions[nom] = decision
    return decisions


# Calcule la prochaine case de chaque robot à partir de sa décision.
def calculer_intentions(positions_debut, decisions):
    # Renvoie deux valeurs (intentions, raison). Le format des intentions est {nom du robot : coordonnées de la prochaine case ou None}.
    intentions = {}
    for nom, decision in decisions.items():
        intentions[nom] = None  # Par défaut, le robot ne prévoit aucun déplacement.
        if decision["action"] != "aller":
            continue  # Le chargement, le déchargement et l'attente ne nécessitent aucun chemin.

        depart = positions_debut[nom]
        cible = decision["cible"]
        chemin = env.astar(depart, cible, env.TAILLE_GRILLE, env.OBSTACLES)
        if chemin is None:
            raison = f"{nom} : aucun chemin de {depart} à {cible}."
            return intentions, raison
        if len(chemin) > 1:
            intentions[nom] = chemin[1]  # chemin[0] est le départ et chemin[1] la prochaine case.

    return intentions, None


# ============================================================
# Exécution des actions
# ============================================================
def executer_actions(pas, positions_debut, decisions, autorisations):
    # Renvoie un booléen : True si un déplacement, un chargement ou un déchargement a réussi pendant le pas, False sinon.

    # 1. Préparer la table des directions.
    directions = {(-1, 0): "haut", (1, 0): "bas", (0, -1): "gauche", (0, 1): "droite"}
    progres = False

    # 2. Lire l'intention du robot. Si c'est « attendre », passer au suivant.
    for nom, decision in decisions.items():
        action = decision["action"]
        if action == "attendre":
            continue

        print(f"Pas {pas} | {nom} | règle : {decision['regle']}")

        # 3. Exécuter l'action du robot et enregistrer son résultat dans reussie.
        reussie = False
        if action == "aller":  # Aller.
            if nom not in autorisations:  # SMA
                continue

            depart = positions_debut[nom]
            arrivee = autorisations[nom]
            # Convertir l'écart de ligne et de colonne en direction pour l'environnement.
            ecart = (arrivee[0] - depart[0], arrivee[1] - depart[1])
            direction = directions.get(ecart)
            reussie = env.deplacer(nom, direction)

        elif action == "charger":  # Charger le matériau indiqué dans la décision.
            reussie = env.charger(nom, decision["materiau"])
        elif action == "decharger":  # Décharger au dépôt les matériaux transportés.
            reussie = env.decharger(nom)

        # 4. Une seule action réussie suffit pour que le pas compte comme un progrès.
        if reussie:
            progres = True

    return progres  # Renvoyer à simuler() le résultat du pas après avoir traité les deux robots.


# Vérifie à la fin du pas si la livraison est terminée.
def livraison_terminee():
    # Renvoie True si tous les matériaux ont l'état « livré », False sinon.
    for materiau in env.materiaux.values():
        if materiau["etat"] != "livré":
            return False
    return True


# ============================================================
# Boucle principale et point d'entrée de la simulation
# ============================================================


# Prépare les actions, les coordonne, les exécute et vérifie les conditions d'arrêt.
def simuler(delai=0):
    # Renvoie un dictionnaire avec le statut, le nombre de pas et la raison de l'arrêt.

    max_pas = 200  # 200 pas au maximum.
    limite_blocage = 5  # Signaler le blocage après 5 pas sans progrès.

    # 1. Initialiser l'environnement et appeler le CSP pour répartir les matériaux.
    env.reinitialiser()
    affectation = services.resoudre_csp(env.robots, env.materiaux)
    if affectation is None:
        return {"statut": "csp_insoluble", "pas": 0, "raison": "Aucune affectation possible."}

    sans_progres = 0
    for pas in range(1, max_pas + 1):
        if pas > 1 and delai > 0:
            sleep(delai)

        # Recueillir les positions initiales du pas, les décisions et les intentions.
        positions_debut = lire_positions()
        decisions = choisir_actions(affectation)
        intentions, raison = calculer_intentions(positions_debut, decisions)
        if raison is not None:
            return {"statut": "chemin_absent", "pas": pas, "raison": raison}

        # Passer ensuite au SMA pour la coordination.
        autorisations = coordonner(positions_debut, intentions)
        progres = executer_actions(pas, positions_debut, decisions, autorisations)  # Le robot se déplace réellement.
        env.afficher_grille()  # Affichage.

        if livraison_terminee():  # Vérifier si la livraison est terminée.
            return {"statut": "succes", "pas": pas, "raison": "Tous les matériaux sont livrés."}

        if progres:
            sans_progres = 0
        else:
            sans_progres += 1
        if sans_progres >= limite_blocage:  # Vérifier si l'absence de progrès persiste.
            raison = f"Aucun progrès depuis {sans_progres} pas. "
            raison += f"Positions : {positions_debut}. Intentions : {intentions}."
            return {"statut": "blocage", "pas": pas, "raison": raison}

    # Fin de la boucle.
    raison = "Nombre maximal de pas atteint."
    return {"statut": "limite_pas", "pas": max_pas, "raison": raison}


if __name__ == "__main__":
    resultat = simuler(delai=1)  # Attendre une seconde entre deux pas.
    print(resultat["statut"], "après", resultat["pas"], "pas.", resultat["raison"])  # Afficher le résultat final.
