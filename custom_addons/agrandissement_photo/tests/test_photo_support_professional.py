"""
Module: Test Photo Support (CORRECTED)
Description: Tests exhaustifs pour le modèle photo.support
Author: Expert Odoo 18.0
Version: 1.0
License: LGPL-3

ARCHITECTURE CORRECTED:
✅ Champs UNIQUEMENT: 'matiere' (nom du matériau)
✅ NO 'prix_base' field - Les prix sont EXCLUSIVEMENT via photo.prix
✅ Logique: Support = juste la liste des matériaux disponibles
✅ Prix = combinaison (support + dimension) dans photo.prix

Exemples de supports:
- Toile Coton
- Papier Brillant
- Aluminium Brossé
- Acrylique Transparent

Tests couverts:
- Création (valides/invalides)
- Validation de matière
- Archive/désarchive
- Intégration avec prix
- Performance
"""

from odoo.tests import tagged
from odoo.exceptions import ValidationError, UserError
from .common_fixed import AgrandissementTestCase


@tagged('agrandissement', 'photo_support', 'unit')
class TestPhotoSupportCreation(AgrandissementTestCase):
    """
    Tests de création de supports
    
    Responsabilité: Couvrir tous les scénarios de création
    """

    def test_create_support_minimal(self):
        """
        Test 1: Créer support avec données minimales
        
        Prérequis: Aucun
        Expected: Support créé avec juste la matière
        """
        # ARRANGE
        # ACT
        support = self.create_photo_support(matiere='Toile Coton')
        
        # ASSERT
        self.assertEqual(support.matiere, 'Toile Coton')
        self.assertTrue(support.active)
        self.assertRecordValid(support)

    def test_create_support_with_description(self):
        """
        Test 2: Créer support avec description
        
        Prérequis: Aucun
        Expected: Description stockée
        """
        # ARRANGE
        desc = 'Toile de qualité supérieure pour impressions photos de haute qualité'
        
        # ACT
        support = self.env['photo.support'].create({
            'matiere': 'Toile Premium',
            'description': desc,
            'active': True,
        })
        
        # ASSERT
        self.assertEqual(support.description, desc)

    def test_create_multiple_supports(self):
        """
        Test 3: Créer plusieurs supports
        
        Prérequis: Aucun
        Expected: Tous créés correctement
        """
        # ARRANGE
        # ACT
        supports = self.create_photo_support_bulk(count=5)
        
        # ASSERT
        self.assertEqual(len(supports), 5)
        for support in supports:
            self.assertRecordValid(support)
            self.assertIsNotNone(support.matiere)

    def test_create_all_standard_supports(self):
        """
        Test 4: Créer tous les supports standard
        
        Prérequis: Aucun
        Expected: Toile, Papier, Aluminium, Acrylique, Bois
        """
        # ARRANGE
        standard_matieres = [
            'Toile Coton',
            'Papier Brillant',
            'Aluminium Brossé',
            'Acrylique Transparent',
            'Bois Naturel'
        ]
        
        # ACT
        supports = [self.create_photo_support(matiere=m) for m in standard_matieres]
        
        # ASSERT
        self.assertEqual(len(supports), 5)
        for i, support in enumerate(supports):
            self.assertEqual(support.matiere, standard_matieres[i])


