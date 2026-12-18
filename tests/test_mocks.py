"""Vérifie uniquement les doublures, sans valider le SMA de l'étudiant 3 ni le T5 réel."""

from copy import deepcopy
import unittest

from mocks import etudiant1 as env
from mocks import etudiant2 as services


class TestEnvironnementDouble(unittest.TestCase):
    def setUp(self):
        env.reinitialiser()

    def test_reset_preserves_dictionary_references_and_restores_state(self):
        robots, materiaux = env.robots, env.materiaux
        robots["R1"]["pos"] = (0, 0)
        robots["R1"]["portes"].append("M1")
        materiaux["M1"]["etat"] = "transporté"
        env.reinitialiser()
        self.assertIs(env.robots, robots)
        self.assertIs(env.materiaux, materiaux)
        self.assertEqual(robots["R1"]["pos"], (1, 0))
        self.assertEqual(robots["R1"]["portes"], [])
        self.assertEqual(materiaux["M1"]["etat"], "au stock")

    def test_moves_validate_direction_bounds_and_obstacles(self):
        self.assertTrue(env.deplacer("R1", "droite"))
        self.assertEqual(env.robots["R1"]["pos"], (1, 1))
        env.robots["R1"]["pos"] = (2, 1)
        self.assertFalse(env.deplacer("R1", "droite"))
        self.assertEqual(env.robots["R1"]["pos"], (2, 1))
        env.robots["R1"]["pos"] = (0, 0)
        self.assertFalse(env.deplacer("R1", "haut"))
        self.assertFalse(env.deplacer("R1", "diagonale"))

    def test_loading_material_follows_then_unloads_at_depot(self):
        env.robots["R1"]["pos"] = env.materiaux["M1"]["pos"]
        self.assertTrue(env.charger("R1", "M1"))
        self.assertEqual(env.robots["R1"]["charge"], 4)
        self.assertFalse(env.charger("R1", "M1"))
        self.assertTrue(env.deplacer("R1", "droite"))
        self.assertEqual(env.materiaux["M1"]["pos"], env.robots["R1"]["pos"])
        self.assertFalse(env.decharger("R1"))
        for direction in ("bas", "bas", "bas", "bas"):
            self.assertTrue(env.deplacer("R1", direction))
        self.assertTrue(env.decharger("R1"))
        self.assertEqual(env.materiaux["M1"]["etat"], "livré")
        self.assertEqual(env.materiaux["M1"]["pos"], (5, 4))
        self.assertEqual(env.robots["R1"]["charge"], 0)
        self.assertEqual(env.robots["R1"]["portes"], [])
        self.assertFalse(env.decharger("R1"))

    def test_loading_refuses_wrong_position_and_overload(self):
        self.assertFalse(env.charger("R1", "M1"))
        env.robots["R1"].update(pos=(1, 3), charge=8)
        before = deepcopy((env.robots, env.materiaux))
        self.assertFalse(env.charger("R1", "M1"))
        self.assertEqual((env.robots, env.materiaux), before)

    def test_nominal_paths_and_suffixes_are_valid(self):
        endpoints = (
            ((1, 0), (1, 3)), ((1, 3), (1, 5)), ((1, 5), (5, 4)),
            ((4, 0), (4, 1)), ((4, 1), (4, 4)), ((4, 4), (5, 5)),
        )
        for depart, but in endpoints:
            with self.subTest(depart=depart, but=but):
                chemin = env.astar(depart, but, env.TAILLE_GRILLE, env.OBSTACLES)
                self.assertEqual((chemin[0], chemin[-1]), (depart, but))
                self.assertTrue(all(env.case_valide(pos) for pos in chemin))
                for a, b in zip(chemin, chemin[1:]):
                    self.assertEqual(abs(a[0] - b[0]) + abs(a[1] - b[1]), 1)
                suffixe = env.astar(chemin[1], but, env.TAILLE_GRILLE, env.OBSTACLES)
                self.assertEqual(suffixe, chemin[1:])

    def test_example_path_cost_and_same_start_goal(self):
        chemin = env.astar((2, 1), (2, 3), env.TAILLE_GRILLE, env.OBSTACLES)
        self.assertEqual(len(chemin) - 1, 4)
        self.assertEqual(env.astar((0, 0), (0, 0), 6, env.OBSTACLES), [(0, 0)])

    def test_invalid_endpoints_and_unsupported_route_are_distinct(self):
        self.assertIsNone(env.astar((1, 0), (2, 2), 6, env.OBSTACLES))
        self.assertIsNone(env.astar((-1, 0), (1, 3), 6, env.OBSTACLES))
        with self.assertRaises(NotImplementedError):
            env.astar((0, 0), (5, 5), 6, env.OBSTACLES)
        with self.assertRaises(NotImplementedError):
            env.astar((1, 0), (1, 3), 6, [])


