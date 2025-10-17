# -*- coding: utf-8 -*-
"""
Contrôleur unifié pour le module agrandissement_photo
Compatible Odoo 19.0
=====================================================

Ce contrôleur gère :
- L’API REST (designs, agrandissements, stats)
- Les pages web configurateur et panier
- L’intégration avec le shop et le checkout d’Odoo

Auteur : Expert Odoo 19.0
Date : 2025
"""

import json
import logging
from datetime import datetime
from odoo import http, _
from odoo.http import request, Response, route
from odoo.exceptions import AccessError, ValidationError

_logger = logging.getLogger(__name__)

# =====================================================================
# CONTRÔLEUR PRINCIPAL - API + FRONT WEB
# =====================================================================
class AgrandissementController(http.Controller):
    """Contrôleur unifié pour les pages web et API REST du module."""

    # --------------------------------------------------------
    # OUTILS GÉNÉRIQUES
    # --------------------------------------------------------
    def _authenticate_user(self):
        """Vérifie que l’utilisateur courant est authentifié (pour l’API REST)."""
        if not request.env.user.has_group('base.group_user'):
            raise AccessError("Authentification requise")
        return request.env.user

    def _serialize_record(self, record, fields=None):
        """Convertit un record Odoo en dictionnaire JSON sérialisable."""
        if not record:
            return None
        if fields is None:
            fields = ['id', 'name', 'display_name']
        data = {}
        for field_name in fields:
            if field_name not in record._fields:
                continue
            field = record._fields[field_name]
            value = record[field_name]
            if field.type == 'many2one':
                data[field_name] = {'id': value.id, 'name': value.name} if value else None
            elif field.type in ('one2many', 'many2many'):
                data[field_name] = [{'id': rec.id, 'name': getattr(rec, 'name', str(rec.id))} for rec in value]
            elif field.type in ('datetime', 'date'):
                data[field_name] = value.isoformat() if value else None
            else:
                data[field_name] = value
        return data

    def _handle_error(self, error, status_code=400):
        """Retourne une réponse JSON d’erreur uniforme."""
        error_data = {
            'error': True,
            'message': str(error),
            'timestamp': datetime.now().isoformat(),
        }
        return Response(
            json.dumps(error_data, ensure_ascii=False),
            status=status_code,
            content_type='application/json',
        )

    # --------------------------------------------------------
    # PAGES WEB : CONFIGURATEUR ET PANIER
    # --------------------------------------------------------
    @route(['/agrandissement/configure_design/<int:design_id>'], type='http', auth='public', website=True)
    def configure_design(self, design_id, **kwargs):
        """Affiche la page de configuration d’un design spécifique."""
        try:
            service = request.env['agrandissement.service'].sudo()
            design = service.validate_design_id(design_id)
            config_data = service.get_configuration_data()

            # NE PAS créer de produit temporaire ici
            request.session['current_design_id'] = design.id

            values = {
                'design': design,
                'dimensions': config_data['dimensions'],
                'supports': config_data['supports'],
                'prix_dict': config_data['prix_dict'],
            }
            return request.render('agrandissement_photo.website_design_configurator', values)

        except ValidationError as e:
            _logger.error(f"Erreur validation design: {e}")
            return request.redirect('/agrandissement/error?message=Design%20invalide')
        except Exception as e:
            _logger.exception("Erreur configuration design")
            return request.redirect('/agrandissement/error?message=Erreur%20de%20configuration')

    @route(['/agrandissement/add_design_to_cart'], type='http', auth='public', website=True, methods=['POST'])
    def add_design_to_cart(self, **post):
        """Ajoute un agrandissement basé sur un design au panier (Odoo 19)."""
        try:
            service = request.env['agrandissement.service'].sudo()

            data = {
                'design_id': post.get('design_id'),
                'dimension_id': post.get('dimension_id'),
                'support_id': post.get('support_id'),
                'texte_personnalise': post.get('texte_personnalise', ''),
                'quantity': int(post.get('quantity', 1)),
                'user_images': request.httprequest.files.getlist('user_images'),
            }

            # Vérification : au moins une image doit être téléversée
            if not data['user_images']:
                raise ValidationError(_('Vous devez téléverser au moins une image avant de créer l\'agrandissement.'))

            # Créer l’agrandissement uniquement si toutes les données sont présentes
            agrandissement = service.create_agrandissement(data)
            design = agrandissement.design_id

            temp_product = request.env['product.template'].sudo().create({
                'name': f"Agrandissement - Design {design.id}",
                'is_agrandissement_product': True,
                'design_id': design.id,
                'list_price': agrandissement.prix_calcule,
                'sale_ok': True,
                'type': 'service',
                'website_published': True,
                'website_id': request.website.id,
            })

            request.session['current_design_id'] = design.id

            # Obtenir ou créer la commande website
            order = None
            try:
                order = request.website.sale_get_order(force_create=True)
            except Exception:
                order = None

            if not order:
                try:
                    order = request.cart
                except Exception:
                    order = None

                if not order:
                    try:
                        order = request.website._create_cart()
                    except Exception:
                        order = None

                if not order:
                    partner = None
                    try:
                        public_user = request.env.ref('base.public_user')
                        if request.env.user and request.env.user.id != public_user.id:
                            partner = request.env.user.partner_id
                    except Exception:
                        if request.env.user and request.env.user.login:
                            partner = request.env.user.partner_id

                    domain = [('state', '=', 'draft')]
                    if partner:
                        domain.append(('partner_id', '=', partner.id))
                    order = request.env['sale.order'].sudo().search(domain, limit=1)
                    if not order:
                        order_vals = {
                            'partner_id': partner.id if partner else False,
                            'company_id': request.env.company.id,
                            'user_id': request.env.user.id,
                            'website_id': request.website.id,
                        }
                        order = request.env['sale.order'].sudo().create(order_vals)

                    try:
                        request.session['sale_order_id'] = order.id
                        request.session['website_sale_cart_quantity'] = order.cart_quantity
                        request.cart = order
                    except Exception:
                        _logger.warning('Impossible d’écrire sale_order_id dans la session; le panier peut ne pas s’afficher.')

            # Ajouter la ligne au panier
            product = temp_product.product_variant_id
            if not product:
                raise ValidationError(_('Produit non disponible pour l\'ajout au panier.'))

            line = order.order_line.filtered(lambda l: l.product_id == product)
            if line:
                line.sudo().write({'product_uom_qty': line.product_uom_qty + data['quantity']})
            else:
                order.sudo().write({'order_line': [(0, 0, {
                    'product_id': product.id,
                    'product_uom_qty': data['quantity'],
                    'price_unit': temp_product.list_price,
                    'name': temp_product.name,
                })]})

            return request.redirect('/shop/cart')

        except ValidationError as e:
            _logger.error(f"Erreur validation ajout panier: {e}")
            return request.redirect('/agrandissement/error?message=Configuration%20invalide')
        except Exception as e:
            _logger.exception("Erreur ajout design au panier")
            return request.redirect('/agrandissement/error?message=Erreur%20lors%20de%20l\'ajout%20au%20panier')

    @route(['/agrandissement/error'], type='http', auth='public', website=True)
    def error_page(self, **kwargs):
        """Page d’erreur personnalisée."""
        message = kwargs.get('message', 'Une erreur est survenue')
        return request.render('agrandissement_photo.error_page', {'error_message': message})

    # --------------------------------------------------------
    # API REST - DESIGN, AGRANDISSEMENT ET STATISTIQUES
    # --------------------------------------------------------
    @http.route('/api/agrandissement_photo/designs', type='http', auth='user', methods=['GET'])
    def get_designs(self, **kwargs):
        """Récupère la liste des designs disponibles."""
        try:
            self._authenticate_user()
            service = request.env['agrandissement.service']
            domain = [('active', '=', True)]
            if kwargs.get('name'):
                domain.append(('name', 'ilike', kwargs['name']))
            if kwargs.get('category_id'):
                domain.append(('category_id', '=', int(kwargs['category_id'])))
            designs = service.get_designs_with_metadata(domain=domain)
            data = [self._serialize_record(d) for d in designs]
            return Response(
                json.dumps({'success': True, 'count': len(data), 'data': data}),
                content_type='application/json',
            )
        except Exception as e:
            _logger.exception("Erreur récupération designs")
            return self._handle_error(e)

    @http.route('/api/agrandissement_photo/designs', type='jsonrpc', auth='user', methods=['POST'])
    def create_design(self, **kwargs):
        """Crée un nouveau design."""
        try:
            self._authenticate_user()
            name = kwargs.get('name')
            image = kwargs.get('image')
            category_id = kwargs.get('category_id')

            if not name:
                raise ValidationError("Le nom du design est obligatoire")
            if not image:
                raise ValidationError("L'image du design est obligatoire")
            if not category_id:
                raise ValidationError("La catégorie est obligatoire")

            design = request.env['photo.design'].create({
                'name': name,
                'image': image,
                'image_illustration': kwargs.get('image_illustration', ''),
                'category_id': category_id,
                'rating': kwargs.get('rating', 4.5),
                'active': kwargs.get('active', True),
            })

            return {'success': True, 'message': 'Design créé avec succès', 'data': self._serialize_record(design)}
        except Exception as e:
            _logger.exception("Erreur création design")
            return {'error': True, 'message': str(e)}

    @http.route('/api/agrandissement_photo/calculate_price', type='jsonrpc', auth='user', methods=['POST'])
    def calculate_price(self, **kwargs):
        """Calcule le prix d’un agrandissement selon dimension/support."""
        try:
            self._authenticate_user()
            service = request.env['agrandissement.service']
            prix = service.calculate_price(int(kwargs['dimension_id']), int(kwargs['support_id']))
            return {'success': True, 'prix': prix}
        except Exception as e:
            _logger.exception("Erreur calcul prix")
            return {'error': True, 'message': str(e)}

    @http.route('/api/agrandissement_photo/stats', type='http', auth='user', methods=['GET'])
    def get_stats(self, **kwargs):
        """Retourne les statistiques globales du module."""
        try:
            self._authenticate_user()
            stats = {
                'categories_count': request.env['photo.category'].search_count([('active', '=', True)]),
                'designs_count': request.env['photo.design'].search_count([('active', '=', True)]),
                'dimensions_count': request.env['photo.dimension'].search_count([('active', '=', True)]),
                'supports_count': request.env['photo.support'].search_count([('active', '=', True)]),
                'prix_count': request.env['photo.prix'].search_count([('active', '=', True)]),
                'agrandissements_count': request.env['agrandissement'].search_count([]),
            }
            states = ['draft', 'configured', 'ordered', 'approved', 'in_production', 'shipped', 'cancelled']
            stats['agrandissements_by_state'] = {
                s: request.env['agrandissement'].search_count([('state', '=', s)]) for s in states
            }
            return Response(json.dumps({'success': True, 'data': stats}), content_type='application/json')
        except Exception as e:
            _logger.exception("Erreur récupération stats")
            return self._handle_error(e)


