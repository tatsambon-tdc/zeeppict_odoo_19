#!/usr/bin/env python3
"""
Script pour forcer la mise à jour du champ agrandissement_count
Module: agrandissement_photo
"""

import logging
from odoo import api, fields, models, _

_logger = logging.getLogger(__name__)


def force_update_agrandissement_count(env):
    """
    Force la mise à jour du champ agrandissement_count pour tous les designs
    """
    try:
        print("=== FORCE UPDATE AGRANDISSEMENT_COUNT ===")
        
        # 1. S'assurer que le champ existe
        env.cr.execute("""
            ALTER TABLE photo_design 
            ADD COLUMN IF NOT EXISTS agrandissement_count INTEGER DEFAULT 0
        """)
        print("Champ agrandissement_count vérifié")
        
        # 2. Mettre à jour tous les designs avec le bon comptage
        designs = env['photo.design'].search([])
        updated_count = 0
        
        for design in designs:
            # Compter tous les agrandissements utilisant ce design (peu importe qui les a créés)
            count = env['agrandissement'].search_count([
                ('design_id', '=', design.id),
                ('active', '=', True)
            ])
            
            # Mettre à jour le champ
            design.write({'agrandissement_count': count})
            updated_count += 1
            
            print(f"Design '{design.name}' (ID: {design.id}): {count} agrandissements")
        
        print(f"✅ {updated_count} designs mis à jour")
        
        # 3. Vérifier spécifiquement le design 13
        design_13 = env['photo.design'].search([('id', '=', 13)], limit=1)
        if design_13:
            agrandissements_13 = env['agrandissement'].search([
                ('design_id', '=', 13),
                ('active', '=', True)
            ])
            print(f"Design 13 '{design_13.name}': {len(agrandissements_13)} agrandissements trouvés")
            print(f"Champ agrandissement_count: {design_13.agrandissement_count}")
            
            # Afficher les détails des agrandissements
            for agrandissement in agrandissements_13:
                print(f"  - Agrandissement: {agrandissement.name} (ID: {agrandissement.id})")
                print(f"    Créé par: {agrandissement.creator.name if agrandissement.creator else 'N/A'}")
                print(f"    État: {agrandissement.state}")
                print(f"    Ligne de commande: {agrandissement.order_line_id.name if agrandissement.order_line_id else 'Aucune'}")
        else:
            print("⚠️ Design 13 non trouvé")
        
        # 4. Forcer le recalcul du champ calculé
        print("Forçage du recalcul des champs calculés...")
        for design in designs:
            design.invalidate_cache(['agrandissement_count'])
        
        print("=== FORCE UPDATE TERMINÉ ===")
        return True
        
    except Exception as e:
        print(f"ERREUR: {str(e)}")
        return False


def debug_agrandissement_count(env):
    """
    Debug du champ agrandissement_count
    """
    try:
        print("=== DEBUG AGRANDISSEMENT_COUNT ===")
        
        # Vérifier tous les designs
        designs = env['photo.design'].search([])
        print(f"Total designs: {len(designs)}")
        
        for design in designs:
            # Compter manuellement
            manual_count = env['agrandissement'].search_count([
                ('design_id', '=', design.id),
                ('active', '=', True)
            ])
            
            # Vérifier le champ
            field_count = design.agrandissement_count
            
            print(f"Design '{design.name}' (ID: {design.id}):")
            print(f"  - Comptage manuel: {manual_count}")
            print(f"  - Champ agrandissement_count: {field_count}")
            
            if manual_count != field_count:
                print(f"  ⚠️ INCOHÉRENCE DÉTECTÉE!")
        
        print("=== DEBUG TERMINÉ ===")
        return True
        
    except Exception as e:
        print(f"ERREUR: {str(e)}")
        return False


def run_force_update():
    """
    Fonction pour exécuter la mise à jour forcée
    """
    print("Script de mise à jour forcée du champ agrandissement_count")
    print("Pour exécuter:")
    print("  force_update_agrandissement_count(env)")
    print("  debug_agrandissement_count(env)")


if __name__ == '__main__':
    run_force_update() 