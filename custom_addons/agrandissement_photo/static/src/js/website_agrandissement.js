/**
 * JavaScript - Site Web Agrandissements Photo
 * ===========================================
 * 
 * Gestion des interactions e-commerce pour les agrandissements photos
 * Version compatible Odoo 18.0 - Site Public
 */

$(document).ready(function() {
    'use strict';
    
    console.log('JavaScript agrandissement_photo chargé !');
    
    // Initialisation du calculateur de prix
    function initializePriceCalculator() {
        console.log('Initialisation du calculateur de prix...');
        
        // Événements pour les radio buttons
        $('input[name="dimension_id"]').on('change', function() {
            console.log('Dimension changée:', $(this).val());
            updatePrice();
        });
        
        $('input[name="support_id"]').on('change', function() {
            console.log('Support changé:', $(this).val());
            updatePrice();
        });
        
        // Événements pour les select (fallback)
        $('#dimension_id, #support_id').on('change', function() {
            console.log('Select changé:', $(this).val());
            updatePrice();
        });
        
        // Initialisation
        updatePrice();
    }
    
    // Fonction de mise à jour du prix
    function updatePrice() {
        var dimId = $('input[name="dimension_id"]:checked').val() || $('#dimension_id').val();
        var supId = $('input[name="support_id"]:checked').val() || $('#support_id').val();
        var prix = 0.0;
        
        console.log('UpdatePrice - dimId:', dimId, 'supId:', supId);
        
        if (window.PHOTO_PRIX_DICT && dimId && supId) {
            var key = '(' + dimId + ', ' + supId + ')';
            prix = window.PHOTO_PRIX_DICT[key] || 0.0;
            console.log('Clé recherchée:', key, 'Prix trouvé:', prix);
        } else {
            console.log('Données manquantes - PHOTO_PRIX_DICT:', !!window.PHOTO_PRIX_DICT, 'dimId:', dimId, 'supId:', supId);
        }
        
        $('#calculated-price').text(prix.toFixed(2));
        
        // Mise à jour visuelle
        if (prix > 0) {
            $('#calculated-price').addClass('text-success').removeClass('text-muted');
        } else {
            $('#calculated-price').addClass('text-muted').removeClass('text-success');
        }
    }
    
    // Initialisation générale
    if ($('.product-configurator').length > 0) {
        initializePriceCalculator();
    }
    
    // Gestion des clics sur les cartes produit
    $(document).on('click', '.product-card', function() {
        var productId = $(this).data('product-id');
        if (productId) {
            window.location.href = '/shop/product/' + productId;
        }
    });
    
    // Gestion des clics sur configurer
    $(document).on('click', '.btn-configurer', function(e) {
        e.preventDefault();
        var productId = $(this).data('product-id');
        if (productId) {
            window.location.href = '/shop/product/' + productId;
        }
    });
    
    // Gestion du checkout pour utilisateurs non connectés
    $(document).on('click', '.btn-checkout, .btn-express-checkout', function(e) {
        // Vérifier si l'utilisateur est connecté
        var isPublicUser = $('.o_user_menu').length === 0 || 
                          $('.o_user_menu .dropdown-toggle').text().trim() === 'Connexion';
        
        if (isPublicUser) {
            e.preventDefault();
                // Rediriger vers la page de connexion
                window.location.href = '/web/login?redirect=' + encodeURIComponent(window.location.pathname);
            return false;
            }
            
            // Si l'utilisateur est connecté, continuer avec le checkout normal
        return true;
    });
    
    console.log('JavaScript agrandissement_photo initialisé avec succès !');
});
