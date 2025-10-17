#!/usr/bin/env python3
"""
Script pour corriger le comptage en regardant les produits agrandissement commandés
Module: agrandissement_photo
"""

import logging
from odoo import api, fields, models, _

_logger = logging.getLogger(__name__)


def fix_count_orders(env):
    """
    Corrige le comptage en regardant les produits agrandissement commandés
    """
    try:
        print("=== CORRECTION COMPTAGE PRODUITS COMMANDÉS ===")
        
        # 1. Trouver le design 13 (TESTI)
        design_13 = env['photo.design'].search([('id', '=', 13)], limit=1)
        if not design_13:
            print("❌ Design 13 non trouvé")
            return False
        
        print(f"Design trouvé: '{design_13.name}' (ID: {design_13.id})")
        
        # 2. Trouver tous les agrandissements utilisant ce design
        agrandissements = env['agrandissement'].search([
            ('design_id', '=', 13),
            ('active', '=', True)
        ])
        
        print(f"Agrandissements trouvés: {len(agrandissements)}")
        
        # 3. Analyser chaque agrandissement
        ordered_products = []
        for i, agrandissement in enumerate(agrandissements, 1):
            print(f"\n--- Agrandissement {i} ---")
            print(f"  Nom: {agrandissement.name}")
            print(f"  ID: {agrandissement.id}")
            print(f"  État: {agrandissement.state}")
            print(f"  Produit: {agrandissement.product_id.name if agrandissement.product_id else 'Aucun'}")
            
            # Vérifier si cet agrandissement a un produit
            if agrandissement.product_id:
                # Chercher les lignes de commande utilisant ce produit
                order_lines = env['sale.order.line'].search([
                    ('product_id', '=', agrandissement.product_id.id),
                    ('order_id.state', 'in', ['sale', 'done'])
                ])
                
                print(f"  Lignes de commande trouvées: {len(order_lines)}")
                
                for line in order_lines:
                    print(f"    - Commande: {line.order_id.name} (État: {line.order_id.state})")
                    print(f"      Quantité: {line.product_uom_qty}")
                    ordered_products.append({
                        'agrandissement': agrandissement,
                        'product': agrandissement.product_id,
                        'order_line': line,
                        'quantity': line.product_uom_qty
                    })
        
        # 4. Calculer le total des commandes
        total_orders = sum(item['quantity'] for item in ordered_products)
        print(f"\n=== RÉSULTAT ===")
        print(f"Total des commandes pour le design 13: {total_orders}")
        
        # 5. Mettre à jour le champ agrandissement_count
        design_13.write({'agrandissement_count': total_orders})
        design_13.invalidate_cache(['agrandissement_count'])
        
        print(f"Champ agrandissement_count mis à jour: {total_orders}")
        
        # 6. Vérifier la mise à jour
        new_count = design_13.agrandissement_count
        print(f"Vérification: {new_count}")
        
        print("=== CORRECTION TERMINÉE ===")
        return True
        
    except Exception as e:
        print(f"❌ ERREUR: {str(e)}")
        return False


def fix_all_designs_orders(env):
    """
    Corrige le comptage pour tous les designs
    """
    try:
        print("=== CORRECTION TOUS LES DESIGNS ===")
        
        designs = env['photo.design'].search([])
        updated_count = 0
        
        for design in designs:
            print(f"\nTraitement du design: {design.name} (ID: {design.id})")
            
            # Trouver tous les agrandissements de ce design
            agrandissements = env['agrandissement'].search([
                ('design_id', '=', design.id),
                ('active', '=', True)
            ])
            
            total_orders = 0
            
            # Pour chaque agrandissement, compter les commandes de son produit
            for agrandissement in agrandissements:
                if agrandissement.product_id:
                    # Chercher les lignes de commande utilisant ce produit
                    order_lines = env['sale.order.line'].search([
                        ('product_id', '=', agrandissement.product_id.id),
                        ('order_id.state', 'in', ['sale', 'done'])
                    ])
                    
                    # Ajouter les quantités commandées
                    for line in order_lines:
                        total_orders += line.product_uom_qty
            
            # Mettre à jour le champ
            design.write({'agrandissement_count': total_orders})
            design.invalidate_cache(['agrandissement_count'])
            
            print(f"  Commandes totales: {total_orders}")
            updated_count += 1
        
        print(f"\n✅ {updated_count} designs mis à jour")
        print("=== CORRECTION TERMINÉE ===")
        return True
        
    except Exception as e:
        print(f"❌ ERREUR: {str(e)}")
        return False


def test_order_counting(env):
    """
    Test du nouveau système de comptage
    """
    try:
        print("=== TEST NOUVEAU COMPTAGE ===")
        
        # Test pour le design 13
        design_13 = env['photo.design'].browse(13)
        if design_13.exists():
            print(f"Design 13: '{design_13.name}'")
            
            # Ancien comptage (agrandissements)
            old_count = env['agrandissement'].search_count([
                ('design_id', '=', 13),
                ('active', '=', True),
                '|',
                ('order_line_id', '!=', False),
                ('state', 'in', ['ordered', 'in_production', 'shipped'])
            ])
            
            # Nouveau comptage (produits commandés)
            agrandissements = env['agrandissement'].search([
                ('design_id', '=', 13),
                ('active', '=', True)
            ])
            
            new_count = 0
            for agrandissement in agrandissements:
                if agrandissement.product_id:
                    order_lines = env['sale.order.line'].search([
                        ('product_id', '=', agrandissement.product_id.id),
                        ('order_id.state', 'in', ['sale', 'done'])
                    ])
                    for line in order_lines:
                        new_count += line.product_uom_qty
            
            print(f"  Ancien comptage (agrandissements): {old_count}")
            print(f"  Nouveau comptage (produits commandés): {new_count}")
            print(f"  Champ agrandissement_count: {design_13.agrandissement_count}")
            
            if new_count != old_count:
                print("  ⚠️ Différence détectée - le nouveau comptage est plus précis!")
        
        print("=== TEST TERMINÉ ===")
        return True
        
    except Exception as e:
        print(f"❌ ERREUR: {str(e)}")
        return False


def run_fix_orders():
    """
    Fonction pour exécuter les corrections
    """
    print("Script de correction du comptage des commandes")
    print("Pour exécuter:")
    print("  fix_count_orders(env)")
    print("  fix_all_designs_orders(env)")
    print("  test_order_counting(env)")


if __name__ == '__main__':
    run_fix_orders() 