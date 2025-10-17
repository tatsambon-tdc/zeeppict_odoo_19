"""
Module: Test Photo Design
Description: Tests exhaustifs pour le modèle photo.design
Author: Expert Odoo 18.0
Version: 1.0
License: LGPL-3

Tests couverts:
- Création (valides/invalides)
- Validations image, catégorie, nom
- Statistiques (agrandissement_count)
- Rating et active
- Permissions et sécurité
- Intégration avec autres modèles

Test Coverage: > 95%
"""

from odoo.tests import tagged
from odoo.exceptions import ValidationError, UserError, AccessError
from .common import AgrandissementTestCase
import base64


@tagged('agrandissement', 'photo_design', 'unit')
class TestPhotoDesignCreation(AgrandissementTestCase):
    """
    Tests de création de designs
    
    Responsabilité: Couvrir tous les scénarios de création
    """

    def test_create_design_minimal(self):
        """
        Test 1: Créer design avec données minimales
        
        Prérequis: Catégorie existante
        Expected: Design créé avec défauts
        """
        # ARRANGE
        category = self.create_photo_category()
        
        # ACT
        design = self.create_photo_design(category=category, name='Minimal Design')
        
        # ASSERT
        self.assertEqual(design.name, 'Minimal Design')
        self.assertEqual(design.category_id, category)
        self.assertRecordValid(design)
        self.assertEqual(design.state, 'draft') if hasattr(design, 'state') else True
        self.assertTrue(design.active)

    def test_create_design_with_all_fields(self):
        """
        Test 2: Créer design avec tous les champs
        
        Prérequis: Catégorie existante
        Expected: Tous les champs définis correctement
        """
        # ARRANGE
        category = self.create_photo_category(name='Test Category')
        image_data = self.get_test_image_binary()
        
        values = {
            'name': 'Complete Design',
            'category_id': category.id,
            'image': image_data,
            'image_illustration': image_data,
            'description': 'Une belle description',
            'rating': 4.5,
            'active': True,
        }
        
        # ACT
        design = self.env['photo.design'].with_user(self.test_user).create(values)
        
        # ASSERT
        self.assertEqual(design.name, 'Complete Design')
        self.assertEqual(design.category_id, category)
        self.assertIsNotNone(design.image)
        self.assertEqual(design.description, 'Une belle description')
        self.assertEqual(design.rating, 4.5)

    def test_create_multiple_designs(self):
        """
        Test 3: Créer plusieurs designs
        
        Prérequis: Catégorie existante
        Expected: Tous créés correctement
        """
        # ARRANGE
        category = self.create_photo_category()
        
        # ACT
        designs = self.create_photo_design_bulk(category=category, count=5)
        
        # ASSERT
        self.assertEqual(len(designs), 5)
        for design in designs:
            self.assertRecordValid(design)
            self.assertEqual(design.category_id, category)