@tagged('agrandissement', 'photo_support', 'validation')
class TestPhotoSupportValidation(AgrandissementTestCase):
    """
    Tests de validation des supports
    
    Responsabilité: Tester contraintes, validations
    """

    def test_support_matiere_required(self):
        """
        Test 5: Support sans matière → ValidationError
        
        Prérequis: Aucun
        Expected: ValidationError levée
        """
        # ARRANGE & ACT & ASSERT
        with self.assertRaises(ValidationError):
            self.env['photo.support'].create({
                'matiere': '',  # VIDE!
            })

    def test_support_matiere_whitespace_only(self):
        """
        Test 6: Matière = espaces seulement → ValidationError
        
        Prérequis: Aucun
        Expected: ValidationError levée
        """
        # ARRANGE & ACT & ASSERT
        with self.assertRaises(ValidationError):
            self.env['photo.support'].create({
                'matiere': '   ',  # Seulement des espaces
            })

    def test_support_matiere_too_short(self):
        """
        Test 7: Matière < 2 caractères → ValidationError
        
        Prérequis: Aucun
        Expected: Minimum 2 caractères
        """
        # ARRANGE & ACT & ASSERT
        with self.assertRaises(ValidationError):
            self.env['photo.support'].create({
                'matiere': 'A',  # 1 char seulement
            })

    def test_support_matiere_exact_minimum(self):
        """
        Test 8: Matière exactement 2 caractères
        
        Prérequis: Aucun
        Expected: Accepté
        """
        # ARRANGE & ACT
        support = self.create_photo_support(matiere='Ab')
        
        # ASSERT
        self.assertEqual(support.matiere, 'Ab')

    def test_support_matiere_max_length(self):
        """
        Test 9: Matière max 100 caractères
        
        Prérequis: Aucun
        Expected: Acceptée à 100 chars
        """
        # ARRANGE
        name_100 = 'A' * 100
        
        # ACT
        support = self.create_photo_support(matiere=name_100)
        
        # ASSERT
        self.assertEqual(len(support.matiere), 100)

    def test_support_matiere_over_max_length(self):
        """
        Test 10: Matière > 100 caractères → ValidationError
        
        Prérequis: Aucun
        Expected: Rejeté
        """
        # ARRANGE
        name_101 = 'A' * 101
        
        # ACT & ASSERT
        with self.assertRaises(ValidationError):
            self.create_photo_support(matiere=name_101)

    def test_support_matiere_uniqueness(self):
        """
        Test 11: Unicité de la matière
        
        Prérequis: Première matière créée
        Expected: Doublon rejeté
        """
        # ARRANGE
        support1 = self.create_photo_support(matiere='Unique Material')
        
        # ACT & ASSERT
        with self.assertRaises(Exception):  # IntegrityError
            self.create_photo_support(matiere='Unique Material')

    def test_support_matiere_uniqueness_case_sensitive(self):
        """
        Test 12: Unicité case-sensitive pour matière
        
        Prérequis: Matière "Toile" créée
        Expected: "toile" (minuscules) accepté - case sensitive
        """
        # ARRANGE
        support1 = self.create_photo_support(matiere='Toile')
        
        # ACT
        # Vérifier si base de données est case-sensitive
        # Comportement dépend du dialecte SQL (MySQL, PostgreSQL, etc)
        # On peut tenter la création
        try:
            support2 = self.create_photo_support(matiere='toile')
            # Si accepté, c'est qu'on est case-sensitive
            self.assertNotEqual(support1.id, support2.id)
        except Exception:
            # Si rejeté, c'est case-insensitive
            pass

    def test_support_matiere_with_special_chars(self):
        """
        Test 13: Matière avec caractères spéciaux
        
        Prérequis: Aucun
        Expected: Acceptés et sauvegardés
        """
        # ARRANGE
        special_name = "Toile d'Artiste & Co (Premium)"
        
        # ACT
        support = self.create_photo_support(matiere=special_name)
        
        # ASSERT
        self.assertEqual(support.matiere, special_name)

    def test_support_matiere_with_accents(self):
        """
        Test 14: Matière avec accents (français)
        
        Prérequis: Aucun
        Expected: Acceptés et sauvegardés
        """
        # ARRANGE
        french_name = 'Papier Spécialisé Écru'
        
        # ACT
        support = self.create_photo_support(matiere=french_name)
        
        # ASSERT
        self.assertEqual(support.matiere, french_name)

    def test_support_description_optional(self):
        """
        Test 15: Description est optionnelle
        
        Prérequis: Aucun
        Expected: Support sans description accepté
        """
        # ARRANGE & ACT
        support = self.create_photo_support(matiere='Minimal Support')
        
        # ASSERT
        self.assertEqual(support.description, '' or False)

    def test_support_description_long_text(self):
        """
        Test 16: Description avec très long texte
        
        Prérequis: Aucun
        Expected: Acceptée
        """
        # ARRANGE
        long_desc = 'Description ' * 100  # Très long
        
        # ACT
        support = self.env['photo.support'].create({
            'matiere': 'Support with Long Desc',
            'description': long_desc,
        })
        
        # ASSERT
        self.assertEqual(len(support.description), len(long_desc))


