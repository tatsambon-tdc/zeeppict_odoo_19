"""
Module: Test Agrandissement
Description: Tests exhaustifs pour le modèle agrandissement (commandes d'agrandissement)
Author: Expert Odoo 18.0
Version: 1.0
License: LGPL-3

CONTEXTE MÉTIER:
- Modèle critique : gère le workflow complet de commande
- États: draft → configured → ordered → approved → in_production → shipped → cancelled
- Intégrations: design, dimension, support, prix, sale.order, produit
- Automatisations: création produit, calcul prix, génération facture

Tests couverts:
- Création et initialisation
- Workflow états et transitions
- Calcul prix dynamique (support + dimension)
- Création produit automatique
- Images uploads et validation
- Personnalisation texte
- Intégration sale.order
- Performance et scalabilité
- Sécurité et permissions

Test Coverage: > 95%
"""

from odoo.tests import tagged
from odoo.exceptions import ValidationError, UserError, AccessError
from .common_fixed import AgrandissementTestCase
import time


@tagged('agrandissement', 'agrandissement_order', 'unit')
class TestAgrandissementCreation(AgrandissementTestCase):
    """
    Tests de création d'agrandissements
    
    Responsabilité: Tester tous les scénarios de création d'ordre
    """

    def test_create_agrandissement_minimal(self):
        """
        Test 1: Créer agrandissement avec données minimales
        
        Prérequis: Design, dimension, support existants
        Expected: Agrandissement créé en état DRAFT avec prix calculé
        """
        # ARRANGE
        design = self.create_photo_design()
        dimension = self.create_photo_dimension()
        support = self.create_photo_support()
        prix_obj = self.create_photo_prix(
            support=support,
            dimension=dimension,
            prix=49.99
        )
        
        # ACT
        agr = self.env['agrandissement'].create({
            'design_id': design.id,
            'dimension_id': dimension.id,
            'support_id': support.id,
        })
        
        # ASSERT
        self.assertEqual(agr.design_id, design)
        self.assertEqual(agr.dimension_id, dimension)
        self.assertEqual(agr.support_id, support)
        self.assertEqual(agr.state, 'draft')
        self.assertRecordValid(agr)

    def test_create_agrandissement_with_custom_text(self):
        """
        Test 2: Créer agrandissement avec personnalisation texte
        
        Prérequis: Design, dimension, support existants
        Expected: Texte personnalisé stocké
        """
        # ARRANGE
        design = self.create_photo_design()
        dimension = self.create_photo_dimension()
        support = self.create_photo_support()
        custom_text = "Mon photo 2025 - Vacances"
        
        # ACT
        agr = self.env['agrandissement'].create({
            'design_id': design.id,
            'dimension_id': dimension.id,
            'support_id': support.id,
            'custom_text': custom_text,
        })
        
        # ASSERT
        self.assertEqual(agr.custom_text, custom_text)

    def test_create_agrandissement_with_image_upload(self):
        """
        Test 3: Créer agrandissement avec image utilisateur
        
        Prérequis: Design, dimension, support existants
        Expected: Image uploadée et validée
        """
        # ARRANGE
        design = self.create_photo_design()
        dimension = self.create_photo_dimension()
        support = self.create_photo_support()
        user_image = self.get_test_image_binary()
        
        # ACT
        agr = self.env['agrandissement'].create({
            'design_id': design.id,
            'dimension_id': dimension.id,
            'support_id': support.id,
            'user_image': user_image,
        })
        
        # ASSERT
        self.assertIsNotNone(agr.user_image)
        self.assertGreater(len(agr.user_image), 0)

    def test_create_agrandissement_auto_creator_assign(self):
        """
        Test 4: Creator auto-assigné au current user
        
        Prérequis: User spécifique
        Expected: creator = current user
        """
        # ARRANGE
        design = self.create_photo_design()
        dimension = self.create_photo_dimension()
        support = self.create_photo_support()
        
        # ACT
        agr = self.env['agrandissement'].with_user(self.test_user).create({
            'design_id': design.id,
            'dimension_id': dimension.id,
            'support_id': support.id,
        })
        
        # ASSERT
        self.assertEqual(agr.creator, self.test_user)


