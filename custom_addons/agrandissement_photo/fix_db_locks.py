#!/usr/bin/env python3
"""
Script pour nettoyer les verrous de base de données et recréer la base
"""

import psycopg2
import sys
import subprocess
import os

# Configuration de la base de données
DB_CONFIG = {
    'host': 'localhost',
    'port': 5432,
    'user': 'odoo',
    'password': 'root'
}

def clean_database_connections():
    """Nettoie toutes les connexions à la base de données zeeppict"""
    try:
        print("🔧 Connexion à PostgreSQL...")
        conn = psycopg2.connect(**DB_CONFIG, database='postgres')
        cursor = conn.cursor()
        
        print("🧹 Nettoyage des connexions actives...")
        
        # Terminer toutes les connexions à la base zeeppict
        cursor.execute("""
            SELECT pg_terminate_backend(pid) 
            FROM pg_stat_activity 
            WHERE datname = 'zeeppict' 
            AND pid <> pg_backend_pid();
        """)
        
        terminated = cursor.fetchall()
        print(f"✅ {len(terminated)} connexions terminées")
        
        # Supprimer la base de données si elle existe
        cursor.execute("DROP DATABASE IF EXISTS zeeppict;")
        print("✅ Base de données zeeppict supprimée")
        
        # Valider les changements
        conn.commit()
        cursor.close()
        conn.close()
        
        print("🎉 Nettoyage terminé !")
        return True
        
    except psycopg2.Error as e:
        print(f"❌ Erreur PostgreSQL: {e}")
        return False
    except Exception as e:
        print(f"❌ Erreur inattendue: {e}")
        return False

def create_database():
    """Crée une nouvelle base de données zeeppict"""
    try:
        print("📝 Création de la nouvelle base de données...")
        
        # Chemin vers odoo-bin
        odoo_bin = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'odoo-bin'))
        
        # Créer la base de données
        result = subprocess.run([
            sys.executable, odoo_bin,
            '-d', 'zeeppict',
            '--stop-after-init',
            '--without-demo=all'
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Base de données créée avec succès !")
            return True
        else:
            print(f"❌ Erreur lors de la création: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return False

def install_module():
    """Installe le module Agrandissement Photo"""
    try:
        print("📦 Installation du module Agrandissement Photo...")
        
        # Chemin vers odoo-bin
        odoo_bin = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'odoo-bin'))
        
        # Installer le module
        result = subprocess.run([
            sys.executable, odoo_bin,
            '-d', 'zeeppict',
            '--stop-after-init',
            '--without-demo=all',
            '-i', 'agrandissement_photo'
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Module installé avec succès !")
            return True
        else:
            print(f"❌ Erreur lors de l'installation: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return False

if __name__ == "__main__":
    print("🔧 Script de réparation de base de données")
    print("=" * 50)
    
    # Demander confirmation
    response = input("⚠️  Ce script va supprimer et recréer la base de données. Continuer ? (y/N): ")
    if response.lower() != 'y':
        print("❌ Opération annulée")
        sys.exit(0)
    
    # Étape 1: Nettoyer les connexions
    if not clean_database_connections():
        sys.exit(1)
    
    # Étape 2: Créer la base de données
    if not create_database():
        sys.exit(1)
    
    # Étape 3: Installer le module
    if not install_module():
        sys.exit(1)
    
    print("🎉 Toutes les opérations terminées avec succès !")
    print("📝 Vous pouvez maintenant démarrer Odoo normalement.") 