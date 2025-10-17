#!/usr/bin/env python3
"""
Script pour corriger les followers dupliqués
Module: agrandissement_photo
"""

import logging
from odoo import api, fields, models, _

_logger = logging.getLogger(__name__)


def fix_duplicate_followers(env):
    """
    Corrige les followers dupliqués dans la base de données
    """
    try:
        print("=== CORRECTION DES FOLLOWERS DUPLIQUÉS ===")
        
        # 1. Identifier et supprimer les followers dupliqués
        env.cr.execute("""
            DELETE FROM mail_followers 
            WHERE id NOT IN (
                SELECT MIN(id) 
                FROM mail_followers 
                GROUP BY res_model, res_id, partner_id
            )
        """)
        
        deleted_count = env.cr.rowcount
        print(f"{deleted_count} followers dupliqués supprimés")
        
        # 2. Vérifier et corriger les contraintes uniques
        env.cr.execute("""
            SELECT res_model, res_id, partner_id, COUNT(*) as count
            FROM mail_followers 
            GROUP BY res_model, res_id, partner_id 
            HAVING COUNT(*) > 1
        """)
        
        duplicates = env.cr.fetchall()
        if duplicates:
            print(f"ATTENTION: {len(duplicates)} groupes de followers dupliqués trouvés")
            for duplicate in duplicates:
                print(f"  - {duplicate[0]} (ID: {duplicate[1]}) - Partner: {duplicate[2]} - Count: {duplicate[3]}")
        else:
            print("Aucun follower dupliqué trouvé")
        
        # 3. Nettoyer les données orphelines
        env.cr.execute("""
            DELETE FROM mail_followers 
            WHERE res_id NOT IN (
                SELECT id FROM sale_order WHERE id IS NOT NULL
                UNION
                SELECT id FROM res_partner WHERE id IS NOT NULL
                UNION
                SELECT id FROM photo_design WHERE id IS NOT NULL
                UNION
                SELECT id FROM agrandissement WHERE id IS NOT NULL
            )
        """)
        
        orphaned_count = env.cr.rowcount
        print(f"{orphaned_count} followers orphelins supprimés")
        
        # 4. Vérifier l'intégrité des données
        env.cr.execute("""
            SELECT COUNT(*) FROM mail_followers
        """)
        total_followers = env.cr.fetchone()[0]
        print(f"Total de followers après nettoyage: {total_followers}")
        
        print("=== CORRECTION DES FOLLOWERS TERMINÉE ===")
        return True
        
    except Exception as e:
        print(f"ERREUR LORS DE LA CORRECTION DES FOLLOWERS: {str(e)}")
        return False


def fix_sale_order_followers(env):
    """
    Corrige spécifiquement les followers des commandes de vente
    """
    try:
        print("=== CORRECTION DES FOLLOWERS DES COMMANDES ===")
        
        # 1. Supprimer les followers dupliqués pour les commandes
        env.cr.execute("""
            DELETE FROM mail_followers 
            WHERE res_model = 'sale.order' 
            AND id NOT IN (
                SELECT MIN(id) 
                FROM mail_followers 
                WHERE res_model = 'sale.order'
                GROUP BY res_id, partner_id
            )
        """)
        
        deleted_count = env.cr.rowcount
        print(f"{deleted_count} followers de commandes dupliqués supprimés")
        
        # 2. Vérifier les commandes sans followers
        env.cr.execute("""
            SELECT so.id, so.name, so.partner_id
            FROM sale_order so
            LEFT JOIN mail_followers mf ON mf.res_model = 'sale.order' AND mf.res_id = so.id
            WHERE mf.id IS NULL
        """)
        
        orders_without_followers = env.cr.fetchall()
        if orders_without_followers:
            print(f"{len(orders_without_followers)} commandes sans followers trouvées")
            for order in orders_without_followers:
                print(f"  - Commande {order[1]} (ID: {order[0]}) - Client: {order[2]}")
        
        print("=== CORRECTION DES COMMANDES TERMINÉE ===")
        return True
        
    except Exception as e:
        print(f"ERREUR LORS DE LA CORRECTION DES COMMANDES: {str(e)}")
        return False


def run_fix_followers():
    """
    Fonction pour exécuter la correction des followers
    """
    print("Script de correction des followers dupliqués")
    print("Pour exécuter:")
    print("  fix_duplicate_followers(env)")
    print("  fix_sale_order_followers(env)")


if __name__ == '__main__':
    run_fix_followers() 