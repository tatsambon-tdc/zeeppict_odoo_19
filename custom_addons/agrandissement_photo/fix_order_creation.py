#!/usr/bin/env python3
"""
Script pour diagnostiquer et corriger le problème de création de commandes
"""

import os
import sys

# Configuration Odoo
os.environ['ODOO_RC'] = 'odoo.conf'
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

def diagnose_order_creation():
    """Diagnostique le problème de création de commandes"""
    
    print("🔍 === DIAGNOSTIC CRÉATION DE COMMANDES ===")
    
    try:
        import odoo
        from odoo import api, SUPERUSER_ID
        from odoo.modules.registry import Registry
        
        # Initialiser Odoo
        odoo.cli.server.main()
        
        # Obtenir le registre
        registry = Registry('odoo18')
        env = api.Environment(registry.cr, SUPERUSER_ID, {})
        
        print("✅ Odoo initialisé avec succès")
        
        # 1. Vérifier les commandes existantes
        print("\n📊 === COMMANDES EXISTANTES ===")
        sale_orders = env['sale.order'].search([])
        print(f"Nombre total de commandes: {len(sale_orders)}")
        
        for order in sale_orders:
            print(f"  - {order.name}: {order.state} (Client: {order.partner_id.name})")
            print(f"    Lignes: {len(order.order_line)}")
            for line in order.order_line:
                print(f"      * {line.product_id.name} (Qty: {line.product_uom_qty})")
        
        # 2. Vérifier les produits agrandissement
        print("\n📦 === PRODUITS AGRANDISSEMENT ===")
        agrandissement_products = env['product.template'].search([
            ('is_agrandissement_product', '=', True)
        ])
        print(f"Produits agrandissement: {len(agrandissement_products)}")
        
        for product in agrandissement_products:
            print(f"  - {product.name} (ID: {product.id})")
            print(f"    Prix: {product.list_price}")
            print(f"    Design ID: {getattr(product, 'design_id', 'N/A')}")
        
        # 3. Vérifier les agrandissements
        print("\n🖼️ === AGRANDISSEMENTS ===")
        agrandissements = env['agrandissement'].search([])
        print(f"Agrandissements: {len(agrandissements)}")
        
        for agrandissement in agrandissements:
            print(f"  - {agrandissement.name} (État: {agrandissement.state})")
            print(f"    Design: {agrandissement.design_id.name}")
            print(f"    Produit: {agrandissement.product_id.name if agrandissement.product_id else 'Aucun'}")
            print(f"    Ligne commande: {agrandissement.order_line_id.name if agrandissement.order_line_id else 'Aucune'}")
        
        # 4. Vérifier les permissions
        print("\n🔐 === PERMISSIONS ===")
        user = env['res.users'].browse(SUPERUSER_ID)
        print(f"Utilisateur: {user.name}")
        
        groups = user.groups_id
        print(f"Groupes: {len(groups)}")
        for group in groups:
            print(f"  - {group.name}")
        
        # 5. Vérifier les règles d'accès
        print("\n📋 === RÈGLES D'ACCÈS SALE.ORDER ===")
        sale_order_model = env['ir.model'].search([('model', '=', 'sale.order')])
        if sale_order_model:
            access_rules = env['ir.rule'].search([
                ('model_id', '=', sale_order_model.id)
            ])
            print(f"Règles d'accès: {len(access_rules)}")
            for rule in access_rules:
                print(f"  - {rule.name}: {rule.domain_force or 'Aucun domaine'}")
        
        print("\n✅ === DIAGNOSTIC TERMINÉ ===")
        
    except Exception as e:
        print(f"❌ Erreur lors du diagnostic: {e}")
        import traceback
        traceback.print_exc()

def fix_order_creation():
    """Corrige le problème de création de commandes"""
    
    print("🔧 === CORRECTION CRÉATION DE COMMANDES ===")
    
    try:
        import odoo
        from odoo import api, SUPERUSER_ID
        from odoo.modules.registry import Registry
        
        # Initialiser Odoo
        odoo.cli.server.main()
        
        # Obtenir le registre
        registry = Registry('odoo18')
        env = api.Environment(registry.cr, SUPERUSER_ID, {})
        
        # 1. Créer une commande de test
        print("Création d'une commande de test...")
        
        # Trouver un client
        partner = env['res.partner'].search([], limit=1)
        if not partner:
            partner = env['res.partner'].create({
                'name': 'Client Test',
                'email': 'test@example.com'
            })
        
        # Trouver un produit
        product = env['product.template'].search([('sale_ok', '=', True)], limit=1)
        if not product:
            product = env['product.template'].create({
                'name': 'Produit Test',
                'sale_ok': True,
                'list_price': 10.0
            })
        
        # Créer la commande
        order = env['sale.order'].create({
            'partner_id': partner.id,
            'order_line': [(0, 0, {
                'product_id': product.id,
                'product_uom_qty': 1,
                'price_unit': product.list_price
            })]
        })
        
        print(f"✅ Commande créée: {order.name}")
        print(f"État: {order.state}")
        print(f"Client: {order.partner_id.name}")
        print(f"Lignes: {len(order.order_line)}")
        
        # 2. Confirmer la commande
        print("Confirmation de la commande...")
        order.action_confirm()
        print(f"✅ Commande confirmée: {order.state}")
        
        print("\n✅ === CORRECTION TERMINÉE ===")
        
    except Exception as e:
        print(f"❌ Erreur lors de la correction: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("Choisissez une action:")
    print("1. Diagnostiquer le problème")
    print("2. Corriger le problème")
    
    choice = input("Votre choix (1 ou 2): ").strip()
    
    if choice == "1":
        diagnose_order_creation()
    elif choice == "2":
        fix_order_creation()
    else:
        print("Choix invalide") 