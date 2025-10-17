#!/usr/bin/env python3
"""
Script de nettoyage ultra-simple utilisant subprocess
"""

import subprocess
import sys
import os

def clean_with_psql():
    """Nettoie la base de données en utilisant psql via subprocess"""
    
    # Commande SQL à exécuter
    sql_commands = [
        "DELETE FROM agrandissement;",
        "DELETE FROM ir_model_data WHERE model = 'agrandissement';",
        "DELETE FROM ir_model_access WHERE model_id IN (SELECT id FROM ir_model WHERE model = 'agrandissement');",
        "DELETE FROM ir_model_data WHERE name LIKE 'view_agrandissement%';",
        "DELETE FROM ir_model_data WHERE name LIKE 'menu_agrandissement%';",
        "DELETE FROM ir_translation WHERE name LIKE 'agrandissement%';"
    ]
    
    print("🧹 Nettoyage de la base de données...")
    
    try:
        # Construire la commande psql
        psql_cmd = [
            'psql',
            '-h', 'localhost',
            '-p', '5432',
            '-U', 'odoo',
            '-d', 'zeeppict',
            '-c', '; '.join(sql_commands)
        ]
        
        # Exécuter la commande
        result = subprocess.run(psql_cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Nettoyage réussi !")
            print("📝 Vous pouvez maintenant redémarrer Odoo.")
        else:
            print(f"❌ Erreur: {result.stderr}")
            
    except FileNotFoundError:
        print("❌ psql non trouvé. Assurez-vous que PostgreSQL est installé et dans le PATH.")
        print("💡 Alternative: Utilisez pgAdmin pour exécuter le fichier clean.sql")
    except Exception as e:
        print(f"❌ Erreur: {e}")

if __name__ == "__main__":
    print("🧹 Script de nettoyage simple - Module Agrandissement Photo")
    print("=" * 60)
    
    # Demander confirmation
    response = input("⚠️  Continuer le nettoyage ? (y/N): ")
    if response.lower() != 'y':
        print("❌ Opération annulée")
        sys.exit(0)
    
    # Exécuter le nettoyage
    clean_with_psql() 