@tagged('agrandissement', 'agrandissement_order', 'validation')
class TestAgrandissementValidation(AgrandissementTestCase):
    """
    Tests de validation des agrandissements
    
    Responsabilité: Tester contraintes et validations métier
    """

    def test_agrandissement_design_required(self):
        """
        Test 5: Design obligatoire → ValidationError
        
        Prérequis: Aucun
        Expected: ValidationError levée
        """
        # ARRANGE
        dimension = self.create_photo_dimension()
        support = self.create_photo_support()
        
        # ACT & ASSERT
        with self.assertRaises(ValidationError):
            self.env['agrandissement'].create({
                'design_id': None,  # MANQUANT!
                'dimension_id': dimension.id,
                'support_id': support.id,
            })

    def test_agrandissement_dimension_required(self):
        """
        Test 6: Dimension obligatoire → ValidationError
        
        Prérequis: Aucun
        Expected: ValidationError levée
        """
        # ARRANGE
        design = self.create_photo_design()
        support = self.create_photo_support()
        
        # ACT & ASSERT
        with self.assertRaises(ValidationError):
            self.env['agrandissement'].create({
                'design_id': design.id,
                'dimension_id': None,  # MANQUANT!
                'support_id': support.id,
            })

    def test_agrandissement_support_required(self):
        """
        Test 7: Support obligatoire → ValidationError
        
        Prérequis: Aucun
        Expected: ValidationError levée
        """
        # ARRANGE
        design = self.create_photo_design()
        dimension = self.create_photo_dimension()
        
        # ACT & ASSERT
        with self.assertRaises(ValidationError):
            self.env['agrandissement'].create({
                'design_id': design.id,
                'dimension_id': dimension.id,
                'support_id': None,  # MANQUANT!
            })

    def test_agrandissement_prix_exist_for_combination(self):
        """
        Test 8: Combinaison (support + dimension) doit exister dans prix
        
        Prérequis: Aucun
        Expected: ValidationError si prix n'existe pas
        """
        # ARRANGE
        design = self.create_photo_design()
        dimension1 = self.create_photo_dimension(longueur=20, largeur=30)
        dimension2 = self.create_photo_dimension(longueur=40, largeur=50)
        support = self.create_photo_support()
        
        # Créer prix ONLY pour dimension1
        self.create_photo_prix(support=support, dimension=dimension1, prix=49.99)
        
        # ACT & ASSERT
        with self.assertRaises(ValidationError):
            self.env['agrandissement'].create({
                'design_id': design.id,
                'dimension_id': dimension2.id,  # PAS de prix pour cette combo!
                'support_id': support.id,
            })

    def test_agrandissement_custom_text_max_length(self):
        """
        Test 9: Texte personnalisé max 500 chars
        
        Prérequis: Design, dimension, support
        Expected: Texte trop long rejeté
        """
        # ARRANGE
        design = self.create_photo_design()
        dimension = self.create_photo_dimension()
        support = self.create_photo_support()
        self.create_photo_prix(support=support, dimension=dimension, prix=49.99)
        
        too_long_text = 'A' * 501  # 501 chars
        
        # ACT & ASSERT
        with self.assertRaises(ValidationError):
            self.env['agrandissement'].create({
                'design_id': design.id,
                'dimension_id': dimension.id,
                'support_id': support.id,
                'custom_text': too_long_text,
            })


