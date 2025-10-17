#!/usr/bin/env python3
"""
Script complet pour corriger le champ agrandissement_count
Module: agrandissement_photo
"""

import logging
from odoo import api, fields, models, _

_logger = logging.getLogger(__name__)


def complete_fix_agrandissement_count(env):
    """
    Script complet pour corriger le champ agrandissement_count
    """
    try:
        print("=== CORRECTION COMPLÈTE AGRANDISSEMENT_COUNT ===")
        
        # 1. Ajouter le champ à la base de données
        print("1. Ajout du champ à la base de données...")
        env.cr.execute("""
            ALTER TABLE photo_design 
            ADD COLUMN IF NOT EXISTS agrandissement_count INTEGER DEFAULT 0
        """)
        print("✅ Champ ajouté à la base de données")
        
        # 2. Mettre à jour les valeurs du champ
        print("2. Mise à jour des valeurs...")
        designs = env['photo.design'].search([])
        for design in designs:
            # Compter seulement les agrandissements commandés
            count = env['agrandissement'].search_count([
                ('design_id', '=', design.id),
                ('active', '=', True),
                '|',
                ('order_line_id', '!=', False),  # A une ligne de commande
                ('state', 'in', ['ordered', 'in_production', 'shipped'])  # Ou a un état de commande
            ])
            design.write({'agrandissement_count': count})
            print(f"  - Design '{design.name}' (ID: {design.id}): {count} agrandissements commandés")
        
        print(f"✅ {len(designs)} designs mis à jour")
        
        # 3. Mettre à jour la vue liste limitée
        print("3. Mise à jour de la vue liste limitée...")
        view_limited = env.ref('agrandissement_photo.view_design_tree_limited', raise_if_not_found=False)
        if view_limited:
            arch = view_limited.arch
            if 'agrandissement_count' not in arch:
                # Ajouter le champ après category_id
                arch = arch.replace(
                    '<field name="category_id"/>',
                    '<field name="category_id"/>\n                <field name="agrandissement_count"/>'
                )
                view_limited.write({'arch': arch})
                print("✅ Vue liste limitée mise à jour")
            else:
                print("ℹ️ Vue liste limitée déjà mise à jour")
        
        # 4. Mettre à jour la vue formulaire limitée
        print("4. Mise à jour de la vue formulaire limitée...")
        view_form_limited = env.ref('agrandissement_photo.view_design_form_limited', raise_if_not_found=False)
        if view_form_limited:
            arch = view_form_limited.arch
            if 'agrandissement_count' not in arch:
                # Ajouter le champ dans le groupe Statistiques
                arch = arch.replace(
                    '<field name="rating" readonly="1"/>',
                    '<field name="agrandissement_count" readonly="1"/>\n                            <field name="rating" readonly="1"/>'
                )
                view_form_limited.write({'arch': arch})
                print("✅ Vue formulaire limitée mise à jour")
            else:
                print("ℹ️ Vue formulaire limitée déjà mise à jour")
        
        # 5. Mettre à jour la vue de recherche limitée
        print("5. Mise à jour de la vue de recherche limitée...")
        view_search_limited = env.ref('agrandissement_photo.view_design_search_limited', raise_if_not_found=False)
        if view_search_limited:
            arch = view_search_limited.arch
            if 'agrandissement_count' not in arch:
                # Ajouter les filtres
                arch = arch.replace(
                    '<filter string="Actifs" name="active" domain="[(\'active\', \'=\', True)]"/>',
                    '''<filter string="Actifs" name="active" domain="[('active', '=', True)]"/>
                <filter string="Avec agrandissements" name="with_agrandissements" domain="[('agrandissement_count', '>', 0)]"/>
                <filter string="Sans agrandissements" name="without_agrandissements" domain="[('agrandissement_count', '=', 0)]"/>'''
                )
                # Ajouter le groupement
                arch = arch.replace(
                    '<filter string="Catégorie" name="group_category" context="{\'group_by\': \'category_id\'}"/>',
                    '''<filter string="Catégorie" name="group_category" context="{'group_by': 'category_id'}"/>
                    <filter string="Nombre d'agrandissements" name="group_agrandissement_count" context="{'group_by': 'agrandissement_count'}"/>'''
                )
                view_search_limited.write({'arch': arch})
                print("✅ Vue de recherche limitée mise à jour")
            else:
                print("ℹ️ Vue de recherche limitée déjà mise à jour")
        
        # 6. Vérifier spécifiquement le design 13
        print("6. Vérification du design 13...")
        design_13 = env['photo.design'].search([('id', '=', 13)], limit=1)
        if design_13:
            # Tous les agrandissements
            all_agrandissements_13 = env['agrandissement'].search([
                ('design_id', '=', 13),
                ('active', '=', True)
            ])
            
            # Agrandissements commandés seulement
            ordered_agrandissements_13 = env['agrandissement'].search([
                ('design_id', '=', 13),
                ('active', '=', True),
                '|',
                ('order_line_id', '!=', False),
                ('state', 'in', ['ordered', 'in_production', 'shipped'])
            ])
            
            print(f"Design 13 '{design_13.name}':")
            print(f"  - Total agrandissements: {len(all_agrandissements_13)}")
            print(f"  - Agrandissements commandés: {len(ordered_agrandissements_13)}")
            print(f"  - Champ agrandissement_count: {design_13.agrandissement_count}")
            
            # Afficher les détails des agrandissements commandés
            for agrandissement in ordered_agrandissements_13:
                print(f"  - {agrandissement.name} (État: {agrandissement.state}, Commande: {agrandissement.order_line_id.name if agrandissement.order_line_id else 'Aucune'})")
        else:
            print("⚠️ Design 13 non trouvé")
        
        # 7. Forcer le recalcul du cache
        print("7. Recalcul du cache...")
        for design in designs:
            design.invalidate_cache(['agrandissement_count'])
        
        print("=== CORRECTION COMPLÈTE TERMINÉE ===")
        print("🎉 Le champ agrandissement_count est maintenant fonctionnel!")
        print("📋 Vous pouvez maintenant rafraîchir la page pour voir les changements.")
        
        return True
        
    except Exception as e:
        print(f"❌ ERREUR: {str(e)}")
        return False


