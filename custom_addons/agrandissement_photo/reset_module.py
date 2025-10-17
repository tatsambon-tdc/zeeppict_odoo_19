#!/usr/bin/env python3
"""
Script simple pour réinitialiser le module Agrandissement Photo
"""

import subprocess
import sys
import os

def reset_module():
    """Réinitialise le module en utilisant la ligne de commande Odoo"""
    
    # Chemin vers odoo-bin
    odoo_bin = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'odoo-bin'))
    
    print("🔧 Réinitialisation du module Agrandissement Photo...")
    print("=" * 50)
    
    try:
        # 1. Désinstaller le module
        print("📤 Désinstallation du module...")
        subprocess.run([
            sys.executable, odoo_bin,
            '-d', 'zeeppict',
            '--stop-after-init',
            '--without-demo=all',
            '-i', 'agrandissement_photo'
        ], check=True)
        
        print("✅ Module désinstallé avec succès")
        
        # 2. Réinstaller le module
        print("📥 Réinstallation du module...")
        subprocess.run([
            sys.executable, odoo_bin,
            '-d', 'zeeppict',
            '--stop-after-init',
            '--without-demo=all',
            '-i', 'agrandissement_photo'
        ], check=True)
        
        print("✅ Module réinstallé avec succès")
        print("🎉 Réinitialisation terminée !")
        print("📝 Vous pouvez maintenant redémarrer Odoo normalement.")
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Erreur lors de l'exécution: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Erreur inattendue: {e}")
        sys.exit(1)

if __name__ == "__main__":
    # Demander confirmation
    response = input("⚠️  Ce script va réinitialiser complètement le module. Continuer ? (y/N): ")
    if response.lower() != 'y':
        print("❌ Opération annulée")
        sys.exit(0)
    
    # Exécuter la réinitialisation
    reset_module() 