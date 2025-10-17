"""
Module: Test Photo Prix (CORRECTED)
Description: Tests exhaustifs pour le modèle photo.prix - La matrice de tarification
Author: Expert Odoo 18.0
Version: 1.0
License: LGPL-3

ARCHITECTURE MÉTIER - PRICING:
✅ SEUL endroit où se définissent les prix
✅ Prix = combinaison UNIQUE (support_id + dimension_id)
✅ Format: prix en euros (2 décimales)
✅ Support n'a PAS de prix_base (juste la matière)
✅ Dimension n'a PAS de prix (juste les dimensions)

Logique de tarification:
- Support: Toile Coton, Papier Brillant, etc (défini dans photo.support)
- Dimension: 20x30, 30x40, etc (défini dans photo.dimension)
- Prix: La combinaison (Toile + 20x30) = 49.99€, (Toile + 30x40) = 69.99€, etc

Champs calculés:
- prix_par_cm2: Prix / surface (pour optimisation)
- surface: longueur × largeur (récupéré depuis dimension)
- currency_id: Devise de la société

Tests couverts:
- Création (valides/invalides)
- Unicité de combinaison
- Validation prix
- Calculs automatiques
- Performance matrice
- Cas limites
"""

from odoo.tests import tagged
from odoo.exceptions import ValidationError, UserError
from .common_fixed import AgrandissementTestCase


@tagged('agrandissement', 'photo_prix', 'unit')
class TestPhotoPrixCreation(AgrandissementTestCase):
    """
    Tests de création de prix
    
    Responsabilité: Couvrir tous les scénarios de création
    """

    def test_create_prix_minimal(self):
        """
        Test 1: Créer prix avec données minimales
        
        Prérequis: Support et dimension existants
        Expected: Prix créé avec support + dimension + prix
        """
        # ARRANGE
        support = self.create_photo_support(matiere='Toile Test')
        dimension = self.create_photo_dimension()
        
        # ACT
        prix = self.create_photo_prix(support=support, dimension=dimension, prix=49.99)
        
        # ASSERT
        self.assertEqual(prix.support_id, support)
        self.assertEqual(prix.dimension_id, dimension)
        self.assertEqual(prix.prix, 49.99)
        self.assertTrue(prix.active)
        self.assertRecordValid(prix)

    def test_create_prix_matrix_complete(self):
        """
        Test 2: Créer matrice complète (3 supports × 3 dimensions)
        
        Prérequis: Aucun
        Expected: 9 prix créés
        """
        # ARRANGE
        supports = self.create_photo_support_bulk(count=3)
        dimensions = self.create_photo_dimension_bulk(count=3)
        
        # ACT
        prix_list = self.create_photo_prix_bulk(supports=supports, dimensions=dimensions, count=9)
        
        # ASSERT
        self.assertEqual(len(prix_list), 9)
        for prix in prix_list:
            self.assertRecordValid(prix)
            self.assertIsNotNone(prix.prix)

    def test_create_prix_with_different_prices(self):
        """
        Test 3: Créer prix avec différents prix
        
        Prérequis: Aucun
        Expected: Tous les prix sauvegardés
        """
        # ARRANGE
        support = self.create_photo_support()
        
        # ACT
        prix_values = [29.99, 49.99, 69.99, 99.99, 149.99]
        prix_list = []
        
        for prix_value in prix_values:
            dim = self.create_photo_dimension(longueur=10+len(prix_list)*10, largeur=20+len(prix_list)*10)
            prix = self.create_photo_prix(support=support, dimension=dim, prix=prix_value)
            prix_list.append(prix)
        
        # ASSERT
        for i, prix in enumerate(prix_list):
            self.assertEqual(prix.prix, prix_values[i])


