#!/usr/bin/env python3
"""
Script de correction rapide pour les followers dupliqués
Module: agrandissement_photo
"""

import logging
from odoo import api, fields, models, _

_logger = logging.getLogger(__name__)


def quick_fix_followers(env):
    """
    Correction rapide des followers dupliqués
    """
    try:
        print("=== CORRECTION RAPIDE DES FOLLOWERS ===")
        
        # Supprimer les followers dupliqués pour les commandes de vente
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
        print(f"{deleted_count} followers dupliqués supprimés")
        
        # Vérifier qu'il n'y a plus de doublons
        env.cr.execute("""
            SELECT COUNT(*) 
            FROM (
                SELECT res_id, partner_id, COUNT(*) as count
                FROM mail_followers 
                WHERE res_model = 'sale.order'
                GROUP BY res_id, partner_id 
                HAVING COUNT(*) > 1
            ) as duplicates
        """)
        
        remaining_duplicates = env.cr.fetchone()[0]
        if remaining_duplicates == 0:
            print("✅ Aucun follower dupliqué restant")
        else:
            print(f"⚠️ {remaining_duplicates} groupes de followers dupliqués restent")
        
        print("=== CORRECTION RAPIDE TERMINÉE ===")
        return True
        
    except Exception as e:
        print(f"ERREUR: {str(e)}")
        return False


def run_quick_fix():
    """
    Fonction pour exécuter la correction rapide
    """
    print("Script de correction rapide des followers")
    print("Pour exécuter: quick_fix_followers(env)")


if __name__ == '__main__':
    run_quick_fix() 