"""Doublure de l'étudiant 2 : affectation fixe et décisions simples selon l'état.

Sans solveur par retour arrière ni base de faits séparée.
"""


_AFFECTATION = {"M1": "R1", "M2": "R1", "M3": "R2", "M4": "R2"}


def resoudre_csp(robots, materiaux):
    """Vérifie l'affectation fixe et renvoie None si le poids total dépasse la capacité totale."""
    if set(robots) != {"R1", "R2"} or set(materiaux) != set(_AFFECTATION):
        raise NotImplementedError("Instance non prévue / 测试替身未覆盖此实例")
    if sum(mat["poids"] for mat in materiaux.values()) > sum(r["capacite"] for r in robots.values()):
        return None
    for nom_robot, robot in robots.items():
        poids = sum(materiaux[m]["poids"] for m, r in _AFFECTATION.items() if r == nom_robot)
        if poids > robot["capacite"]:
            raise NotImplementedError("Autre affectation nécessaire / 此实例需要其他分配")
    return dict(_AFFECTATION)


def decider(nom_robot, robots, materiaux, affectation):
    """Renvoie une décision sans modifier les entrées, en examinant les matériaux par numéro."""
    robot = robots[nom_robot]
    au_stock = sorted(
        nom for nom, responsable in affectation.items()
        if responsable == nom_robot and materiaux[nom]["etat"] == "au stock"
    )

    # Charger en priorité un matériau affecté au robot et présent sur sa case.
    for nom_mat in au_stock:
        mat = materiaux[nom_mat]
        if robot["pos"] == mat["pos"] and robot["charge"] + mat["poids"] <= robot["capacite"]:
            return {"action": "charger", "materiau": nom_mat, "regle": "CHARGER"}

    # Viser le prochain matériau en stock, ou attendre si la capacité empêche de le charger sur place.
    if au_stock:
        cible = materiaux[au_stock[0]]["pos"]
        if robot["pos"] == cible:
            return {"action": "attendre", "regle": None}
        return {"action": "aller", "cible": cible, "regle": "PROCHAIN_MATERIAU"}

    # Une fois la collecte terminée, rejoindre le dépôt et décharger à l'arrivée.
    if robot["portes"]:
        if robot["pos"] == robot["depot"]:
            return {"action": "decharger", "regle": "DECHARGER"}
        return {"action": "aller", "cible": robot["depot"], "regle": "DEPOT"}

    return {"action": "attendre", "regle": None}


if __name__ == "__main__":
    from mocks import etudiant1 as environnement

    affectation = resoudre_csp(environnement.robots, environnement.materiaux)
    print("Affectation fixe / 固定分配 :", affectation)
    for nom_robot in environnement.robots:
        print(nom_robot, decider(nom_robot, environnement.robots, environnement.materiaux, affectation))