@tagged('agrandissement', 'photo_prix', 'validation')
class TestPhotoPrixValidation(AgrandissementTestCase):
    """
    Tests de validation des prix
    
    Responsabilité: Tester contraintes, validations
    """

    def test_prix_support_required(self):
        """
        Test 4: Prix sans support → ValidationError
        
        Prérequis: Aucun
        Expected: Support obligatoire
        """
        # ARRANGE
        dimension = self.create_photo_dimension()
        
        # ACT & ASSERT
        with self.assertRaises(ValidationError):
            self.env['photo.prix'].create({
                'support_id': None,  # MANQUANT!
                'dimension_id': dimension.id,
                'prix': 49.99,
            })

    def test_prix_dimension_required(self):
        """
        Test 5: Prix sans dimension → ValidationError
        
        Prérequis: Aucun
        Expected: Dimension obligatoire
        """
        # ARRANGE
        support = self.create_photo_support()
        
        # ACT & ASSERT
        with self.assertRaises(ValidationError):
            self.env['photo.prix'].create({
                'support_id': support.id,
                'dimension_id': None,  # MANQUANT!
                'prix': 49.99,
            })

    def test_prix_prix_required(self):
        """
        Test 6: Prix sans montant → ValidationError
        
        Prérequis: Aucun
        Expected: Prix montant obligatoire
        """
        # ARRANGE
        support = self.create_photo_support()
        dimension = self.create_photo_dimension()
        
        # ACT & ASSERT
        with self.assertRaises(ValidationError):
            self.env['photo.prix'].create({
                'support_id': support.id,
                'dimension_id': dimension.id,
                'prix': None,  # MANQUANT!
            })

    def test_prix_positive_value(self):
        """
        Test 7: Prix négatif → ValidationError
        
        Prérequis: Aucun
        Expected: Prix doit être positif
        """
        # ARRANGE & ACT & ASSERT
        with self.assertRaises(ValidationError):
            self.create_photo_prix(prix=-49.99)  # NÉGATIF!

    def test_prix_zero_not_allowed(self):
        """
        Test 8: Prix = 0 → ValidationError
        
        Prérequis: Aucun
        Expected: Prix > 0
        """
        # ARRANGE & ACT & ASSERT
        with self.assertRaises(ValidationError):
            self.create_photo_prix(prix=0)  # ZÉRO!

    def test_prix_maximum_value(self):
        """
        Test 9: Prix max = 10000€
        
        Prérequis: Aucun
        Expected: 10000 accepté
        """
        # ARRANGE & ACT
        prix = self.create_photo_prix(prix=10000.00)
        
        # ASSERT
        self.assertEqual(prix.prix, 10000.00)

    def test_prix_over_maximum_value(self):
        """
        Test 10: Prix > 10000€ → ValidationError
        
        Prérequis: Aucun
        Expected: Rejeté
        """
        # ARRANGE & ACT & ASSERT
        with self.assertRaises(ValidationError):
            self.create_photo_prix(prix=10000.01)  # Dépasse max

    def test_prix_decimal_precision(self):
        """
        Test 11: Prix avec 2 décimales exactement
        
        Prérequis: Aucun
        Expected: Accepté
        """
        # ARRANGE & ACT
        prix = self.create_photo_prix(prix=49.99)
        
        # ASSERT
        self.assertEqual(prix.prix, 49.99)

    def test_prix_decimal_one_decimal(self):
        """
        Test 12: Prix avec 1 décimale
        
        Prérequis: Aucun
        Expected: Accepté (49.9 = 49.90)
        """
        # ARRANGE & ACT
        prix = self.create_photo_prix(prix=49.9)
        
        # ASSERT
        self.assertEqual(prix.prix, 49.9)

    def test_prix_integer(self):
        """
        Test 13: Prix entier (pas de décimale)
        
        Prérequis: Aucun
        Expected: Accepté (50 = 50.00)
        """
        # ARRANGE & ACT
        prix = self.create_photo_prix(prix=50)
        
        # ASSERT
        self.assertEqual(prix.prix, 50)

    def test_prix_too_many_decimals(self):
        """
        Test 14: Prix avec 3+ décimales → ValidationError
        
        Prérequis: Aucun
        Expected: Maximum 2 décimales
        """
        # ARRANGE & ACT & ASSERT
        with self.assertRaises(ValidationError):
            self.create_photo_prix(prix=49.999)  # 3 décimales

    def test_prix_string_conversion(self):
        """
        Test 15: Prix en string convertible en float
        
        Prérequis: Aucun
        Expected: "49.99" converti en 49.99
        """
        # ARRANGE
        support = self.create_photo_support()
        dimension = self.create_photo_dimension()
        
        # ACT
        prix = self.env['photo.prix'].create({
            'support_id': support.id,
            'dimension_id': dimension.id,
            'prix': '49.99',  # String!
        })
        
        # ASSERT
        self.assertEqual(prix.prix, 49.99)

    def test_prix_support_dimension_uniqueness(self):
        """
        Test 16: Unicité de combinaison (support + dimension)
        
        Prérequis: Première combinaison créée
        Expected: Doublon rejeté
        """
        # ARRANGE
        support = self.create_photo_support()
        dimension = self.create_photo_dimension()
        prix1 = self.create_photo_prix(support=support, dimension=dimension, prix=49.99)
        
        # ACT & ASSERT
        with self.assertRaises(Exception):  # IntegrityError
            self.create_photo_prix(support=support, dimension=dimension, prix=59.99)

    def test_prix_same_support_different_dimension(self):
        """
        Test 17: Même support, dimensions différentes = OK
        
        Prérequis: Aucun
        Expected: Accepté (pas de conflit)
        """
        # ARRANGE
        support = self.create_photo_support()
        dim1 = self.create_photo_dimension(longueur=20, largeur=30)
        dim2 = self.create_photo_dimension(longueur=30, largeur=40)
        
        # ACT
        prix1 = self.create_photo_prix(support=support, dimension=dim1, prix=49.99)
        prix2 = self.create_photo_prix(support=support, dimension=dim2, prix=69.99)
        
        # ASSERT
        self.assertNotEqual(prix1.id, prix2.id)

    def test_prix_same_dimension_different_support(self):
        """
        Test 18: Même dimension, supports différents = OK
        
        Prérequis: Aucun
        Expected: Accepté (pas de conflit)
        """
        # ARRANGE
        support1 = self.create_photo_support(matiere='Toile')
        support2 = self.create_photo_support(matiere='Papier')
        dimension = self.create_photo_dimension()
        
        # ACT
        prix1 = self.create_photo_prix(support=support1, dimension=dimension, prix=49.99)
        prix2 = self.create_photo_prix(support=support2, dimension=dimension, prix=29.99)
        
        # ASSERT
        self.assertNotEqual(prix1.id, prix2.id)