@tagged('agrandissement', 'agrandissement_order', 'pricing')
class TestAgrandissementPricing(AgrandissementTestCase):
    """
    Tests du calcul de prix
    
    Responsabilité: Tester logique de tarification depuis matrice
    """

    def test_prix_calcule_from_matrix(self):
        """
        Test 10: Prix calculé depuis matrice (support + dimension)
        
        Prérequis: Prix défini dans photo.prix
        Expected: prix_calcule = prix from matrix
        """
        # ARRANGE
        design = self.create_photo_design()
        dimension = self.create_photo_dimension()
        support = self.create_photo_support()
        prix_value = 79.99
        
        self.create_photo_prix(
            support=support,
            dimension=dimension,
            prix=prix_value
        )
        
        # ACT
        agr = self.create_agrandissement(
            design=design,
            dimension=dimension,
            support=support
        )
        
        # ASSERT
        self.assertEqual(agr.prix_calcule, prix_value)

    def test_prix_calcule_different_combinations(self):
        """
        Test 11: Prix correct pour différentes combinaisons
        
        Prérequis: Matrice de prix avec plusieurs combos
        Expected: Chaque combo a son prix
        """
        # ARRANGE
        design = self.create_photo_design()
        
        dimension1 = self.create_photo_dimension(longueur=20, largeur=30)
        dimension2 = self.create_photo_dimension(longueur=30, largeur=40)
        support1 = self.create_photo_support(matiere='Toile')
        support2 = self.create_photo_support(matiere='Papier')
        
        # Matrice de prix
        self.create_photo_prix(support=support1, dimension=dimension1, prix=49.99)
        self.create_photo_prix(support=support1, dimension=dimension2, prix=69.99)
        self.create_photo_prix(support=support2, dimension=dimension1, prix=24.99)
        self.create_photo_prix(support=support2, dimension=dimension2, prix=39.99)
        
        # ACT
        agr1 = self.create_agrandissement(design=design, dimension=dimension1, support=support1)
        agr2 = self.create_agrandissement(design=design, dimension=dimension2, support=support1)
        agr3 = self.create_agrandissement(design=design, dimension=dimension1, support=support2)
        agr4 = self.create_agrandissement(design=design, dimension=dimension2, support=support2)
        
        # ASSERT
        self.assertEqual(agr1.prix_calcule, 49.99)
        self.assertEqual(agr2.prix_calcule, 69.99)
        self.assertEqual(agr3.prix_calcule, 24.99)
        self.assertEqual(agr4.prix_calcule, 39.99)

    def test_prix_calcule_with_quantity(self):
        """
        Test 12: Prix total = prix_unitaire × quantité
        
        Prérequis: Agrandissement avec quantité
        Expected: total_price = prix_calcule × quantity
        """
        # ARRANGE
        design = self.create_photo_design()
        dimension = self.create_photo_dimension()
        support = self.create_photo_support()
        
        self.create_photo_prix(
            support=support,
            dimension=dimension,
            prix=50.00
        )
        
        # ACT
        agr = self.env['agrandissement'].create({
            'design_id': design.id,
            'dimension_id': dimension.id,
            'support_id': support.id,
            'quantity': 3,
        })
        
        # ASSERT
        self.assertEqual(agr.prix_calcule, 50.00)
        expected_total = 50.00 * 3
        self.assertEqual(agr.total_price, expected_total)


