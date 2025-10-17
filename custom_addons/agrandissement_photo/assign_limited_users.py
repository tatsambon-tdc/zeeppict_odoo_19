#!/usr/bin/env python3
"""
Script pour assigner le groupe d'utilisateurs limités aux utilisateurs sans droits spéciaux
Module: agrandissement_photo
"""

import logging
from odoo import api, fields, models, _
from odoo.exceptions import UserError

_logger = logging.getLogger(__name__)


class LimitedUserAssignment(models.TransientModel):
    _name = 'limited.user.assignment.wizard'
    _description = 'Assistant d\'assignation des utilisateurs limités'
    _rec_name = 'id'

    def action_assign_limited_users(self):
        """Assigne le groupe d'utilisateurs limités aux utilisateurs sans droits spéciaux"""
        try:
            # Récupérer le groupe d'utilisateurs limités
            limited_group = self.env.ref('agrandissement_photo.group_agrandissement_photo_limited_user', raise_if_not_found=False)
            if not limited_group:
                raise UserError(_('Le groupe d\'utilisateurs limités n\'existe pas. Veuillez vérifier l\'installation du module.'))
            
            # Récupérer les groupes avec droits spéciaux
            user_group = self.env.ref('agrandissement_photo.group_agrandissement_photo_user', raise_if_not_found=False)
            manager_group = self.env.ref('agrandissement_photo.group_agrandissement_photo_manager', raise_if_not_found=False)
            
            # Trouver tous les utilisateurs actifs
            all_users = self.env['res.users'].search([('active', '=', True)])
            
            # Filtrer les utilisateurs qui n'ont pas de droits spéciaux
            users_to_assign = []
            for user in all_users:
                has_special_rights = False
                
                # Vérifier si l'utilisateur a des droits spéciaux
                if user_group and user in user_group.users:
                    has_special_rights = True
                if manager_group and user in manager_group.users:
                    has_special_rights = True
                
                # Si l'utilisateur n'a pas de droits spéciaux et n'est pas déjà dans le groupe limité
                if not has_special_rights and user not in limited_group.users:
                    users_to_assign.append(user)
            
            # Assigner le groupe limité aux utilisateurs sélectionnés
            if users_to_assign:
                limited_group.users = [(4, user.id) for user in users_to_assign]
                _logger.info(f"Assignation réussie: {len(users_to_assign)} utilisateurs assignés au groupe limité")
                
                return {
                    'type': 'ir.actions.client',
                    'tag': 'display_notification',
                    'params': {
                        'title': _('Assignation réussie'),
                        'message': _('%d utilisateurs ont été assignés au groupe d\'utilisateurs limités.') % len(users_to_assign),
                        'type': 'success',
                        'sticky': False,
                    }
                }
            else:
                return {
                    'type': 'ir.actions.client',
                    'tag': 'display_notification',
                    'params': {
                        'title': _('Aucune action nécessaire'),
                        'message': _('Tous les utilisateurs ont déjà les droits appropriés.'),
                        'type': 'info',
                        'sticky': False,
                    }
                }
                
        except Exception as e:
            _logger.error(f"Erreur lors de l'assignation des utilisateurs limités: {str(e)}")
            raise UserError(_('Erreur lors de l\'assignation: %s') % str(e))

    def action_remove_limited_users(self):
        """Retire le groupe d'utilisateurs limités de tous les utilisateurs"""
        try:
            # Récupérer le groupe d'utilisateurs limités
            limited_group = self.env.ref('agrandissement_photo.group_agrandissement_photo_limited_user', raise_if_not_found=False)
            if not limited_group:
                raise UserError(_('Le groupe d\'utilisateurs limités n\'existe pas.'))
            
            # Retirer tous les utilisateurs du groupe limité
            users_to_remove = limited_group.users
            if users_to_remove:
                limited_group.users = [(5, 0, 0)]  # Vider le groupe
                _logger.info(f"Retrait réussi: {len(users_to_remove)} utilisateurs retirés du groupe limité")
                
                return {
                    'type': 'ir.actions.client',
                    'tag': 'display_notification',
                    'params': {
                        'title': _('Retrait réussi'),
                        'message': _('%d utilisateurs ont été retirés du groupe d\'utilisateurs limités.') % len(users_to_remove),
                        'type': 'success',
                        'sticky': False,
                    }
                }
            else:
                return {
                    'type': 'ir.actions.client',
                    'tag': 'display_notification',
                    'params': {
                        'title': _('Aucune action nécessaire'),
                        'message': _('Aucun utilisateur n\'était dans le groupe limité.'),
                        'type': 'info',
                        'sticky': False,
                    }
                }
                
        except Exception as e:
            _logger.error(f"Erreur lors du retrait des utilisateurs limités: {str(e)}")
            raise UserError(_('Erreur lors du retrait: %s') % str(e))


def assign_limited_users_automatically():
    """Fonction pour assigner automatiquement les utilisateurs limités"""
    try:
        env = api.Environment(cr, uid, {})
        wizard = env['limited.user.assignment.wizard'].create({})
        wizard.action_assign_limited_users()
        _logger.info("Assignation automatique des utilisateurs limités terminée")
    except Exception as e:
        _logger.error(f"Erreur lors de l'assignation automatique: {str(e)}")


if __name__ == '__main__':
    # Code pour exécution directe (si nécessaire)
    pass 