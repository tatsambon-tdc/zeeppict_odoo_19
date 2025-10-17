#!/usr/bin/env python3
"""
Script sécurisé pour corriger le comptage en regardant les produits agrandissement commandés
Module: agrandissement_photo
"""

import logging
from odoo import api, fields, models, _

_logger = logging.getLogger(__name__)


def fix_count_orders_safe(env):
    """
    Corrige le comptage en regardant les produits agrandissement commandés (version sécurisée)
    """
    try:
        print("=== CORRECTION COMPTAGE PRODUITS COMMANDES (SECURISEE) ===")
        
        # 1. Trouver le design 13 (TESTI)
        design_13 = env['photo.design'].search([('id', '=', 13)], limit=1)
        if not design_13:
            print("Design 13 non trouve")
            return False
        
        print(f"Design trouve: '{design_13.name}' (ID: {design_13.id})")
        
        # 2. Trouver tous les agrandissements utilisant ce design
        agrandissements = env['agrandissement'].search([
            ('design_id', '=', 13),
            ('active', '=', True)
        ])
        
        print(f"Agrandissements trouves: {len(agrandissements)}")
        
        # 3. Analyser chaque agrandissement
        ordered_products = []
        for i, agrandissement in enumerate(agrandissements, 1):
            print(f"\n--- Agrandissement {i} ---")
            print(f"  Nom: {agrandissement.name}")
            print(f"  ID: {agrandissement.id}")
            print(f"  Etat: {agrandissement.state}")
            print(f"  Produit: {agrandissement.product_id.name if agrandissement.product_id else 'Aucun'}")
            
            # Vérifier si cet agrandissement a un produit
            if agrandissement.product_id:
                # Chercher les lignes de commande utilisant ce produit
                order_lines = env['sale.order.line'].search([
                    ('product_id', '=', agrandissement.product_id.id),
                    ('order_id.state', 'in', ['sale', 'done'])
                ])
                
                print(f"  Lignes de commande trouvees: {len(order_lines)}")
                
                for line in order_lines:
                    print(f"    - Commande: {line.order_id.name} (Etat: {line.order_id.state})")
                    print(f"      Quantite: {line.product_uom_qty}")
                    ordered_products.append({
                        'agrandissement': agrandissement,
                        'product': agrandissement.product_id,
                        'order_line': line,
                        'quantity': line.product_uom_qty
                    })
        
        # 4. Calculer le total des commandes
        total_orders = sum(item['quantity'] for item in ordered_products)
        print(f"\n=== RESULTAT ===")
        print(f"Total des commandes pour le design 13: {total_orders}")
        
        # 5. Mettre à jour le champ agrandissement_count avec gestion de transaction
        try:
            # Commencer une nouvelle transaction
            env.cr.execute("SAVEPOINT fix_count_orders")
            
            # Mettre à jour le champ
            design_13.write({'agrandissement_count': total_orders})
            design_13.invalidate_cache(['agrandissement_count'])
            
            # Valider la transaction
            env.cr.execute("RELEASE SAVEPOINT fix_count_orders")
            
            print(f"Champ agrandissement_count mis a jour: {total_orders}")
            
            # 6. Vérifier la mise à jour
            new_count = design_13.agrandissement_count
            print(f"Verification: {new_count}")
            
        except Exception as e:
            # Annuler la transaction en cas d'erreur
            env.cr.execute("ROLLBACK TO SAVEPOINT fix_count_orders")
            print(f"Erreur lors de la mise a jour: {str(e)}")
            return False
        
        print("=== CORRECTION TERMINEE ===")
        return True
        
    except Exception as e:
        print(f"ERREUR: {str(e)}")
        return False


def fix_all_designs_orders_safe(env):
    """
    Corrige le comptage pour tous les designs (version sécurisée)
    """
    try:
        print("=== CORRECTION TOUS LES DESIGNS (SECURISEE) ===")
        
        designs = env['photo.design'].search([])
        updated_count = 0
        
        for design in designs:
            print(f"\nTraitement du design: {design.name} (ID: {design.id})")
            
            try:
                # Commencer une nouvelle transaction pour chaque design
                env.cr.execute("SAVEPOINT fix_design_orders")
                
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
                
                # Valider la transaction
                env.cr.execute("RELEASE SAVEPOINT fix_design_orders")
                
                print(f"  Commandes totales: {total_orders}")
                updated_count += 1
                
            except Exception as e:
                # Annuler la transaction en cas d'erreur
                env.cr.execute("ROLLBACK TO SAVEPOINT fix_design_orders")
                print(f"  Erreur pour le design {design.name}: {str(e)}")
                continue
        
        print(f"\n{updated_count} designs mis a jour")
        print("=== CORRECTION TERMINEE ===")
        return True
        
    except Exception as e:
        print(f"ERREUR: {str(e)}")
        return False


def test_order_counting_safe(env):
    """
    Test du nouveau système de comptage (version sécurisée)
    """
    try:
        print("=== TEST NOUVEAU COMPTAGE (SECURISE) ===")
        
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
            print(f"  Nouveau comptage (produits commandes): {new_count}")
            print(f"  Champ agrandissement_count: {design_13.agrandissement_count}")
            
            if new_count != old_count:
                print("  Difference detectee - le nouveau comptage est plus precis!")
        
        print("=== TEST TERMINE ===")
        return True
        
    except Exception as e:
        print(f"ERREUR: {str(e)}")
        return False


def simple_fix_design_13(env):
    """
    Correction simple et directe pour le design 13
    """
    try:
        print("=== CORRECTION SIMPLE DESIGN 13 ===")
        
        # Trouver le design 13
        design_13 = env['photo.design'].browse(13)
        if not design_13.exists():
            print("Design 13 non trouve")
            return False
        
        print(f"Design: {design_13.name}")
        
        # Compter les produits commandés
        agrandissements = env['agrandissement'].search([
            ('design_id', '=', 13),
            ('active', '=', True)
        ])
        
        total_orders = 0
        for agrandissement in agrandissements:
            if agrandissement.product_id:
                order_lines = env['sale.order.line'].search([
                    ('product_id', '=', agrandissement.product_id.id),
                    ('order_id.state', 'in', ['sale', 'done'])
                ])
                for line in order_lines:
                    total_orders += line.product_uom_qty
        
        print(f"Commandes trouvees: {total_orders}")
        
        # Mise a jour directe
        design_13.agrandissement_count = total_orders
        
        print(f"Champ mis a jour: {design_13.agrandissement_count}")
        print("=== CORRECTION TERMINEE ===")
        
        return True
        
    except Exception as e:
        print(f"ERREUR: {str(e)}")
        return False


def run_fix_orders_safe():
    """
    Fonction pour exécuter les corrections sécurisées
    """
    print("Script de correction sécurisé du comptage des commandes")
    print("Pour exécuter:")
    print("  test_order_counting_safe(env)")
    print("  simple_fix_design_13(env)")
    print("  fix_count_orders_safe(env)")
    print("  fix_all_designs_orders_safe(env)")


if __name__ == '__main__':
    run_fix_orders_safe() 