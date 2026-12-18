# Tâche de l'étudiant 3 (Ziyang) : vérifier le scénario d'intégration T5 du PDF avec les doublures de développement.

import unittest
from unittest.mock import patch

from simulation import env, simuler


class TestSimulation(unittest.TestCase):
    def test_livraison_complete(self):
        self.deplacer_original = env.deplacer  # Conserver la fonction de déplacement d'origine.
        with patch.object(env, "deplacer", side_effect=self.verifier_deplacement):
            resultat = simuler()

        self.verifier_livraison(resultat)
        self.verifier_charges_finales()

    # Vérifier la position des deux robots à chaque déplacement.
    def verifier_deplacement(self, nom, direction):
        reussie = self.deplacer_original(nom, direction)
        self.assertNotEqual(env.robots["R1"]["pos"], env.robots["R2"]["pos"])
        return reussie

    # Vérifier les matériaux.
    def verifier_livraison(self, resultat):
        self.assertEqual(resultat["statut"], "succes")
        self.assertEqual(len(env.materiaux), 4)
        for materiau in env.materiaux.values():
            self.assertEqual(materiau["etat"], "livré")

    # 3. Vérifier la charge des robots.
    def verifier_charges_finales(self):
        for robot in env.robots.values():
            self.assertEqual(robot["charge"], 0)