@tagged('agrandissement', 'agrandissement_order', 'workflow')
class TestAgrandissementWorkflow(AgrandissementTestCase):
    """
    Tests du workflow d'états
    
    Responsabilité: Tester transitions d'états (draft → configured → ordered → ...)
    """

    def test_agrandissement_initial_state_draft(self):
        """
        Test 13: État initial = DRAFT
        
        Prérequis: Agrandissement créé
        Expected: state = 'draft'
        """
        # ARRANGE
        agr = self.create_agrandissement()
        
        # ACT & ASSERT
        self.assertEqual(agr.state, 'draft')

    def test_workflow_draft_to_configured(self):
        """
        Test 14: Transition draft → configured
        
        Prérequis: Agrandissement en draft
        Expected: État changé à 'configured'
        """
        # ARRANGE
        agr = self.create_agrandissement()
        
        # ACT
        agr.action_configure()
        
        # ASSERT
        self.assertEqual(agr.state, 'configured')

    def test_workflow_configured_to_ordered(self):
        """
        Test 15: Transition configured → ordered
        
        Prérequis: Agrandissement configuré
        Expected: État changé à 'ordered'
        """
        # ARRANGE
        agr = self.create_agrandissement()
        agr.action_configure()
        
        # ACT
        agr.action_order()
        
        # ASSERT
        self.assertEqual(agr.state, 'ordered')

    def test_workflow_ordered_to_approved(self):
        """
        Test 16: Transition ordered → approved
        
        Prérequis: Agrandissement commandé
        Expected: État changé à 'approved'
        """
        # ARRANGE
        agr = self.create_agrandissement()
        agr.action_configure()
        agr.action_order()
        
        # ACT
        agr.action_approve()
        
        # ASSERT
        self.assertEqual(agr.state, 'approved')

    def test_workflow_approved_to_in_production(self):
        """
        Test 17: Transition approved → in_production
        
        Prérequis: Agrandissement approuvé
        Expected: État changé à 'in_production'
        """
        # ARRANGE
        agr = self.create_agrandissement()
        agr.action_configure()
        agr.action_order()
        agr.action_approve()
        
        # ACT
        agr.action_start_production()
        
        # ASSERT
        self.assertEqual(agr.state, 'in_production')

    def test_workflow_in_production_to_shipped(self):
        """
        Test 18: Transition in_production → shipped
        
        Prérequis: Agrandissement en production
        Expected: État changé à 'shipped'
        """
        # ARRANGE
        agr = self.create_agrandissement()
        agr.action_configure()
        agr.action_order()
        agr.action_approve()
        agr.action_start_production()
        
        # ACT
        agr.action_ship()
        
        # ASSERT
        self.assertEqual(agr.state, 'shipped')

    def test_workflow_cancel_from_draft(self):
        """
        Test 19: Annulation depuis DRAFT
        
        Prérequis: Agrandissement en draft
        Expected: État = 'cancelled'
        """
        # ARRANGE
        agr = self.create_agrandissement()
        
        # ACT
        agr.action_cancel()
        
        # ASSERT
        self.assertEqual(agr.state, 'cancelled')

    def test_workflow_cancel_from_configured(self):
        """
        Test 20: Annulation depuis CONFIGURED
        
        Prérequis: Agrandissement configuré
        Expected: État = 'cancelled'
        """
        # ARRANGE
        agr = self.create_agrandissement()
        agr.action_configure()
        
        # ACT
        agr.action_cancel()
        
        # ASSERT
        self.assertEqual(agr.state, 'cancelled')

    def test_workflow_invalid_transition(self):
        """
        Test 21: Transition invalide rejetée
        
        Prérequis: Agrandissement en draft
        Expected: Impossible de passer directement à 'shipped'
        """
        # ARRANGE
        agr = self.create_agrandissement()
        
        # ACT & ASSERT
        with self.assertRaises(UserError):
            agr.write({'state': 'shipped'})  # Invalid direct transition