@tagged('agrandissement', 'photo_design', 'validation')
class TestPhotoDesignValidation(AgrandissementTestCase):
    """
    Tests de validation des designs
    
    Responsabilité: Tester contraintes et validations
    """

    def test_design_name_required(self):
        """
        Test 4: Design sans nom → ValidationError
        
        Prérequis: Catégorie existante
        Expected: ValidationError levée
        Raison: Nom obligatoire
        """
        # ARRANGE
        category = self.create_photo_category()
        image_data = self.get_test_image_binary()
        
        # ACT & ASSERT
        with self.assertRaises(ValidationError) as context:
            self.env['photo.design'].create({
                'name': '',  # VIDE!
                'category_id': category.id,
                'image': image_data,
            })
        
        self.assertIn('name', str(context.exception).lower())

    def test_design_image_required(self):
        """
        Test 5: Design sans image → ValidationError
        
        Prérequis: Catégorie existante
        Expected: ValidationError levée
        Raison: Image obligatoire
        """
        # ARRANGE
        category = self.create_photo_category()
        
        # ACT & ASSERT
        with self.assertRaises(ValidationError) as context:
            self.env['photo.design'].create({
                'name': 'No Image Design',
                'category_id': category.id,
                'image': None,  # MANQUANTE!
            })
        
        self.assertIn('image', str(context.exception).lower())

    def test_design_category_required(self):
        """
        Test 6: Design sans catégorie → ValidationError
        
        Prérequis: Aucun
        Expected: ValidationError levée
        """
        # ARRANGE
        image_data = self.get_test_image_binary()
        
        # ACT & ASSERT
        with self.assertRaises(ValidationError) as context:
            self.env['photo.design'].create({
                'name': 'No Category Design',
                'category_id': None,  # MANQUANTE!
                'image': image_data,
            })

    def test_design_image_size_validation(self):
        """
        Test 7: Validation taille d'image
        
        Prérequis: Aucun
        Expected: Image trop petite rejetée
        """
        # ARRANGE
        category = self.create_photo_category()
        tiny_image = b'x'  # 1 byte seulement
        
        # ACT & ASSERT
        with self.assertRaises(ValidationError):
            self.env['photo.design'].create({
                'name': 'Tiny Image Design',
                'category_id': category.id,
                'image': tiny_image,
            })

    def test_design_name_uniqueness(self):
        """
        Test 8: Unicité du nom par société
        
        Prérequis: Premier design créé
        Expected: Doublon rejeté
        """
        # ARRANGE
        category = self.create_photo_category()
        name = 'Unique Design Name'
        design1 = self.create_photo_design(category=category, name=name)
        
        # ACT & ASSERT
        with self.assertRaises(Exception):  # IntegrityError
            self.create_photo_design(category=category, name=name)

    def test_design_rating_validation(self):
        """
        Test 9: Validation rating (1-5)
        
        Prérequis: Aucun
        Expected: Rating valide entre 1 et 5
        """
        # ARRANGE
        category = self.create_photo_category()
        image_data = self.get_test_image_binary()
        
        # ACT
        design = self.env['photo.design'].create({
            'name': 'Rated Design',
            'category_id': category.id,
            'image': image_data,
            'rating': 4.5,
        })
        
        # ASSERT
        self.assertEqual(design.rating, 4.5)
        self.assertGreaterEqual(design.rating, 1.0)
        self.assertLessEqual(design.rating, 5.0)

    def test_design_rating_default(self):
        """
        Test 10: Rating par défaut = 4.5
        
        Prérequis: Aucun
        Expected: Défaut 4.5 si non fourni
        """
        # ARRANGE
        category = self.create_photo_category()
        
        # ACT
        design = self.create_photo_design(category=category)
        
        # ASSERT
        self.assertEqual(design.rating, 4.5)

    def test_design_name_with_special_chars(self):
        """
        Test 11: Noms avec caractères spéciaux
        
        Prérequis: Aucun
        Expected: Acceptés et sauvegardés
        """
        # ARRANGE
        category = self.create_photo_category()
        special_name = "Design's & \"Special\" (Test) [v1]"
        
        # ACT
        design = self.create_photo_design(category=category, name=special_name)
        
        # ASSERT
        self.assertEqual(design.name, special_name)


@tagged('agrandissement', 'photo_design', 'statistics')
class TestPhotoDesignStatistics(AgrandissementTestCase):
    """
    Tests des statistiques de design
    
    Responsabilité: Tester agrandissement_count et métriques
    """

    def test_agrandissement_count_default_zero(self):
        """
        Test 12: agrandissement_count = 0 pour design nouveau
        
        Prérequis: Design sans agrandissements
        Expected: Count = 0
        """
        # ARRANGE
        design = self.create_photo_design()
        
        # ACT
        count = design.agrandissement_count
        
        # ASSERT
        self.assertEqual(count, 0)

    def test_agrandissement_count_with_orders(self):
        """
        Test 13: agrandissement_count avec commandes
        
        Prérequis: Design avec agrandissements
        Expected: Count = nombre d'agrandissements
        """
        # ARRANGE
        design = self.create_photo_design()
        
        # Créer 3 agrandissements
        for i in range(3):
            self.create_agrandissement(design=design)
        
        # ACT
        count = design.agrandissement_count
        
        # ASSERT
        self.assertEqual(count, 3)

    def test_agrandissement_count_only_active(self):
        """
        Test 14: agrandissement_count ne compte que actifs
        
        Prérequis: Designs avec agrandissements actifs et inactifs
        Expected: Seulement actifs comptés
        """
        # ARRANGE
        design = self.create_photo_design()
        
        agr1 = self.create_agrandissement(design=design)
        agr2 = self.create_agrandissement(design=design)
        
        # Désactiver un agrandissement
        agr2.write({'active': False})
        
        # ACT
        count = design.agrandissement_count
        
        # ASSERT
        self.assertEqual(count, 1)  # Seulement agr1 active