@tagged('agrandissement', 'photo_prix', 'calculations')
class TestPhotoPrixCalculations(AgrandissementTestCase):
    """
    Tests des calculs automatiques
    
    Responsabilité: Tester prix_par_cm2, surface, etc
    """

    def test_prix_surface_calculation(self):
        """
        Test 19: Surface calculée = longueur × largeur
        
        Prérequis: Prix créé
        Expected: surface = dimension.get_surface()
        """
        # ARRANGE
        dimension = self.create_photo_dimension(longueur=20, largeur=30)  # 600 cm²
        prix = self.create_photo_prix(dimension=dimension)
        
        # ACT & ASSERT
        self.assertEqual(prix.surface, 20 * 30)
        self.assertEqual(prix.surface, 600)

    def test_prix_par_cm2_calculation(self):
        """
        Test 20: Prix/cm² = prix / surface
        
        Prérequis: Prix créé
        Expected: prix_par_cm2 calculé
        """
        # ARRANGE
        dimension = self.create_photo_dimension(longueur=20, largeur=30)  # 600 cm²
        prix = self.create_photo_prix(dimension=dimension, prix=60.00)  # 60€ / 600 cm² = 0.1€/cm²
        
        # ACT
        prix_par_cm2 = prix.prix_par_cm2
        
        # ASSERT
        self.assertAlmostEqual(prix_par_cm2, 60.00 / 600, places=4)  # 0.1

    def test_prix_par_cm2_various_sizes(self):
        """
        Test 21: Calculer prix/cm² pour différentes tailles
        
        Prérequis: Aucun
        Expected: Tous calculés correctement
        """
        # ARRANGE
        cases = [
            (10, 10, 50, 50 / 100),      # 10x10, 50€ → 0.5€/cm²
            (20, 30, 60, 60 / 600),      # 20x30, 60€ → 0.1€/cm²
            (50, 50, 100, 100 / 2500),   # 50x50, 100€ → 0.04€/cm²
        ]
        
        # ACT & ASSERT
        for longueur, largeur, prix_value, expected_ratio in cases:
            dim = self.create_photo_dimension(longueur=longueur, largeur=largeur)
            prix = self.create_photo_prix(dimension=dim, prix=prix_value)
            self.assertAlmostEqual(prix.prix_par_cm2, expected_ratio, places=4)
            dim.unlink()


