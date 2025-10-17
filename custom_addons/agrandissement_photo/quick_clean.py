#!/usr/bin/env python3
"""
Script de nettoyage rapide de la base de données
"""

import psycopg2
import sys

# Configuration de la base de données (depuis odoo.conf)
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
        print("🔧 Connexion à la base de données...")
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        print("🧹 Nettoyage en cours...")
        
        # 1. Supprimer les données de la table agrandissement
        cursor.execute("DELETE FROM agrandissement;")
        print("✅ Table agrandissement nettoyée")
        
        # 2. Supprimer les métadonnées du modèle
        cursor.execute("DELETE FROM ir_model_data WHERE model = 'agrandissement';")
        print("✅ Métadonnées supprimées")
        
        # 3. Supprimer les données de sécurité
        cursor.execute("""
            DELETE FROM ir_model_access 
            WHERE model_id IN (SELECT id FROM ir_model WHERE model = 'agrandissement');
        """)
        print("✅ Données de sécurité supprimées")
        
        # 4. Supprimer les vues associées
        cursor.execute("DELETE FROM ir_model_data WHERE name LIKE 'view_agrandissement%';")
        print("✅ Vues supprimées")
        
        # 5. Supprimer les menus associés
        cursor.execute("DELETE FROM ir_model_data WHERE name LIKE 'menu_agrandissement%';")
        print("✅ Menus supprimés")
        
        # 6. Nettoyer les données de traduction
        cursor.execute("DELETE FROM ir_translation WHERE name LIKE 'agrandissement%';")
        print("✅ Traductions supprimées")
        
        # 7. Valider les changements
        conn.commit()
        print("✅ Changements validés")
        
        # 8. Fermer la connexion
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

if __name__ == "__main__":
    print("🧹 Script de nettoyage rapide - Module Agrandissement Photo")
    print("=" * 60)
    
    # Demander confirmation
    response = input("⚠️  Ce script va supprimer toutes les données du module. Continuer ? (y/N): ")
    if response.lower() != 'y':
        print("❌ Opération annulée")
        sys.exit(0)
    
    # Exécuter le nettoyage
    clean_database() 