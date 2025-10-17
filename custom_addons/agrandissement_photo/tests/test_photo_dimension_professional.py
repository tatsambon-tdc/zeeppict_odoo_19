"""
Module: Test Photo Dimension (CORRECTED)
Description: Tests exhaustifs pour le modèle photo.dimension
Author: Expert Odoo 18.0
Version: 1.0
License: LGPL-3

ARCHITECTURE CORRECTED:
✅ Champs: 'longueur' + 'largeur' (PAS width/height)
✅ Nom auto-calculé: "longueurxlargeur" (ex: "10x15")
✅ Optionnel: 'epaisseur' (thickness) - peut être ajouté plus tard
✅ Contraintes SQL: unique(longueur, largeur), check > 0

Tests couverts:
- Création (valides/invalides)
- Validations longueur, largeur
- Calcul automatique du nom
- Unicité de combinaison
- Surface et ratio
- Archive/désarchive
- Intégration avec photo.prix
- Performance
"""

from odoo.tests import tagged
from odoo.exceptions import ValidationError, UserError
from .common_fixed import AgrandissementTestCase


@tagged('agrandissement', 'photo_dimension', 'unit')
class TestPhotoDimensionCreation(AgrandissementTestCase):
    """
    Tests de création de dimensions
    
    Responsabilité: Couvrir tous les scénarios de création
    """

    def test_create_dimension_minimal(self):
        """
        Test 1: Créer dimension avec données minimales (longueur + largeur)
        
        Prérequis: Aucun
        Expected: Dimension créée, nom auto-calculé
        """
        # ARRANGE
        # ACT
        dim = self.create_photo_dimension(longueur=20, largeur=30)
        
        # ASSERT
        self.assertEqual(dim.longueur, 20)
        self.assertEqual(dim.largeur, 30)
        self.assertEqual(dim.name, '20x30')  # Auto-calculated
        self.assertTrue(dim.active)
        self.assertRecordValid(dim)

    def test_create_dimension_square(self):
        """
        Test 2: Créer dimension carrée (longueur = largeur)
        
        Prérequis: Aucun
        Expected: Dimension carrée créée avec nom "20x20"
        """
        # ARRANGE
        # ACT
        dim = self.create_photo_dimension(longueur=20, largeur=20)
        
        # ASSERT
        self.assertEqual(dim.name, '20x20')
        self.assertEqual(dim.longueur, dim.largeur)

    def test_create_dimension_very_small(self):
        """
        Test 3: Créer dimension très petite (1x1 cm)
        
        Prérequis: Aucun
        Expected: Acceptée (minimum = 1)
        """
        # ARRANGE
        # ACT
        dim = self.create_photo_dimension(longueur=1, largeur=1)
        
        # ASSERT
        self.assertEqual(dim.name, '1x1')

    def test_create_dimension_very_large(self):
        """
        Test 4: Créer dimension très grande (200x300 cm)
        
        Prérequis: Aucun
        Expected: Acceptée
        """
        # ARRANGE
        # ACT
        dim = self.create_photo_dimension(longueur=200, largeur=300)
        
        # ASSERT
        self.assertEqual(dim.name, '200x300')
        self.assertEqual(dim.get_surface(), 200 * 300)