@tagged('agrandissement', 'photo_prix', 'modification')
class TestPhotoPrixModification(AgrandissementTestCase):
    """
    Tests de modification
    
    Responsabilité: Tester updates, archives
    """

    def test_prix_update_montant(self):
        """
        Test 22: Modifier le montant du prix
        
        Prérequis: Prix existant
        Expected: Montant mis à jour
        """
        # ARRANGE
        prix = self.create_photo_prix(prix=49.99)
        
        # ACT
        prix.write({'prix': 59.99})
        
        # ASSERT
        self.assertEqual(prix.prix, 59.99)

    def test_prix_archive(self):
        """
        Test 23: Archiver un prix (soft delete)
        
        Prérequis: Prix existant
        Expected: Inactif mais non supprimé
        """
        # ARRANGE
        prix = self.create_photo_prix()
        
        # ACT
        prix.write({'active': False})
        
        # ASSERT
        self.assertFalse(prix.active)
        self.assertRecordValid(prix)

    def test_prix_unarchive(self):
        """
        Test 24: Réactiver un prix archivé
        
        Prérequis: Prix archivé
        Expected: Réactivé
        """
        # ARRANGE
        prix = self.create_photo_prix()
        prix.write({'active': False})
        
        # ACT
        prix.write({'active': True})
        
        # ASSERT
        self.assertTrue(prix.active)

    def test_prix_deletion(self):
        """
        Test 25: Supprimer un prix
        
        Prérequis: Prix existant
        Expected: Suppression réussie
        """
        # ARRANGE
        prix = self.create_photo_prix()
        prix_id = prix.id
        
        # ACT
        prix.unlink()
        
        # ASSERT
        result = self.env['photo.prix'].search([('id', '=', prix_id)])
        self.assertEqual(len(result), 0)


