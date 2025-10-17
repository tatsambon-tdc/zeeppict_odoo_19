#!/usr/bin/env python3
"""
Script de diagnostic pour identifier les caractères problématiques dans prix_dict
"""

import sys
import os

# Ajouter le chemin Odoo
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

try:
    import odoo
    from odoo import api, SUPERUSER_ID
    from odoo.modules.registry import Registry
except ImportError as e:
    print(f"❌ Erreur import Odoo: {e}")
    print("💡 Assurez-vous d'être dans l'environnement Odoo")
    sys.exit(1)

def test_prix_dict():
    """Teste le contenu de prix_dict pour identifier les caractères problématiques"""
    
    try:
        # Initialiser Odoo
        odoo.cli.server.main()
        
        # Obtenir le registre
        registry = Registry('odoo18')
        env = api.Environment(registry.cr, SUPERUSER_ID, {})
        
        print("🔍 === DIAGNOSTIC PRIX_DICT ===")
        
        # Récupérer les données de configuration
        service = env['agrandissement.service']
        config_data = service.get_configuration_data()
        
        prix_dict = config_data.get('prix_dict', {})
        
        print(f"📊 Prix dict type: {type(prix_dict)}")
        print(f"📊 Prix dict keys: {list(prix_dict.keys())}")
        print(f"📊 Nombre d'entrées: {len(prix_dict)}")
        
        # Analyser chaque entrée pour les caractères problématiques
        problematic_chars = []
        
        for key, value in prix_dict.items():
            print(f"\n🔍 Clé: {key} (type: {type(key)})")
            print(f"   Valeur: {value} (type: {type(value)})")
            
            # Vérifier les caractères problématiques
            if isinstance(key, str):
                if '&' in key:
                    problematic_chars.append(f"Clé '{key}' contient '&'")
                if '<' in key:
                    problematic_chars.append(f"Clé '{key}' contient '<'")
                if '>' in key:
                    problematic_chars.append(f"Clé '{key}' contient '>'")
                if '"' in key:
                    problematic_chars.append(f"Clé '{key}' contient '\"'")
                if "'" in key:
                    problematic_chars.append(f"Clé '{key}' contient \"'\"")
            
            if isinstance(value, str):
                if '&' in value:
                    problematic_chars.append(f"Valeur '{value}' contient '&'")
                if '<' in value:
                    problematic_chars.append(f"Valeur '{value}' contient '<'")
                if '>' in value:
                    problematic_chars.append(f"Valeur '{value}' contient '>'")
                if '"' in value:
                    problematic_chars.append(f"Valeur '{value}' contient '\"'")
                if "'" in value:
                    problematic_chars.append(f"Valeur '{value}' contient \"'\"")
        
        # Afficher les problèmes trouvés
        if problematic_chars:
            print(f"\n❌ CARACTÈRES PROBLÉMATIQUES TROUVÉS:")
            for problem in problematic_chars:
                print(f"   - {problem}")
        else:
            print(f"\n✅ Aucun caractère problématique trouvé")
        
        # Test de sérialisation JSON
        import json
        try:
            json_str = json.dumps(prix_dict)
            print(f"\n✅ Sérialisation JSON réussie")
            print(f"📏 Taille JSON: {len(json_str)} caractères")
        except Exception as e:
            print(f"\n❌ Erreur sérialisation JSON: {e}")
        
        # Test d'échappement HTML
        import html
        try:
            escaped_dict = {}
            for k, v in prix_dict.items():
                if isinstance(k, str):
                    k = html.escape(k, quote=False)
                if isinstance(v, str):
                    v = html.escape(v, quote=False)
                escaped_dict[k] = v
            
            print(f"✅ Échappement HTML réussi")
            
            # Test JSON après échappement
            json_escaped = json.dumps(escaped_dict)
            print(f"📏 Taille JSON échappé: {len(json_escaped)} caractères")
            
        except Exception as e:
            print(f"❌ Erreur échappement HTML: {e}")
        
        print(f"\n🔍 === FIN DIAGNOSTIC ===")
        
    except Exception as e:
        print(f"❌ Erreur lors du diagnostic: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_prix_dict() 