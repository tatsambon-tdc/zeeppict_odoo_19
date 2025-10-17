#!/usr/bin/env python3
"""
Script pour forcer la création du menu Agrandissement Photo
"""

import psycopg2
import sys

def force_create_menu():
    """Force la création du menu via SQL direct"""
    
    try:
        # Connexion à la base de données
        conn = psycopg2.connect(
            dbname="odoo18",
            user="odoo",
            password="odoo",
            host="localhost",
            port="5432"
        )
        
        cursor = conn.cursor()
        
        print("🔧 Forçage de la création du menu...")
        
        # Supprimer l'ancien menu s'il existe
        cursor.execute("""
            DELETE FROM ir_ui_menu WHERE name = 'Agrandissement Photo'
        """)
        
        # Créer le menu principal
        cursor.execute("""
            INSERT INTO ir_ui_menu (name, parent_id, sequence, active, create_uid, create_date, write_uid, write_date)
            VALUES ('Agrandissement Photo', NULL, 10, true, 1, NOW(), 1, NOW())
            RETURNING id
        """)
        
        menu_id = cursor.fetchone()[0]
        print(f"✅ Menu principal créé avec ID: {menu_id}")
        
        # Créer les sous-menus
        submenus = [
            ('Tableau de bord', 1),
            ('Catégories', 10),
            ('Designs', 20),
            ('Dimensions', 30),
            ('Supports', 40),
            ('Grille tarifaire', 60),
            ('Images Téléversées', 30),
            ('Agrandissements', 20),
        ]
        
        for name, sequence in submenus:
            cursor.execute("""
                INSERT INTO ir_ui_menu (name, parent_id, sequence, active, create_uid, create_date, write_uid, write_date)
                VALUES (%s, %s, %s, true, 1, NOW(), 1, NOW())
            """, (name, menu_id, sequence))
            print(f"✅ Sous-menu créé: {name}")
        
        # Vérifier que le menu existe
        cursor.execute("""
            SELECT id, name, parent_id, sequence, active 
            FROM ir_ui_menu 
            WHERE name = 'Agrandissement Photo'
        """)
        
        result = cursor.fetchone()
        if result:
            print(f"\n🎯 Menu trouvé dans la base:")
            print(f"   ID: {result[0]}")
            print(f"   Nom: {result[1]}")
            print(f"   Parent: {result[2]}")
            print(f"   Séquence: {result[3]}")
            print(f"   Actif: {result[4]}")
        else:
            print("❌ Menu non trouvé après création")
        
        # Compter les sous-menus
        cursor.execute("""
            SELECT COUNT(*) FROM ir_ui_menu WHERE parent_id = %s
        """, (menu_id,))
        
        count = cursor.fetchone()[0]
        print(f"✅ {count} sous-menus créés")
        
        conn.commit()
        cursor.close()
        conn.close()
        
        print("\n🎯 Instructions:")
        print("1. Rafraîchissez votre navigateur")
        print("2. Vérifiez que le menu 'Agrandissement Photo' apparaît")
        print("3. Si pas visible, redémarrez Odoo complètement")
        
    except Exception as e:
        print(f"❌ Erreur: {e}")

if __name__ == "__main__":
    force_create_menu() 