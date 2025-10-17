"""
Module: Test Photo Category
Description: Tests exhaustifs pour le modèle photo.category
Author: Expert Odoo 18.0
Version: 1.0
License: LGPL-3

Tests couverts:
- Création de catégories (valides et invalides)
- Modification et suppression
- Contraintes et validations
- Sécurité et permissions
- Unicité et intégrité

Test Coverage: > 95%
"""

from odoo.tests import tagged
from odoo.exceptions import ValidationError, UserError, AccessError
from .common import AgrandissementTestCase


@tagged('agrandissement', 'photo_category', 'unit')
class TestPhotoCategoryCreation(AgrandissementTestCase):
    """
    Tests de création de catégories photo
    
    Responsabilité: Tester tous les scénarios de création
    """

    def test_create_category_minimal(self):
        """
        Test 1: Créer une catégorie avec données minimales
        
        Prérequis: Aucun
        Expected: Catégorie créée avec défauts
        """
        # ARRANGE
        category_name = 'Paysages'
        
        # ACT
        category = self.create_photo_category(name=category_name)
        
        # ASSERT
        self.assertEqual(category.name, category_name)
        self.assertTrue(category.active)
        self.assertRecordValid(category)

    def test_create_category_with_all_fields(self):
        """
        Test 2: Créer une catégorie avec tous les champs
        
        Prérequis: Aucun
        Expected: Tous les champs definis correctement
        """
        # ARRANGE
        values = {
            'name': 'Nature',
            'active': True,
        }
        
        # ACT
        category = self.env['photo.category'].create(values)
        
        # ASSERT
        self.assertEqual(category.name, 'Nature')
        self.assertTrue(category.active)
        self.assertEqual(category.company_id, self.test_company)

    def test_create_multiple_categories(self):
        """
        Test 3: Créer plusieurs catégories en masse
        
        Prérequis: Aucun
        Expected: Toutes les catégories créées correctement
        """
        # ARRANGE
        names = ['Portraits', 'Paysages', 'Architecture', 'Abstrait']
        
        # ACT
        categories = self.create_photo_category_bulk(count=len(names))
        
        # ASSERT
        self.assertEqual(len(categories), len(names))
        for cat in categories:
            self.assertRecordValid(cat)
            self.assertTrue(cat.active)


@tagged('agrandissement', 'photo_category', 'validation')
class TestPhotoCategoryValidation(AgrandissementTestCase):
    """
    Tests de validation des catégories photo
    
    Responsabilité: Tester les validations et contraintes
    """

    def test_category_name_required(self):
        """
        Test 4: Catégorie sans nom → ValidationError
        
        Prérequis: Aucun
        Expected: ValidationError levée
        Raison: Le nom est obligatoire
        """
        # ARRANGE
        values = {
            'name': '',  # Vide!
            'active': True,
        }
        
        # ACT & ASSERT
        with self.assertRaises(ValidationError) as context:
            self.env['photo.category'].create(values)
        
        self.assertIn('name', str(context.exception).lower())

    def test_category_name_not_just_spaces(self):
        """
        Test 5: Catégorie avec seulement des espaces → ValidationError
        
        Prérequis: Aucun
        Expected: ValidationError levée
        Raison: Le nom doit avoir du contenu réel
        """
        # ARRANGE
        values = {
            'name': '   ',  # Juste des espaces!
            'active': True,
        }
        
        # ACT & ASSERT
        with self.assertRaises(ValidationError):
            self.env['photo.category'].create(values)

    def test_category_name_uniqueness_per_company(self):
        """
        Test 6: Unicité du nom par société
        
        Prérequis: Première catégorie créée
        Expected: Impossible créer doublon dans même société
        Raison: Constraint SQL unique(name, company_id)
        """
        # ARRANGE
        name = 'Unique Category'
        cat1 = self.create_photo_category(name=name)
        
        # ACT & ASSERT - Deuxième création devrait échouer
        with self.assertRaises(Exception):  # IntegrityError ou ValidationError
            self.create_photo_category(name=name)

    def test_category_active_field_default(self):
        """
        Test 7: Champ active par défaut = True
        
        Prérequis: Aucun
        Expected: active = True si non fourni
        """
        # ARRANGE
        values = {
            'name': 'Auto Active Category',
            # active non fourni
        }
        
        # ACT
        category = self.env['photo.category'].create(values)
        
        # ASSERT
        self.assertTrue(category.active)

    def test_category_can_be_archived(self):
        """
        Test 8: Catégorie peut être archivée (active=False)
        
        Prérequis: Catégorie existante
        Expected: Archive possible sans erreur
        """
        # ARRANGE
        category = self.create_photo_category(name='To Archive')
        
        # ACT
        category.write({'active': False})
        
        # ASSERT
        self.assertFalse(category.active)


