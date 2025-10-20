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
            # Support d'edition: si order_line_id est fourni en query param,
            # charger l'agrandissement existant reli la ligne et prremplir le formulaire
            order_line_id = kwargs.get('order_line_id') or request.params.get('order_line_id')
            agrandissement = None
            order_line = None
            if order_line_id:
                try:
                    order_line = request.env['sale.order.line'].sudo().browse(int(order_line_id))
                    if order_line and order_line.exists() and order_line.agrandissement_id:
                        agrandissement = order_line.agrandissement_id.sudo()
                        # overwrite the design variable with the existing agrandissement design
                        design = agrandissement.design_id
                        # store in session so the add/update action can detect edit mode
                        request.session['current_agrandissement_id'] = agrandissement.id
                        request.session['current_order_line_id'] = order_line.id
                except Exception:
                    _logger.warning('Order line %s introuvable pour l\'edition', order_line_id)
            config_data = service.get_configuration_data()

            # NE PAS créer de produit temporaire ici
            # si on est en edition on a dja prrempli current_agrandissement_id
            if not request.session.get('current_agrandissement_id'):
                request.session['current_design_id'] = design.id
            else:
                # keep current_design_id consistent
                request.session['current_design_id'] = design.id

            # Récupérer la commande website courante (pour le badge panier)
            order = None
            try:
                order = request.website.sale_get_order(force_create=False)
            except Exception:
                order = None

            values = {
                'design': design,
                'dimensions': config_data['dimensions'],
                'supports': config_data['supports'],
                'prix_dict': config_data['prix_dict'],
                'website_sale_order': order,
                'agrandissement': agrandissement,
                'order_line': order_line,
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
                'current_agrandissement_id': post.get('current_agrandissement_id'),
                'current_order_line_id': post.get('current_order_line_id'),
            }

            # Vérification : au moins une image (nouvelle ou conservée) doit exister
            user_images = data.get('user_images') or []
            if not user_images:
                # If creating a new agrandissement: require at least one uploaded image
                if not data.get('current_agrandissement_id'):
                    raise ValidationError(_('Vous devez téléverser au moins une image avant de créer l\'agrandissement.'))

                # If editing an existing agrandissement: allow no new uploads as long as
                # at least one existing active image remains OR at least one existing image
                # has been explicitly kept in the form data. We only reject if the update
                # would leave the agrandissement without active images.
                try:
                    agr = request.env['agrandissement'].sudo().browse(int(data.get('current_agrandissement_id')))
                    if agr and agr.exists():
                        # Count currently active images
                        current_active_count = len(agr.image_ids.filtered(lambda i: i.active))
                        # If the client indicated kept images via existing_kept_count, use it
                        try:
                            existing_kept_count = int(request.params.get('existing_kept_count') or 0)
                        except Exception:
                            existing_kept_count = 0
                        if existing_kept_count > 0:
                            # client explicitly keeps some images: OK
                            pass
                        else:
                            # Fallback: inspect keep_image_<id> flags
                            keep_any = False
                            for img in agr.image_ids.filtered(lambda i: i.active):
                                if request.params.get(f'keep_image_{img.id}') in ('on', 'true', '1'):
                                    keep_any = True
                                    break
                            # If no keep flags and no current active images, it's invalid
                            if not keep_any and current_active_count == 0:
                                raise ValidationError(_('Vous devez téléverser au moins une image ou conserver une image existante.'))
                except ValidationError:
                    raise
                except Exception:
                    # If anything unexpected happens while checking existing images,
                    # fallback to the conservative behavior and require an upload.
                    raise ValidationError(_('Erreur lors de la vérification des images existantes. Veuillez téléverser au moins une image.'))

            # Créer l’agrandissement uniquement si toutes les données sont présentes
            agrandissement = None
            design = None
            if data.get('current_agrandissement_id'):
                try:
                    agrandissement = request.env['agrandissement'].sudo().browse(int(data.get('current_agrandissement_id')))
                    if agrandissement and agrandissement.exists():
                        # Update basic fields
                        agrandissement.sudo().write({
                            'dimension_id': int(data['dimension_id']),
                            'support_id': int(data['support_id']),
                            'texte_personnalise': data.get('texte_personnalise', ''),
                        })
                        # Preserve existing images according to checkboxes: keep_image_<id>
                        existing_keep_ids = []
                        # Only consider currently active images when deciding what to keep/remove
                        for img in agrandissement.image_ids.filtered(lambda i: i.active):
                            checkbox_name = f'keep_image_{img.id}'
                            if request.params.get(checkbox_name) in ('on', 'true', '1'):
                                existing_keep_ids.append(img.id)

                        # Remove images not kept (only active ones)
                        to_unlink = agrandissement.image_ids.filtered(lambda i: i.active and i.id not in existing_keep_ids)
                        if to_unlink:
                            try:
                                to_unlink.sudo().unlink()
                            except Exception:
                                _logger.exception('Impossible de supprimer certaines images lors de la mise à jour')

                        # Process newly uploaded images
                        service._process_uploaded_images(agrandissement, data.get('user_images') or [])

                        # After processing deletions and uploads, ensure at least one active image remains
                        active_images = agrandissement.image_ids.filtered(lambda i: i.active)
                        if not active_images:
                            # No active images left -> invalid
                            raise ValidationError(_('Vous devez téléverser au moins une image ou conserver une image existante.'))

                        agrandissement.sudo().action_configure()
                        design = agrandissement.design_id
                except Exception:
                    _logger.exception('Erreur lors de la mise à jour de l\'agrandissement existant')

            if not agrandissement:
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

            # Dernier recours : chercher/créer une commande draft et l'attacher à la session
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

            # Assurer que la session référence la commande website et le cart_quantity
            try:
                # Forcer un refresh des quantités côté serveur après création éventuelle
                cart_quantity = int(order.cart_quantity or 0)
                request.session['sale_order_id'] = order.id
                request.session['website_sale_cart_quantity'] = cart_quantity
                request.cart = order
            except Exception as err:
                _logger.warning('Impossible d’écrire sale_order_id ou website_sale_cart_quantity dans la session; le panier peut ne pas s’afficher. %s', err)

            # Ajouter ou mettre à jour la ligne au panier
            product = temp_product.product_variant_id
            if not product:
                raise ValidationError(_('Produit non disponible pour l\'ajout au panier.'))

            # assure order exists before manipulating ses lignes
            if not order:
                raise ValidationError(_('Impossible de récupérer ou créer une commande pour le panier.'))

            handled_line = False

            # Si on est en mode édition explicite (order_line fourni), mettre à jour cette ligne en priorité
            if data.get('current_order_line_id'):
                try:
                    order_line = request.env['sale.order.line'].sudo().browse(int(data.get('current_order_line_id')))
                    if order_line and order_line.exists():
                        order_line.sudo().write({
                            'product_id': product.id,
                            'product_uom_qty': data['quantity'],
                            'price_unit': temp_product.list_price,
                            'name': temp_product.name,
                            'agrandissement_id': agrandissement.id,
                        })
                        agrandissement.sudo().write({'order_line_id': order_line.id})
                        handled_line = True
                except Exception:
                    _logger.exception('Impossible de mettre à jour la ligne existante du panier')

            # Si la mise à jour par order_line n'a pas eu lieu, chercher une ligne existante par produit
            if not handled_line:
                line = order.order_line.filtered(lambda l: l.product_id == product)
                if line:
                    line = line.sudo()
                    line.write({'product_uom_qty': line.product_uom_qty + data['quantity']})
                    # Associer l'agrandissement à la ligne existante
                    try:
                        line.agrandissement_id = agrandissement
                        agrandissement.sudo().write({'order_line_id': line.id})
                    except Exception:
                        _logger.exception('Impossible d\'associer agrandissement à la ligne existante')
                else:
                    # Créer une nouvelle ligne si aucune correspondance
                    order.sudo().write({'order_line': [(0, 0, {
                        'product_id': product.id,
                        'product_uom_qty': data['quantity'],
                        'price_unit': temp_product.list_price,
                        'name': temp_product.name,
                        'agrandissement_id': agrandissement.id,
                                })]})
                    # récupérer la ligne créée et associer l'agrandissement inverse si nécessaire
                    try:
                        new_line = order.order_line.filtered(lambda l: l.product_id == product and l.agrandissement_id == agrandissement)
                        if new_line:
                            agrandissement.sudo().write({'order_line_id': new_line[0].id})
                    except Exception:
                        _logger.exception('Impossible de lier agrandissement -> order_line après création')
                            # --- Mettre à jour la session pour activer le badge du panier ---
            # Après avoir écrit/modifié la ligne, recalculer et forcer la mise à jour en session
            try:
                # Try to refresh computed fields when possible, but some environments
                # (or proxy objects) may not expose invalidate_cache on the record.
                try:
                    if hasattr(order, 'invalidate_cache') and callable(getattr(order, 'invalidate_cache')):
                        order.invalidate_cache()
                except Exception:
                    _logger.debug('invalidate_cache non disponible sur order, on saute le rafraîchissement')
                cart_quantity = int(order.cart_quantity or 0)
                request.session['website_sale_cart_quantity'] = cart_quantity
                request.session['sale_order_id'] = order.id
                request.cart = order
                _logger.info("[AGRANDISSEMENT] Panier mis à jour : %s article(s)", cart_quantity)
            except Exception as e:
                _logger.warning("Impossible de mettre à jour le badge du panier : %s", e)

            # If request comes from AJAX (fetch with X-Requested-With), return JSON to allow
            # the frontend to update the floating badge without a full page redirect.
            try:
                resp = {'success': True, 'cart_quantity': cart_quantity}
                # Robust AJAX detection: prefer X-Requested-With but accept other hints
                xhr = request.httprequest.headers.get('X-Requested-With')
                accept = request.httprequest.headers.get('Accept', '') or ''
                content_type = request.httprequest.headers.get('Content-Type', '') or getattr(request.httprequest, 'mimetype', '') or ''
                referer = request.httprequest.headers.get('Referer', '') or ''
                is_ajax = False
                if xhr and xhr == 'XMLHttpRequest':
                    is_ajax = True
                elif request.params.get('ajax') in ('1', 'true', 'on'):
                    is_ajax = True
                elif 'application/json' in accept:
                    is_ajax = True
                # Note: we intentionally do NOT treat multipart/form-data+referer as AJAX anymore
                # because a normal form POST would cause the browser to navigate to the JSON
                # response (which is undesirable). JSON responses must be requested explicitly
                # via X-Requested-With or Accept or a query param 'ajax'.
                if is_ajax:
                    return Response(json.dumps(resp, ensure_ascii=False), content_type='application/json')
            except Exception:
                # ignore and fallback to redirect
                pass

            return request.redirect('/shop/cart')

        except ValidationError as e:
            # Render the configurator again with an inline error message (better UX than redirect)
            _logger.error(f"Erreur validation ajout panier: {e}")
            try:
                config_data = service.get_configuration_data()
            except Exception:
                config_data = {'dimensions': [], 'supports': [], 'prix_dict': {}}
            order = None
            try:
                order = request.website.sale_get_order(force_create=False)
            except Exception:
                order = None
            values = {
                'design': request.env['photo.design'].browse(int(post.get('design_id'))) if post.get('design_id') else None,
                'dimensions': config_data.get('dimensions'),
                'supports': config_data.get('supports'),
                'prix_dict': config_data.get('prix_dict'),
                'website_sale_order': order,
                'agrandissement': agrandissement if 'agrandissement' in locals() else None,
                'order_line': order_line if 'order_line' in locals() else None,
                'error_message': str(e),
            }
            return request.render('agrandissement_photo.website_design_configurator', values)
        except Exception as e:
            _logger.exception("Erreur ajout design au panier")
            return request.redirect('/agrandissement/error?message=Erreur%20lors%20de%20l\'ajout%20au%20panier')

    @route(['/agrandissement/error'], type='http', auth='public', website=True)
    def error_page(self, **kwargs):
        """Page d’erreur personnalisée."""
        message = kwargs.get('message', 'Une erreur est survenue')
        order = None
        try:
            order = request.website.sale_get_order(force_create=False)
        except Exception:
            order = None
        return request.render('agrandissement_photo.error_page', {
            'error_message': message,
            'website_sale_order': order,
        })

    @route(['/agrandissement/delete_image'], type='jsonrpc', auth='public', website=True, methods=['POST'])
    def delete_image(self, **post):
        """Supprime immédiatement une image existante via AJAX.
        Paramètres attendus : image_id
        Retourne JSON {success: True} ou {success: False, error: 'msg'}
        """
        try:
            _logger.debug('[delete_image] post kwargs: %s', bool(post) and post or '{}')
            # 1) Try common sources first
            image_id = post.get('image_id') or request.params.get('image_id')

            # 2) If not found, try to parse raw body (handles JSON fetch and JSON-RPC envelopes)
            if not image_id:
                try:
                    raw = request.httprequest.get_data(as_text=True) or ''
                    _logger.debug('[delete_image] raw body: %s', raw[:1000])
                    if raw:
                        parsed = json.loads(raw)
                        # JSON-RPC envelope: params may contain our dict
                        if isinstance(parsed, dict) and 'params' in parsed and isinstance(parsed['params'], dict):
                            image_id = parsed['params'].get('image_id')
                        # Direct JSON payload: {"image_id": 123}
                        elif isinstance(parsed, dict) and 'image_id' in parsed:
                            image_id = parsed.get('image_id')
                except Exception as e:
                    _logger.debug('[delete_image] impossible de parser le body JSON: %s', e)

            if not image_id:
                _logger.warning('[delete_image] image_id introuvable après tentatives (post, params, body)')
                return {'success': False, 'error': 'image_id manquant'}

            # Le modèle s'appelle `photo.agrandissement.image` (dot notation)
            img = request.env['photo.agrandissement.image'].sudo().browse(int(image_id))
            if not img or not img.exists():
                return {'success': False, 'error': 'image introuvable'}

            # Before deleting, ensure we don't remove the last active image of the agrandissement
            try:
                agr = False
                if hasattr(img, 'agrandissement_id'):
                    agr = img.agrandissement_id
                # If agrandissement exists, check remaining active images excluding this one
                if agr and agr.exists():
                    remaining = agr.image_ids.filtered(lambda i: i.active and i.id != img.id)
                    if not remaining:
                        # Do not allow deleting the last active image
                        _logger.warning('Tentative de suppression de la dernière image pour agrandissement %s', agr.id)
                        return {'success': False, 'error': "Impossible de supprimer la dernière image. Conservez au moins une image."}

                # Soft-delete preferred: set active=False if the field exists
                try:
                    img.sudo().write({'active': False})
                    return {'success': True, 'message': 'image archived'}
                except Exception:
                    # fallback: unlink if soft-delete not supported
                    try:
                        img.sudo().unlink()
                        return {'success': True, 'message': 'image deleted'}
                    except Exception as e:
                        _logger.exception('Erreur suppression image via AJAX - unlink fallback')
                        return {'success': False, 'error': str(e)}
            except Exception as e:
                _logger.exception('Erreur lors de la vérification avant suppression image')
                return {'success': False, 'error': str(e)}
        except Exception as e:
            _logger.exception('delete_image exception')
            return {'success': False, 'error': str(e)}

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
    import importlib
    _mod = importlib.import_module('odoo.addons.website_sale.controllers.main')
    WebsiteSale = getattr(_mod, 'WebsiteSale', None)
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

        # Récupérer la commande website (pour le badge panier)
        order = None
        try:
            order = request.website.sale_get_order(force_create=False)
        except Exception:
            order = None

        return request.render('agrandissement_photo.website_shop_designs', {
            'designs': designs,
            'products': products,
            'categories': categories,
            'search_filter': post.get('search_filter', ''),
            'category_filter': post.get('category_filter', ''),
            'total_designs': len(designs),
            'website_sale_order': order,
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