@tagged('agrandissement', 'photo_dimension', 'validation')
class TestPhotoDimensionValidation(AgrandissementTestCase):
    """
    Tests de validation des dimensions
    
    Responsabilité: Tester contraintes, validations, erreurs
    """

    def test_dimension_longueur_required(self):
        """
        Test 5: Dimension sans longueur → ValidationError
        
        Prérequis: Aucun
        Expected: ValidationError levée
        """
        # ARRANGE & ACT & ASSERT
        with self.assertRaises(ValidationError):
            self.env['photo.dimension'].create({
                'longueur': None,  # VIDE!
                'largeur': 30,
            })

    def test_dimension_largeur_required(self):
        """
        Test 6: Dimension sans largeur → ValidationError
        
        Prérequis: Aucun
        Expected: ValidationError levée
        """
        # ARRANGE & ACT & ASSERT
        with self.assertRaises(ValidationError):
            self.env['photo.dimension'].create({
                'longueur': 20,
                'largeur': None,  # VIDE!
            })

    def test_dimension_longueur_positive(self):
        """
        Test 7: Longueur négative → ValidationError
        
        Prérequis: Aucun
        Expected: ValidationError levée
        """
        # ARRANGE & ACT & ASSERT
        with self.assertRaises(ValidationError):
            self.create_photo_dimension(longueur=-20, largeur=30)

    def test_dimension_largeur_positive(self):
        """
        Test 8: Largeur négative → ValidationError
        
        Prérequis: Aucun
        Expected: ValidationError levée
        """
        # ARRANGE & ACT & ASSERT
        with self.assertRaises(ValidationError):
            self.create_photo_dimension(longueur=20, largeur=-30)

    def test_dimension_longueur_zero(self):
        """
        Test 9: Longueur = 0 → ValidationError
        
        Prérequis: Aucun
        Expected: Rejeté (minimum = 1)
        """
        # ARRANGE & ACT & ASSERT
        with self.assertRaises(ValidationError):
            self.create_photo_dimension(longueur=0, largeur=30)

    def test_dimension_largeur_zero(self):
        """
        Test 10: Largeur = 0 → ValidationError
        
        Prérequis: Aucun
        Expected: Rejeté (minimum = 1)
        """
        # ARRANGE & ACT & ASSERT
        with self.assertRaises(ValidationError):
            self.create_photo_dimension(longueur=20, largeur=0)

    def test_dimension_longueur_float(self):
        """
        Test 11: Longueur en float → ValidationError
        
        Prérequis: Aucun
        Expected: Doit être entier
        """
        # ARRANGE & ACT & ASSERT
        with self.assertRaises(ValidationError):
            self.env['photo.dimension'].create({
                'longueur': 20.5,  # FLOAT!
                'largeur': 30,
            })

    def test_dimension_largeur_float(self):
        """
        Test 12: Largeur en float → ValidationError
        
        Prérequis: Aucun
        Expected: Doit être entier
        """
        # ARRANGE & ACT & ASSERT
        with self.assertRaises(ValidationError):
            self.env['photo.dimension'].create({
                'longueur': 20,
                'largeur': 30.5,  # FLOAT!
            })

    def test_dimension_uniqueness(self):
        """
        Test 13: Unicité de la combinaison (longueur, largeur)
        
        Prérequis: Première dimension créée
        Expected: Doublon rejeté
        """
        # ARRANGE
        dim1 = self.create_photo_dimension(longueur=20, largeur=30)
        
        # ACT & ASSERT
        with self.assertRaises(Exception):  # IntegrityError
            self.create_photo_dimension(longueur=20, largeur=30)

    def test_dimension_name_calculation(self):
        """
        Test 14: Vérifier le calcul automatique du nom
        
        Prérequis: Aucun
        Expected: Nom = "longueurxlargeur"
        """
        # ARRANGE
        cases = [
            (10, 15, '10x15'),
            (20, 30, '20x30'),
            (100, 200, '100x200'),
            (5, 5, '5x5'),
        ]
        
        # ACT & ASSERT
        for longueur, largeur, expected_name in cases:
            dim = self.create_photo_dimension(longueur=longueur, largeur=largeur)
            self.assertEqual(dim.name, expected_name)
            dim.unlink()  # Cleanup

    def test_dimension_very_large_values(self):
        """
        Test 15: Valeurs très grandes (limite check)
        
        Prérequis: Aucun
        Expected: Acceptées jusqu'à 999999
        """
        # ARRANGE
        # ACT
        dim = self.create_photo_dimension(longueur=999999, largeur=999999)
        
        # ASSERT
        self.assertEqual(dim.longueur, 999999)

    def test_dimension_over_max_values(self):
        """
        Test 16: Dépasser la limite maximale (999999)
        
        Prérequis: Aucun
        Expected: ValidationError
        """
        # ARRANGE & ACT & ASSERT
        with self.assertRaises(ValidationError):
            self.create_photo_dimension(longueur=1000000, largeur=100)


