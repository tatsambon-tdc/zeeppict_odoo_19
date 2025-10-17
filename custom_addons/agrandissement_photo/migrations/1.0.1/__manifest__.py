# -*- coding: utf-8 -*-

def migrate(cr, version):
    """
    Migration script pour la version 1.0.1
    - Met à jour le champ agrandissement_count pour tous les designs existants
    - Assigne automatiquement le groupe d'utilisateurs limités
    """
    
    # Mettre à jour le champ agrandissement_count pour tous les designs existants
    cr.execute("""
        UPDATE photo_design 
        SET agrandissement_count = (
            SELECT COUNT(*) 
            FROM agrandissement 
            WHERE agrandissement.design_id = photo_design.id 
            AND agrandissement.active = true
            AND (agrandissement.order_line_id IS NOT NULL OR agrandissement.state IN ('ordered', 'in_production', 'shipped'))
        )
    """)
    
    # Assigner automatiquement le groupe d'utilisateurs limités aux utilisateurs sans droits spéciaux
    cr.execute("""
        INSERT INTO res_groups_users_rel (gid, uid)
        SELECT 
            (SELECT id FROM res_groups WHERE name = 'Utilisateur Limitée Agrandissement Photo' LIMIT 1) as gid,
            u.id as uid
        FROM res_users u
        WHERE u.active = true
        AND u.id NOT IN (
            SELECT DISTINCT uid 
            FROM res_groups_users_rel rgur
            JOIN res_groups rg ON rgur.gid = rg.id
            WHERE rg.name IN ('Utilisateur Agrandissement Photo', 'Manager Agrandissement Photo')
        )
        AND u.id NOT IN (
            SELECT DISTINCT uid 
            FROM res_groups_users_rel rgur
            JOIN res_groups rg ON rgur.gid = rg.id
            WHERE rg.name = 'Utilisateur Limitée Agrandissement Photo'
        )
    """)
    
    print("Migration 1.0.1 terminée avec succès") 