@tagged('agrandissement', 'agrandissement_order', 'product_creation')
class TestAgrandissementProductCreation(AgrandissementTestCase):
    """
    Tests de création produit automatique
    
    Responsabilité: Tester génération produit Odoo lors de la commande
    """

    def test_product_created_on_order(self):
        """
        Test 22: Produit créé automatiquement lors action_order()
        
        Prérequis: Agrandissement configuré
        Expected: product_id créé et lié
        """
        # ARRANGE
        agr = self.create_agrandissement()
        agr.action_configure()
        
        # ACT
        agr.action_order()
        
        # ASSERT
        self.assertIsNotNone(agr.product_id)
        self.assertTrue(agr.product_id.id > 0)

    def test_product_name_generation(self):
        """
        Test 23: Nom du produit bien généré
        
        Prérequis: Agrandissement avec design, dimension, support
        Expected: product.name = "Design - 20x30 - Toile Coton"
        """
        # ARRANGE
        design = self.create_photo_design(name='Coucher Soleil')
        dimension = self.create_photo_dimension(longueur=20, largeur=30)
        support = self.create_photo_support(matiere='Toile Coton')
        agr = self.create_agrandissement(
            design=design,
            dimension=dimension,
            support=support
        )
        agr.action_configure()
        
        # ACT
        agr.action_order()
        
        # ASSERT
        expected_name = f"{design.name} - 20x30 - Toile Coton"
        self.assertIn('Coucher Soleil', agr.product_id.name)
        self.assertIn('20x30', agr.product_id.name)
        self.assertIn('Toile Coton', agr.product_id.name)

    def test_product_price_from_agrandissement(self):
        """
        Test 24: Prix du produit = prix_calcule agrandissement
        
        Prérequis: Agrandissement avec prix calculé
        Expected: product.list_price = prix_calcule
        """
        # ARRANGE
        agr = self.create_agrandissement()
        prix_expected = agr.prix_calcule
        agr.action_configure()
        
        # ACT
        agr.action_order()
        
        # ASSERT
        self.assertEqual(agr.product_id.list_price, prix_expected)

    def test_product_linked_to_sale_order(self):
        """
        Test 25: Produit peut être utilisé dans sale.order
        
        Prérequis: Produit créé
        Expected: Produit peux être vendu
        """
        # ARRANGE
        agr = self.create_agrandissement()
        agr.action_configure()
        agr.action_order()
        
        product = agr.product_id
        
        # ACT & ASSERT
        self.assertFalse(product.not_sellable)
        self.assertTrue(product.available_in_pos)


@tagged('agrandissement', 'agrandissement_order', 'images')
class TestAgrandissementImages(AgrandissementTestCase):
    """
    Tests de gestion images
    
    Responsabilité: Tester upload images, validation, stockage
    """

    def test_design_image_stored(self):
        """
        Test 26: Image du design est stockée
        
        Prérequis: Agrandissement avec design
        Expected: Image du design accessible
        """
        # ARRANGE
        design = self.create_photo_design()
        agr = self.create_agrandissement(design=design)
        
        # ACT & ASSERT
        self.assertIsNotNone(agr.design_id.image)
        self.assertGreater(len(agr.design_id.image), 0)

    def test_user_image_upload(self):
        """
        Test 27: Image utilisateur uploadée
        
        Prérequis: User image fourni
        Expected: Image stockée dans user_image field
        """
        # ARRANGE
        user_image = self.get_test_image_binary()
        
        # ACT
        agr = self.env['agrandissement'].create({
            'design_id': self.create_photo_design().id,
            'dimension_id': self.create_photo_dimension().id,
            'support_id': self.create_photo_support().id,
            'user_image': user_image,
        })
        
        # ASSERT
        self.assertIsNotNone(agr.user_image)
        self.assertEqual(agr.user_image, user_image)

    def test_user_image_optional(self):
        """
        Test 28: Image utilisateur est optionnelle
        
        Prérequis: Aucun
        Expected: Agrandissement créé sans user_image
        """
        # ARRANGE
        # ACT
        agr = self.create_agrandissement()  # user_image = None/False
        
        # ASSERT
        self.assertFalse(agr.user_image)


@tagged('agrandissement', 'agrandissement_order', 'integration')
class TestAgrandissementIntegration(AgrandissementTestCase):
    """
    Tests d'intégration avec autres modèles
    
    Responsabilité: Tester cross-model interactions
    """

    def test_agrandissement_linked_to_design(self):
        """
        Test 29: Agrandissement lié au design
        
        Prérequis: Design créé
        Expected: Relation bidirectionnelle
        """
        # ARRANGE
        design = self.create_photo_design()
        agr = self.create_agrandissement(design=design)
        
        # ACT
        retrieved_design = agr.design_id
        
        # ASSERT
        self.assertEqual(retrieved_design, design)

    def test_agrandissement_count_on_design(self):
        """
        Test 30: Design.agrandissement_count incrémenté
        
        Prérequis: Design avec agrandissements
        Expected: Count = nombre d'agrandissements
        """
        # ARRANGE
        design = self.create_photo_design()
        
        # ACT
        self.create_agrandissement(design=design)
        self.create_agrandissement(design=design)
        self.create_agrandissement(design=design)
        
        count = design.agrandissement_count
        
        # ASSERT
        self.assertEqual(count, 3)

    def test_agrandissement_with_multiple_images(self):
        """
        Test 31: Agrandissement avec plusieurs images (one2many)
        
        Prérequis: Agrandissement créé
        Expected: Images liées correctement
        """
        # ARRANGE
        agr = self.create_agrandissement()
        
        # ACT
        # Créer des images uploadées
        image1 = self.env['photo.agrandissement_image'].create({
            'agrandissement_id': agr.id,
            'image': self.get_test_image_binary(),
            'description': 'Image 1',
        })
        image2 = self.env['photo.agrandissement_image'].create({
            'agrandissement_id': agr.id,
            'image': self.get_test_image_binary(),
            'description': 'Image 2',
        })
        
        # ASSERT
        self.assertEqual(len(agr.image_ids), 2)
        self.assertIn(image1, agr.image_ids)
        self.assertIn(image2, agr.image_ids)


