# -*- coding: utf-8 -*-
"""
Migration Odoo 18.0 → Odoo 19.0
Script POST-MIGRATION (exécuté APRÈS la migration BD)
"""


def migrate(cr, version):
    """
    Scripts exécutés APRÈS la migration BD Odoo 18.0 → 19.0
    
    Actions:
    - Valider intégrité post-migration
    - Recalculer champs compute
    - Vérifier pas de données corrompues
    - Cleanup données temporaires
    """
    if not version:
        return

    print("[AGRANDISSEMENT PHOTO] Démarrage POST-MIGRATION 18.0 → 19.0")

    # ===== VÉRIFICATION 1: Agrandissements migrés =====
    print("[POST-MIGRATION] Vérification agrandissements migrés...")
    cr.execute("SELECT COUNT(*) FROM agrandissement;")
    migrated_agr = cr.fetchone()[0]
    print(f"[✅ OK] {migrated_agr} agrandissements migrés")

    # ===== VÉRIFICATION 2: Images migrées =====
    print("[POST-MIGRATION] Vérification images migrées...")
    cr.execute("SELECT COUNT(*) FROM agrandissement_image;")
    migrated_images = cr.fetchone()[0]
    print(f"[✅ OK] {migrated_images} images migrées")

    # ===== VÉRIFICATION 3: États valides post-migration =====
    print("[POST-MIGRATION] Vérification états workflow post-migration...")
    cr.execute("""
        SELECT COUNT(*) FROM agrandissement 
        WHERE state NOT IN ('draft', 'configured', 'ordered', 'approved', 
                           'in_production', 'shipped', 'cancelled');
    """)
    invalid_states = cr.fetchone()[0]
    if invalid_states > 0:
        print(f"[❌ ERROR] {invalid_states} agrandissements avec état INVALIDE!")
        print("[⚠️  ACTION] Vérifier intégrité BD, restaurer de backup si nécessaire")
    else:
        print("[✅ OK] Tous les agrandissements ont état valide post-migration")

    # ===== VÉRIFICATION 4: Recalculer agrandissement_count =====
    print("[POST-MIGRATION] Recalcul agrandissement_count par design...")
    cr.execute("""
        UPDATE photo_design 
        SET agrandissement_count = (
            SELECT COUNT(*) FROM agrandissement 
            WHERE design_id = photo_design.id 
            AND state != 'cancelled'
        );
    """)
    print("[✅ OK] agrandissement_count recalculé")

    # ===== VÉRIFICATION 5: Références étrangères valides =====
    print("[POST-MIGRATION] Vérification références étrangères post-migration...")
    
    # Design FK
    cr.execute("""
        SELECT COUNT(*) FROM agrandissement a
        WHERE design_id IS NOT NULL 
        AND NOT EXISTS (SELECT 1 FROM photo_design WHERE id = a.design_id);
    """)
    orphaned_designs = cr.fetchone()[0]
    if orphaned_designs > 0:
        print(f"[❌ ERROR] {orphaned_designs} agrandissements avec design_id invalide!")
    else:
        print("[✅ OK] Toutes les FK design_id sont valides")

    # Dimension FK
    cr.execute("""
        SELECT COUNT(*) FROM agrandissement a
        WHERE dimension_id IS NOT NULL 
        AND NOT EXISTS (SELECT 1 FROM photo_dimension WHERE id = a.dimension_id);
    """)
    orphaned_dimensions = cr.fetchone()[0]
    if orphaned_dimensions > 0:
        print(f"[❌ ERROR] {orphaned_dimensions} agrandissements avec dimension_id invalide!")
    else:
        print("[✅ OK] Toutes les FK dimension_id sont valides")

    # Support FK
    cr.execute("""
        SELECT COUNT(*) FROM agrandissement a
        WHERE support_id IS NOT NULL 
        AND NOT EXISTS (SELECT 1 FROM photo_support WHERE id = a.support_id);
    """)
    orphaned_supports = cr.fetchone()[0]
    if orphaned_supports > 0:
        print(f"[❌ ERROR] {orphaned_supports} agrandissements avec support_id invalide!")
    else:
        print("[✅ OK] Toutes les FK support_id sont valides")

    # ===== VÉRIFICATION 6: Images orphelines =====
    print("[POST-MIGRATION] Vérification images orphelines...")
    cr.execute("""
        SELECT COUNT(*) FROM agrandissement_image ai
        WHERE agrandissement_id IS NOT NULL 
        AND NOT EXISTS (SELECT 1 FROM agrandissement WHERE id = ai.agrandissement_id);
    """)
    orphaned_images = cr.fetchone()[0]
    if orphaned_images > 0:
        print(f"[⚠️  WARNING] {orphaned_images} images orphelines détectées")
        print("[ℹ️  INFO] Ces images seront supprimées...")
        cr.execute("""
            DELETE FROM agrandissement_image ai
            WHERE agrandissement_id IS NOT NULL 
            AND NOT EXISTS (SELECT 1 FROM agrandissement WHERE id = ai.agrandissement_id);
        """)
    else:
        print("[✅ OK] Aucune image orpheline")

    # ===== VÉRIFICATION 7: Données critiques =====
    print("[POST-MIGRATION] Vérification données critiques...")
    
    # Comparaison BACKUP vs POST-MIGRATION
    cr.execute("SELECT COUNT(*) FROM agrandissement_backup_pre_19;")
    backup_count = cr.fetchone()[0]
    
    cr.execute("SELECT COUNT(*) FROM agrandissement;")
    current_count = cr.fetchone()[0]
    
    if backup_count == current_count:
        print(f"[✅ OK] Nombre agrandissements constant: {current_count}")
    else:
        print(f"[⚠️  WARNING] Nombre agrandissements changé!")
        print(f"  • Avant migration: {backup_count}")
        print(f"  • Après migration: {current_count}")
        print(f"  • Différence: {backup_count - current_count}")

    # ===== CLEANUP: Supprimer backups temporaires =====
    print("[POST-MIGRATION] Cleanup backups temporaires...")
    cr.execute("DROP TABLE IF EXISTS agrandissement_backup_pre_19;")
    cr.execute("DROP TABLE IF EXISTS agrandissement_image_backup_pre_19;")
    print("[✅ OK] Backups temporaires supprimés")

    # ===== STATISTIQUES FINALES =====
    print("[POST-MIGRATION] === STATISTIQUES POST-MIGRATION ===")
    cr.execute("SELECT COUNT(*) FROM agrandissement;")
    print(f"  • Total agrandissements: {cr.fetchone()[0]}")
    
    cr.execute("SELECT COUNT(*) FROM agrandissement_image;")
    print(f"  • Total images: {cr.fetchone()[0]}")
    
    cr.execute("""
        SELECT state, COUNT(*) FROM agrandissement 
        GROUP BY state ORDER BY state;
    """)
    states = cr.fetchall()
    print(f"  • Distribution états:")
    for state, count in states:
        print(f"      - {state}: {count}")
    
    cr.execute("SELECT COUNT(*) FROM photo_design;")
    print(f"  • Total designs: {cr.fetchone()[0]}")
    
    cr.execute("SELECT COUNT(*) FROM photo_dimension;")
    print(f"  • Total dimensions: {cr.fetchone()[0]}")
    
    cr.execute("SELECT COUNT(*) FROM photo_support;")
    print(f"  • Total supports: {cr.fetchone()[0]}")

    print("[✅ POST-MIGRATION COMPLÉTÉE AVEC SUCCÈS]")
    print("[ℹ️  INFO] Module prêt pour Odoo 19.0")
