#!/usr/bin/env python3
"""
Script de debug pour le design 13 (TESTI)
Module: agrandissement_photo
"""

import logging
from odoo import api, fields, models, _

_logger = logging.getLogger(__name__)


def debug_design_13(env):
    """
    Debug spécifique pour le design 13 (TESTI)
    """
    try:
        print("=== DEBUG DESIGN 13 (TESTI) ===")
        
        # 1. Trouver le design 13
        design_13 = env['photo.design'].search([('id', '=', 13)], limit=1)
        if not design_13:
            print("❌ Design 13 non trouvé")
            return False
        
        print(f"Design trouvé: '{design_13.name}' (ID: {design_13.id})")
        print(f"Créé par: {design_13.creator.name if design_13.creator else 'N/A'}")
        print(f"Date de création: {design_13.create_date}")
        
        # 2. Vérifier le champ agrandissement_count
        print(f"\nChamp agrandissement_count: {design_13.agrandissement_count}")
        
        # 3. Rechercher tous les agrandissements utilisant ce design
        all_agrandissements = env['agrandissement'].search([
            ('design_id', '=', 13),
            ('active', '=', True)
        ])
        
        print(f"\nTotal agrandissements utilisant ce design: {len(all_agrandissements)}")
        
        # 4. Analyser chaque agrandissement
        for i, agrandissement in enumerate(all_agrandissements, 1):
            print(f"\n--- Agrandissement {i} ---")
            print(f"  Nom: {agrandissement.name}")
            print(f"  ID: {agrandissement.id}")
            print(f"  État: {agrandissement.state}")
            print(f"  Créé par: {agrandissement.creator.name if agrandissement.creator else 'N/A'}")
            print(f"  Ligne de commande: {agrandissement.order_line_id.name if agrandissement.order_line_id else 'Aucune'}")
            print(f"  Commande: {agrandissement.order_line_id.order_id.name if agrandissement.order_line_id and agrandissement.order_line_id.order_id else 'Aucune'}")
            
            # Vérifier si cet agrandissement devrait être compté
            should_be_counted = (
                agrandissement.order_line_id or 
                agrandissement.state in ['ordered', 'in_production', 'shipped']
            )
            print(f"  Devrait être compté: {'✅ OUI' if should_be_counted else '❌ NON'}")
        
        # 5. Compter manuellement les agrandissements commandés
        ordered_agrandissements = env['agrandissement'].search([
            ('design_id', '=', 13),
            ('active', '=', True),
            '|',
            ('order_line_id', '!=', False),
            ('state', 'in', ['ordered', 'in_production', 'shipped'])
        ])
        
        print(f"\nAgrandissements commandés (comptage manuel): {len(ordered_agrandissements)}")
        
        # 6. Vérifier la différence
        difference = len(ordered_agrandissements) - design_13.agrandissement_count
        if difference != 0:
            print(f"⚠️ INCOHÉRENCE DÉTECTÉE: Différence de {difference}")
        else:
            print("✅ Comptage cohérent")
        
        # 7. Forcer la mise à jour du champ
        print(f"\n--- MISE À JOUR DU CHAMP ---")
        old_count = design_13.agrandissement_count
        design_13.write({'agrandissement_count': len(ordered_agrandissements)})
        design_13.invalidate_cache(['agrandissement_count'])
        new_count = design_13.agrandissement_count
        
        print(f"Ancien count: {old_count}")
        print(f"Nouveau count: {new_count}")
        print(f"Mis à jour: {'✅ OUI' if new_count != old_count else '❌ NON'}")
        
        print("\n=== DEBUG TERMINÉ ===")
        return True
        
    except Exception as e:
        print(f"❌ ERREUR: {str(e)}")
        return False


def force_update_design_13(env):
    """
    Force la mise à jour du design 13
    """
    try:
        print("=== FORCE UPDATE DESIGN 13 ===")
        
        design_13 = env['photo.design'].search([('id', '=', 13)], limit=1)
        if not design_13:
            print("❌ Design 13 non trouvé")
            return False
        
        # Compter les agrandissements commandés
        count = env['agrandissement'].search_count([
            ('design_id', '=', 13),
            ('active', '=', True),
            '|',
            ('order_line_id', '!=', False),
            ('state', 'in', ['ordered', 'in_production', 'shipped'])
        ])
        
        # Mettre à jour le champ
        design_13.write({'agrandissement_count': count})
        design_13.invalidate_cache(['agrandissement_count'])
        
        print(f"Design 13 '{design_13.name}' mis à jour: {count} agrandissements commandés")
        print("=== FORCE UPDATE TERMINÉ ===")
        return True
        
    except Exception as e:
        print(f"❌ ERREUR: {str(e)}")
        return False


def run_debug():
    """
    Fonction pour exécuter le debug
    """
    print("Script de debug pour le design 13 (TESTI)")
    print("Pour exécuter:")
    print("  debug_design_13(env)")
    print("  force_update_design_13(env)")


if __name__ == '__main__':
    run_debug() 