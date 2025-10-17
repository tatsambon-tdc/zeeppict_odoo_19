"""
Module: Common Test Utilities (CORRECTED)
Description: Fixtures et utilities partagées pour tous les tests du module agrandissement_photo
Author: Expert Odoo 18.0
Version: 2.0
License: LGPL-3

CORRECTIONS APPORTÉES:
1. photo.dimension: utilise 'longueur' + 'largeur' (pas width/height)
2. photo.support: n'a QUE 'matiere' (pas de prix_base)
3. photo.prix: SEUL endroit où se définissent les prix (support + dimension)

Ce module fournit:
- Classe TestBase pour tous les tests
- Fixtures communes (categories, designs, dimensions, supports, prix)
- Helpers pour création données de test
- Méthodes d'assertion personnalisées
"""

from odoo.tests import TransactionCase, tagged
from odoo.exceptions import ValidationError, UserError, AccessError
from datetime import datetime, timedelta
import logging

_logger = logging.getLogger(__name__)


@tagged('agrandissement', 'common')
class AgrandissementTestCase(TransactionCase):
    """
    Classe de base pour tous les tests du module agrandissement_photo
    
    Fournit:
    - Setup complet environnement de test
    - Fixtures réutilisables
    - Helpers de création données
    - Méthodes d'assertion custom
    """

    @classmethod
    def setUpClass(cls):
        """
        Setup initial pour toute la classe de test
        
        Appelé une seule fois avant tous les tests de la classe
        """
        super().setUpClass()
        
        # Désactiver les mails en test
        cls.env['ir.config_parameter'].set_param(
            'mail.catchall.domain',
            'test.local'
        )
        
        # Configuration de test
        cls.test_admin = cls.env.ref('base.user_admin')
        cls.test_company = cls.env.ref('base.main_company')
        cls.test_partner = cls.env.ref('base.partner_admin')

    def setUp(self):
        """
        Setup pour chaque test
        
        Appelé avant chaque test individual
        """
        super().setUp()
        
        # Créer un user test pour sécurité
        self.test_user = self.env['res.users'].create({
            'name': 'Test User',
            'login': f'test_user_{datetime.now().timestamp()}',
            'email': 'test@example.com',
            'group_ids': [(6, 0, [self.env.ref('base.group_user').id])],
            'company_id': self.test_company.id,
            'company_ids': [(4, self.test_company.id)],
        })

    # =========================================================================
    # FIXTURES - CATÉGORIES
    # =========================================================================

    def create_photo_category(self, name='Test Category', **kwargs):
        """
        Créer une catégorie photo de test
        
        Args:
            name (str): Nom de la catégorie
            **kwargs: Autres champs à définir
        
        Returns:
            photo.category: La catégorie créée
        
        Example:
            >>> category = self.create_photo_category(name='Paysages')
            >>> self.assertEqual(category.name, 'Paysages')
        """
        default_vals = {
            'name': name,
            'active': True,
        }
        default_vals.update(kwargs)
        
        category = self.env['photo.category'].create(default_vals)
        _logger.info(f"Catégorie créée: {category.name} (ID: {category.id})")
        return category

    def create_photo_category_bulk(self, count=5):
        """
        Créer plusieurs catégories standards
        
        Args:
            count (int): Nombre de catégories
        
        Returns:
            list[photo.category]: Les catégories créées
        """
        categories = []
        standard_names = ['Paysages', 'Portraits', 'Nature', 'Urbain', 'Macro'][:count]
        
        for name in standard_names:
            cat = self.create_photo_category(name=name)
            categories.append(cat)
        return categories

    # =========================================================================
    # FIXTURES - DESIGNS
    # =========================================================================

    def create_photo_design(self, category=None, name='Test Design', **kwargs):
        """
        Créer un design photo de test
        
        Args:
            category (photo.category): Catégorie (créée si None)
            name (str): Nom du design
            **kwargs: Autres champs
        
        Returns:
            photo.design: Le design créé
        """
        if category is None:
            category = self.create_photo_category()
        
        image_data = self.get_test_image_binary()
        
        default_vals = {
            'name': name,
            'category_id': category.id,
            'image': image_data,
            'rating': 4.5,
            'active': True,
        }
        default_vals.update(kwargs)
        
        design = self.env['photo.design'].with_user(self.test_user).create(default_vals)
        _logger.info(f"Design créé: {design.name} (ID: {design.id})")
        return design

    def create_photo_design_bulk(self, category=None, count=5):
        """
        Créer plusieurs designs standards
        
        Args:
            category (photo.category): Catégorie (créée si None)
            count (int): Nombre de designs
        
        Returns:
            list[photo.design]: Les designs créés
        """
        if category is None:
            category = self.create_photo_category()
        
        designs = []
        for i in range(count):
            design = self.create_photo_design(category=category, name=f'Design {i+1}')
            designs.append(design)
        return designs

    # =========================================================================
    # FIXTURES - DIMENSIONS (CORRECTED: longueur + largeur)
    # =========================================================================

    def create_photo_dimension(self, longueur=20, largeur=30, **kwargs):
        """
        Créer une dimension photo de test
        
        IMPORTANT: Le modèle utilise 'longueur' et 'largeur' (pas width/height)
        La dimension est calculée automatiquement comme "longueurxlargeur"
        
        Args:
            longueur (int): Longueur en cm (default 20)
            largeur (int): Largeur en cm (default 30)
            **kwargs: Autres champs
        
        Returns:
            photo.dimension: La dimension créée
        
        Example:
            >>> dim = self.create_photo_dimension(longueur=10, largeur=15)
            >>> self.assertEqual(dim.name, '10x15')
        """
        default_vals = {
            'longueur': longueur,
            'largeur': largeur,
            'active': True,
        }
        default_vals.update(kwargs)
        
        dimension = self.env['photo.dimension'].create(default_vals)
        _logger.info(f"Dimension créée: {dimension.name} (ID: {dimension.id})")
        return dimension

    def create_photo_dimension_bulk(self, count=3):
        """
        Créer plusieurs dimensions standards
        
        Args:
            count (int): Nombre de dimensions
        
        Returns:
            list[photo.dimension]: Les dimensions créées
        """
        dimensions = []
        sizes = [(20, 30), (30, 40), (40, 60), (50, 70), (60, 90)][:count]
        
        for longueur, largeur in sizes:
            dim = self.create_photo_dimension(longueur=longueur, largeur=largeur)
            dimensions.append(dim)
        return dimensions

    # =========================================================================
    # FIXTURES - SUPPORTS (CORRECTED: no prix_base)
    # =========================================================================

    def create_photo_support(self, matiere='Toile', **kwargs):
        """
        Créer un support photo de test
        
        IMPORTANT: photo.support ne contient QUE 'matiere' (nom du matériau)
        Les prix sont EXCLUSIVEMENT définis via la matrice photo.prix
        qui lie (support + dimension) pour un prix unique
        
        Args:
            matiere (str): Matière (Toile, Papier Brillant, Aluminium, etc)
            **kwargs: Autres champs
        
        Returns:
            photo.support: Le support créé
        
        Example:
            >>> support = self.create_photo_support(matiere='Papier Brillant')
            >>> self.assertEqual(support.matiere, 'Papier Brillant')
        """
        default_vals = {
            'matiere': matiere,
            'active': True,
        }
        default_vals.update(kwargs)
        
        support = self.env['photo.support'].create(default_vals)
        _logger.info(f"Support créé: {support.matiere} (ID: {support.id})")
        return support

    def create_photo_support_bulk(self, count=3):
        """
        Créer plusieurs supports standards
        
        Args:
            count (int): Nombre de supports
        
        Returns:
            list[photo.support]: Les supports créés
        """
        supports = []
        standard_matieres = [
            'Toile Coton',
            'Papier Brillant',
            'Aluminium Brossé',
            'Acrylique Transparent',
            'Bois Naturel'
        ][:count]
        
        for matiere in standard_matieres:
            support = self.create_photo_support(matiere=matiere)
            supports.append(support)
        return supports

    # =========================================================================
    # FIXTURES - PRIX (CORRECTED: ONLY through support + dimension)
    # =========================================================================

    def create_photo_prix(self, support=None, dimension=None, prix=49.99, **kwargs):
        """
        Créer une grille de prix photo.prix
        
        ARCHITECTURE MÉTIER:
        - Les prix sont UNIQUEMENT définis par la COMBINAISON (support + dimension)
        - photo.support n'a PAS de prix_base
        - photo.dimension n'a PAS de prix
        - photo.prix est la SEULE table de tarification
        
        Example de logique:
        - Toile 20x30 = 49.99€
        - Toile 30x40 = 69.99€
        - Papier 20x30 = 29.99€
        - Papier 30x40 = 39.99€
        
        Args:
            support (photo.support): Support (créé si None)
            dimension (photo.dimension): Dimension (créée si None)
            prix (float): Prix en euros (default 49.99)
            **kwargs: Autres champs
        
        Returns:
            photo.prix: La grille de prix créée
        
        Example:
            >>> support = self.create_photo_support(matiere='Toile')
            >>> dim = self.create_photo_dimension(longueur=20, largeur=30)
            >>> prix = self.create_photo_prix(support=support, dimension=dim, prix=49.99)
            >>> self.assertEqual(prix.prix, 49.99)
        """
        if support is None:
            support = self.create_photo_support()
        if dimension is None:
            dimension = self.create_photo_dimension()
        
        default_vals = {
            'support_id': support.id,
            'dimension_id': dimension.id,
            'prix': prix,
            'active': True,
        }
        default_vals.update(kwargs)
        
        prix_obj = self.env['photo.prix'].create(default_vals)
        _logger.info(f"Prix créé: {prix}€ pour {dimension.name} - {support.matiere}")
        return prix_obj

    def create_photo_prix_bulk(self, supports=None, dimensions=None, count=9):
        """
        Créer une matrice complète de prix (all combinations)
        
        Exemple: 3 supports × 3 dimensions = 9 prix
        
        Args:
            supports (list): Liste des supports (créés si None)
            dimensions (list): Liste des dimensions (créées si None)
            count (int): Nombre total de prix à créer
        
        Returns:
            list[photo.prix]: Les prix créés
        """
        if supports is None:
            supports = self.create_photo_support_bulk(count=3)
        if dimensions is None:
            dimensions = self.create_photo_dimension_bulk(count=3)
        
        prix_list = []
        prix_base = 29.99
        
        for i, support in enumerate(supports):
            for j, dimension in enumerate(dimensions):
                # Augmenter le prix selon la taille
                prix = prix_base + (i * 10) + (j * 15)
                prix_obj = self.create_photo_prix(
                    support=support,
                    dimension=dimension,
                    prix=prix
                )
                prix_list.append(prix_obj)
        
        return prix_list[:count]

    # =========================================================================
    # FIXTURES - AGRANDISSEMENTS
    # =========================================================================

    def create_agrandissement(self, design=None, dimension=None, support=None, **kwargs):
        """
        Créer un agrandissement de test
        
        L'agrandissement lie:
        - Un design (photo template choisi par user)
        - Une dimension (20x30, 30x40, etc)
        - Un support (Toile, Papier, etc)
        
        Le prix est calculé automatiquement via photo.prix[support+dimension]
        
        Args:
            design (photo.design): Design (créé si None)
            dimension (photo.dimension): Dimension (créée si None)
            support (photo.support): Support (créé si None)
            **kwargs: Autres champs
        
        Returns:
            agrandissement: L'agrandissement créé
        
        Example:
            >>> agr = self.create_agrandissement()
            >>> self.assertEqual(agr.state, 'draft')
            >>> self.assertIsNotNone(agr.prix_calcule)
        """
        if design is None:
            design = self.create_photo_design()
        if dimension is None:
            dimension = self.create_photo_dimension()
        if support is None:
            support = self.create_photo_support()
        
        # Créer le prix si n'existe pas
        prix_entry = self.env['photo.prix'].search([
            ('support_id', '=', support.id),
            ('dimension_id', '=', dimension.id)
        ], limit=1)
        
        if not prix_entry:
            self.create_photo_prix(support=support, dimension=dimension, prix=49.99)
        
        default_vals = {
            'design_id': design.id,
            'dimension_id': dimension.id,
            'support_id': support.id,
            'state': 'draft',
        }
        default_vals.update(kwargs)
        
        agrandissement = self.env['agrandissement'].create(default_vals)
        _logger.info(f"Agrandissement créé: {agrandissement.name} (ID: {agrandissement.id})")
        return agrandissement

    def create_agrandissement_bulk(self, designs=None, count=5):
        """
        Créer plusieurs agrandissements
        
        Args:
            designs (list): Designs à utiliser
            count (int): Nombre à créer
        
        Returns:
            list[agrandissement]: Les agrandissements créés
        """
        if designs is None:
            designs = self.create_photo_design_bulk(count=2)
        
        agrandissements = []
        dimensions = self.create_photo_dimension_bulk(count=3)
        supports = self.create_photo_support_bulk(count=2)
        
        # Créer matrice de prix
        for support in supports:
            for dimension in dimensions:
                self.create_photo_prix(support=support, dimension=dimension)
        
        for i in range(count):
            agr = self.create_agrandissement(
                design=designs[i % len(designs)],
                dimension=dimensions[i % len(dimensions)],
                support=supports[i % len(supports)]
            )
            agrandissements.append(agr)
        
        return agrandissements

    # =========================================================================
    # SCENARIOS COMPLETS
    # =========================================================================

    def create_complete_scenario(self):
        """
        Créer un scénario complet de test:
        - 2 catégories
        - 5 designs
        - 3 dimensions
        - 3 supports
        - Matrice complète de prix (9 prix)
        - 5 agrandissements
        
        Returns:
            dict: Tous les objets créés
        """
        categories = self.create_photo_category_bulk(count=2)
        designs = []
        for cat in categories:
            designs.extend(self.create_photo_design_bulk(category=cat, count=2))
        
        dimensions = self.create_photo_dimension_bulk(count=3)
        supports = self.create_photo_support_bulk(count=3)
        
        # Créer matrice complète
        prix_matrix = self.create_photo_prix_bulk(
            supports=supports,
            dimensions=dimensions,
            count=9
        )
        
        # Créer agrandissements
        agrandissements = self.create_agrandissement_bulk(designs=designs, count=5)
        
        return {
            'categories': categories,
            'designs': designs,
            'dimensions': dimensions,
            'supports': supports,
            'prix_matrix': prix_matrix,
            'agrandissements': agrandissements,
        }

    # =========================================================================
    # HELPERS
    # =========================================================================

    @staticmethod
    def get_test_image_binary():
        """
        Retourne une image PNG de test valide (minimal)
        
        Returns:
            bytes: PNG binary data
        """
        import base64
        
        # PNG header (8 bytes) + IHDR chunk (13+12 bytes) + IEND chunk (12 bytes)
        png_data = (
            b'\x89PNG\r\n\x1a\n'  # PNG signature
            b'\x00\x00\x00\x0d'    # IHDR length
            b'IHDR'                # IHDR type
            b'\x00\x00\x00\x01'    # Width (1px)
            b'\x00\x00\x00\x01'    # Height (1px)
            b'\x08\x02\x00\x00\x00' # Bit depth, color type, etc.
            b'\x00\x00\x00\x00'    # IEND length
            b'IEND'                # IEND type
            b'\xae\x42\x60\x82'    # IEND CRC
        )
        
        # Return base64-encoded string which is what Odoo expects
        # The field 'image' in photo.design expects base64 encoded binary data
        return base64.b64encode(png_data)

    # =========================================================================
    # ASSERTIONS PERSONNALISÉES
    # =========================================================================

    def assertRecordValid(self, record):
        """
        Vérifie qu'un record est valide et non supprimé
        
        Args:
            record: Odoo record à vérifier
        """
        self.assertIsNotNone(record)
        self.assertTrue(record.exists(), f"Record {record._name} (ID: {record.id}) doesn't exist")

    def assertValidationError(self, func, error_msg=None):
        """
        Vérifie qu'une fonction lève ValidationError
        
        Args:
            func: Fonction à appeler
            error_msg: Message d'erreur optionnel
        """
        with self.assertRaises(ValidationError):
            func()

    def assertUserError(self, func):
        """
        Vérifie qu'une fonction lève UserError
        
        Args:
            func: Fonction à appeler
        """
        with self.assertRaises(UserError):
            func()

    def assertAccessError(self, func):
        """
        Vérifie qu'une fonction lève AccessError
        
        Args:
            func: Fonction à appeler
        """
        with self.assertRaises(AccessError):
            func()

    def assertFieldEqual(self, record, field_name, expected_value):
        """
        Vérifie qu'un champ d'un record a la valeur attendue
        
        Args:
            record: Odoo record
            field_name: Nom du champ
            expected_value: Valeur attendue
        """
        actual_value = getattr(record, field_name)
        self.assertEqual(
            actual_value,
            expected_value,
            f"Field {field_name}: expected {expected_value}, got {actual_value}"
        )

    def assertRecordCount(self, model_name, count, domain=None):
        """
        Vérifie le nombre de records dans un modèle
        
        Args:
            model_name (str): Nom du modèle
            count (int): Nombre attendu
            domain (list): Domaine optionnel
        """
        domain = domain or []
        records = self.env[model_name].search(domain)
        self.assertEqual(
            len(records),
            count,
            f"Expected {count} {model_name} records, got {len(records)}"
        )


if __name__ == '__main__':
    import unittest
    unittest.main()
