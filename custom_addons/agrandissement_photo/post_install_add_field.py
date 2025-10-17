#!/usr/bin/env python3
"""
Script de post-installation pour ajouter le champ agrandissement_count
Module: agrandissement_photo
"""

import logging
from odoo import api, fields, models, _

_logger = logging.getLogger(__name__)


def add_agrandissement_count_field(env):
    """
    Ajoute le champ agrandissement_count au modèle photo.design
    """
    try:
        print("=== AJOUT DU CHAMP AGRANDISSEMENT_COUNT ===")
        
        # 1. Ajouter le champ via SQL
        env.cr.execute("""
            ALTER TABLE photo_design 
            ADD COLUMN IF NOT EXISTS agrandissement_count INTEGER DEFAULT 0
        """)
        print("Champ agrandissement_count ajouté à la table")
        
        # 2. Mettre à jour les valeurs
        designs = env['photo.design'].search([])
        for design in designs:
            count = env['agrandissement'].search_count([
                ('design_id', '=', design.id),
                ('active', '=', True)
            ])
            design.write({'agrandissement_count': count})
        print(f"Valeurs mises à jour pour {len(designs)} designs")
        
        # 3. Mettre à jour la vue pour inclure le champ
        view_limited = env.ref('agrandissement_photo.view_design_tree_limited', raise_if_not_found=False)
        if view_limited:
            # Mettre à jour la vue pour inclure le champ agrandissement_count
            arch = view_limited.arch
            if 'agrandissement_count' not in arch:
                # Ajouter le champ dans la vue
                arch = arch.replace(
                    '<field name="category_id"/>',
                    '<field name="category_id"/>\n                <field name="agrandissement_count"/>'
                )
                view_limited.write({'arch': arch})
                print("Vue limitée mise à jour avec le champ agrandissement_count")
        
        # 4. Mettre à jour la vue formulaire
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
                print("Vue formulaire limitée mise à jour avec le champ agrandissement_count")
        
        # 5. Mettre à jour la vue de recherche
        view_search_limited = env.ref('agrandissement_photo.view_design_search_limited', raise_if_not_found=False)
        if view_search_limited:
            arch = view_search_limited.arch
            if 'agrandissement_count' not in arch:
                # Ajouter les filtres et le groupement
                arch = arch.replace(
                    '<filter string="Actifs" name="active" domain="[(\'active\', \'=\', True)]"/>',
                    '''<filter string="Actifs" name="active" domain="[('active', '=', True)]"/>
                <filter string="Avec agrandissements" name="with_agrandissements" domain="[('agrandissement_count', '>', 0)]"/>
                <filter string="Sans agrandissements" name="without_agrandissements" domain="[('agrandissement_count', '=', 0)]"/>'''
                )
                arch = arch.replace(
                    '<filter string="Catégorie" name="group_category" context="{\'group_by\': \'category_id\'}"/>',
                    '''<filter string="Catégorie" name="group_category" context="{'group_by': 'category_id'}"/>
                    <filter string="Nombre d'agrandissements" name="group_agrandissement_count" context="{'group_by': 'agrandissement_count'}"/>'''
                )
                view_search_limited.write({'arch': arch})
                print("Vue de recherche limitée mise à jour")
        
        print("=== CHAMP AGRANDISSEMENT_COUNT AJOUTÉ AVEC SUCCÈS ===")
        return True
        
    except Exception as e:
        print(f"ERREUR LORS DE L'AJOUT DU CHAMP: {str(e)}")
        return False


def run_post_install_add_field():
    """
    Fonction pour exécuter le script de post-installation
    """
    print("Script de post-installation pour ajouter le champ agrandissement_count")
    print("Pour exécuter: add_agrandissement_count_field(env)")


if __name__ == '__main__':
    run_post_install_add_field() 