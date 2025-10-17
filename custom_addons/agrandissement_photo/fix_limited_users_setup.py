#!/usr/bin/env python3
"""
Script de correction pour les utilisateurs limités
Module: agrandissement_photo
"""

import logging
from odoo import api, fields, models, _
from odoo.exceptions import UserError

_logger = logging.getLogger(__name__)


def fix_limited_users_setup(env):
    """
    Fonction pour corriger la configuration des utilisateurs limités
    """
    try:
        # 1. Vérifier que le groupe d'utilisateurs limités existe
        limited_group = env.ref('agrandissement_photo.group_agrandissement_photo_limited_user', raise_if_not_found=False)
        if not limited_group:
            _logger.error("Groupe d'utilisateurs limités non trouvé")
            return False
        
        # 2. Vérifier que le champ agrandissement_count existe sur le modèle photo.design
        design_model = env['photo.design']
        if not hasattr(design_model, 'agrandissement_count'):
            _logger.error("Champ agrandissement_count non trouvé sur le modèle photo.design")
            return False
        
        # 3. Mettre à jour le champ agrandissement_count pour tous les designs existants
        designs = design_model.search([])
        for design in designs:
            # Calculer le nombre d'agrandissements utilisant ce design
            agrandissement_count = env['agrandissement'].search_count([
                ('design_id', '=', design.id),
                ('active', '=', True)
            ])
            design.write({'agrandissement_count': agrandissement_count})
        
        _logger.info(f"Champ agrandissement_count mis à jour pour {len(designs)} designs")
        
        # 4. Assigner automatiquement le groupe limité aux utilisateurs sans droits spéciaux
        user_group = env.ref('agrandissement_photo.group_agrandissement_photo_user', raise_if_not_found=False)
        manager_group = env.ref('agrandissement_photo.group_agrandissement_photo_manager', raise_if_not_found=False)
        
        # Trouver tous les utilisateurs actifs
        all_users = env['res.users'].search([('active', '=', True)])
        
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
        
        # 5. Vérifier que le modèle wizard existe
        wizard_model = env['limited.user.assignment.wizard']
        _logger.info("Modèle wizard d'assignation trouvé")
        
        return True
        
    except Exception as e:
        _logger.error(f"Erreur lors de la correction: {str(e)}")
        return False


def run_fix_script():
    """
    Fonction pour exécuter le script de correction
    """
    try:
        # Créer un environnement Odoo
        import odoo
        odoo.cli.main(['shell', '-d', 'your_database_name'])
        
        # Dans le shell Odoo, exécuter:
        # from odoo import api, fields, models
        # env = api.Environment(cr, uid, {})
        # from agrandissement_photo.fix_limited_users_setup import fix_limited_users_setup
        # fix_limited_users_setup(env)
        
        print("Script de correction prêt à être exécuté")
        
    except Exception as e:
        print(f"Erreur lors de l'exécution du script: {str(e)}")


if __name__ == '__main__':
    run_fix_script() 