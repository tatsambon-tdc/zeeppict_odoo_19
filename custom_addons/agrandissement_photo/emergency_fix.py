#!/usr/bin/env python3
"""
Script de correction d'urgence pour les utilisateurs limités
Module: agrandissement_photo
"""

import logging
from odoo import api, fields, models, _

_logger = logging.getLogger(__name__)


def emergency_fix_limited_users(env):
    """
    Correction d'urgence pour les utilisateurs limités
    """
    try:
        print("=== DÉBUT DE LA CORRECTION D'URGENCE ===")
        
        # 1. Vérifier et créer le groupe d'utilisateurs limités s'il n'existe pas
        limited_group = env.ref('agrandissement_photo.group_agrandissement_photo_limited_user', raise_if_not_found=False)
        if not limited_group:
            print("Création du groupe d'utilisateurs limités...")
            limited_group = env['res.groups'].create({
                'name': 'Utilisateur Limitée Agrandissement Photo',
                'category_id': env.ref('base.module_category_hidden').id,
                'implied_ids': [(4, env.ref('base.group_user').id)],
                'comment': 'Utilisateurs pouvant seulement voir les statistiques de leurs designs sans accès aux agrandissements'
            })
            print(f"Groupe créé avec l'ID: {limited_group.id}")
        else:
            print(f"Groupe d'utilisateurs limités trouvé: {limited_group.id}")
        
        # 2. Vérifier que le champ agrandissement_count existe
        design_model = env['photo.design']
        if not hasattr(design_model, 'agrandissement_count'):
            print("Ajout du champ agrandissement_count...")
            # Ajouter le champ manuellement via SQL
            env.cr.execute("""
                ALTER TABLE photo_design 
                ADD COLUMN IF NOT EXISTS agrandissement_count INTEGER DEFAULT 0
            """)
            print("Champ agrandissement_count ajouté")
        
        # 3. Mettre à jour le champ agrandissement_count
        print("Mise à jour du champ agrandissement_count...")
        designs = design_model.search([])
        for design in designs:
            count = env['agrandissement'].search_count([
                ('design_id', '=', design.id),
                ('active', '=', True)
            ])
            design.write({'agrandissement_count': count})
        print(f"Champ agrandissement_count mis à jour pour {len(designs)} designs")
        
        # 4. Assigner le groupe limité aux utilisateurs sans droits spéciaux
        print("Assignation des utilisateurs limités...")
        user_group = env.ref('agrandissement_photo.group_agrandissement_photo_user', raise_if_not_found=False)
        manager_group = env.ref('agrandissement_photo.group_agrandissement_photo_manager', raise_if_not_found=False)
        
        all_users = env['res.users'].search([('active', '=', True)])
        users_to_assign = []
        
        for user in all_users:
            has_special_rights = False
            if user_group and user in user_group.users:
                has_special_rights = True
            if manager_group and user in manager_group.users:
                has_special_rights = True
            
            if not has_special_rights and user not in limited_group.users:
                users_to_assign.append(user)
        
        if users_to_assign:
            limited_group.users = [(4, user.id) for user in users_to_assign]
            print(f"{len(users_to_assign)} utilisateurs assignés au groupe limité")
        else:
            print("Aucun utilisateur à assigner")
        
        # 5. Créer les permissions du wizard si nécessaire
        print("Vérification des permissions du wizard...")
        try:
            wizard_model = env['limited.user.assignment.wizard']
            manager_group = env.ref('agrandissement_photo.group_agrandissement_photo_manager', raise_if_not_found=False)
            
            if manager_group:
                existing_access = env['ir.model.access'].search([
                    ('name', '=', 'limited.user.assignment.wizard.manager'),
                    ('model_id.model', '=', 'limited.user.assignment.wizard'),
                    ('group_id', '=', manager_group.id)
                ])
                
                if not existing_access:
                    env['ir.model.access'].create({
                        'name': 'limited.user.assignment.wizard.manager',
                        'model_id': env['ir.model'].search([('model', '=', 'limited.user.assignment.wizard')]).id,
                        'group_id': manager_group.id,
                        'perm_read': True,
                        'perm_write': True,
                        'perm_create': True,
                        'perm_unlink': True,
                    })
                    print("Permissions du wizard créées")
                else:
                    print("Permissions du wizard déjà existantes")
        except Exception as e:
            print(f"Erreur lors de la création des permissions du wizard: {str(e)}")
        
        print("=== CORRECTION D'URGENCE TERMINÉE ===")
        return True
        
    except Exception as e:
        print(f"ERREUR LORS DE LA CORRECTION: {str(e)}")
        return False


def run_emergency_fix():
    """
    Fonction pour exécuter la correction d'urgence
    """
    print("Script de correction d'urgence pour les utilisateurs limités")
    print("Pour exécuter: emergency_fix_limited_users(env)")


if __name__ == '__main__':
    run_emergency_fix() 