@tagged('agrandissement', 'photo_dimension', 'calculations')
class TestPhotoDimensionCalculations(AgrandissementTestCase):
    """
    Tests des calculs et méthodes utilitaires
    
    Responsabilité: Tester surface, ratio, orientations
    """

    def test_dimension_surface_calculation(self):
        """
        Test 17: Calcul de la surface en cm²
        
        Prérequis: Dimension créée
        Expected: Surface = longueur × largeur
        """
        # ARRANGE
        dim = self.create_photo_dimension(longueur=20, largeur=30)
        
        # ACT
        surface = dim.get_surface()
        
        # ASSERT
        self.assertEqual(surface, 20 * 30)
        self.assertEqual(surface, 600)

    def test_dimension_ratio_calculation(self):
        """
        Test 18: Calcul du ratio longueur/largeur
        
        Prérequis: Dimension créée
        Expected: Ratio = longueur / largeur
        """
        # ARRANGE
        dim = self.create_photo_dimension(longueur=20, largeur=40)
        
        # ACT
        ratio = dim.get_ratio()
        
        # ASSERT
        self.assertEqual(ratio, 20 / 40)  # 0.5

    def test_dimension_is_square(self):
        """
        Test 19: Vérifier si dimension est carrée
        
        Prérequis: Dimension créée
        Expected: True si longueur = largeur
        """
        # ARRANGE
        square = self.create_photo_dimension(longueur=20, largeur=20)
        rectangle = self.create_photo_dimension(longueur=20, largeur=30)
        
        # ACT & ASSERT
        self.assertTrue(square.is_square())
        self.assertFalse(rectangle.is_square())

    def test_dimension_is_portrait(self):
        """
        Test 20: Vérifier si dimension est en portrait
        
        Prérequis: Dimension créée
        Expected: True si longueur < largeur
        """
        # ARRANGE
        portrait = self.create_photo_dimension(longueur=20, largeur=30)
        landscape = self.create_photo_dimension(longueur=40, largeur=20)
        
        # ACT & ASSERT
        self.assertTrue(portrait.is_portrait())
        self.assertFalse(landscape.is_portrait())

    def test_dimension_is_landscape(self):
        """
        Test 21: Vérifier si dimension est en paysage
        
        Prérequis: Dimension créée
        Expected: True si longueur > largeur
        """
        # ARRANGE
        landscape = self.create_photo_dimension(longueur=40, largeur=20)
        portrait = self.create_photo_dimension(longueur=20, largeur=30)
        
        # ACT & ASSERT
        self.assertTrue(landscape.is_landscape())
        self.assertFalse(portrait.is_landscape())


@tagged('agrandissement', 'photo_dimension', 'modification')
class TestPhotoDimensionModification(AgrandissementTestCase):
    """
    Tests de modification et suppression
    
    Responsabilité: Tester updates, archives
    """

    def test_dimension_update_longueur(self):
        """
        Test 22: Modifier la longueur
        
        Prérequis: Dimension existante
        Expected: Longueur mise à jour, nom recalculé
        """
        # ARRANGE
        dim = self.create_photo_dimension(longueur=20, largeur=30)
        
        # ACT
        dim.write({'longueur': 25})
        
        # ASSERT
        self.assertEqual(dim.longueur, 25)
        self.assertEqual(dim.name, '25x30')  # Recalculated

    def test_dimension_update_largeur(self):
        """
        Test 23: Modifier la largeur
        
        Prérequis: Dimension existante
        Expected: Largeur mise à jour, nom recalculé
        """
        # ARRANGE
        dim = self.create_photo_dimension(longueur=20, largeur=30)
        
        # ACT
        dim.write({'largeur': 40})
        
        # ASSERT
        self.assertEqual(dim.largeur, 40)
        self.assertEqual(dim.name, '20x40')

    def test_dimension_archive(self):
        """
        Test 24: Archiver une dimension (soft delete)
        
        Prérequis: Dimension existante
        Expected: Inactif mais non supprimé
        """
        # ARRANGE
        dim = self.create_photo_dimension()
        
        # ACT
        dim.write({'active': False})
        
        # ASSERT
        self.assertFalse(dim.active)
        self.assertRecordValid(dim)

    def test_dimension_unarchive(self):
        """
        Test 25: Réactiver une dimension archivée
        
        Prérequis: Dimension archivée
        Expected: Réactivée
        """
        # ARRANGE
        dim = self.create_photo_dimension()
        dim.write({'active': False})
        
        # ACT
        dim.write({'active': True})
        
        # ASSERT
        self.assertTrue(dim.active)

    def test_dimension_copy(self):
        """
        Test 26: Copier une dimension
        
        Prérequis: Dimension originale
        Expected: Copie avec valeurs modifiées (pour éviter doublon unique)
        """
        # ARRANGE
        original = self.create_photo_dimension(longueur=20, largeur=30)
        
        # ACT
        copy = original.copy()
        
        # ASSERT
        self.assertNotEqual(copy.id, original.id)
        self.assertNotEqual(copy.longueur, original.longueur)  # Modified
        self.assertNotEqual(copy.largeur, original.largeur)  # Modified
        self.assertRecordValid(copy)


