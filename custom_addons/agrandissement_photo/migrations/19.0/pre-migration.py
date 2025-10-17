# -*- coding: utf-8 -*-
"""
Migration Odoo 18.0 → Odoo 19.0
Script PRÉ-MIGRATION (exécuté AVANT la migration BD)
"""


def migrate(cr, version):
    """
    Scripts exécutés AVANT la migration BD Odoo 18.0 → 19.0
    
    Actions:
    - Vérifier intégrité des données
    - Créer backup des données critiques
    - Logger le processus
    """
    if not version:
        return

    print("[AGRANDISSEMENT PHOTO] Démarrage PRÉ-MIGRATION 18.0 → 19.0")
    
    # ===== VÉRIFICATION 1: Intégrité des agrandissements =====
    print("[PRE-MIGRATION] Vérification intégrité agrandissements...")
    cr.execute("""
        SELECT COUNT(*) FROM agrandissement 
        WHERE design_id IS NULL OR dimension_id IS NULL;
    """)
    orphaned = cr.fetchone()[0]
    if orphaned > 0:
        print(f"[⚠️  WARNING] {orphaned} agrandissements avec données manquantes!")
    else:
        print("[✅ OK] Tous les agrandissements ont design_id et dimension_id")

    # ===== VÉRIFICATION 2: États workflow valides =====
    print("[PRE-MIGRATION] Vérification états workflow...")
    cr.execute("""
        SELECT COUNT(*) FROM agrandissement 
        WHERE state NOT IN ('draft', 'configured', 'ordered', 'approved', 
                           'in_production', 'shipped', 'cancelled');
    """)
    invalid_states = cr.fetchone()[0]
    if invalid_states > 0:
        print(f"[⚠️  WARNING] {invalid_states} agrandissements avec état invalide!")
    else:
        print("[✅ OK] Tous les agrandissements ont état valide")

    # ===== VÉRIFICATION 3: Images liées =====
    print("[PRE-MIGRATION] Vérification images liées...")
    cr.execute("""
        SELECT COUNT(*) FROM agrandissement 
        WHERE id NOT IN (SELECT DISTINCT agrandissement_id 
                         FROM agrandissement_image WHERE agrandissement_id IS NOT NULL);
    """)
    no_images = cr.fetchone()[0]
    if no_images > 0:
        print(f"[⚠️  WARNING] {no_images} agrandissements sans images!")
    else:
        print("[✅ OK] Tous les agrandissements ont au moins 1 image")

    # ===== BACKUP 1: Backup agrandissements =====
    print("[PRE-MIGRATION] Création BACKUP table agrandissement...")
    cr.execute("""
        DROP TABLE IF EXISTS agrandissement_backup_pre_19;
    """)
    cr.execute("""
        CREATE TABLE agrandissement_backup_pre_19 AS 
        SELECT * FROM agrandissement;
    """)
    cr.execute("SELECT COUNT(*) FROM agrandissement_backup_pre_19;")
    backup_count = cr.fetchone()[0]
    print(f"[✅ BACKUP] {backup_count} agrandissements sauvegardés")

    # ===== BACKUP 2: Backup images =====
    print("[PRE-MIGRATION] Création BACKUP table agrandissement_image...")
    cr.execute("""
        DROP TABLE IF EXISTS agrandissement_image_backup_pre_19;
    """)
    cr.execute("""
        CREATE TABLE agrandissement_image_backup_pre_19 AS 
        SELECT * FROM agrandissement_image;
    """)
    cr.execute("SELECT COUNT(*) FROM agrandissement_image_backup_pre_19;")
    images_backup = cr.fetchone()[0]
    print(f"[✅ BACKUP] {images_backup} images sauvegardées")

    # ===== VÉRIFICATION 4: Références FK valides =====
    print("[PRE-MIGRATION] Vérification références étrangères...")
    cr.execute("""
        SELECT COUNT(*) FROM agrandissement a
        WHERE NOT EXISTS (SELECT 1 FROM photo_design WHERE id = a.design_id);
    """)
    orphaned_designs = cr.fetchone()[0]
    if orphaned_designs > 0:
        print(f"[⚠️  WARNING] {orphaned_designs} agrandissements avec design_id invalide!")
    else:
        print("[✅ OK] Toutes les FK design_id sont valides")

    cr.execute("""
        SELECT COUNT(*) FROM agrandissement a
        WHERE NOT EXISTS (SELECT 1 FROM photo_dimension WHERE id = a.dimension_id);
    """)
    orphaned_dimensions = cr.fetchone()[0]
    if orphaned_dimensions > 0:
        print(f"[⚠️  WARNING] {orphaned_dimensions} agrandissements avec dimension_id invalide!")
    else:
        print("[✅ OK] Toutes les FK dimension_id sont valides")

    # ===== STATISTIQUES =====
    print("[PRE-MIGRATION] === STATISTIQUES PRÉ-MIGRATION ===")
    cr.execute("SELECT COUNT(*) FROM agrandissement;")
    print(f"  • Total agrandissements: {cr.fetchone()[0]}")
    
    cr.execute("SELECT COUNT(*) FROM agrandissement_image;")
    print(f"  • Total images: {cr.fetchone()[0]}")
    
    cr.execute("SELECT COUNT(*) FROM photo_design;")
    print(f"  • Total designs: {cr.fetchone()[0]}")
    
    cr.execute("SELECT COUNT(*) FROM photo_dimension;")
    print(f"  • Total dimensions: {cr.fetchone()[0]}")
    
    cr.execute("SELECT COUNT(*) FROM photo_support;")
    print(f"  • Total supports: {cr.fetchone()[0]}")

    print("[✅ PRÉ-MIGRATION COMPLÉTÉE AVEC SUCCÈS]")
    print("[ℹ️  INFO] La migration BD peut maintenant procéder")