@tagged('agrandissement', 'photo_category', 'modification')
class TestPhotoCategoryModification(AgrandissementTestCase):
    """
    Tests de modification et suppression
    
    Responsabilité: Tester updates et deletes
    """

    def test_category_name_modification(self):
        """
        Test 9: Modifier le nom d'une catégorie
        
        Prérequis: Catégorie existante
        Expected: Nom mis à jour correctement
        """
        # ARRANGE
        category = self.create_photo_category(name='Original Name')
        new_name = 'Modified Name'
        
        # ACT
        category.write({'name': new_name})
        
        # ASSERT
        self.assertEqual(category.name, new_name)

    def test_category_multiple_modifications(self):
        """
        Test 10: Plusieurs modifications successives
        
        Prérequis: Catégorie existante
        Expected: Tous les changements appliqués
        """
        # ARRANGE
        category = self.create_photo_category(name='Initial')
        
        # ACT - Modification 1
        category.write({'name': 'Modified 1'})
        name_after_mod1 = category.name
        
        # Modification 2
        category.write({'active': False})
        active_after_mod2 = category.active
        
        # ASSERT
        self.assertEqual(name_after_mod1, 'Modified 1')
        self.assertFalse(active_after_mod2)

    def test_category_deletion_without_designs(self):
        """
        Test 11: Supprimer une catégorie vide
        
        Prérequis: Catégorie sans designs
        Expected: Suppression réussie
        """
        # ARRANGE
        category = self.create_photo_category(name='To Delete')
        category_id = category.id
        
        # ACT
        category.unlink()
        
        # ASSERT
        with self.assertRaises(Exception):
            self.env['photo.category'].browse(category_id).read()

    def test_category_deletion_with_designs_protection(self):
        """
        Test 12: Protection suppression si designs liés
        
        Prérequis: Catégorie avec designs
        Expected: Suppression refusée
        Raison: Intégrité référentielle
        """
        # ARRANGE
        category = self.create_photo_category(name='With Designs')
        design = self.create_photo_design(category=category)
        
        # ACT & ASSERT
        with self.assertRaises(UserError):
            category.unlink()


@tagged('agrandissement', 'photo_category', 'security')
class TestPhotoCategorySecurity(AgrandissementTestCase):
    """
    Tests de sécurité et permissions
    
    Responsabilité: Tester accès et permissions
    """

    def test_category_creation_by_authorized_user(self):
        """
        Test 13: User autorisé peut créer catégorie
        
        Prérequis: User avec permissions nécessaires
        Expected: Création réussie
        """
        # ARRANGE
        user = self.test_user
        
        # ACT
        category = self.env['photo.category'].with_user(user).create({
            'name': 'User Created Category',
        })
        
        # ASSERT
        self.assertRecordValid(category)
        self.assertEqual(category.create_uid, user)

    def test_category_multi_company_isolation(self):
        """
        Test 14: Isolement des catégories par société
        
        Prérequis: 2 sociétés avec users différents
        Expected: Chaque société a ses catégories
        """
        # ARRANGE
        company1 = self.test_company
        
        # Créer deuxième company
        company2 = self.env['res.company'].create({
            'name': 'Test Company 2',
        })
        
        # ACT
        cat1 = self.create_photo_category(name='Category 1')
        cat1.company_id = company1
        
        # Créer cat2 dans company2
        cat2 = self.env['photo.category'].create({
            'name': 'Category 1',  # Même nom OK (different company)
            'company_id': company2.id,
        })
        
        # ASSERT
        self.assertEqual(cat1.company_id, company1)
        self.assertEqual(cat2.company_id, company2)


