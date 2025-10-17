# -*- coding: utf-8 -*-
"""
Modèle Product Template - Extension pour Agrandissements
=======================================================

Ce module étend le modèle product.template d'Odoo pour supporter
les agrandissements photos personnalisés dans le système e-commerce.

Fonctionnalités :
- Intégration avec les designs
- Configuration des dimensions et supports disponibles
- Calcul dynamique des prix
- Personnalisation des produits
- Gestion du catalogue e-commerce

Auteur : Expert Odoo 18.0
Date : 2024
"""

import logging
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError

_logger = logging.getLogger(__name__)


class ProductTemplate(models.Model):
    """
    Extension du modèle product.template pour les agrandissements
    """
    _inherit = 'product.template'

    # ============================================================================
    # CHAMPS AGRANDISSEMENT
    # ============================================================================
    
    is_agrandissement_product = fields.Boolean(
        string='Est un produit agrandissement',
        default=False,
        help="Indique si ce produit est un agrandissement photo personnalisable"
    )
    
    design_id = fields.Many2one(
        'photo.design',
        string='Design associé',
        ondelete='restrict',
        help="Design/template associé à ce produit"
    )
    
    category_id = fields.Many2one(
        'photo.category',
        string='Catégorie photo',
        ondelete='restrict',
        help="Catégorie photo associée à ce produit"
    )
    
    allow_customization = fields.Boolean(
        string='Permet la personnalisation',
        default=True,
        help="Permet aux clients d'ajouter du texte personnalisé"
    )
    
    # ============================================================================
    # OPTIONS DISPONIBLES
    # ============================================================================
    
    available_dimensions = fields.Many2many(
        'photo.dimension',
        string='Dimensions disponibles',
        help="Dimensions disponibles pour ce produit"
    )
    
    available_supports = fields.Many2many(
        'photo.support',
        string='Supports disponibles',
        help="Supports disponibles pour ce produit"
    )
    
    min_price = fields.Float(
        string='Prix minimum',
        compute='_compute_price_range',
        store=True,
        help="Prix minimum pour ce produit"
    )
    
    max_price = fields.Float(
        string='Prix maximum',
        compute='_compute_price_range',
        store=True,
        help="Prix maximum pour ce produit"
    )
    
    # ============================================================================
    # CONFIGURATION E-COMMERCE
    # ============================================================================
    
    customization_instructions = fields.Text(
        string='Instructions de personnalisation',
        help="Instructions affichées aux clients pour la personnalisation"
    )
    
    delivery_time = fields.Integer(
        string='Délai de livraison (jours)',
        default=7,
        help="Délai de livraison en jours"
    )
    
    is_featured = fields.Boolean(
        string='En vedette',
        default=False,
        help="Affiche le produit en vedette sur le site"
    )
    
    # ============================================================================
    # RELATIONS
    # ============================================================================
    
    agrandissement_ids = fields.One2many(
        'agrandissement',
        'product_id',
        string='Agrandissements',
        help="Agrandissements créés à partir de ce produit"
    )
    
    # ============================================================================
    # MÉTHODES CALCULÉES
    # ============================================================================
    
    @api.depends('available_dimensions', 'available_supports')
    def _compute_price_range(self):
        """
        Calcule la fourchette de prix selon les dimensions et supports disponibles
        """
        for record in self:
            if record.is_agrandissement_product and record.available_dimensions and record.available_supports:
                prix_list = self.env['photo.prix'].search([
                    ('dimension_id', 'in', record.available_dimensions.ids),
                    ('support_id', 'in', record.available_supports.ids),
                    ('active', '=', True)
                ])
                
                if prix_list:
                    record.min_price = min(prix_list.mapped('prix'))
                    record.max_price = max(prix_list.mapped('prix'))
                else:
                    record.min_price = 0.0
                    record.max_price = 0.0
            else:
                record.min_price = record.list_price
                record.max_price = record.list_price
    
    # ============================================================================
    # MÉTHODES MÉTIER
    # ============================================================================
    
    def create_agrandissement_from_product(self, dimension_id, support_id, texte_personnalise='', **kwargs):
        """
        Crée un agrandissement à partir d'un produit
        
        Args:
            dimension_id (int): ID de la dimension sélectionnée
            support_id (int): ID du support sélectionné
            texte_personnalise (str): Texte personnalisé
            **kwargs: Autres paramètres
            
        Returns:
            agrandissement: L'agrandissement créé
        """
        self.ensure_one()
        
        if not self.is_agrandissement_product:
            raise ValidationError(_('Ce produit n\'est pas un produit agrandissement.'))
        
        if not self.design_id:
            raise ValidationError(_('Ce produit n\'a pas de design associé.'))
        
        # Vérifier que la dimension et le support sont disponibles
        if dimension_id not in self.available_dimensions.ids:
            raise ValidationError(_('Cette dimension n\'est pas disponible pour ce produit.'))
        
        if support_id not in self.available_supports.ids:
            raise ValidationError(_('Ce support n\'est pas disponible pour ce produit.'))
        
        # Créer l'agrandissement
        agrandissement_vals = {
            'design_id': self.design_id.id,
            'dimension_id': dimension_id,
            'support_id': support_id,
            'texte_personnalise': texte_personnalise,
            'state': 'draft',
            'is_product': True,
            'product_type': 'consu',
        }
        
        agrandissement = self.env['agrandissement'].create(agrandissement_vals)
        
        _logger.info(f"Agrandissement créé depuis le produit {self.name}: {agrandissement.id}")
        return agrandissement
    
    def get_available_combinations(self):
        """
        Retourne toutes les combinaisons dimension/support disponibles avec leurs prix
        
        Returns:
            list: Liste des combinaisons avec prix
        """
        self.ensure_one()
        
        if not self.is_agrandissement_product:
            return []
        
        combinations = []
        for dimension in self.available_dimensions:
            for support in self.available_supports:
                prix = self.env['photo.prix'].search([
                    ('dimension_id', '=', dimension.id),
                    ('support_id', '=', support.id),
                    ('active', '=', True)
                ], limit=1)
                
                if prix:
                    combinations.append({
                        'dimension_id': dimension.id,
                        'dimension_name': dimension.name,
                        'support_id': support.id,
                        'support_name': support.matiere,
                        'prix': prix.prix,
                        'available': True
                    })
                else:
                    combinations.append({
                        'dimension_id': dimension.id,
                        'dimension_name': dimension.name,
                        'support_id': support.id,
                        'support_name': support.matiere,
                        'prix': 0.0,
                        'available': False
                    })
        
        return combinations
    
    def get_available_dimensions(self):
        """
        Retourne les dimensions disponibles pour le produit, ou toutes les dimensions actives si aucune n'est définie.
        """
        self.ensure_one()
        return self.available_dimensions or self.env['photo.dimension'].search([('active', '=', True)])

    def get_available_supports(self):
        """
        Retourne les supports disponibles pour le produit, ou tous les supports actifs si aucun n'est défini.
        """
        self.ensure_one()
        return self.available_supports or self.env['photo.support'].search([('active', '=', True)])
    
    # ============================================================================
    # MÉTHODES E-COMMERCE
    # ============================================================================
    
    def get_website_meta(self):
        """
        Métadonnées pour le site web
        """
        meta = super().get_website_meta()
        
        if self.is_agrandissement_product:
            meta.update({
                'is_agrandissement': True,
                'allow_customization': self.allow_customization,
                'delivery_time': self.delivery_time,
                'customization_instructions': self.customization_instructions,
            })
        
        return meta
    
    def get_website_sale_product_image(self, website):
        """
        Image principale pour le site web
        """
        if self.is_agrandissement_product and self.design_id and self.design_id.image:
            return self.design_id.image
        return super().get_website_sale_product_image(website)
    
    # ============================================================================
    # CONTRAINTES ET VALIDATIONS
    # ============================================================================
    
    @api.constrains('is_agrandissement_product', 'design_id')
    def _check_agrandissement_config(self):
        """
        Valide la configuration des produits agrandissement
        """
        for record in self:
            if record.is_agrandissement_product and not record.design_id:
                raise ValidationError(_('Un produit agrandissement doit avoir un design associé.'))
    
    # Je retire la contrainte _check_available_options pour permettre le fallback dynamique
    
    # ============================================================================
    # MÉTHODES DE RECHERCHE
    # ============================================================================
    
    @api.model
    def _search_agrandissement_products(self, operator, value):
        """
        Recherche de produits agrandissement
        """
        domain = [('is_agrandissement_product', '=', True)]
        
        if value:
            if operator == '=':
                domain.append(('name', 'ilike', value))
            elif operator == '!=':
                domain.append(('name', 'not ilike', value))
        
        return domain
    
    @api.model
    def _search_by_category(self, operator, value):
        """
        Recherche par catégorie photo
        """
        return [('category_id', operator, value)]
    
    @api.model
    def _search_by_design(self, operator, value):
        """
        Recherche par design
        """
        return [('design_id', operator, value)]
    
    @api.model
    def _search_featured_products(self, operator, value):
        """
        Recherche de produits en vedette
        """
        return [('is_featured', '=', True)]
    
    # ============================================================================
    # MÉTHODES DE CRÉATION
    # ============================================================================
    
    @api.model_create_multi
    def create(self, vals_list):
        """
        Création avec validation spécifique aux agrandissements
        """
        for vals in vals_list:
            if vals.get('is_agrandissement_product'):
                # Définir le type par défaut
                if 'type' not in vals:
                    vals['type'] = 'consu'
                
                # Définir la catégorie par défaut si pas spécifiée
                if 'categ_id' not in vals:
                    default_categ = self.env.ref('product.product_category_all', raise_if_not_found=False)
                    if default_categ:
                        vals['categ_id'] = default_categ.id
        
        return super().create(vals_list)
    
    def write(self, vals):
        """
        Écriture avec validation spécifique aux agrandissements
        """
        result = super().write(vals)
        
        # Recalculer les prix si les options changent
        if any(field in vals for field in ['available_dimensions', 'available_supports']):
            self._compute_price_range()
        
        return result 

    # Méthodes pour la gestion des variantes
    def create_or_get_variant(self, dimension_id, support_id):
        """Crée ou récupère une variante avec les attributs spécifiés"""
        self.ensure_one()
        
        # Vérifier si la variante existe déjà
        existing_variant = self.product_variant_ids.filtered(
            lambda v: v.dimension_id.id == dimension_id and v.support_id.id == support_id
        )
        
        if existing_variant:
            return existing_variant[0]
        
        # Créer les attributs et valeurs si nécessaire
        dimension_attr = self.env['product.attribute'].search([('name', '=', 'Dimension')], limit=1)
        if not dimension_attr:
            dimension_attr = self.env['product.attribute'].create({
                'name': 'Dimension',
                'create_variant': 'always',
            })
        
        dimension_value = self.env['product.attribute.value'].search([
            ('attribute_id', '=', dimension_attr.id),
            ('name', '=', f"{self.env['photo.dimension'].browse(dimension_id).name}")
        ], limit=1)
        
        if not dimension_value:
            dimension_value = self.env['product.attribute.value'].create({
                'attribute_id': dimension_attr.id,
                'name': self.env['photo.dimension'].browse(dimension_id).name,
            })
        
        support_attr = self.env['product.attribute'].search([('name', '=', 'Support')], limit=1)
        if not support_attr:
            support_attr = self.env['product.attribute'].create({
                'name': 'Support',
                'create_variant': 'always',
            })
        
        support_value = self.env['product.attribute.value'].search([
            ('attribute_id', '=', support_attr.id),
            ('name', '=', f"{self.env['photo.support'].browse(support_id).matiere}")
        ], limit=1)
        
        if not support_value:
            support_value = self.env['product.attribute.value'].create({
                'attribute_id': support_attr.id,
                'name': self.env['photo.support'].browse(support_id).matiere,
            })
        
        # Lier les attributs au template
        self._link_attributes_to_template(dimension_attr, support_attr)
        
        # Récupérer les attribute_line_ids
        dimension_line = self.attribute_line_ids.filtered(lambda l: l.attribute_id == dimension_attr)
        support_line = self.attribute_line_ids.filtered(lambda l: l.attribute_id == support_attr)
        
        # Créer les product.template.attribute.value
        template_values = []
        
        if dimension_line:
            # Vérifier si la valeur existe déjà dans la ligne
            existing_dim_value = dimension_line.product_template_value_ids.filtered(
                lambda v: v.product_attribute_value_id == dimension_value
            )
            if not existing_dim_value:
                template_values.append((0, 0, {
                    'attribute_line_id': dimension_line.id,
                    'product_attribute_value_id': dimension_value.id,
                    'product_tmpl_id': self.id,
                }))
        
        if support_line:
            # Vérifier si la valeur existe déjà dans la ligne
            existing_sup_value = support_line.product_template_value_ids.filtered(
                lambda v: v.product_attribute_value_id == support_value
            )
            if not existing_sup_value:
                template_values.append((0, 0, {
                    'attribute_line_id': support_line.id,
                    'product_attribute_value_id': support_value.id,
                    'product_tmpl_id': self.id,
                }))
        
        # Ajouter les nouvelles valeurs au template
        if template_values:
            # Ajouter les valeurs aux lignes d'attributs existantes
            for template_value in template_values:
                if template_value[0] == 0:  # (0, 0, {...})
                    line_id = template_value[2]['attribute_line_id']
                    attr_line = self.attribute_line_ids.browse(line_id)
                    if attr_line.exists():
                        attr_line.product_template_value_ids = [(0, 0, {
                            'product_attribute_value_id': template_value[2]['product_attribute_value_id'],
                            'product_tmpl_id': self.id,
                        })]
        
        # Créer la variante avec les données de base
        variant_values = {
            'product_tmpl_id': self.id,
            'dimension_id': dimension_id,
            'support_id': support_id,
            'active': True,
        }
        
        # Récupérer le prix
        prix_record = self.env['photo.prix'].search([
            ('dimension_id', '=', dimension_id),
            ('support_id', '=', support_id),
            ('active', '=', True)
        ], limit=1)
        
        if prix_record:
            variant_values['list_price'] = prix_record.prix
            variant_values['standard_price'] = prix_record.prix
        
        # Créer la variante
        variant = self.env['product.product'].create(variant_values)
        
        # Assigner les valeurs d'attributs à la variante
        variant_values_to_assign = []
        
        if dimension_line:
            dim_template_value = dimension_line.product_template_value_ids.filtered(
                lambda v: v.product_attribute_value_id == dimension_value
            )
            if dim_template_value:
                variant_values_to_assign.append(dim_template_value[0].id)
        
        if support_line:
            sup_template_value = support_line.product_template_value_ids.filtered(
                lambda v: v.product_attribute_value_id == support_value
            )
            if sup_template_value:
                variant_values_to_assign.append(sup_template_value[0].id)
        
        # La variante sera automatiquement liée aux attributs via le template
        # Pas besoin d'assigner manuellement les product_template_attribute_value_ids
        
        return variant
    

    
    def _link_attributes_to_template(self, dimension_attr, support_attr):
        """Lie les attributs au template de produit"""
        for attr in [dimension_attr, support_attr]:
            existing_line = self.attribute_line_ids.filtered(lambda l: l.attribute_id == attr)
            if not existing_line:
                # Créer une nouvelle ligne d'attribut
                self.attribute_line_ids = [(0, 0, {
                    'attribute_id': attr.id,
                    'value_ids': [(6, 0, attr.value_ids.ids)],
                })]
            else:
                # Mettre à jour la ligne existante avec toutes les valeurs
                existing_line.value_ids = [(6, 0, attr.value_ids.ids)]
    
    def get_variant_price(self, dimension_id, support_id):
        """Récupère le prix d'une variante spécifique"""
        prix_record = self.env['photo.prix'].search([
            ('dimension_id', '=', dimension_id),
            ('support_id', '=', support_id),
            ('active', '=', True)
        ], limit=1)
        
        return prix_record.prix if prix_record else 0.0 


class ProductProduct(models.Model):
    _inherit = 'product.product'
    
    dimension_id = fields.Many2one('photo.dimension', string='Dimension')
    support_id = fields.Many2one('photo.support', string='Support')
    is_agrandissement_variant = fields.Boolean(
        string='Est une variante agrandissement',
        related='product_tmpl_id.is_agrandissement_product',
        store=True,
        help='Indique si ce produit est une variante d\'agrandissement'
    )
    
    @api.onchange('dimension_id', 'support_id')
    def _onchange_dimension_support(self):
        """Met à jour le prix quand dimension/support change"""
        if self.dimension_id and self.support_id:
            prix = self.product_tmpl_id.get_variant_price(self.dimension_id.id, self.support_id.id)
            self.list_price = prix
            self.standard_price = prix 