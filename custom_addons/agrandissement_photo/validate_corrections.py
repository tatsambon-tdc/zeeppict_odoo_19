#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de validation des corrections critiques
=============================================

Ce script vérifie que toutes les corrections apportées au module
agrandissement_photo ont été correctement implémentées.

Auteur : Expert Odoo 18.0
Date : 2024
"""

import os
import sys
import logging
from pathlib import Path

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class CorrectionsValidator:
    """
    Validateur des corrections critiques
    """
    
    def __init__(self, module_path):
        self.module_path = Path(module_path)
        self.errors = []
        self.warnings = []
        self.success = []
    
    def validate_file_exists(self, file_path, description):
        """Vérifie qu'un fichier existe"""
        full_path = self.module_path / file_path
        if full_path.exists():
            self.success.append(f"✓ {description}: {file_path}")
            return True
        else:
            self.errors.append(f"✗ {description}: {file_path} - FICHIER MANQUANT")
            return False
    
    def validate_file_content(self, file_path, required_content, description):
        """Vérifie le contenu d'un fichier"""
        full_path = self.module_path / file_path
        if not full_path.exists():
            self.errors.append(f"✗ {description}: {file_path} - FICHIER MANQUANT")
            return False
        
        try:
            with open(full_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            for item in required_content:
                if item in content:
                    self.success.append(f"✓ {description}: {item} trouvé dans {file_path}")
                else:
                    self.errors.append(f"✗ {description}: {item} MANQUANT dans {file_path}")
                    return False
            return True
        except Exception as e:
            self.errors.append(f"✗ {description}: Erreur lecture {file_path} - {e}")
            return False
    
    def validate_migration(self):
        """Valide la migration des données"""
        logger.info("🔍 Validation de la migration...")
        
        # Vérifier le fichier photo_design.py
        required_content = [
            '_auto_init',
            'rating = fields.Float',
            'designs_without_rating = self.search',
            'designs_without_rating.write({\'rating\': 4.5})'
        ]
        
        self.validate_file_content(
            'models/photo_design.py',
            required_content,
            'Migration rating field'
        )
    
    def validate_service(self):
        """Valide le service dédié"""
        logger.info("🔍 Validation du service dédié...")
        
        # Vérifier l'existence du service
        self.validate_file_exists('models/agrandissement_service.py', 'Service dédié')
        
        # Vérifier le contenu du service
        required_content = [
            'class AgrandissementService',
            'get_designs_with_metadata',
            'validate_design_id',
            'validate_configuration',
            'validate_image_upload',
            'create_agrandissement',
            'calculate_price',
            'check_user_permissions'
        ]
        
        self.validate_file_content(
            'models/agrandissement_service.py',
            required_content,
            'Méthodes du service'
        )
    
    def validate_controller_unification(self):
        """Valide l'unification des contrôleurs"""
        logger.info("🔍 Validation de l'unification des contrôleurs...")
        
        # Vérifier que l'ancien contrôleur a été supprimé
        old_controller = self.module_path / 'controllers/shop_override.py'
        if old_controller.exists():
            self.errors.append("✗ Ancien contrôleur non supprimé: controllers/shop_override.py")
        else:
            self.success.append("✓ Ancien contrôleur supprimé: controllers/shop_override.py")
        
        # Vérifier le contrôleur unifié
        required_content = [
            'class AgrandissementController',
            'configure_design',
            'add_design_to_cart',
            'get_designs',
            'create_design',
            'calculate_price',
            'create_agrandissement',
            'get_stats'
        ]
        
        self.validate_file_content(
            'controllers/agrandissement_controller.py',
            required_content,
            'Contrôleur unifié'
        )
    
    def validate_templates(self):
        """Valide les templates"""
        logger.info("🔍 Validation des templates...")
        
        # Vérifier les templates principaux
        templates_to_check = [
            'views/website_agrandissement_templates.xml'
        ]
        
        for template_file in templates_to_check:
            self.validate_file_exists(template_file, 'Template')
        
        # Vérifier le contenu des templates
        required_content = [
            'website_shop_designs',
            'website_design_configurator',
            'error_page',
            'photo.design',
            'design.rating'
        ]
        
        self.validate_file_content(
            'views/website_agrandissement_templates.xml',
            required_content,
            'Templates principaux'
        )
    
    def validate_imports(self):
        """Valide les imports"""
        logger.info("🔍 Validation des imports...")
        
        # Vérifier l'import du service dans models/__init__.py
        required_content = ['from . import agrandissement_service']
        self.validate_file_content(
            'models/__init__.py',
            required_content,
            'Import du service'
        )
        
        # Vérifier que l'ancien contrôleur n'est plus importé
        old_import = 'from . import shop_override'
        full_path = self.module_path / 'controllers/__init__.py'
        
        if full_path.exists():
            with open(full_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            if old_import in content:
                self.errors.append("✗ Ancien contrôleur encore importé dans controllers/__init__.py")
            else:
                self.success.append("✓ Ancien contrôleur retiré des imports")
    
    def validate_tests(self):
        """Valide les tests"""
        logger.info("🔍 Validation des tests...")
        
        # Vérifier l'existence des tests
        self.validate_file_exists('tests/test_corrections.py', 'Tests de correction')
        
        # Vérifier le contenu des tests
        required_content = [
            'TestAgrandissementCorrections',
            'test_01_migration_rating_field',
            'test_02_service_validation',
            'test_03_service_price_calculation',
            'test_04_service_designs_retrieval',
            'test_05_service_configuration_data',
            'test_06_image_upload_validation',
            'test_07_agrandissement_creation',
            'test_08_user_permissions',
            'test_09_controller_integration',
            'test_10_template_rendering',
            'test_11_data_consistency',
            'test_12_error_handling',
            'test_13_performance_optimization'
        ]
        
        self.validate_file_content(
            'tests/test_corrections.py',
            required_content,
            'Tests de correction'
        )
    
    def validate_security(self):
        """Valide la sécurité"""
        logger.info("🔍 Validation de la sécurité...")
        
        # Vérifier les fichiers de sécurité
        security_files = [
            'security/security.xml',
            'security/ir.model.access.csv'
        ]
        
        for security_file in security_files:
            self.validate_file_exists(security_file, 'Fichier de sécurité')
    
    def validate_performance(self):
        """Valide les optimisations de performance"""
        logger.info("🔍 Validation des optimisations de performance...")
        
        # Vérifier les optimisations dans le service
        performance_content = [
            'designs.mapped(\'creator\')',
            'designs.mapped(\'category_id\')',
            'designs.mapped(\'company_id\')',
            'dimensions.mapped(\'name\')',
            'supports.mapped(\'name\')',
            'prix_records.mapped(\'dimension_id\')'
        ]
        
        self.validate_file_content(
            'models/agrandissement_service.py',
            performance_content,
            'Optimisations de performance'
        )
    
    def run_all_validations(self):
        """Exécute toutes les validations"""
        logger.info("🚀 Début de la validation des corrections...")
        
        self.validate_migration()
        self.validate_service()
        self.validate_controller_unification()
        self.validate_templates()
        self.validate_imports()
        self.validate_tests()
        self.validate_security()
        self.validate_performance()
        
        # Affichage des résultats
        logger.info("\n" + "="*60)
        logger.info("📊 RÉSULTATS DE LA VALIDATION")
        logger.info("="*60)
        
        if self.success:
            logger.info(f"\n✅ SUCCÈS ({len(self.success)}):")
            for success in self.success:
                logger.info(f"  {success}")
        
        if self.warnings:
            logger.info(f"\n⚠️  AVERTISSEMENTS ({len(self.warnings)}):")
            for warning in self.warnings:
                logger.info(f"  {warning}")
        
        if self.errors:
            logger.info(f"\n❌ ERREURS ({len(self.errors)}):")
            for error in self.errors:
                logger.info(f"  {error}")
        
        # Résumé final
        total_checks = len(self.success) + len(self.warnings) + len(self.errors)
        success_rate = (len(self.success) / total_checks * 100) if total_checks > 0 else 0
        
        logger.info(f"\n📈 RÉSUMÉ:")
        logger.info(f"  Total des vérifications: {total_checks}")
        logger.info(f"  Succès: {len(self.success)}")
        logger.info(f"  Avertissements: {len(self.warnings)}")
        logger.info(f"  Erreurs: {len(self.errors)}")
        logger.info(f"  Taux de succès: {success_rate:.1f}%")
        
        if self.errors:
            logger.info(f"\n🔧 ACTIONS REQUISES:")
            logger.info("  - Corriger les erreurs listées ci-dessus")
            logger.info("  - Relancer la validation après correction")
            return False
        else:
            logger.info(f"\n🎉 VALIDATION RÉUSSIE!")
            logger.info("  Toutes les corrections ont été appliquées correctement.")
            return True


def main():
    """Fonction principale"""
    # Déterminer le chemin du module
    if len(sys.argv) > 1:
        module_path = sys.argv[1]
    else:
        # Chemin par défaut
        module_path = "addons/agrandissement_photo"
    
    # Vérifier que le module existe
    if not os.path.exists(module_path):
        logger.error(f"❌ Module non trouvé: {module_path}")
        sys.exit(1)
    
    # Créer le validateur et exécuter les validations
    validator = CorrectionsValidator(module_path)
    success = validator.run_all_validations()
    
    # Code de sortie
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main() 