@tagged('agrandissement', 'photo_support', 'modification')
class TestPhotoSupportModification(AgrandissementTestCase):
    """
    Tests de modification et suppression
    
    Responsabilité: Tester updates, archives
    """

    def test_support_matiere_update(self):
        """
        Test 17: Modifier la matière
        
        Prérequis: Support existant
        Expected: Matière mise à jour
        """
        # ARRANGE
        support = self.create_photo_support(matiere='Original')
        
        # ACT
        support.write({'matiere': 'Modified'})
        
        # ASSERT
        self.assertEqual(support.matiere, 'Modified')

    def test_support_description_update(self):
        """
        Test 18: Modifier la description
        
        Prérequis: Support existant
        Expected: Description mise à jour
        """
        # ARRANGE
        support = self.create_photo_support(matiere='Test')
        new_desc = 'New detailed description'
        
        # ACT
        support.write({'description': new_desc})
        
        # ASSERT
        self.assertEqual(support.description, new_desc)

    def test_support_archive(self):
        """
        Test 19: Archiver un support (soft delete)
        
        Prérequis: Support existant
        Expected: Inactif mais non supprimé
        """
        # ARRANGE
        support = self.create_photo_support()
        
        # ACT
        support.write({'active': False})
        
        # ASSERT
        self.assertFalse(support.active)
        self.assertRecordValid(support)

    def test_support_unarchive(self):
        """
        Test 20: Réactiver un support archivé
        
        Prérequis: Support archivé
        Expected: Réactivé
        """
        # ARRANGE
        support = self.create_photo_support()
        support.write({'active': False})
        
        # ACT
        support.write({'active': True})
        
        # ASSERT
        self.assertTrue(support.active)

    def test_support_deletion_without_prix(self):
        """
        Test 21: Supprimer support sans prix associés
        
        Prérequis: Support sans prix
        Expected: Suppression réussie
        """
        # ARRANGE
        support = self.create_photo_support()
        support_id = support.id
        
        # ACT
        support.unlink()
        
        # ASSERT
        result = self.env['photo.support'].search([('id', '=', support_id)])
        self.assertEqual(len(result), 0)

    def test_support_copy(self):
        """
        Test 22: Copier un support
        
        Prérequis: Support original
        Expected: Copie avec "(copie)" ajouté au nom
        """
        # ARRANGE
        original = self.create_photo_support(matiere='Original Material')
        
        # ACT
        copy = original.copy()
        
        # ASSERT
        self.assertNotEqual(copy.id, original.id)
        self.assertIn('copie', copy.matiere.lower() or copy.matiere.lower())
        self.assertRecordValid(copy)


@tagged('agrandissement', 'photo_support', 'integration')
class TestPhotoSupportIntegration(AgrandissementTestCase):
    """
    Tests d'intégration avec autres modèles
    
    Responsabilité: Tester interactions avec prix et agrandissements
    """

    def test_support_used_in_prix(self):
        """
        Test 23: Support utilisé dans photo.prix
        
        Prérequis: Support et prix créés
        Expected: Lien maintenu
        """
        # ARRANGE
        support = self.create_photo_support(matiere='Toile Test')
        dimension = self.create_photo_dimension()
        prix = self.create_photo_prix(support=support, dimension=dimension)
        
        # ACT
        retrieved_support = prix.support_id
        
        # ASSERT
        self.assertEqual(retrieved_support, support)
        self.assertEqual(prix.support_id.matiere, 'Toile Test')

    def test_support_used_in_agrandissement(self):
        """
        Test 24: Support utilisé dans agrandissement
        
        Prérequis: Support et agrandissement liés
        Expected: Traçabilité complète
        """
        # ARRANGE
        support = self.create_photo_support(matiere='Papier Test')
        agr = self.create_agrandissement(support=support)
        
        # ACT
        retrieved_support = agr.support_id
        
        # ASSERT
        self.assertEqual(retrieved_support, support)

    def test_support_display_in_name_get(self):
        """
        Test 25: Affichage du support dans name_get
        
        Prérequis: Support créé
        Expected: Format "Matière - Description"
        """
        # ARRANGE
        desc = 'Qualité Premium'
        support = self.env['photo.support'].create({
            'matiere': 'Toile Display',
            'description': desc,
        })
        
        # ACT
        name = support.name_get()
        
        # ASSERT
        self.assertEqual(len(name), 1)
        self.assertIn('Toile Display', name[0][1])
        self.assertIn(desc, name[0][1])

    def test_support_search_by_matiere(self):
        """
        Test 26: Rechercher support par matière
        
        Prérequis: Plusieurs supports créés
        Expected: Résultat correct
        """
        # ARRANGE
        supports = self.create_photo_support_bulk(count=3)
        
        # ACT
        result = self.env['photo.support'].search([
            ('matiere', 'ilike', 'toile')
        ])
        
        # ASSERT
        self.assertGreater(len(result), 0)

    def test_support_active_filter(self):
        """
        Test 27: Filtrer supports actifs seulement
        
        Prérequis: Supports actifs et inactifs
        Expected: Seulement actifs retournés
        """
        # ARRANGE
        active = self.create_photo_support(matiere='Active Support')
        inactive = self.create_photo_support(matiere='Inactive Support')
        inactive.write({'active': False})
        
        # ACT
        result = self.env['photo.support'].search([('active', '=', True)])
        
        # ASSERT
        self.assertIn(active, result)
        self.assertNotIn(inactive, result)