# =====================================================================
# EXTENSION SHOP / CHECKOUT (WebsiteSale)
# =====================================================================
try:
    from odoo.addons.website_sale.controllers.main import WebsiteSale
except Exception:
    WebsiteSale = None


class WebsiteSaleAgrandissement(WebsiteSale if WebsiteSale is not None else object):
    """Extension du contrôleur WebsiteSale pour le module agrandissement_photo."""

    @route(['/shop'], type='http', auth="public", website=True, sitemap=True)
    def shop(self, page=0, category=None, search='', ppg=False, **post):
        """Affiche la boutique avec les designs filtrables."""
        _logger.info("[AGRANDISSEMENT] Shop override - affichage des designs")
        domain = [('active', '=', True)]
        if post.get('category_filter'):
            domain.append(('category_id', '=', int(post['category_filter'])))
        if post.get('search_filter'):
            domain += ['|', ('name', 'ilike', post['search_filter']), ('description', 'ilike', post['search_filter'])]

        designs = request.env['photo.design'].sudo().search(domain)
        categories = request.env['photo.category'].sudo().search([('active', '=', True)])
        products = request.env['product.template'].sudo().search([
            ('design_id', 'in', designs.ids),
            ('is_agrandissement_product', '=', True)
        ])

        return request.render('agrandissement_photo.website_shop_designs', {
            'designs': designs,
            'products': products,
            'categories': categories,
            'search_filter': post.get('search_filter', ''),
            'category_filter': post.get('category_filter', ''),
            'total_designs': len(designs),
        })

    @route(['/shop/checkout'], type='http', auth="user", website=True)
    def checkout(self, **post):
        """Forcer la connexion avant validation de commande."""
        _logger.info("[CHECKOUT] Accès autorisé - utilisateur connecté.")
        try:
            return super().checkout(**post)
        except AttributeError:
            _logger.warning("[CHECKOUT] Méthode checkout non trouvée, redirection paiement.")
            return request.redirect('/shop/payment')