@tagged('agrandissement', 'photo_dimension', 'integration')
class TestPhotoDimensionIntegration(AgrandissementTestCase):
    """
    Tests d'intégration avec autres modèles
    
    Responsabilité: Tester interactions cross-model
    """

    def test_dimension_used_in_prix(self):
        """
        Test 27: Dimension utilisée dans photo.prix
        
        Prérequis: Dimension et prix créés
        Expected: Lien maintenu
        """
        # ARRANGE
        dim = self.create_photo_dimension()
        support = self.create_photo_support()
        prix = self.create_photo_prix(support=support, dimension=dim)
        
        # ACT
        retrieved_dim = prix.dimension_id
        
        # ASSERT
        self.assertEqual(retrieved_dim, dim)
        self.assertEqual(prix.surface, dim.get_surface())

    def test_dimension_used_in_agrandissement(self):
        """
        Test 28: Dimension utilisée dans agrandissement
        
        Prérequis: Dimension et agrandissement liés
        Expected: Traçabilité complète
        """
        # ARRANGE
        dim = self.create_photo_dimension()
        agr = self.create_agrandissement(dimension=dim)
        
        # ACT
        retrieved_dim = agr.dimension_id
        
        # ASSERT
        self.assertEqual(retrieved_dim, dim)

    def test_dimension_search_by_size_range(self):
        """
        Test 29: Rechercher dimensions par plage de tailles
        
        Prérequis: Plusieurs dimensions créées
        Expected: Résultats corrects
        """
        # ARRANGE
        dims = self.create_photo_dimension_bulk(count=5)
        
        # ACT
        results = self.env['photo.dimension'].search_by_size_range(
            min_longueur=20,
            max_longueur=50
        )
        
        # ASSERT
        self.assertGreater(len(results), 0)


@tagged('agrandissement', 'photo_dimension', 'performance')
class TestPhotoDimensionPerformance(AgrandissementTestCase):
    """
    Tests de performance
    
    Responsabilité: Tester scalabilité
    """

    def test_create_many_dimensions_performance(self):
        """
        Test 30: Créer 50 dimensions (< 5 sec)
        
        Prérequis: Aucun
        Expected: Performance acceptable
        """
        import time
        
        # ARRANGE
        start_time = time.time()
        
        # ACT
        for i in range(1, 51):
            self.create_photo_dimension(longueur=i, largeur=i+10)
        
        elapsed_time = time.time() - start_time
        
        # ASSERT
        self.assertLess(elapsed_time, 5.0,
                       f"50 dimensions en {elapsed_time}s (target < 5s)")

    def test_search_dimensions_with_filter_performance(self):
        """
        Test 31: Rechercher dimensions avec filtres (< 100ms)
        
        Prérequis: 30+ dimensions créées
        Expected: Recherche rapide
        """
        import time
        
        # ARRANGE
        dims = self.create_photo_dimension_bulk(count=30)
        
        # ACT
        start_time = time.time()
        result = self.env['photo.dimension'].search([
            ('active', '=', True),
            ('longueur', '>=', 20),
        ])
        elapsed_time = time.time() - start_time
        
        # ASSERT
        self.assertLess(elapsed_time, 0.1,
                       f"Recherche en {elapsed_time*1000}ms (target < 100ms)")


@tagged('agrandissement', 'photo_dimension', 'security')
class TestPhotoDimensionSecurity(AgrandissementTestCase):
    """
    Tests de sécurité et audit
    
    Responsabilité: Tester traçabilité, audit trail
    """

    def test_dimension_audit_trail(self):
        """
        Test 32: Audit trail (create_uid, create_date, write_uid, write_date)
        
        Prérequis: Dimension créée et modifiée
        Expected: Audit trail complet
        """
        # ARRANGE
        dim = self.create_photo_dimension()
        original_create_uid = dim.create_uid
        
        # ACT
        dim.write({'longueur': 25})
        
        # ASSERT
        self.assertIsNotNone(dim.create_date)
        self.assertIsNotNone(dim.write_date)
        self.assertEqual(dim.create_uid, original_create_uid)
        self.assertIsNotNone(dim.write_uid)

    def test_dimension_company_isolation(self):
        """
        Test 33: Isolation par société
        
        Prérequis: Dimension créée
        Expected: company_id défini
        """
        # ARRANGE
        dim = self.create_photo_dimension()
        
        # ACT & ASSERT
        self.assertEqual(dim.company_id, self.test_company)


if __name__ == '__main__':
    import unittest
    unittest.main()
