#!/usr/bin/env python3
"""
Script de post-installation pour ajouter les permissions du wizard
Module: agrandissement_photo
"""

import logging
from odoo import api, fields, models, _

_logger = logging.getLogger(__name__)


def add_wizard_access_rights(env):
    """
    Ajoute les permissions d'accès pour le wizard d'assignation des utilisateurs limités
    """
    try:
        # Vérifier que le modèle wizard existe
        wizard_model = env['limited.user.assignment.wizard']
        manager_group = env.ref('agrandissement_photo.group_agrandissement_photo_manager', raise_if_not_found=False)
        
        if not manager_group:
            _logger.error("Groupe manager non trouvé")
            return False
        
        # Vérifier si l'accès existe déjà
        existing_access = env['ir.model.access'].search([
            ('name', '=', 'limited.user.assignment.wizard.manager'),
            ('model_id.model', '=', 'limited.user.assignment.wizard'),
            ('group_id', '=', manager_group.id)
        ])
        
        if existing_access:
            _logger.info("Permissions du wizard déjà existantes")
            return True
        
        # Créer l'accès
        env['ir.model.access'].create({
            'name': 'limited.user.assignment.wizard.manager',
            'model_id': wizard_model._name,
            'group_id': manager_group.id,
            'perm_read': True,
            'perm_write': True,
            'perm_create': True,
            'perm_unlink': True,
        })
        
        _logger.info("Permissions du wizard créées avec succès")
        return True
        
    except Exception as e:
        _logger.error(f"Erreur lors de la création des permissions du wizard: {str(e)}")
        return False


def run_post_install():
    """
    Fonction pour exécuter le script de post-installation
    """
    try:
        # Cette fonction sera appelée après l'installation du module
        print("Script de post-installation pour les permissions du wizard")
        print("Exécutez manuellement: add_wizard_access_rights(env)")
        
    except Exception as e:
        print(f"Erreur lors de l'exécution du script: {str(e)}")


if __name__ == '__main__':
    run_post_install() 