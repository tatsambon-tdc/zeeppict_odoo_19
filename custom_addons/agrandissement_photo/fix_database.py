#!/usr/bin/env python3
"""
Script de correction de la base de données via l'API Odoo
"""

import os
import sys

# Ajouter le chemin d'Odoo au PYTHONPATH
odoo_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, odoo_path)

def fix_database():
    """Corrige la base de données via l'API Odoo"""
    try:
        import odoo
        from odoo import api, SUPERUSER_ID
        from odoo.modules.registry import Registry
        
        print("🔧 Initialisation d'Odoo...")
        
        # Initialiser Odoo
        odoo.cli.server.main()
        
        # Obtenir le registre
        registry = Registry('zeeppict')
        
        with api.Environment.manage():
            with registry.cursor() as cr:
                env = api.Environment(cr, SUPERUSER_ID, {})
                
                print("🧹 Nettoyage des données corrompues...")
                
                # 1. Supprimer les enregistrements du modèle agrandissement
                agrandissement_model = env['agrandissement']
                count = agrandissement_model.search_count([])
                if count > 0:
                    agrandissement_model.search([]).unlink()
                    print(f"✅ {count} enregistrements supprimés de la table agrandissement")
                
                # 2. Nettoyer les métadonnées
                model_data = env['ir.model.data'].search([('model', '=', 'agrandissement')])
                if model_data:
                    model_data.unlink()
                    print("✅ Métadonnées nettoyées")
                
                # 3. Valider les changements
                cr.commit()
                print("✅ Changements validés")
                
        print("🎉 Correction terminée avec succès !")
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        sys.exit(1)

if __name__ == "__main__":
    print("🔧 Script de correction - Module Agrandissement Photo")
    print("=" * 50)
    
    # Demander confirmation
    response = input("⚠️  Ce script va supprimer toutes les données du module. Continuer ? (y/N): ")
    if response.lower() != 'y':
        print("❌ Opération annulée")
        sys.exit(0)
    
    # Exécuter la correction
    fix_database() 