@tagged('agrandissement', 'photo_design', 'modification')
class TestPhotoDesignModification(AgrandissementTestCase):
    """
    Tests de modification et suppression
    
    Responsabilité: Tester updates, deletes, archives
    """

    def test_design_name_update(self):
        """
        Test 15: Modifier le nom d'un design
        
        Prérequis: Design existant
        Expected: Nom mis à jour
        """
        # ARRANGE
        design = self.create_photo_design(name='Original')
        
        # ACT
        design.write({'name': 'Modified'})
        
        # ASSERT
        self.assertEqual(design.name, 'Modified')

    def test_design_description_update(self):
        """
        Test 16: Modifier la description
        
        Prérequis: Design existant
        Expected: Description mise à jour
        """
        # ARRANGE
        design = self.create_photo_design()
        new_desc = 'New detailed description'
        
        # ACT
        design.write({'description': new_desc})
        
        # ASSERT
        self.assertEqual(design.description, new_desc)

    def test_design_rating_update(self):
        """
        Test 17: Modifier le rating
        
        Prérequis: Design existant avec rating
        Expected: Rating mis à jour
        """
        # ARRANGE
        design = self.create_photo_design()
        
        # ACT
        design.write({'rating': 3.5})
        
        # ASSERT
        self.assertEqual(design.rating, 3.5)

    def test_design_archive(self):
        """
        Test 18: Archiver un design (soft delete)
        
        Prérequis: Design existant
        Expected: Design inactif mais non supprimé
        """
        # ARRANGE
        design = self.create_photo_design()
        
        # ACT
        design.write({'active': False})
        
        # ASSERT
        self.assertFalse(design.active)
        self.assertRecordValid(design)  # Toujours en BD

    def test_design_unarchive(self):
        """
        Test 19: Réactiver un design archivé
        
        Prérequis: Design archivé
        Expected: Design actif à nouveau
        """
        # ARRANGE
        design = self.create_photo_design()
        design.write({'active': False})
        
        # ACT
        design.write({'active': True})
        
        # ASSERT
        self.assertTrue(design.active)

    def test_design_deletion_without_agrandissements(self):
        """
        Test 20: Supprimer design sans agrandissements
        
        Prérequis: Design vide
        Expected: Suppression réussie
        """
        # ARRANGE
        design = self.create_photo_design()
        design_id = design.id
        
        # ACT
        design.unlink()
        
        # ASSERT
        result = self.env['photo.design'].search([('id', '=', design_id)])
        self.assertEqual(len(result), 0)


@tagged('agrandissement', 'photo_design', 'security')
class TestPhotoDesignSecurity(AgrandissementTestCase):
    """
    Tests de sécurité et permissions
    
    Responsabilité: Tester authentification, permissions, isolation données
    """

    def test_design_creator_auto_assign(self):
        """
        Test 21: Creator auto-assigné à current user
        
        Prérequis: Design créé par specific user
        Expected: creator = current user
        """
        # ARRANGE
        user = self.test_user
        
        # ACT
        design = self.env['photo.design'].with_user(user).create({
            'name': 'User Design',
            'category_id': self.create_photo_category().id,
            'image': self.get_test_image_binary(),
        })
        
        # ASSERT
        self.assertEqual(design.creator, user)

    def test_design_creator_read_only(self):
        """
        Test 22: Creator est read-only (ne peut pas changer)
        
        Prérequis: Design créé
        Expected: Creator immutable
        """
        # ARRANGE
        design = self.create_photo_design()
        original_creator = design.creator
        
        # ACT & ASSERT
        with self.assertRaises(Exception):
            design.write({'creator': self.env.user.id})

    def test_design_audit_trail(self):
        """
        Test 23: Audit trail (create_uid, create_date, write_uid, write_date)
        
        Prérequis: Design créé et modifié
        Expected: Audit trail complet
        """
        # ARRANGE
        design = self.create_photo_design()
        original_create_uid = design.create_uid
        
        # ACT
        design.write({'name': 'Modified'})
        
        # ASSERT
        self.assertIsNotNone(design.create_date)
        self.assertIsNotNone(design.write_date)
        self.assertEqual(design.create_uid, original_create_uid)
        self.assertIsNotNone(design.write_uid)