@tagged('agrandissement', 'photo_prix', 'search')
class TestPhotoPrixSearch(AgrandissementTestCase):
    """
    Tests de recherche et filtrage
    
    Responsabilité: Tester get_prix_for, get_prix_range
    """

    def test_get_prix_for_specific_combination(self):
        """
        Test 26: Récupérer prix pour combinaison spécifique
        
        Prérequis: Prix créé
        Expected: Retourne le prix
        """
        # ARRANGE
        support = self.create_photo_support(matiere='Canvas')
        dimension = self.create_photo_dimension(longueur=20, largeur=30)
        expected_prix = 49.99
        prix_entry = self.create_photo_prix(support=support, dimension=dimension, prix=expected_prix)
        
        # ACT
        result = self.env['photo.prix'].get_prix_for(support.id, dimension.id)
        
        # ASSERT
        self.assertEqual(result, expected_prix)

    def test_get_prix_for_nonexistent_combination(self):
        """
        Test 27: Récupérer prix pour combinaison inexistante
        
        Prérequis: Aucun prix créé
        Expected: Retourne False
        """
        # ARRANGE
        support = self.create_photo_support()
        dimension = self.create_photo_dimension()
        # Ne pas créer de prix
        
        # ACT
        result = self.env['photo.prix'].get_prix_for(support.id, dimension.id)
        
        # ASSERT
        self.assertFalse(result)

    def test_get_prix_range_min_max(self):
        """
        Test 28: Récupérer prix dans fourchette
        
        Prérequis: Plusieurs prix créés
        Expected: Seulement dans la fourchette retournés
        """
        # ARRANGE
        prix_list = []
        for p in [29.99, 49.99, 69.99, 99.99, 149.99]:
            dim = self.create_photo_dimension(longueur=10+len(prix_list)*10, largeur=20+len(prix_list)*10)
            prix_entry = self.create_photo_prix(dimension=dim, prix=p)
            prix_list.append(prix_entry)
        
        # ACT
        result = self.env['photo.prix'].get_prix_range(min_prix=50, max_prix=100)
        
        # ASSERT
        self.assertGreater(len(result), 0)
        for prix in result:
            self.assertGreaterEqual(prix.prix, 50)
            self.assertLessEqual(prix.prix, 100)

    def test_search_prix_by_support(self):
        """
        Test 29: Rechercher tous les prix d'un support
        
        Prérequis: Multiple prix pour un support
        Expected: Tous les prix du support retournés
        """
        # ARRANGE
        support = self.create_photo_support(matiere='Toile Special')
        dimensions = self.create_photo_dimension_bulk(count=3)
        
        for dim in dimensions:
            self.create_photo_prix(support=support, dimension=dim)
        
        # ACT
        result = self.env['photo.prix'].search([('support_id', '=', support.id)])
        
        # ASSERT
        self.assertEqual(len(result), 3)

    def test_search_prix_by_dimension(self):
        """
        Test 30: Rechercher tous les prix d'une dimension
        
        Prérequis: Multiple prix pour une dimension
        Expected: Tous les prix de la dimension retournés
        """
        # ARRANGE
        dimension = self.create_photo_dimension()
        supports = self.create_photo_support_bulk(count=3)
        
        for support in supports:
            self.create_photo_prix(support=support, dimension=dimension)
        
        # ACT
        result = self.env['photo.prix'].search([('dimension_id', '=', dimension.id)])
        
        # ASSERT
        self.assertEqual(len(result), 3)


@tagged('agrandissement', 'photo_prix', 'performance')
class TestPhotoPrixPerformance(AgrandissementTestCase):
    """
    Tests de performance
    
    Responsabilité: Tester scalabilité de la matrice
    """

    def test_create_large_prix_matrix_performance(self):
        """
        Test 31: Créer matrice 10×10 (100 prix) (< 5 sec)
        
        Prérequis: Aucun
        Expected: Performance acceptable
        """
        import time
        
        # ARRANGE
        supports = self.create_photo_support_bulk(count=10)
        dimensions = self.create_photo_dimension_bulk(count=10)
        
        start_time = time.time()
        
        # ACT
        for support in supports:
            for dimension in dimensions:
                self.create_photo_prix(support=support, dimension=dimension)
        
        elapsed_time = time.time() - start_time
        
        # ASSERT
        self.assertLess(elapsed_time, 5.0,
                       f"100 prix en {elapsed_time}s (target < 5s)")

    def test_search_prix_large_matrix_performance(self):
        """
        Test 32: Rechercher dans matrice 50×50 (< 200ms)
        
        Prérequis: Matrice créée
        Expected: Recherche rapide
        """
        import time
        
        # ARRANGE
        supports = self.create_photo_support_bulk(count=10)
        dimensions = self.create_photo_dimension_bulk(count=10)
        
        for support in supports:
            for dimension in dimensions:
                self.create_photo_prix(support=support, dimension=dimension)
        
        # ACT
        start_time = time.time()
        result = self.env['photo.prix'].search([
            ('prix', '>=', 40),
            ('active', '=', True),
        ])
        elapsed_time = time.time() - start_time
        
        # ASSERT
        self.assertLess(elapsed_time, 0.2,
                       f"Recherche en {elapsed_time*1000}ms (target < 200ms)")