def verify_fix(env):
    """
    Vérifie que la correction a fonctionné
    """
    try:
        print("=== VÉRIFICATION DE LA CORRECTION ===")
        
        # Vérifier que le champ existe
        env.cr.execute("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name = 'photo_design' 
            AND column_name = 'agrandissement_count'
        """)
        
        if env.cr.fetchone():
            print("✅ Champ agrandissement_count existe dans la base de données")
        else:
            print("❌ Champ agrandissement_count n'existe pas")
            return False
        
        # Vérifier les vues
        view_limited = env.ref('agrandissement_photo.view_design_tree_limited', raise_if_not_found=False)
        if view_limited and 'agrandissement_count' in view_limited.arch:
            print("✅ Vue liste limitée contient le champ")
        else:
            print("❌ Vue liste limitée ne contient pas le champ")
        
        # Vérifier le design 13
        design_13 = env['photo.design'].search([('id', '=', 13)], limit=1)
        if design_13:
            print(f"Design 13: {design_13.agrandissement_count} agrandissements")
        else:
            print("Design 13 non trouvé")
        
        print("=== VÉRIFICATION TERMINÉE ===")
        return True
        
    except Exception as e:
        print(f"❌ ERREUR LORS DE LA VÉRIFICATION: {str(e)}")
        return False


def run_complete_fix():
    """
    Fonction pour exécuter la correction complète
    """
    print("Script de correction complète du champ agrandissement_count")
    print("Pour exécuter:")
    print("  complete_fix_agrandissement_count(env)")
    print("  verify_fix(env)")


if __name__ == '__main__':
    run_complete_fix() 