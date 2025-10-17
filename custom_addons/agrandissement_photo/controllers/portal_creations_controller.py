from odoo import http
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal
import logging
from odoo import fields

_logger = logging.getLogger(__name__)


class PortalCreationsController(CustomerPortal):

    @http.route(['/my/creations', '/my/creations/page/<int:page>'], type='http', auth="public", website=True)
    def portal_my_creations(self, page=1, **kw):
        """Page des créations de l'utilisateur"""
        # Vérifier que l'utilisateur est connecté (pas un utilisateur public)
        if request.env.user._is_public():
            return request.redirect('/my')
        
        values = self._prepare_portal_layout_values()
        
        # Récupérer les créations de l'utilisateur
        partner = request.env.user.partner_id
        
        # Récupérer les paramètres de filtrage
        category_filter = kw.get('category', '')
        search_filter = kw.get('search', '')
        
        # Construire le domaine de recherche
        domain = [('creator', '=', request.env.user.id)]
        
        # Filtre par catégorie
        if category_filter:
            domain.append(('category_id', '=', int(category_filter)))
        
        # Filtre par recherche (nom ou description)
        if search_filter:
            domain.append('|')
            domain.append(('name', 'ilike', search_filter))
            domain.append(('description', 'ilike', search_filter))
        
        # Rechercher les designs créés par l'utilisateur avec filtres
        designs = request.env['photo.design'].search(domain)
        
        # Récupérer toutes les catégories pour le filtre
        categories = request.env['photo.category'].search([('active', '=', True)])
        
        # Récupérer tous les IDs des designs
        design_ids = designs.ids
        
        # OPTIMISATION DES REQUÊTES - Calculer en une seule requête le nombre de PRODUITS commandés pour tous les designs
        agrandissement_counts = {}
        if design_ids:
            # Requête SQL optimisée pour compter les PRODUITS commandés (pas les agrandissements)
            request.env.cr.execute("""
                SELECT a.design_id, COALESCE(SUM(sol.product_uom_qty), 0) as count
                FROM agrandissement a
                LEFT JOIN product_product pp ON a.product_id = pp.id
                LEFT JOIN sale_order_line sol ON pp.id = sol.product_id
                LEFT JOIN sale_order so ON sol.order_id = so.id
                WHERE a.design_id = ANY(%s) 
                AND a.active = true
                AND so.state IN ('sale', 'done')
                GROUP BY a.design_id
            """, (design_ids,))
            
            for design_id, count in request.env.cr.fetchall():
                agrandissement_counts[design_id] = int(count)
        
        # Préparer les données du tableau de bord pour chaque design
        dashboard_data = []
        for design in designs:
            # Vérifier les permissions de l'utilisateur pour les agrandissements
            has_agrandissement_access = request.env.user.has_group('agrandissement_photo.group_agrandissement_photo_user')
            
            # CALCUL EN TEMPS RÉEL - Récupérer le nombre d'agrandissements commandés
            agrandissements_count = agrandissement_counts.get(design.id, 0)
            
            # Récupérer la note du design
            note = design.rating or 0.0
            
            dashboard_data.append({
                'design': design,
                'categorie': design.category_id.name if design.category_id else 'Non classé',
                'note': note,
                'commandes_agrandissements': agrandissements_count,
                'has_agrandissement_access': has_agrandissement_access
            })
        
        # Supprimer la section "Mes Agrandissements" - on ne calcule plus agrandissements_count
        agrandissements_count = 0
        
        # Debug: afficher les créations et les comptages
        _logger.info(f"Designs trouvés: {len(designs)}")
        _logger.info(f"Design IDs: {design_ids}")
        _logger.info(f"Comptages d'agrandissements: {agrandissement_counts}")
        _logger.info(f"Données tableau de bord: {len(dashboard_data)}")
        
        # Debug spécifique pour le design 13 (TESTI)
        if 13 in design_ids:
            testi_count = agrandissement_counts.get(13, 0)
            _logger.info(f"Design 13 (TESTI) - Comptage: {testi_count}")
        
        # Si l'utilisateur n'a pas de créations, afficher un message
        if not dashboard_data:
            values.update({
                'dashboard_data': [],
                'partner': partner,
                'page_name': 'creations',
                'no_creations': True,
                'categories': categories,
                'current_category': category_filter or '',
                'current_search': search_filter or '',
            })
            return request.render('agrandissement_photo.portal_my_creations', values)
        
        # Préparer les données pour l'affichage
        values.update({
            'dashboard_data': dashboard_data,
            'partner': partner,
            'page_name': 'creations',
            'categories': categories,
            'current_category': category_filter or '',
            'current_search': search_filter or '',
        })
        
        return request.render('agrandissement_photo.portal_my_creations', values)

    @http.route(['/my/creations/upload'], type='http', auth="public", website=True)
    def portal_upload_design(self, **kw):
        """Page pour téléverser un nouveau design"""
        # Vérifier que l'utilisateur est connecté (pas un utilisateur public)
        if request.env.user._is_public():
            return request.redirect('/my')
        
        values = self._prepare_portal_layout_values()
        partner = request.env.user.partner_id
        
        # Récupérer les catégories disponibles
        categories = request.env['photo.category'].search([('active', '=', True)])
        
        values.update({
            'categories': categories,
            'partner': partner,
            'page_name': 'upload_design',
        })
        
        return request.render('agrandissement_photo.portal_upload_design', values)

    @http.route(['/my/creations/upload/submit'], type='http', auth="public", website=True, methods=['POST'], csrf=False)
    def portal_submit_design(self, **kw):
        """Soumettre un nouveau design"""
        # Vérifier que l'utilisateur est connecté (pas un utilisateur public)
        if request.env.user._is_public():
            return request.redirect('/my')
        
        partner = request.env.user.partner_id
        
        try:
            # Récupérer les données du formulaire
            name = kw.get('name', '').strip()
            category_id = int(kw.get('category_id', 0))
            description = kw.get('description', '').strip()
            
            # Validation des données
            if not name:
                return request.redirect('/my/creations/upload?error=no_name')
            
            if not category_id:
                return request.redirect('/my/creations/upload?error=no_category')
            
            # Récupérer l'image (obligatoire)
            image_file = kw.get('image')
            if not image_file:
                _logger.error("Tentative de création de design sans image")
                return request.redirect('/my/creations/upload?error=no_image')
            
            # Validation supplémentaire du fichier
            if hasattr(image_file, 'filename') and not image_file.filename:
                _logger.error("Fichier image vide détecté")
                return request.redirect('/my/creations/upload?error=invalid_image')
            
            # Traiter l'image uploadée
            image_data = None
            if hasattr(image_file, 'read'):
                # Lire les données binaires de l'image
                image_data = image_file.read()
                # Encoder en base64
                import base64
                image_data = base64.b64encode(image_data).decode('utf-8')
            else:
                # Si ce n'est pas un fichier, essayer de le traiter directement
                image_data = image_file
            
            # Créer le design
            design_vals = {
                'name': name,
                'category_id': category_id,
                'creator': request.env.user.id,
                'active': True,
            }
            
            # Ajouter la description si fournie
            if description:
                design_vals['description'] = description
            
                         # Validation finale obligatoire de l'image
            if not image_data:
                 _logger.error("Tentative de création de design sans données d'image")
                 return request.redirect('/my/creations/upload?error=no_image_data')
             
             # Ajouter l'image (obligatoire)
            design_vals['image'] = image_data
             
             # Validation supplémentaire avant création
            if len(image_data) < 100:  # Vérification basique de la taille
                 _logger.error("Image trop petite ou invalide")
                 return request.redirect('/my/creations/upload?error=invalid_image_size')
             
            design = request.env['photo.design'].create(design_vals)
            
            # Rediriger vers la page des créations avec un message de succès
            return request.redirect('/my/creations?success=design_created')
            
        except Exception as e:
            # Log l'erreur pour le débogage
            _logger.error(f"Erreur lors de la création du design: {str(e)}")
            _logger.error(f"Type de l'image: {type(image_file) if 'image_file' in locals() else 'Non défini'}")
            return request.redirect('/my/creations/upload?error=1')

    @http.route(['/my/creations/design/<int:design_id>'], type='http', auth="public", website=True)
    def portal_design_detail(self, design_id, **kw):
        """Page de détail d'un design"""
        # Vérifier que l'utilisateur est connecté (pas un utilisateur public)
        if request.env.user._is_public():
            return request.redirect('/my')
        
        values = self._prepare_portal_layout_values()
        partner = request.env.user.partner_id
        
        # Récupérer le design (seulement si créé par l'utilisateur)
        design = request.env['photo.design'].search([
            ('id', '=', design_id),
            ('creator', '=', request.env.user.id)
        ])
        
        if not design:
            return request.redirect('/my/creations')
        
        # Récupérer les agrandissements utilisant ce design
        agrandissements = request.env['agrandissement'].search([
            ('design_id', '=', design.id),
            ('creator', '=', request.env.user.id)
        ])
        
        values.update({
            'design': design,
            'agrandissements': agrandissements,
            'partner': partner,
            'page_name': 'design_detail',
        })
        
        return request.render('agrandissement_photo.portal_design_detail', values)

    @http.route(['/my/creations/agrandissement/<int:agrandissement_id>'], type='http', auth="public", website=True)
    def portal_agrandissement_detail(self, agrandissement_id, **kw):
        """Page de détail d'un agrandissement"""
        # Vérifier que l'utilisateur est connecté (pas un utilisateur public)
        if request.env.user._is_public():
            return request.redirect('/my')
        
        values = self._prepare_portal_layout_values()
        partner = request.env.user.partner_id
        
        # Récupérer l'agrandissement (seulement si créé par l'utilisateur)
        agrandissement = request.env['agrandissement'].search([
            ('id', '=', agrandissement_id),
            ('creator', '=', request.env.user.id)
        ])
        
        if not agrandissement:
            return request.redirect('/my/creations')
        
        values.update({
            'agrandissement': agrandissement,
            'partner': partner,
            'page_name': 'agrandissement_detail',
        })
        
        return request.render('agrandissement_photo.portal_agrandissement_detail', values) 