class TestDecisionsDouble(unittest.TestCase):
    def setUp(self):
        env.reinitialiser()
        self.affectation = services.resoudre_csp(env.robots, env.materiaux)

    def decide(self, nom_robot="R1"):
        return services.decider(nom_robot, env.robots, env.materiaux, self.affectation)

    def test_assignment_is_complete_feasible_and_does_not_mutate_state(self):
        before = deepcopy((env.robots, env.materiaux))
        affectation = services.resoudre_csp(env.robots, env.materiaux)
        self.assertEqual(set(affectation), set(env.materiaux))
        for nom_robot, robot in env.robots.items():
            poids = sum(env.materiaux[m]["poids"] for m, r in affectation.items() if r == nom_robot)
            self.assertLessEqual(poids, robot["capacite"])
        self.assertEqual((env.robots, env.materiaux), before)
        affectation["M1"] = "R2"
        self.assertEqual(services.resoudre_csp(env.robots, env.materiaux)["M1"], "R1")

    def test_m2_at_seven_kg_is_impossible(self):
        env.materiaux["M2"]["poids"] = 7
        self.assertIsNone(services.resoudre_csp(env.robots, env.materiaux))

    def test_unsupported_fixed_assignment_is_not_reported_as_unsatisfiable(self):
        env.robots["R1"]["capacite"] = 9
        env.robots["R2"]["capacite"] = 9
        with self.assertRaises(NotImplementedError):
            services.resoudre_csp(env.robots, env.materiaux)

    def test_initial_decisions_do_not_mutate_state(self):
        before = deepcopy((env.robots, env.materiaux, self.affectation))
        self.assertEqual(self.decide(), {"action": "aller", "cible": (1, 3), "regle": "PROCHAIN_MATERIAU"})
        self.assertEqual(self.decide("R2")["cible"], (4, 1))
        self.assertEqual((env.robots, env.materiaux, self.affectation), before)

    def test_loading_decision_checks_assignment_and_capacity(self):
        env.robots["R1"]["pos"] = env.materiaux["M3"]["pos"]
        self.assertNotEqual(self.decide()["action"], "charger")
        env.robots["R1"]["pos"] = env.materiaux["M1"]["pos"]
        self.assertEqual(self.decide(), {"action": "charger", "materiau": "M1", "regle": "CHARGER"})
        env.robots["R1"]["charge"] = 8
        self.assertEqual(self.decide()["action"], "attendre")

    def test_rules_progress_from_collection_to_delivery(self):
        env.robots["R1"]["pos"] = env.materiaux["M1"]["pos"]
        self.assertEqual(self.decide()["regle"], "CHARGER")
        self.assertTrue(env.charger("R1", "M1"))
        self.assertEqual(self.decide()["cible"], (1, 5))
        env.robots["R1"]["pos"] = env.materiaux["M2"]["pos"]
        self.assertTrue(env.charger("R1", "M2"))
        self.assertEqual(self.decide(), {"action": "aller", "cible": (5, 4), "regle": "DEPOT"})
        env.robots["R1"]["pos"] = env.robots["R1"]["depot"]
        self.assertEqual(self.decide(), {"action": "decharger", "regle": "DECHARGER"})
        self.assertTrue(env.decharger("R1"))
        self.assertEqual(self.decide(), {"action": "attendre", "regle": None})


if __name__ == "__main__":
    unittest.main()