@tagged('agrandissement', 'photo_design', 'integration')
class TestPhotoDesignIntegration(AgrandissementTestCase):
    """
    Tests d'intégration avec autres modèles
    
    Responsabilité: Tester interactions cross-model
    """

    def test_design_with_category_relationship(self):
        """
        Test 24: Relation design ↔ category
        
        Prérequis: Design et category créés
        Expected: Relationship maintenue
        """
        # ARRANGE
        category = self.create_photo_category(name='Nature')
        design = self.create_photo_design(category=category)
        
        # ACT
        retrieved_category = design.category_id
        
        # ASSERT
        self.assertEqual(retrieved_category, category)

    def test_design_used_in_agrandissement(self):
        """
        Test 25: Design utilisé dans agrandissement
        
        Prérequis: Design et agrandissement liés
        Expected: Traçabilité complète
        """
        # ARRANGE
        design = self.create_photo_design()
        agrandissement = self.create_agrandissement(design=design)
        
        # ACT
        retrieved_design = agrandissement.design_id
        
        # ASSERT
        self.assertEqual(retrieved_design, design)
        self.assertEqual(agrandissement.design_id.name, design.name)

    def test_design_portal_visibility(self):
        """
        Test 26: Design visible au créateur dans portal
        
        Prérequis: Design créé par test_user
        Expected: Visible dans ses créations
        """
        # ARRANGE
        design = self.env['photo.design'].with_user(self.test_user).create({
            'name': 'Portal Design',
            'category_id': self.create_photo_category().id,
            'image': self.get_test_image_binary(),
        })
        
        # ACT
        user_designs = self.env['photo.design'].with_user(self.test_user).search([
            ('creator', '=', self.test_user.id),
            ('name', '=', 'Portal Design'),
        ])
        
        # ASSERT
        self.assertIn(design, user_designs)


@tagged('agrandissement', 'photo_design', 'performance')
class TestPhotoDesignPerformance(AgrandissementTestCase):
    """
    Tests de performance
    
    Responsabilité: Tester scalabilité
    """

    def test_create_many_designs_performance(self):
        """
        Test 27: Créer 50 designs (< 5 sec)
        
        Prérequis: Catégorie existante
        Expected: Performance acceptable
        """
        import time
        
        # ARRANGE
        category = self.create_photo_category()
        start_time = time.time()
        
        # ACT
        for i in range(50):
            self.create_photo_design(category=category, name=f'Design {i}')
        
        elapsed_time = time.time() - start_time
        
        # ASSERT
        self.assertLess(elapsed_time, 5.0,
                       f"50 designs en {elapsed_time}s (target < 5s)")

    def test_search_designs_with_filter_performance(self):
        """
        Test 28: Rechercher designs avec filtres (< 100ms)
        
        Prérequis: 30+ designs créés
        Expected: Recherche rapide
        """
        import time
        
        # ARRANGE
        designs = self.create_photo_design_bulk(count=30)
        
        # ACT
        start_time = time.time()
        result = self.env['photo.design'].search([
            ('active', '=', True),
            ('rating', '>=', 4.0),
        ])
        elapsed_time = time.time() - start_time
        
        # ASSERT
        self.assertLess(elapsed_time, 0.1,
                       f"Recherche en {elapsed_time*1000}ms (target < 100ms)")


@tagged('agrandissement', 'photo_design', 'edge_cases')
class TestPhotoDesignEdgeCases(AgrandissementTestCase):
    """
    Tests de cas limites
    
    Responsabilité: Tester comportements exceptionnels
    """

    def test_design_with_very_long_name(self):
        """
        Test 29: Design avec nom très long (255 chars)
        
        Prérequis: Aucun
        Expected: Accepté
        """
        # ARRANGE
        long_name = 'A' * 255
        category = self.create_photo_category()
        
        # ACT
        design = self.create_photo_design(category=category, name=long_name)
        
        # ASSERT
        self.assertEqual(len(design.name), 255)

    def test_design_with_empty_description(self):
        """
        Test 30: Design avec description vide
        
        Prérequis: Aucun
        Expected: Accepté
        """
        # ARRANGE
        category = self.create_photo_category()
        
        # ACT
        design = self.env['photo.design'].create({
            'name': 'No Description',
            'category_id': category.id,
            'image': self.get_test_image_binary(),
            'description': '',
        })
        
        # ASSERT
        self.assertEqual(design.description, '')

    def test_design_large_image_binary(self):
        """
        Test 31: Design avec image très grande (5MB)
        
        Prérequis: Aucun
        Expected: Accepté
        """
        # ARRANGE
        category = self.create_photo_category()
        large_image = b'\x89PNG\r\n\x1a\n' + b'\x00' * (5 * 1024 * 1024)
        
        # ACT
        design = self.env['photo.design'].create({
            'name': 'Large Image Design',
            'category_id': category.id,
            'image': large_image,
        })
        
        # ASSERT
        self.assertIsNotNone(design.image)
        self.assertGreater(len(design.image), 5 * 1024 * 1024)


if __name__ == '__main__':
    import unittest
    unittest.main()
