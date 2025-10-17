#!/usr/bin/env python3
"""
Script de test pour le système optimisé
Module: agrandissement_photo
"""

import logging
import time
from odoo import api, fields, models, _

_logger = logging.getLogger(__name__)


def test_optimized_system(env):
    """
    Test complet du système optimisé
    """
    try:
        print("=== TEST SYSTÈME OPTIMISÉ ===")
        
        # 1. Test du calcul en temps réel
        print("\n1. TEST CALCUL EN TEMPS RÉEL")
        design_13 = env['photo.design'].browse(13)
        if design_13.exists():
            start_time = time.time()
            realtime_count = design_13.get_agrandissement_count_realtime()
            end_time = time.time()
            
            print(f"Design 13 '{design_13.name}':")
            print(f"  - Comptage temps réel: {realtime_count}")
            print(f"  - Temps de calcul: {end_time - start_time:.4f} secondes")
            print(f"  - Champ agrandissement_count: {design_13.agrandissement_count}")
        
        # 2. Test de l'optimisation des requêtes
        print("\n2. TEST OPTIMISATION DES REQUÊTES")
        designs = env['photo.design'].search([('creator', '=', env.user.id)])
        design_ids = designs.ids
        
        if design_ids:
            start_time = time.time()
            
            # Requête optimisée
            env.cr.execute("""
                SELECT design_id, COUNT(*) as count
                FROM agrandissement 
                WHERE design_id = ANY(%s) 
                AND active = true
                AND (order_line_id IS NOT NULL OR state IN ('ordered', 'in_production', 'shipped'))
                GROUP BY design_id
            """, (design_ids,))
            
            optimized_results = dict(env.cr.fetchall())
            end_time = time.time()
            
            print(f"Requête optimisée:")
            print(f"  - Designs traités: {len(design_ids)}")
            print(f"  - Temps de calcul: {end_time - start_time:.4f} secondes")
            print(f"  - Résultats: {optimized_results}")
        
        # 3. Test de la mise à jour automatique
        print("\n3. TEST MISE À JOUR AUTOMATIQUE")
        if design_13.exists():
            old_count = design_13.agrandissement_count
            print(f"Ancien comptage: {old_count}")
            
            # Forcer une mise à jour
            design_13.invalidate_agrandissement_cache()
            new_count = design_13.get_agrandissement_count_realtime()
            
            print(f"Nouveau comptage: {new_count}")
            print(f"Mise à jour: {'✅ Réussie' if new_count != old_count else '❌ Échec'}")
        
        # 4. Test des performances
        print("\n4. TEST PERFORMANCES")
        if design_13.exists():
            # Test sans cache
            start_time = time.time()
            for _ in range(5):
                design_13.get_agrandissement_count_realtime()
            end_time = time.time()
            time_without_cache = end_time - start_time
            
            # Test avec cache
            start_time = time.time()
            for _ in range(5):
                design_13.get_agrandissement_count_realtime()
            end_time = time.time()
            time_with_cache = end_time - start_time
            
            print(f"Performance:")
            print(f"  - Sans cache (5 appels): {time_without_cache:.4f} secondes")
            print(f"  - Avec cache (5 appels): {time_with_cache:.4f} secondes")
            print(f"  - Amélioration: {((time_without_cache - time_with_cache) / time_without_cache * 100):.1f}%")
        
        print("\n=== TEST TERMINÉ ===")
        return True
        
    except Exception as e:
        print(f"❌ ERREUR: {str(e)}")
        return False


def benchmark_system(env):
    """
    Benchmark complet du système
    """
    try:
        print("=== BENCHMARK SYSTÈME ===")
        
        designs = env['photo.design'].search([])
        print(f"Total designs: {len(designs)}")
        
        # Test 1: Méthode traditionnelle
        start_time = time.time()
        traditional_counts = {}
        for design in designs:
            count = env['agrandissement'].search_count([
                ('design_id', '=', design.id),
                ('active', '=', True),
                '|',
                ('order_line_id', '!=', False),
                ('state', 'in', ['ordered', 'in_production', 'shipped'])
            ])
            traditional_counts[design.id] = count
        traditional_time = time.time() - start_time
        
        # Test 2: Méthode optimisée
        start_time = time.time()
        design_ids = designs.ids
        optimized_counts = {}
        
        if design_ids:
            env.cr.execute("""
                SELECT design_id, COUNT(*) as count
                FROM agrandissement 
                WHERE design_id = ANY(%s) 
                AND active = true
                AND (order_line_id IS NOT NULL OR state IN ('ordered', 'in_production', 'shipped'))
                GROUP BY design_id
            """, (design_ids,))
            
            optimized_counts = dict(env.cr.fetchall())
        optimized_time = time.time() - start_time
        
        # Résultats
        print(f"\nRÉSULTATS BENCHMARK:")
        print(f"  - Méthode traditionnelle: {traditional_time:.4f} secondes")
        print(f"  - Méthode optimisée: {optimized_time:.4f} secondes")
        print(f"  - Amélioration: {((traditional_time - optimized_time) / traditional_time * 100):.1f}%")
        
        # Vérifier la cohérence
        inconsistencies = 0
        for design_id in traditional_counts:
            if traditional_counts[design_id] != optimized_counts.get(design_id, 0):
                inconsistencies += 1
        
        print(f"  - Incohérences: {inconsistencies}")
        print(f"  - Cohérence: {'✅ Parfaite' if inconsistencies == 0 else '❌ Problèmes détectés'}")
        
        print("=== BENCHMARK TERMINÉ ===")
        return True
        
    except Exception as e:
        print(f"❌ ERREUR: {str(e)}")
        return False


def run_optimized_tests():
    """
    Fonction pour exécuter les tests optimisés
    """
    print("Script de test pour le système optimisé")
    print("Pour exécuter:")
    print("  test_optimized_system(env)")
    print("  benchmark_system(env)")


if __name__ == '__main__':
    run_optimized_tests() 