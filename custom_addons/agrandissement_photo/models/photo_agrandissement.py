"""
Module: agrandissement_photo
Model: Agrandissement
Description: Gestion des agrandissements photos personnalisés avec intégration e-commerce
Author: Expert Odoo 18.0
Version: 1.0
"""

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
from odoo.tools import float_compare
import logging

_logger = logging.getLogger(__name__)


class Agrandissement(models.Model):
    """
    Modèle Agrandissement - Gestion des agrandissements photos personnalisés
    
    Ce modèle gère le cycle de vie complet d'un agrandissement photo :
    - Configuration (design, dimension, support)
    - Workflow de commande (brouillon → expédié)
    - Intégration produit Odoo pour e-commerce
    - Suivi et traçabilité complète
    
    Hérite de mail.thread pour le suivi des modifications et mail.activity.mixin
    pour la gestion des activités.
    """
    _name = 'agrandissement'
    _description = 'Agrandissement personnalisé'
    _order = 'create_date desc'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _check_company_auto = True

    # ============================================================================
    # CHAMPS MÉTIER
    # ============================================================================
    
    name = fields.Char(
        string='Nom',
        compute='_compute_name',
        store=True,
        index=True,
        help="Nom automatique basé sur le design, dimension et support"
    )
    
    design_id = fields.Many2one(
        'photo.design', 
        string='Design', 
        required=True, 
        ondelete='restrict', 
        index=True,
        domain="[('active', '=', True)]",
        help="Design/template sélectionné pour l'agrandissement"
    )
    
    dimension_id = fields.Many2one(
        'photo.dimension', 
        string='Dimension', 
        required=True, 
        ondelete='restrict', 
        index=True,
        domain="[('active', '=', True)]",
        help="Dimension de l'agrandissement"
    )
    
    support_id = fields.Many2one(
        'photo.support', 
        string='Support', 
        required=True, 
        ondelete='restrict', 
        index=True,
        domain="[('active', '=', True)]",
        help="Support matériel pour l'agrandissement"
    )
    
    texte_personnalise = fields.Text(
        string='Texte personnalisé',
        tracking=True,
        help="Texte personnalisé à ajouter sur l'agrandissement"
    )
    
    prix_calcule = fields.Float(
        string='Prix calculé', 
        compute='_compute_prix_calcule', 
        store=True, 
        readonly=True, 
        digits=(10, 2),
        help="Prix automatiquement calculé selon le support et la dimension"
    )
    
    # ============================================================================
    # WORKFLOW ET ÉTATS
    # ============================================================================
    
    state = fields.Selection([
        ('draft', 'Brouillon'),
        ('configured', 'Configuré'),
        ('ordered', 'Commandé'),
        ('approved', 'Approuvé'),
        ('in_production', 'En production'),
        ('shipped', 'Expédié'),
        ('cancelled', 'Annulé')
    ], 
        string='État', 
        default='draft', 
        required=True, 
        tracking=True,
        index=True,
        help="État actuel dans le workflow de l'agrandissement"
    )
    
    # ============================================================================
    # INTÉGRATION PRODUIT ODOO
    # ============================================================================
    
    product_id = fields.Many2one(
        'product.product', 
        string='Produit Odoo', 
        readonly=True,
        copy=False,
        help="Produit Odoo créé automatiquement pour cet agrandissement"
    )
    
    product_tmpl_id = fields.Many2one(
        'product.template', 
        string='Template produit', 
        readonly=True,
        copy=False,
        help="Template produit associé"
    )
    
    is_product = fields.Boolean(
        string='Est un produit', 
        default=True,
        help="Indique si cet agrandissement doit être traité comme un produit"
    )
    
    product_type = fields.Selection([
        ('consu', 'Consommable'),
        ('service', 'Service'),
        ('product', 'Stockable')
    ], 
        string='Type de produit', 
        default='consu', 
        required=True,
        help="Type de produit Odoo pour l'intégration e-commerce"
    )
    
    # ============================================================================
    # RELATIONS ET LIENS
    # ============================================================================
    
    order_line_id = fields.Many2one(
        'sale.order.line', 
        string='Ligne de commande', 
        ondelete='set null', 
        index=True,
        copy=False,
        help="Ligne de commande de vente associée"
    )
    
    image_ids = fields.One2many(
        'photo.agrandissement.image', 
        'agrandissement_id', 
        string='Images téléversées',
        copy=True,
        help="Images associées à cet agrandissement"
    )
    
    # ============================================================================
    # SÉCURITÉ ET MULTI-COMPANY
    # ============================================================================
    
    active = fields.Boolean(
        string="Actif",
        default=True,
        help="Permet d'archiver l'agrandissement sans le supprimer"
    )
    
    company_id = fields.Many2one(
        'res.company', 
        string='Société', 
        required=True, 
        default=lambda self: self.env.company, 
        index=True,
        help="Société propriétaire de l'agrandissement"
    )
    
    creator = fields.Many2one(
        'res.users', 
        string='Créateur', 
        default=lambda self: self.env.user, 
        readonly=True,
        index=True,
        help="Utilisateur ayant créé l'agrandissement"
    )
    
    # ============================================================================
    # TRAÇABILITÉ
    # ============================================================================
    
    create_date = fields.Datetime(string='Date de création', readonly=True)
    write_date = fields.Datetime(string='Date de modification', readonly=True)
    create_uid = fields.Many2one('res.users', string='Créé par', readonly=True)
    write_uid = fields.Many2one('res.users', string='Modifié par', readonly=True)
    
    # ============================================================================
    # CONTRAINTES SQL
    # ============================================================================
    
    # Contrainte supprimée car elle empêche la logique métier
    # Les clients peuvent commander plusieurs agrandissements identiques
    # _sql_constraints = [
    #     ('unique_agrandissement_config', 
    #      'unique(design_id, dimension_id, support_id, company_id)', 
    #      'Un agrandissement avec cette configuration existe déjà pour cette société.'),
    # ]
    
    # ============================================================================
    # MÉTHODES DE CALCUL
    # ============================================================================
   
    @api.depends('support_id', 'dimension_id')
    def _compute_prix_calcule(self):
        """
        Calcule automatiquement le prix selon le support et la dimension.
        Recherche dans la table des prix le tarif correspondant au support
        et à la dimension sélectionnés.
        Si aucun prix n'est trouvé, retourne 0.0.
        """
        for record in self:
            if record.support_id and record.dimension_id:
                prix = self.env['photo.prix'].search([
                    ('support_id', '=', record.support_id.id),
                        ('dimension_id', '=', record.dimension_id.id),
                        ('active', '=', True)
                ], limit=1)
                record.prix_calcule = prix.prix if prix else 0.0
            else:
                record.prix_calcule = 0.0

    @api.depends('design_id.name', 'dimension_id.name', 'support_id.matiere')
    def _compute_name(self):
        """
        Génère automatiquement le nom de l'agrandissement.
        
        Format: "{Design} - {Dimension} - {Support}"
        """
        for rec in self:
            design_name = rec.design_id.name or ''
            dimension_name = rec.dimension_id.name or ''
            support_matiere = rec.support_id.matiere or ''
            
            if design_name and dimension_name and support_matiere:
                rec.name = f"{design_name} - {dimension_name} - {support_matiere}"
            else:
                rec.name = _("Agrandissement #%s") % rec.id

    # ============================================================================
    # VALIDATIONS ET CONTRAINTES
    # ============================================================================

    @api.constrains('design_id', 'dimension_id', 'support_id')
    def _check_required_fields(self):
        """
        Valide que tous les champs obligatoires sont renseignés.
        
        Raises:
            ValidationError: Si un champ obligatoire est manquant
        """
        for rec in self:
            if not rec.design_id:
                raise ValidationError(_('Le design est obligatoire.'))
            if not rec.dimension_id:
                raise ValidationError(_('La dimension est obligatoire.'))
            if not rec.support_id:
                raise ValidationError(_('Le support est obligatoire.'))
    
    @api.constrains('prix_calcule')
    def _check_prix_positive(self):
        """
        Valide que le prix calculé est positif.
        
        Raises:
            ValidationError: Si le prix est négatif
        """
        for rec in self:
            if float_compare(rec.prix_calcule, 0.0, precision_digits=2) < 0:
                raise ValidationError(_('Le prix calculé ne peut pas être négatif.'))

    # ============================================================================
    # ACTIONS MÉTIER (WORKFLOW)
    # ============================================================================
    
    def action_configure(self):
        """
        Passe l'agrandissement à l'état 'Configuré'.
        
        Vérifie que tous les champs obligatoires sont renseignés avant
        de permettre la configuration.
        """
        for rec in self:
            if not rec.design_id or not rec.dimension_id or not rec.support_id:
                raise UserError(_('Tous les champs obligatoires doivent être renseignés avant la configuration.'))
            rec.state = 'configured'
            rec.message_post(body=_("Agrandissement configuré"))

    def action_order(self):
        """
        Passe l'agrandissement à l'état 'Commandé'.
        
        Crée automatiquement un produit Odoo si nécessaire et peut
        déclencher la création d'une ligne de commande.
        """
        for rec in self:
            if rec.state != 'configured':
                raise UserError(_('Seuls les agrandissements configurés peuvent être commandés.'))
            
            # Créer le produit Odoo si nécessaire
            if rec.is_product and not rec.product_id:
                rec._create_product()
            
            rec.state = 'ordered'
            rec.message_post(body=_("Agrandissement commandé"))

    def action_approve(self):
        """
        Passe l'agrandissement à l'état 'Approuvé'.
        """
        for rec in self:
            if rec.state != 'ordered':
                raise UserError(_('Seuls les agrandissements commandés peuvent être approuvés.'))
            rec.state = 'approved'
            rec.message_post(body=_("Agrandissement approuvé"))

    def action_production(self):
        """
        Passe l'agrandissement à l'état 'En production'.
        """
        for rec in self:
            if rec.state != 'approved':
                raise UserError(_('Seuls les agrandissements approuvés peuvent passer en production.'))
            rec.state = 'in_production'
            rec.message_post(body=_("Agrandissement en production"))

    def action_ship(self):
        """
        Passe l'agrandissement à l'état 'Expédié'.
        """
        for rec in self:
            if rec.state != 'in_production':
                raise UserError(_('Seuls les agrandissements en production peuvent être expédiés.'))
            rec.state = 'shipped'
            rec.message_post(body=_("Agrandissement expédié"))

    def action_cancel(self):
        """
        Annule l'agrandissement.
        
        Permet d'annuler un agrandissement dans certains états.
        """
        for rec in self:
            if rec.state in ['shipped']:
                raise UserError(_('Impossible d\'annuler un agrandissement expédié.'))
            rec.state = 'cancelled'
            rec.message_post(body=_("Agrandissement annulé"))

    def action_reset_to_draft(self):
        """
        Remet l'agrandissement à l'état brouillon.
        """
        for rec in self:
            if rec.state not in ['configured', 'cancelled']:
                raise UserError(_('Seuls les agrandissements configurés ou annulés peuvent être remis en brouillon.'))
            rec.state = 'draft'
            rec.message_post(body=_("Agrandissement remis en brouillon"))

    # ============================================================================
    # MÉTHODES PRIVÉES
    # ============================================================================
    
    def _create_product(self):
        """
        Crée automatiquement un produit Odoo pour cet agrandissement.
        
        Returns:
            product.product: Le produit créé
        """
        self.ensure_one()
        
        product_vals = {
            'name': self.name,
            'list_price': self.prix_calcule,
            'type': self.product_type,
            'default_code': f"AGR-{self.id:06d}",
            'sale_ok': True,
            'purchase_ok': False,
            'company_id': self.company_id.id,
            'categ_id': self.env['product.category'].search([], limit=1).id or False,
            'description': self.texte_personnalise or '',
            'active': True,
        }
        
        product = self.env['product.product'].create(product_vals)
        self.product_id = product.id
        self.product_tmpl_id = product.product_tmpl_id.id
        
        _logger.info(f"Produit créé pour agrandissement {self.id}: {product.name}")
        return product

    # ============================================================================
    # SÉCURITÉ ET PROTECTION
    # ============================================================================
    
    def unlink(self):
        """
        Protection contre la suppression d'agrandissements en cours.
        
        Raises:
            ValidationError: Si l'agrandissement ne peut pas être supprimé
        """
        for rec in self:
            if rec.state not in ('draft', 'configured', 'cancelled'):
                raise ValidationError(_('Impossible de supprimer un agrandissement déjà commandé, produit ou expédié.'))
            
            # Supprimer le produit associé si il existe
            if rec.product_id:
                rec.product_id.unlink()
        
        return super().unlink()

    # ============================================================================
    # CRÉATION ET MODIFICATION
    # ============================================================================

    @api.model_create_multi
    def create(self, vals_list):
        """
        Création d'agrandissements avec validation et création automatique de produits.
        
        Args:
            vals_list (list): Liste des valeurs pour créer les agrandissements
            
        Returns:
            agrandissement: Les agrandissements créés
            
        Raises:
            ValidationError: Si les données sont invalides
        """
        # Validation des données
        for vals in vals_list:
            if not isinstance(vals, dict):
                continue
                
            for field in ['design_id', 'dimension_id', 'support_id']:
                if not vals.get(field):
                    raise ValidationError(_('Le champ %s est obligatoire.') % field)
        
        # Création des enregistrements
        records = super().create(vals_list)
        
        # Création automatique des produits si nécessaire
        for record in records:
            if record.is_product and not record.product_id:
                record._create_product()
        
        # Plus de mise à jour ni d'invalidation: le comptage est calculé à l'affichage
        
        return records

    def write(self, vals):
        """
        Modification d'agrandissements avec validation et mise à jour des produits.
        
        Args:
            vals (dict): Valeurs à modifier
            
        Returns:
            bool: True si la modification a réussi
        """
        # Validation avant modification
        if 'state' in vals:
            for rec in self:
                if rec.state == 'shipped' and vals['state'] != 'shipped':
                    raise UserError(_('Impossible de modifier un agrandissement expédié.'))
        
        result = super().write(vals)
        
        # Mise à jour du produit associé si nécessaire
        if 'name' in vals or 'prix_calcule' in vals:
            for rec in self:
                if rec.product_id:
                    product_vals = {}
                    if 'name' in vals:
                        product_vals['name'] = vals['name']
                    if 'prix_calcule' in vals:
                        product_vals['list_price'] = vals['prix_calcule']
                    
                    if product_vals:
                        rec.product_id.write(product_vals)
        
        # Plus de mise à jour ni d'invalidation: le comptage est calculé à l'affichage
        
        return result

    # ============================================================================
    # MÉTHODES DE RECHERCHE ET FILTRAGE
    # ============================================================================
    
    @api.model
    def _search_available_designs(self, operator, value):
        """
        Recherche personnalisée pour les designs disponibles.
        
        Args:
            operator (str): Opérateur de recherche
            value: Valeur de recherche
            
        Returns:
            list: Domaine de recherche
        """
        if operator == '=' and value:
            return [('design_id.active', '=', True)]
        return []

    @api.model
    def _search_by_price_range(self, operator, value):
        """
        Recherche par plage de prix.
        
        Args:
            operator (str): Opérateur de recherche
            value (tuple): Plage de prix (min, max)
            
        Returns:
            list: Domaine de recherche
        """
        if isinstance(value, (list, tuple)) and len(value) == 2:
            min_price, max_price = value
            return [('prix_calcule', '>=', min_price), ('prix_calcule', '<=', max_price)]
        return []

    # ============================================================================
    # MÉTHODES D'AIDE
    # ============================================================================
    
    def get_related_products(self):
        """
        Récupère les produits liés à cet agrandissement.
        
        Returns:
            product.product: Produits liés
        """
        return self.mapped('product_id')

    def get_total_value(self):
        """
        Calcule la valeur totale de l'agrandissement.
        
        Returns:
            float: Valeur totale
        """
        return sum(self.mapped('prix_calcule'))

    def duplicate_agrandissement(self):
        """
        Duplique l'agrandissement actuel.
        
        Returns:
            agrandissement: Nouvel agrandissement créé
        """
        self.ensure_one()
        
        # Préparer les valeurs pour la duplication
        vals = self.copy_data({
            'state': 'draft',
            'product_id': False,
            'product_tmpl_id': False,
            'order_line_id': False,
            'name': f"{self.name} (Copie)"
        })[0]
        
        # Créer le nouvel agrandissement
        new_agrandissement = self.create(vals)
        
        # Dupliquer les images si nécessaire
        for image in self.image_ids:
            image.copy({
                'agrandissement_id': new_agrandissement.id
            })
        
        return new_agrandissement

    def _update_design_agrandissement_count(self):
        """Conservé pour compatibilité, ne fait plus rien (comptage non stocké)."""
        return True