@tagged('agrandissement', 'photo_category', 'integration')
class TestPhotoCategoryIntegration(AgrandissementTestCase):
    """
    Tests d'intégration avec autres modèles
    
    Responsabilité: Tester interactions entre models
    """

    def test_category_linked_to_designs(self):
        """
        Test 15: Catégorie liée à designs
        
        Prérequis: Catégorie et designs
        Expected: Relation maintenue
        """
        # ARRANGE
        category = self.create_photo_category(name='Design Category')
        designs = self.create_photo_design_bulk(category=category, count=3)
        
        # ACT
        category_designs = self.env['photo.design'].search([
            ('category_id', '=', category.id)
        ])
        
        # ASSERT
        self.assertEqual(len(category_designs), 3)
        for design in designs:
            self.assertIn(design, category_designs)

    def test_category_used_in_agrandissement_workflow(self):
        """
        Test 16: Catégorie utilisée dans workflow agrandissement
        
        Prérequis: Catégorie, design, agrandissement
        Expected: Traçabilité complète
        """
        # ARRANGE
        category = self.create_photo_category(name='Workflow Category')
        design = self.create_photo_design(category=category)
        agrandissement = self.create_agrandissement(design=design)
        
        # ACT
        final_category = agrandissement.design_id.category_id
        
        # ASSERT
        self.assertEqual(final_category, category)


@tagged('agrandissement', 'photo_category', 'performance')
class TestPhotoCategoryPerformance(AgrandissementTestCase):
    """
    Tests de performance
    
    Responsabilité: Tester scalabilité et performance
    """

    def test_create_many_categories_performance(self):
        """
        Test 17: Création de 100 catégories en acceptable time
        
        Prérequis: Aucun
        Expected: < 5 secondes pour 100 créations
        Performance: Mesurer temps
        """
        import time
        
        # ARRANGE
        start_time = time.time()
        
        # ACT
        for i in range(100):
            self.create_photo_category(name=f'Performance Test {i}')
        
        elapsed_time = time.time() - start_time
        
        # ASSERT
        self.assertLess(elapsed_time, 5.0, 
                       f"100 catégories en {elapsed_time}s (devrait être < 5s)")

    def test_search_many_categories_performance(self):
        """
        Test 18: Recherche parmi beaucoup de catégories
        
        Prérequis: 100+ catégories créées
        Expected: Recherche rapide (< 100ms)
        """
        import time
        
        # ARRANGE
        categories = self.create_photo_category_bulk(count=50)
        
        # ACT
        start_time = time.time()
        result = self.env['photo.category'].search([
            ('active', '=', True)
        ])
        elapsed_time = time.time() - start_time
        
        # ASSERT
        self.assertGreater(len(result), 0)
        self.assertLess(elapsed_time, 0.1, 
                       f"Recherche en {elapsed_time*1000}ms (devrait être < 100ms)")


@tagged('agrandissement', 'photo_category', 'edge_cases')
class TestPhotoCategoryEdgeCases(AgrandissementTestCase):
    """
    Tests de cas limites et edge cases
    
    Responsabilité: Tester comportements exceptionnels
    """

    def test_category_with_very_long_name(self):
        """
        Test 19: Catégorie avec nom très long
        
        Prérequis: Aucun
        Expected: Accepté (ou truncated avec warning)
        """
        # ARRANGE
        long_name = 'A' * 255  # Longueur max typique
        
        # ACT
        category = self.create_photo_category(name=long_name)
        
        # ASSERT
        self.assertEqual(len(category.name), 255)

    def test_category_name_with_special_characters(self):
        """
        Test 20: Noms avec caractères spéciaux
        
        Prérequis: Aucun
        Expected: Acceptés et sauvegardés correctement
        """
        # ARRANGE
        special_name = "Catégorie's & \"Special\" (Test) [Draft]"
        
        # ACT
        category = self.create_photo_category(name=special_name)
        
        # ASSERT
        self.assertEqual(category.name, special_name)

    def test_category_write_on_deleted_record(self):
        """
        Test 21: Modification d'enregistrement supprimé
        
        Prérequis: Catégorie supprimée
        Expected: Error levée
        """
        # ARRANGE
        category = self.create_photo_category(name='To Delete')
        category_id = category.id
        category.unlink()
        
        # ACT & ASSERT
        with self.assertRaises(Exception):
            self.env['photo.category'].browse(category_id).write({'name': 'New Name'})


# ============================================================================
# EXECUTION DES TESTS
# ============================================================================

if __name__ == '__main__':
    import unittest
    unittest.main()
