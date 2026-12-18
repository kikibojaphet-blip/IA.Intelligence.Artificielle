# Tâche de l'étudiant 3 (Ziyang) : coordination multiagents (PDF, étape 5 et T4).


# À partir des positions au début du pas et des intentions, renvoie {nom du robot : case autorisée}.
def coordonner(positions_debut, intentions):
    autorisations = {}

    # Traiter les robots par nom, avec R1 prioritaire. Ignorer ceux qui attendent.
    for nom in sorted(positions_debut):
        cible = intentions.get(nom)
        if cible is None:
            continue

        # Conditions de refus.
        if cible in positions_debut.values():  # Échange de positions ou entrée dans une case tout juste libérée.
            continue
        if cible in autorisations.values():  # Les deux robots visent la même case.
            continue

        # Enregistrer le déplacement.
        autorisations[nom] = cible

    return autorisations