@tagged('agrandissement', 'photo_prix', 'integration')
class TestPhotoPrixIntegration(AgrandissementTestCase):
    """
    Tests d'intégration avec agrandissement
    
    Responsabilité: Tester utilisation dans commandes
    """

    def test_prix_used_in_agrandissement(self):
        """
        Test 33: Prix utilisé pour calculer prix agrandissement
        
        Prérequis: Prix créé et utilisé dans agrandissement
        Expected: prix_calcule = prix de la matrice
        """
        # ARRANGE
        support = self.create_photo_support()
        dimension = self.create_photo_dimension()
        prix_entry = self.create_photo_prix(support=support, dimension=dimension, prix=49.99)
        
        # ACT
        agr = self.create_agrandissement(support=support, dimension=dimension)
        
        # ASSERT
        self.assertEqual(agr.prix_calcule, 49.99)

    def test_prix_matrix_for_agrandissement_selection(self):
        """
        Test 34: Matrice de prix pour sélection dans agrandissement
        
        Prérequis: Matrice complète créée
        Expected: Toutes les combinaisons disponibles
        """
        # ARRANGE
        supports = self.create_photo_support_bulk(count=3)
        dimensions = self.create_photo_dimension_bulk(count=3)
        
        for i, support in enumerate(supports):
            for j, dimension in enumerate(dimensions):
                prix_value = 30 + (i * 10) + (j * 15)
                self.create_photo_prix(support=support, dimension=dimension, prix=prix_value)
        
        # ACT
        all_prix = self.env['photo.prix'].search([])
        
        # ASSERT
        self.assertEqual(len(all_prix), 9)


@tagged('agrandissement', 'photo_prix', 'edge_cases')
class TestPhotoPrixEdgeCases(AgrandissementTestCase):
    """
    Tests de cas limites
    
    Responsabilité: Tester comportements exceptionnels
    """

    def test_prix_very_small_value(self):
        """
        Test 35: Prix très petit (0.01€)
        
        Prérequis: Aucun
        Expected: Accepté
        """
        # ARRANGE & ACT
        prix = self.create_photo_prix(prix=0.01)
        
        # ASSERT
        self.assertEqual(prix.prix, 0.01)

    def test_prix_very_large_value(self):
        """
        Test 36: Prix max (9999.99€)
        
        Prérequis: Aucun
        Expected: Accepté
        """
        # ARRANGE & ACT
        prix = self.create_photo_prix(prix=9999.99)
        
        # ASSERT
        self.assertEqual(prix.prix, 9999.99)

    def test_prix_display_info(self):
        """
        Test 37: Affichage formaté du prix
        
        Prérequis: Prix créé
        Expected: Infos formatées pour affichage
        """
        # ARRANGE
        support = self.create_photo_support(matiere='Toile')
        dimension = self.create_photo_dimension(longueur=20, largeur=30)
        prix = self.create_photo_prix(support=support, dimension=dimension, prix=49.99)
        
        # ACT
        info = prix.get_display_info()
        
        # ASSERT
        self.assertIn('support', info)
        self.assertIn('dimension', info)
        self.assertIn('prix', info)
        self.assertIn('49.99€', info['prix'])


if __name__ == '__main__':
    import unittest
    unittest.main()
