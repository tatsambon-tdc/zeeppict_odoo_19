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


class SaleOrderLine(models.Model):
    """
    Extension de sale.order.line pour stocker le lien vers un agrandissement
    et maintenir la cohérence entre la ligne et l'enregistrement d'agrandissement.
    """
    _inherit = 'sale.order.line'

    agrandissement_id = fields.Many2one(
        'agrandissement',
        string='Agrandissement',
        ondelete='set null',
        copy=False,
        index=True,
        help="Agrandissement personnalisé lié à cette ligne de commande"
    )

    @api.model_create_multi
    def create(self, vals_list):
        lines = super().create(vals_list)
        for line in lines:
            if line.agrandissement_id:
                try:
                    line.agrandissement_id.sudo().write({'order_line_id': line.id})
                except Exception:
                    _logger = getattr(__import__('logging'), 'getLogger')(__name__)
                    _logger.exception('Impossible de lier agrandissement -> order_line lors de la création de la ligne')
        return lines

    def write(self, vals):
        # Récupérer les anciens agrandissements avant modification si nécessaire
        old_agrandissements = {}
        if 'agrandissement_id' in vals:
            for line in self:
                old_agrandissements[line.id] = line.agrandissement_id.id if line.agrandissement_id else False

        res = super().write(vals)

        # Après écriture, maintenir la référence inverse order_line_id
        if 'agrandissement_id' in vals:
            for line in self:
                try:
                    if line.agrandissement_id:
                        line.agrandissement_id.sudo().write({'order_line_id': line.id})
                    else:
                        # Si le champ a été retiré, nettoyer l'ancien agrandissement
                        old_id = old_agrandissements.get(line.id)
                        if old_id:
                            try:
                                self.env['agrandissement'].sudo().browse(old_id).write({'order_line_id': False})
                            except Exception:
                                pass
                except Exception:
                    _logger = getattr(__import__('logging'), 'getLogger')(__name__)
                    _logger.exception('Impossible de maintenir la liaison agrandissement -> order_line lors de l\'écriture')

        return res

    def unlink(self):
        for line in self:
            if line.agrandissement_id:
                try:
                    line.agrandissement_id.sudo().write({'order_line_id': False})
                except Exception:
                    _logger = getattr(__import__('logging'), 'getLogger')(__name__)
                    _logger.exception('Impossible de nettoyer agrandissement.order_line_id lors de la suppression de la ligne')
        return super().unlink()