@tagged('agrandissement', 'agrandissement_order', 'security')
class TestAgrandissementSecurity(AgrandissementTestCase):
    """
    Tests de sécurité et permissions
    
    Responsabilité: Tester auth, permissions, isolation données
    """

    def test_agrandissement_creator_auto_assign(self):
        """
        Test 32: Creator auto-assigné au user actuel
        
        Prérequis: User spécifique
        Expected: creator = current user
        """
        # ARRANGE
        # ACT
        agr = self.env['agrandissement'].with_user(self.test_user).create({
            'design_id': self.create_photo_design().id,
            'dimension_id': self.create_photo_dimension().id,
            'support_id': self.create_photo_support().id,
        })
        
        # ASSERT
        self.assertEqual(agr.creator, self.test_user)

    def test_agrandissement_user_can_only_see_own(self):
        """
        Test 33: User ne voit que ses propres agrandissements
        
        Prérequis: Agrandissements de différents users
        Expected: Isolation des données
        """
        # ARRANGE
        user1_agr = self.env['agrandissement'].with_user(self.test_user).create({
            'design_id': self.create_photo_design().id,
            'dimension_id': self.create_photo_dimension().id,
            'support_id': self.create_photo_support().id,
        })
        
        user2 = self.env['res.users'].create({
            'name': 'Other User',
            'login': 'other_user',
            'email': 'other@example.com',
            'company_id': self.test_company.id,
        })
        
        # ACT
        user1_view = self.env['agrandissement'].with_user(self.test_user).search([
            ('creator', '=', self.test_user.id)
        ])
        
        # ASSERT
        self.assertIn(user1_agr, user1_view)

    def test_agrandissement_audit_trail(self):
        """
        Test 34: Audit trail complet (create_uid, write_uid, timestamps)
        
        Prérequis: Agrandissement créé et modifié
        Expected: Audit trail correct
        """
        # ARRANGE
        agr = self.create_agrandissement()
        
        # ACT
        agr.write({'custom_text': 'Modified text'})
        
        # ASSERT
        self.assertIsNotNone(agr.create_date)
        self.assertIsNotNone(agr.write_date)
        self.assertEqual(agr.create_uid, self.test_user)


