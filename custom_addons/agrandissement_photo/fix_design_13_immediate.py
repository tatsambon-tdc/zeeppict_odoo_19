#!/usr/bin/env python3
"""
Script de correction immédiate pour le design 13 (TESTI)
Module: agrandissement_photo
"""

import logging
from odoo import api, fields, models, _

_logger = logging.getLogger(__name__)


def fix_design_13_immediate(env):
    """
    Correction immédiate pour le design 13 (TESTI)
    """
    try:
        print("=== CORRECTION IMMÉDIATE DESIGN 13 (TESTI) ===")
        
        # 1. Trouver le design 13
        design_13 = env['photo.design'].search([('id', '=', 13)], limit=1)
        if not design_13:
            print("❌ Design 13 non trouvé")
            return False
        
        print(f"Design trouvé: '{design_13.name}' (ID: {design_13.id})")
        print(f"Ancien agrandissement_count: {design_13.agrandissement_count}")
        
        # 2. Rechercher tous les agrandissements utilisant ce design
        all_agrandissements = env['agrandissement'].search([
            ('design_id', '=', 13),
            ('active', '=', True)
        ])
        
        print(f"Total agrandissements trouvés: {len(all_agrandissements)}")
        
        # 3. Analyser chaque agrandissement
        ordered_count = 0
        for i, agrandissement in enumerate(all_agrandissements, 1):
            print(f"\nAgrandissement {i}:")
            print(f"  - Nom: {agrandissement.name}")
            print(f"  - État: {agrandissement.state}")
            print(f"  - Ligne de commande: {agrandissement.order_line_id.name if agrandissement.order_line_id else 'Aucune'}")
            
            # Vérifier si c'est un agrandissement commandé
            is_ordered = (
                agrandissement.order_line_id or 
                agrandissement.state in ['ordered', 'in_production', 'shipped']
            )
            
            if is_ordered:
                ordered_count += 1
                print(f"  - ✅ COMPTÉ comme commandé")
            else:
                print(f"  - ❌ NON compté (pas commandé)")
        
        print(f"\nAgrandissements commandés: {ordered_count}")
        
        # 4. Mettre à jour le champ
        design_13.write({'agrandissement_count': ordered_count})
        design_13.invalidate_cache(['agrandissement_count'])
        
        # 5. Vérifier la mise à jour
        new_count = design_13.agrandissement_count
        print(f"Nouveau agrandissement_count: {new_count}")
        
        if new_count == ordered_count:
            print("✅ Mise à jour réussie!")
        else:
            print("❌ Problème lors de la mise à jour")
        
        print("=== CORRECTION TERMINÉE ===")
        return True
        
    except Exception as e:
        print(f"❌ ERREUR: {str(e)}")
        return False


def force_update_all_designs(env):
    """
    Force la mise à jour de tous les designs
    """
    try:
        print("=== FORCE UPDATE TOUS LES DESIGNS ===")
        
        designs = env['photo.design'].search([])
        updated_count = 0
        
        for design in designs:
            # Compter les agrandissements commandés
            count = env['agrandissement'].search_count([
                ('design_id', '=', design.id),
                ('active', '=', True),
                '|',
                ('order_line_id', '!=', False),
                ('state', 'in', ['ordered', 'in_production', 'shipped'])
            ])
            
            # Mettre à jour le champ
            design.write({'agrandissement_count': count})
            design.invalidate_cache(['agrandissement_count'])
            
            print(f"Design '{design.name}' (ID: {design.id}): {count} agrandissements commandés")
            updated_count += 1
        
        print(f"✅ {updated_count} designs mis à jour")
        print("=== FORCE UPDATE TERMINÉ ===")
        return True
        
    except Exception as e:
        print(f"❌ ERREUR: {str(e)}")
        return False


def run_fix_immediate():
    """
    Fonction pour exécuter la correction immédiate
    """
    print("Script de correction immédiate pour le design 13 (TESTI)")
    print("Pour exécuter:")
    print("  fix_design_13_immediate(env)")
    print("  force_update_all_designs(env)")


if __name__ == '__main__':
    run_fix_immediate() 