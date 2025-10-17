#!/usr/bin/env python3
"""
Script de nettoyage pour corriger la base de données corrompue
du module Agrandissement Photo
"""

import psycopg2
import sys
import os

# Configuration de la base de données
DB_CONFIG = {
    'host': 'localhost',
    'port': 5432,
    'database': 'zeeppict',
    'user': 'odoo',
    'password': 'root'
}

def clean_database():
    """Nettoie la base de données des données corrompues"""
    try:
        # Connexion à la base de données
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        print("🔧 Nettoyage de la base de données...")
        
        # 1. Supprimer les données de la table agrandissement
        cursor.execute("DELETE FROM agrandissement;")
        print("✅ Données supprimées de la table agrandissement")
        
        # 2. Supprimer les métadonnées du modèle
        cursor.execute("DELETE FROM ir_model_data WHERE model = 'agrandissement';")
        print("✅ Métadonnées du modèle supprimées")
        
        # 3. Supprimer les données de sécurité corrompues
        cursor.execute("DELETE FROM ir_model_access WHERE model_id IN (SELECT id FROM ir_model WHERE model = 'agrandissement');")
        print("✅ Données de sécurité supprimées")
        
        # 4. Valider les changements
        conn.commit()
        print("✅ Changements validés dans la base de données")
        
        # 5. Fermer la connexion
        cursor.close()
        conn.close()
        
        print("🎉 Nettoyage terminé avec succès !")
        print("📝 Vous pouvez maintenant redémarrer Odoo et mettre à jour le module.")
        
    except psycopg2.Error as e:
        print(f"❌ Erreur PostgreSQL: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Erreur inattendue: {e}")
        sys.exit(1)

def check_database_connection():
    """Vérifie la connexion à la base de données"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        conn.close()
        print("✅ Connexion à la base de données réussie")
        return True
    except psycopg2.Error as e:
        print(f"❌ Impossible de se connecter à la base de données: {e}")
        print("📝 Vérifiez vos paramètres de connexion dans le script")
        return False

if __name__ == "__main__":
    print("🧹 Script de nettoyage - Module Agrandissement Photo")
    print("=" * 50)
    
    # Vérifier la connexion
    if not check_database_connection():
        sys.exit(1)
    
    # Demander confirmation
    response = input("⚠️  Ce script va supprimer toutes les données du module. Continuer ? (y/N): ")
    if response.lower() != 'y':
        print("❌ Opération annulée")
        sys.exit(0)
    
    # Exécuter le nettoyage
    clean_database() 