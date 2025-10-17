#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Migration pour ajouter le champ 'description' au modèle photo.design
"""

import logging
from odoo import api, SUPERUSER_ID

_logger = logging.getLogger(__name__)

def migrate(cr, version):
    """Ajouter le champ description à la table photo_design"""
    
    try:
        # Vérifier si la colonne existe déjà
        cr.execute("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name = 'photo_design' 
            AND column_name = 'description'
        """)
        
        column_exists = cr.fetchone()
        
        if not column_exists:
            # Ajouter la colonne description
            cr.execute("""
                ALTER TABLE photo_design 
                ADD COLUMN description TEXT
            """)
            
            _logger.info("✅ Colonne 'description' ajoutée à la table photo_design")
        else:
            _logger.info("ℹ️ Colonne 'description' existe déjà dans la table photo_design")
            
    except Exception as e:
        _logger.error(f"❌ Erreur lors de l'ajout de la colonne description: {str(e)}")
        raise

def rollback(cr, version):
    """Supprimer le champ description (rollback)"""
    
    try:
        # Vérifier si la colonne existe
        cr.execute("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name = 'photo_design' 
            AND column_name = 'description'
        """)
        
        column_exists = cr.fetchone()
        
        if column_exists:
            # Supprimer la colonne description
            cr.execute("""
                ALTER TABLE photo_design 
                DROP COLUMN description
            """)
            
            _logger.info("✅ Colonne 'description' supprimée de la table photo_design")
        else:
            _logger.info("ℹ️ Colonne 'description' n'existe pas dans la table photo_design")
            
    except Exception as e:
        _logger.error(f"❌ Erreur lors de la suppression de la colonne description: {str(e)}")
        raise
