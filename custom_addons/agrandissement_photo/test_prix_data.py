#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de test pour vérifier les données prix
=============================================

Ce script teste la génération des données prix et identifie les caractères problématiques.
"""

import sys
import os
import json

# Ajouter le chemin Odoo
sys.path.append('/e:/Dev/Odoo/Zeeppict/odoo-18.0')

import odoo
from odoo import api, SUPERUSER_ID

def test_prix_data():
    """Test de génération des données prix"""
    
    # Initialiser Odoo
    odoo.cli.server.main()
    
    # Créer un environnement
    env = api.Environment(odoo.registry('test').cursor(), SUPERUSER_ID, {})
    
    try:
        print("=== TEST DONNÉES PRIX ===")
        
        # Récupérer le service
        service = env['agrandissement.service']
        print("Service récupéré avec succès")
        
        # Récupérer les données de configuration
        config_data = service.get_configuration_data()
        print(f"Données de configuration récupérées: {list(config_data.keys())}")
        
        # Analyser le dictionnaire de prix
        prix_dict = config_data['prix_dict']
        print(f"Nombre de clés prix: {len(prix_dict)}")
        
        # Vérifier chaque clé et valeur
        for key, value in prix_dict.items():
            print(f"Clé: '{key}' (type: {type(key)})")
            print(f"Valeur: {value} (type: {type(value)})")
            
            # Vérifier les caractères spéciaux
            if isinstance(key, str):
                if '&' in key:
                    print(f"  ⚠️  Clé contient '&': {key}")
                if '<' in key or '>' in key:
                    print(f"  ⚠️  Clé contient '<' ou '>': {key}")
            
            if isinstance(value, str):
                if '&' in value:
                    print(f"  ⚠️  Valeur contient '&': {value}")
                if '<' in value or '>' in value:
                    print(f"  ⚠️  Valeur contient '<' ou '>': {value}")
        
        # Tester l'échappement
        print("\n=== TEST ÉCHAPPEMENT ===")
        escaped_dict = service._escape_for_js(prix_dict)
        print(f"Nombre de clés après échappement: {len(escaped_dict)}")
        
        # Vérifier que l'échappement fonctionne
        for key, value in escaped_dict.items():
            if isinstance(key, str) and ('&' in key or '<' in key or '>' in key):
                print(f"  ❌ Clé non échappée: {key}")
            if isinstance(value, str) and ('&' in value or '<' in value or '>' in value):
                print(f"  ❌ Valeur non échappée: {value}")
        
        # Tester la sérialisation JSON
        print("\n=== TEST SÉRIALISATION JSON ===")
        try:
            json_str = json.dumps(prix_dict, ensure_ascii=False)
            print(f"JSON généré avec succès ({len(json_str)} caractères)")
            print(f"Premiers 200 caractères: {json_str[:200]}")
        except Exception as e:
            print(f"❌ Erreur sérialisation JSON: {e}")
        
        # Tester la sérialisation JSON avec échappement
        try:
            json_str_escaped = json.dumps(escaped_dict, ensure_ascii=False)
            print(f"JSON échappé généré avec succès ({len(json_str_escaped)} caractères)")
            print(f"Premiers 200 caractères: {json_str_escaped[:200]}")
        except Exception as e:
            print(f"❌ Erreur sérialisation JSON échappé: {e}")
        
        print("\n=== FIN TEST ===")
        
    except Exception as e:
        print(f"❌ Erreur lors du test: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        env.cr.close()

if __name__ == '__main__':
    test_prix_data() 