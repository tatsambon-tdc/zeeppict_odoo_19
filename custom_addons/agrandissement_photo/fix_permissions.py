#!/usr/bin/env python3
"""
Script pour corriger les permissions utilisateur
"""

import sys
import os

# Ajouter le chemin Odoo
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

try:
    import odoo
    from odoo import api, SUPERUSER_ID
    from odoo.modules.registry import Registry
except ImportError as e:
    print(f"❌ Erreur import Odoo: {e}")
    sys.exit(1)

def fix_user_permissions():
    """Corrige les permissions de l'utilisateur"""
    
    try:
        # Initialiser Odoo avec les arguments
        import sys
        sys.argv = ['odoo', '--database=odoo18', '--stop-after-init']
        odoo.cli.server.main()
        
        # Obtenir le registre
        registry = Registry('odoo18')
        env = api.Environment(registry.cr, SUPERUSER_ID, {})
        
        print("🔧 === CORRECTION DES PERMISSIONS ===")
        
        # Récupérer l'utilisateur admin
        admin_user = env['res.users'].browse(SUPERUSER_ID)
        print(f"👤 Utilisateur admin: {admin_user.name} (ID: {admin_user.id})")
        
        # Groupes nécessaires pour les ventes
        required_groups = [
            'sales_team.group_sale_salesman',  # Sales/User
            'sales_team.group_sale_manager',   # Sales/Administrator
            'account.group_account_invoice',   # Invoicing/Invoicing
            'stock.group_stock_user',          # Inventory/User
        ]
        
        print(f"\n📋 Groupes requis:")
        for group_name in required_groups:
            group = env.ref(group_name, raise_if_not_found=False)
            if group:
                print(f"   ✅ {group.name} ({group_name})")
            else:
                print(f"   ❌ Groupe non trouvé: {group_name}")
        
        # Vérifier les groupes actuels de l'admin
        print(f"\n👤 Groupes actuels de l'admin:")
        for group in admin_user.groups_id:
            print(f"   - {group.name} ({group.xml_id})")
        
        # Ajouter les groupes manquants
        print(f"\n🔧 Ajout des groupes manquants...")
        for group_name in required_groups:
            group = env.ref(group_name, raise_if_not_found=False)
            if group and group not in admin_user.groups_id:
                admin_user.write({'groups_id': [(4, group.id)]})
                print(f"   ✅ Ajouté: {group.name}")
            elif group:
                print(f"   ℹ️  Déjà présent: {group.name}")
            else:
                print(f"   ⚠️  Groupe non trouvé: {group_name}")
        
        # Vérifier les permissions sur sale.order
        print(f"\n🔍 Vérification des permissions sale.order...")
        sale_order_model = env['ir.model'].search([('model', '=', 'sale.order')])
        if sale_order_model:
            print(f"   ✅ Modèle sale.order trouvé (ID: {sale_order_model.id})")
            
            # Vérifier les règles d'accès
            access_rules = env['ir.rule'].search([
                ('model_id', '=', sale_order_model.id)
            ])
            print(f"   📋 {len(access_rules)} règles d'accès trouvées")
            
            for rule in access_rules:
                print(f"      - {rule.name}: {rule.domain_force or 'Aucun domaine'}")
        else:
            print(f"   ❌ Modèle sale.order non trouvé")
        
        # Vérifier les droits d'accès
        print(f"\n🔍 Test des droits d'accès...")
        try:
            sale_orders = env['sale.order'].search([])
            print(f"   ✅ Accès aux commandes de vente: {len(sale_orders)} commandes trouvées")
        except Exception as e:
            print(f"   ❌ Erreur accès commandes: {e}")
        
        print(f"\n✅ === CORRECTION TERMINÉE ===")
        
    except Exception as e:
        print(f"❌ Erreur lors de la correction: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    fix_user_permissions() 