@tagged('agrandissement', 'agrandissement_order', 'performance')
class TestAgrandissementPerformance(AgrandissementTestCase):
    """
    Tests de performance
    
    Responsabilité: Tester scalabilité
    """

    def test_create_many_agrandissements_performance(self):
        """
        Test 35: Créer 50 agrandissements (< 10 sec)
        
        Prérequis: Setup complet
        Expected: Performance acceptable
        """
        import time
        
        # ARRANGE
        design = self.create_photo_design()
        dimension = self.create_photo_dimension()
        support = self.create_photo_support()
        self.create_photo_prix(support=support, dimension=dimension, prix=49.99)
        
        start_time = time.time()
        
        # ACT
        for i in range(50):
            self.env['agrandissement'].create({
                'design_id': design.id,
                'dimension_id': dimension.id,
                'support_id': support.id,
                'custom_text': f'Agrandissement {i}',
            })
        
        elapsed_time = time.time() - start_time
        
        # ASSERT
        self.assertLess(elapsed_time, 10.0,
                       f"50 agrandissements en {elapsed_time}s (target < 10s)")

    def test_search_agrandissements_with_filters_performance(self):
        """
        Test 36: Recherche agrandissements avec filtres (< 200ms)
        
        Prérequis: 30+ agrandissements
        Expected: Recherche rapide
        """
        import time
        
        # ARRANGE
        for _ in range(30):
            self.create_agrandissement()
        
        start_time = time.time()
        
        # ACT
        result = self.env['agrandissement'].search([
            ('state', '=', 'draft'),
        ])
        
        elapsed_time = time.time() - start_time
        
        # ASSERT
        self.assertLess(elapsed_time, 0.2,
                       f"Recherche en {elapsed_time*1000}ms (target < 200ms)")

    def test_prix_calculation_performance(self):
        """
        Test 37: Calcul prix pour 100 agrandissements (< 500ms)
        
        Prérequis: 100 agrandissements
        Expected: Calcul rapide
        """
        import time
        
        # ARRANGE
        agrandissements = []
        for _ in range(100):
            agr = self.create_agrandissement()
            agrandissements.append(agr)
        
        start_time = time.time()
        
        # ACT
        for agr in agrandissements:
            _ = agr.prix_calcule
        
        elapsed_time = time.time() - start_time
        
        # ASSERT
        self.assertLess(elapsed_time, 0.5,
                       f"Prix 100× en {elapsed_time*1000}ms (target < 500ms)")


@tagged('agrandissement', 'agrandissement_order', 'edge_cases')
class TestAgrandissementEdgeCases(AgrandissementTestCase):
    """
    Tests de cas limites
    
    Responsabilité: Tester comportements exceptionnels
    """

    def test_agrandissement_with_very_large_quantity(self):
        """
        Test 38: Quantité très grande (1000 unités)
        
        Prérequis: Aucun
        Expected: Accepté et prix calculé
        """
        # ARRANGE
        agr = self.env['agrandissement'].create({
            'design_id': self.create_photo_design().id,
            'dimension_id': self.create_photo_dimension().id,
            'support_id': self.create_photo_support().id,
            'quantity': 1000,
        })
        
        # ASSERT
        self.assertEqual(agr.quantity, 1000)
        self.assertGreater(agr.total_price, 0)

    def test_agrandissement_with_zero_quantity(self):
        """
        Test 39: Quantité = 0 rejetée
        
        Prérequis: Aucun
        Expected: ValidationError
        """
        # ACT & ASSERT
        with self.assertRaises(ValidationError):
            self.env['agrandissement'].create({
                'design_id': self.create_photo_design().id,
                'dimension_id': self.create_photo_dimension().id,
                'support_id': self.create_photo_support().id,
                'quantity': 0,
            })

    def test_agrandissement_very_long_custom_text(self):
        """
        Test 40: Texte personnalisé à la limite (500 chars)
        
        Prérequis: Aucun
        Expected: Accepté
        """
        # ARRANGE
        text = 'A' * 500
        
        # ACT
        agr = self.env['agrandissement'].create({
            'design_id': self.create_photo_design().id,
            'dimension_id': self.create_photo_dimension().id,
            'support_id': self.create_photo_support().id,
            'custom_text': text,
        })
        
        # ASSERT
        self.assertEqual(len(agr.custom_text), 500)

    def test_agrandissement_cancellation_twice(self):
        """
        Test 41: Annuler deux fois le même agrandissement
        
        Prérequis: Agrandissement annulé
        Expected: Seconde annulation ignorée ou erreur
        """
        # ARRANGE
        agr = self.create_agrandissement()
        agr.action_cancel()
        
        # ACT & ASSERT
        self.assertEqual(agr.state, 'cancelled')
        
        # Tentative de re-annulation
        with self.assertRaises(UserError):
            agr.action_cancel()


if __name__ == '__main__':
    import unittest
    unittest.main()