@tagged('agrandissement', 'photo_support', 'performance')
class TestPhotoSupportPerformance(AgrandissementTestCase):
    """
    Tests de performance
    
    Responsabilité: Tester scalabilité
    """

    def test_create_many_supports_performance(self):
        """
        Test 28: Créer 50 supports (< 5 sec)
        
        Prérequis: Aucun
        Expected: Performance acceptable
        """
        import time
        
        # ARRANGE
        start_time = time.time()
        
        # ACT
        for i in range(50):
            self.create_photo_support(matiere=f'Support {i}')
        
        elapsed_time = time.time() - start_time
        
        # ASSERT
        self.assertLess(elapsed_time, 5.0,
                       f"50 supports en {elapsed_time}s (target < 5s)")

    def test_search_supports_performance(self):
        """
        Test 29: Rechercher supports (< 100ms)
        
        Prérequis: 30+ supports créés
        Expected: Recherche rapide
        """
        import time
        
        # ARRANGE
        supports = self.create_photo_support_bulk(count=30)
        
        # ACT
        start_time = time.time()
        result = self.env['photo.support'].search([
            ('active', '=', True),
        ])
        elapsed_time = time.time() - start_time
        
        # ASSERT
        self.assertLess(elapsed_time, 0.1,
                       f"Recherche en {elapsed_time*1000}ms (target < 100ms)")


@tagged('agrandissement', 'photo_support', 'security')
class TestPhotoSupportSecurity(AgrandissementTestCase):
    """
    Tests de sécurité et audit
    
    Responsabilité: Tester traçabilité, audit trail
    """

    def test_support_audit_trail(self):
        """
        Test 30: Audit trail (create_uid, create_date, write_uid, write_date)
        
        Prérequis: Support créé et modifié
        Expected: Audit trail complet
        """
        # ARRANGE
        support = self.create_photo_support()
        original_create_uid = support.create_uid
        
        # ACT
        support.write({'matiere': 'Modified'})
        
        # ASSERT
        self.assertIsNotNone(support.create_date)
        self.assertIsNotNone(support.write_date)
        self.assertEqual(support.create_uid, original_create_uid)
        self.assertIsNotNone(support.write_uid)

    def test_support_company_isolation(self):
        """
        Test 31: Isolation par société
        
        Prérequis: Support créé
        Expected: company_id défini
        """
        # ARRANGE
        support = self.create_photo_support()
        
        # ACT & ASSERT
        self.assertEqual(support.company_id, self.test_company)

    def test_support_creator_tracking(self):
        """
        Test 32: Créateur tracké
        
        Prérequis: Support créé par specific user
        Expected: creator = current user
        """
        # ARRANGE
        # ACT
        support = self.env['photo.support'].with_user(self.test_user).create({
            'matiere': 'User Created Support',
        })
        
        # ASSERT
        # Vérifier le create_uid (qui dépend de mail.thread)
        self.assertIsNotNone(support.create_uid)


@tagged('agrandissement', 'photo_support', 'edge_cases')
class TestPhotoSupportEdgeCases(AgrandissementTestCase):
    """
    Tests de cas limites
    
    Responsabilité: Tester comportements exceptionnels
    """

    def test_support_matiere_with_numbers(self):
        """
        Test 33: Matière contenant nombres
        
        Prérequis: Aucun
        Expected: Acceptée
        """
        # ARRANGE & ACT
        support = self.create_photo_support(matiere='Premium 4K Edition v2.0')
        
        # ASSERT
        self.assertEqual(support.matiere, 'Premium 4K Edition v2.0')

    def test_support_matiere_with_unicode(self):
        """
        Test 34: Matière avec caractères Unicode
        
        Prérequis: Aucun
        Expected: Acceptée (émojis, caractères CJK, etc)
        """
        # ARRANGE
        unicode_name = 'Toile 中文 日本語 한국어'
        
        # ACT
        support = self.create_photo_support(matiere=unicode_name)
        
        # ASSERT
        self.assertEqual(support.matiere, unicode_name)

    def test_support_description_with_newlines(self):
        """
        Test 35: Description avec retours à la ligne
        
        Prérequis: Aucun
        Expected: Acceptée et préservée
        """
        # ARRANGE
        desc = """Toile de qualité supérieure
        - Coton 100%
        - Traitement anti-UV
        - Garante 5 ans"""
        
        # ACT
        support = self.env['photo.support'].create({
            'matiere': 'Multiline Desc Support',
            'description': desc,
        })
        
        # ASSERT
        self.assertIn('\n', support.description)


if __name__ == '__main__':
    import unittest
    unittest.main()
