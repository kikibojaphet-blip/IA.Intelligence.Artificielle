# Tâche de l'étudiant 3 (Ziyang) : vérifier les trois scénarios de conflit du test T4 du PDF.

import unittest

from sma import coordonner


class TestCoordination(unittest.TestCase):
    # Scénario 1 : les deux robots visent la même case libre.
    def test_meme_destination(self):
        """Seul R1 peut avancer vers la case convoitée par les deux robots."""
        positions = {"R2": (0, 3), "R1": (0, 1)}
        intentions = {"R2": (0, 2), "R1": (0, 2)}
        self.assertEqual(coordonner(positions, intentions), {"R1": (0, 2)})

    # Scénario 2 : la cible est occupée au début du pas, même si son occupant prévoit de partir.
    def test_case_occupee(self):
        """R2 peut partir, mais R1 ne peut toujours pas entrer dans la case de départ de R2 pendant ce pas."""
        positions = {"R1": (0, 1), "R2": (0, 2)}
        intentions = {"R1": (0, 2), "R2": (0, 3)}
        self.assertEqual(coordonner(positions, intentions), {"R2": (0, 3)})

    # Scénario 3 : chaque robot veut entrer dans la case de départ de l'autre.
    def test_echange_de_positions(self):
        """Aucun déplacement n'est autorisé pour un échange de positions."""
        positions = {"R1": (0, 1), "R2": (0, 2)}
        intentions = {"R1": (0, 2), "R2": (0, 1)}
        self.assertEqual(coordonner(positions, intentions), {})
