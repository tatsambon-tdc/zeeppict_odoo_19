#!/usr/bin/env python3
"""
Script simple pour corriger les permissions utilisateur
"""

import os
import sys

# Configuration Odoo
os.environ['ODOO_RC'] = 'odoo.conf'
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

def fix_permissions():
    """Corrige les permissions via l'interface Odoo"""
    
    print("🔧 === CORRECTION DES PERMISSIONS ===")
    print("📋 Instructions manuelles:")
    print()
    print("1. Connectez-vous à Odoo en tant qu'administrateur")
    print("2. Allez dans: Paramètres > Utilisateurs et entreprises > Utilisateurs")
    print("3. Sélectionnez votre utilisateur")
    print("4. Dans l'onglet 'Accès aux droits', ajoutez ces groupes:")
    print("   ✅ Sales/User")
    print("   ✅ Sales/Administrator") 
    print("   ✅ Invoicing/Invoicing")
    print("   ✅ Inventory/User")
    print()
    print("5. Sauvegardez et reconnectez-vous")
    print()
    print("🔧 === SOLUTION ALTERNATIVE ===")
    print("Ou exécutez cette commande SQL dans la base de données:")
    print()
    print("UPDATE res_users SET groups_id = array_append(groups_id, 1) WHERE id = 1;")
    print("-- (Remplacez '1' par l'ID de votre utilisateur)")
    print()
    print("✅ === FIN ===")

if __name__ == "__main__":
    fix_permissions() 