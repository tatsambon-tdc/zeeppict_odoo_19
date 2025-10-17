# -*- coding: utf-8 -*-
"""
Debug de la sécurisation du checkout
====================================

Script pour diagnostiquer pourquoi la redirection ne fonctionne pas.

Auteur : Expert Odoo 18.0
Date : 2024
"""

import logging

_logger = logging.getLogger(__name__)


def test_checkout_debug(env):
    """
    Test de debug pour la sécurisation du checkout
    
    Args:
        env: Environnement Odoo
    """
    _logger.info("=" * 60)
    _logger.info("DEBUG SÉCURISATION CHECKOUT")
    _logger.info("=" * 60)
    
    try:
        # Test 1: Vérifier que le contrôleur est chargé
        _logger.info("Test 1: Vérification du contrôleur")
        
        # Récupérer le contrôleur
        controller_class = None
        for route in env['ir.http']._get_endpoint_class('WebsiteSaleAgrandissement'):
            controller_class = route
            break
        
        if controller_class:
            _logger.info("✅ Contrôleur WebsiteSaleAgrandissement trouvé")
            _logger.info(f"   Classe: {controller_class}")
        else:
            _logger.error("❌ Contrôleur WebsiteSaleAgrandissement NON TROUVÉ")
            return False
        
        # Test 2: Vérifier les méthodes
        _logger.info("Test 2: Vérification des méthodes")
        
        methods_to_check = [
            '_check_user_authenticated',
            'checkout',
            'checkout_with_path',
            'cart'
        ]
        
        for method_name in methods_to_check:
            if hasattr(controller_class, method_name):
                _logger.info(f"✅ Méthode {method_name} trouvée")
            else:
                _logger.error(f"❌ Méthode {method_name} MANQUANTE")
        
        # Test 3: Vérifier les routes enregistrées
        _logger.info("Test 3: Vérification des routes")
        
        routes_to_check = [
            '/shop/checkout',
            '/shop/cart',
            '/shop/confirm_order',
            '/shop/payment'
        ]
        
        for route in routes_to_check:
            _logger.info(f"   Route {route}: {'✅' if route in str(controller_class) else '❌'}")
        
        # Test 4: Test avec utilisateur public
        _logger.info("Test 4: Test avec utilisateur public")
        
        public_user = env.ref('base.public_user')
        original_user = env.user
        env.user = public_user
        
        _logger.info(f"   Utilisateur public: ID={public_user.id}, Login={public_user.login}")
        _logger.info(f"   Groupe user: {public_user.has_group('base.group_user')}")
        
        # Test 5: Test avec utilisateur normal
        _logger.info("Test 5: Test avec utilisateur normal")
        
        normal_user = env['res.users'].search([('id', '!=', public_user.id)], limit=1)
        if normal_user:
            env.user = normal_user
            _logger.info(f"   Utilisateur normal: ID={normal_user.id}, Login={normal_user.login}")
            _logger.info(f"   Groupe user: {normal_user.has_group('base.group_user')}")
        else:
            _logger.error("   Aucun utilisateur normal trouvé")
        
        # Restaurer l'utilisateur original
        env.user = original_user
        
        # Test 6: Vérifier les logs
        _logger.info("Test 6: Instructions de test manuel")
        _logger.info("   1. Déconnecte-toi complètement")
        _logger.info("   2. Va sur http://localhost:8069/shop/checkout")
        _logger.info("   3. Vérifie les logs pour voir si le contrôleur est appelé")
        _logger.info("   4. Vérifie si la redirection fonctionne")
        
        return True
        
    except Exception as e:
        _logger.error(f"Erreur lors du debug: {e}")
        return False


def force_checkout_redirect(env):
    """
    Force la redirection du checkout (test manuel)
    """
    _logger.info("=" * 60)
    _logger.info("FORCE REDIRECTION CHECKOUT")
    _logger.info("=" * 60)
    
    try:
        # Simuler un accès au checkout
        _logger.info("Simulation d'accès au checkout...")
        
        # Créer une requête de test
        from odoo.http import request
        from odoo.addons.website_sale.controllers.main import WebsiteSale
        
        # Récupérer le contrôleur
        controller = WebsiteSaleAgrandissement()
        
        # Tester la méthode d'authentification
        is_auth = controller._check_user_authenticated()
        _logger.info(f"Résultat authentification: {is_auth}")
        
        if not is_auth:
            _logger.info("Redirection vers: /web/login?redirect=/shop/checkout")
        else:
            _logger.info("Redirection vers: /shop/cart")
        
        return True
        
    except Exception as e:
        _logger.error(f"Erreur lors du test: {e}")
        return False


if __name__ == "__main__":
    # Pour exécuter dans le shell Odoo:
    # exec(open('addons/agrandissement_photo/test_checkout_debug.py').read())
    # test_checkout_debug(env)
    # force_checkout_redirect(env)
    pass 