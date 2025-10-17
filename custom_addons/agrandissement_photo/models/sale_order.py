"""
Module: agrandissement_photo
Model: SaleOrder Extension
Description: Extension du modèle sale.order pour les agrandissements
Author: Expert Odoo 18.0
Version: 1.0
"""

from odoo import models, fields, api, _

class SaleOrder(models.Model):
    _inherit = 'sale.order'

    # ============================================================================
    # CHAMPS CALCULÉS
    # ============================================================================
    
    has_agrandissement = fields.Boolean(
        string='Contient des agrandissements',
        compute='_compute_has_agrandissement',
        store=True,
        help="Indique si cette commande contient des produits agrandissement"
    )
    
    agrandissement_count = fields.Integer(
        string='Nombre d\'agrandissements',
        compute='_compute_agrandissement_count',
        help="Nombre d'agrandissements dans cette commande"
    )
    
    agrandissement_image_count = fields.Integer(
        string='Nombre d\'images',
        compute='_compute_agrandissement_image_count',
        help="Nombre total d'images téléversées pour les agrandissements"
    )

    # ============================================================================
    # MÉTHODES DE CALCUL
    # ============================================================================
    
    @api.depends('order_line.product_id.is_agrandissement_product')
    def _compute_has_agrandissement(self):
        """Calcule si la commande contient des agrandissements"""
        for order in self:
            order.has_agrandissement = any(
                line.product_id.is_agrandissement_product 
                for line in order.order_line
            )
    
    @api.depends('order_line.product_id.is_agrandissement_product')
    def _compute_agrandissement_count(self):
        """Calcule le nombre d'agrandissements"""
        for order in self:
            order.agrandissement_count = len(
                order.order_line.filtered(
                    lambda l: l.product_id.is_agrandissement_product
                )
            )
    
    @api.depends('order_line.product_id.agrandissement_ids.image_ids')
    def _compute_agrandissement_image_count(self):
        """Calcule le nombre total d'images"""
        for order in self:
            total_images = 0
            for line in order.order_line:
                if line.product_id.is_agrandissement_product:
                    for agrandissement in line.product_id.agrandissement_ids:
                        total_images += len(agrandissement.image_ids)
            order.agrandissement_image_count = total_images

    # ============================================================================
    # MÉTHODES D'ACTION
    # ============================================================================
    
    def action_view_agrandissement_images(self):
        """Ouvre la vue des images d'agrandissement"""
        self.ensure_one()
        
        # Récupérer toutes les images des agrandissements de cette commande
        image_ids = []
        for line in self.order_line:
            if line.product_id.is_agrandissement_product:
                for agrandissement in line.product_id.agrandissement_ids:
                    image_ids.extend(agrandissement.image_ids.ids)
        
        if not image_ids:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Aucune image',
                    'message': 'Aucune image téléversée pour cette commande',
                    'type': 'warning',
                }
            }
        
        return {
            'type': 'ir.actions.act_window',
            'name': 'Images des agrandissements',
            'res_model': 'photo.agrandissement.image',
            'view_mode': 'kanban,form',
            'domain': [('id', 'in', image_ids)],
            'context': {
                'default_agrandissement_id': False,
                'search_default_my_images': 1,
            }
        }
    
    def action_view_agrandissements(self):
        """Ouvre la vue des agrandissements de cette commande"""
        self.ensure_one()
        
        # Récupérer tous les agrandissements de cette commande
        agrandissement_ids = []
        for line in self.order_line:
            if line.product_id.is_agrandissement_product:
                agrandissement_ids.extend(line.product_id.agrandissement_ids.ids)
        
        if not agrandissement_ids:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Aucun agrandissement',
                    'message': 'Aucun agrandissement trouvé pour cette commande',
                    'type': 'warning',
                }
            }
        
        return {
            'type': 'ir.actions.act_window',
            'name': 'Agrandissements de la commande',
            'res_model': 'agrandissement',
            'view_mode': 'tree,form',
            'domain': [('id', 'in', agrandissement_ids)],
            'context': {
                'default_order_line_id': False,
            }
        } 