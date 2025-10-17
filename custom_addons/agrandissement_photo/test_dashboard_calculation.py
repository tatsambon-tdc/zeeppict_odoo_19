#!/usr/bin/env python3
"""
Script de test pour le calcul du dashboard en temps réel
Module: agrandissement_photo
"""

import logging
from odoo import api, fields, models, _

_logger = logging.getLogger(__name__)


def test_dashboard_calculation(env, user_id=None):
    """
    Test du calcul du dashboard en temps réel
    """
    try:
        print("=== TEST CALCUL DASHBOARD TEMPS RÉEL ===")
        
        # Utiliser l'utilisateur spécifié ou l'utilisateur admin
        if user_id:
            user = env['res.users'].browse(user_id)
        else:
            user = env.user
        
        print(f"Test pour l'utilisateur: {user.name} (ID: {user.id})")
        
        # 1. Rechercher les designs créés par l'utilisateur
        designs = env['photo.design'].search([
            ('creator', '=', user.id)
        ])
        
        print(f"Designs trouvés: {len(designs)}")
        for design in designs:
            print(f"  - {design.name} (ID: {design.id})")
        
        # 2. Récupérer tous les IDs des designs
        design_ids = designs.ids
        
        # 3. Calculer en une seule requête le nombre d'agrandissements commandés
        agrandissement_counts = {}
        if design_ids:
            # Requête SQL optimisée
            env.cr.execute("""
                SELECT design_id, COUNT(*) as count
                FROM agrandissement 
                WHERE design_id IN %s 
                AND active = true
                AND (order_line_id IS NOT NULL OR state IN ('ordered', 'in_production', 'shipped'))
                GROUP BY design_id
            """, (tuple(design_ids),))
            
            for design_id, count in env.cr.fetchall():
                agrandissement_counts[design_id] = count
        
        print(f"\nComptages d'agrandissements: {agrandissement_counts}")
        
        # 4. Simuler le dashboard
        dashboard_data = []
        for design in designs:
            # Vérifier les permissions
            has_agrandissement_access = user.has_group('agrandissement_photo.group_agrandissement_photo_user')
            
            # Récupérer le comptage
            agrandissements_count = agrandissement_counts.get(design.id, 0)
            
            # Note du design
            note = design.rating or 0.0
            
            dashboard_data.append({
                'design_name': design.name,
                'design_id': design.id,
                'categorie': design.category_id.name if design.category_id else 'Non classé',
                'note': note,
                'commandes_agrandissements': agrandissements_count,
                'has_agrandissement_access': has_agrandissement_access
            })
        
        # 5. Afficher les résultats
        print(f"\n=== RÉSULTATS DASHBOARD ===")
        for item in dashboard_data:
            print(f"Design: {item['design_name']} (ID: {item['design_id']})")
            print(f"  - Catégorie: {item['categorie']}")
            print(f"  - Note: {item['note']}/5")
            print(f"  - Commandes: {item['commandes_agrandissements']}")
            print(f"  - Accès agrandissements: {'✅ OUI' if item['has_agrandissement_access'] else '❌ NON'}")
            print()
        
        # 6. Test spécifique pour le design 13
        if 13 in design_ids:
            print("=== TEST SPÉCIFIQUE DESIGN 13 (TESTI) ===")
            design_13 = env['photo.design'].browse(13)
            count_13 = agrandissement_counts.get(13, 0)
            
            print(f"Design 13: '{design_13.name}'")
            print(f"Comptage calculé: {count_13}")
            
            # Vérifier manuellement
            manual_count = env['agrandissement'].search_count([
                ('design_id', '=', 13),
                ('active', '=', True),
                '|',
                ('order_line_id', '!=', False),
                ('state', 'in', ['ordered', 'in_production', 'shipped'])
            ])
            
            print(f"Comptage manuel: {manual_count}")
            print(f"Champ agrandissement_count: {design_13.agrandissement_count}")
            
            if count_13 == manual_count:
                print("✅ Calcul correct!")
            else:
                print("❌ Incohérence détectée!")
        
        print("=== TEST TERMINÉ ===")
        return True
        
    except Exception as e:
        print(f"❌ ERREUR: {str(e)}")
        return False


def test_specific_user(env, user_name):
    """
    Test pour un utilisateur spécifique par nom
    """
    try:
        user = env['res.users'].search([('name', 'ilike', user_name)], limit=1)
        if not user:
            print(f"❌ Utilisateur '{user_name}' non trouvé")
            return False
        
        return test_dashboard_calculation(env, user.id)
        
    except Exception as e:
        print(f"❌ ERREUR: {str(e)}")
        return False


def run_test():
    """
    Fonction pour exécuter les tests
    """
    print("Script de test pour le calcul du dashboard")
    print("Pour exécuter:")
    print("  test_dashboard_calculation(env)")
    print("  test_dashboard_calculation(env, user_id)")
    print("  test_specific_user(env, 'nom_utilisateur')")


if __name__ == '__main__':
    run_test() 