# -*- coding: utf-8 -*-
"""
Service dédié pour la logique métier des agrandissements
========================================================

Ce service centralise toute la logique métier pour éviter la duplication
et assurer la cohérence des données.

Auteur : TATSAMBON
Date : 2024
"""

import json
import logging
import base64
import os
import mimetypes
from datetime import datetime
from odoo import models, api, fields, _
from odoo.exceptions import ValidationError, AccessError
import html

_logger = logging.getLogger(__name__)


class AgrandissementService(models.AbstractModel):
    """
    Service dédié pour la logique métier des agrandissements
    """
    _name = 'agrandissement.service'
    _description = 'Service Agrandissement'
    
    def _escape_for_js(self, data):
        """
        Échappe les données pour une utilisation sécurisée en JavaScript
        
        Args:
            data: Données à échapper
            
        Returns:
            Données échappées
        """
        if isinstance(data, dict):
            # Ne PAS échapper les clés, seulement les valeurs
            return {str(k): self._escape_for_js(v) for k, v in data.items()}
        elif isinstance(data, list):
            return [self._escape_for_js(item) for item in data]
        elif isinstance(data, str):
            # Échapper les caractères spéciaux pour JavaScript
            return html.escape(data, quote=False)
        else:
            return data

    # ============================================================================
    # MÉTHODES DE RÉCUPÉRATION DE DONNÉES
    # ============================================================================

    @api.model
    def get_designs_with_metadata(self, domain=None, limit=None, order='id'):
        """
        Récupère les designs avec métadonnées optimisées
        
        Args:
            domain (list): Domaine de recherche
            limit (int): Limite de résultats
            order (str): Ordre de tri (par défaut par ID)
            
        Returns:
            recordset: Designs avec métadonnées préchargées
        """
        if domain is None:
            domain = [('active', '=', True)]
        
        # Récupérer les designs avec préchargement optimisé
        # Utiliser 'id' par défaut pour éviter les problèmes d'accès au champ 'name'
        designs = self.env['photo.design'].search(domain, limit=limit, order=order)
        
        # Précharger les relations pour éviter les requêtes N+1
        if designs:
            # Précharger toutes les relations en une seule fois
            designs.mapped('creator')
            designs.mapped('category_id')
            designs.mapped('company_id')
            
            # Précharger les métadonnées supplémentaires
            designs.mapped('create_date')
            designs.mapped('write_date')
            designs.mapped('rating')
        
        return designs

    @api.model
    def get_configuration_data(self):
        """
        Récupère les données de configuration (dimensions, supports, prix)
        
        Returns:
            dict: Données de configuration
        """
        # Récupérer les dimensions actives avec préchargement
        dimensions = self.env['photo.dimension'].search([
            ('active', '=', True)
        ], order='longueur, largeur')
        
        # Récupérer les supports actifs avec préchargement
        supports = self.env['photo.support'].search([
            ('active', '=', True)
        ], order='matiere')
        
        # Précharger les relations pour éviter les requêtes N+1
        if dimensions:
            dimensions.mapped('name')
            dimensions.mapped('longueur')
            dimensions.mapped('largeur')
        
        if supports:
            supports.mapped('matiere')
            supports.mapped('description')
        
        # Préparer le dictionnaire des prix avec optimisation
        prix_records = self.env['photo.prix'].search([('active', '=', True)])
        
        # Précharger les relations des prix
        if prix_records:
            prix_records.mapped('dimension_id')
            prix_records.mapped('support_id')
        
        prix_dict = {}
        _logger.info(f"[PRIX] Création dictionnaire prix - {len(prix_records)} enregistrements trouvés")
        
        for prix in prix_records:
            # Format plus simple pour JavaScript
            key = f"{prix.dimension_id.id}_{prix.support_id.id}"
            prix_dict[key] = prix.prix
            _logger.info(f"[PRIX] Clé: {key} = {prix.prix}€ (Dimension: {prix.dimension_id.name}, Support: {prix.support_id.matiere})")
        
        _logger.info(f"[PRIX] Dictionnaire créé avec {len(prix_dict)} clés: {list(prix_dict.keys())}")
        
        # Retourner le dictionnaire sans échappement HTML
        _logger.info(f"[PRIX] Dictionnaire prêt pour JavaScript")
        
        return {
            'dimensions': dimensions,
            'supports': supports,
            'prix_dict': prix_dict,
        }

    # ============================================================================
    # MÉTHODES DE VALIDATION
    # ============================================================================

    @api.model
    def validate_design_id(self, design_id):
        """
        Valide un ID de design
        
        Args:
            design_id: ID du design à valider
            
        Returns:
            recordset: Design validé
            
        Raises:
            ValidationError: Si le design n'est pas valide
        """
        try:
            design_id = int(design_id)
        except (ValueError, TypeError):
            raise ValidationError(_("ID de design invalide"))
        
        design = self.env['photo.design'].browse(design_id)
        if not design.exists():
            raise ValidationError(_("Design non trouvé"))
        
        if not design.active:
            raise ValidationError(_("Design inactif"))
        
        # S'assurer que le design est bien chargé
        design.ensure_one()
        
        return design

    @api.model
    def validate_configuration(self, data):
        """
        Valide la configuration d'un agrandissement
        
        Args:
            data (dict): Données de configuration
            
        Returns:
            dict: Données validées
            
        Raises:
            ValidationError: Si la configuration est invalide
        """
        errors = []
        
        # Valider design_id
        if not data.get('design_id'):
            errors.append(_("Design requis"))
        
        # Valider dimension_id
        if not data.get('dimension_id'):
            errors.append(_("Dimension requise"))
        else:
            try:
                dimension = self.env['photo.dimension'].browse(int(data['dimension_id']))
                if not dimension.exists() or not dimension.active:
                    errors.append(_("Dimension invalide"))
            except (ValueError, TypeError):
                errors.append(_("ID de dimension invalide"))
        
        # Valider support_id
        if not data.get('support_id'):
            errors.append(_("Support requis"))
        else:
            try:
                support = self.env['photo.support'].browse(int(data['support_id']))
                if not support.exists() or not support.active:
                    errors.append(_("Support invalide"))
            except (ValueError, TypeError):
                errors.append(_("ID de support invalide"))
        
        # Valider quantité
        quantity = data.get('quantity', 1)
        try:
            quantity = int(quantity)
            if quantity < 1 or quantity > 10:
                errors.append(_("Quantité doit être entre 1 et 10"))
        except (ValueError, TypeError):
            errors.append(_("Quantité invalide"))
        
        if errors:
            raise ValidationError("\n".join(errors))
        
        return data

    @api.model
    def validate_image_upload(self, file):
        """
        Valide un upload d'image
        
        Args:
            file: Fichier à valider
            
        Returns:
            str: Données base64 validées
            
        Raises:
            ValidationError: Si le fichier est invalide
        """
        if not file or not file.filename:
            raise ValidationError(_("Fichier requis"))
        
        # Lire le contenu du fichier
        file_content = file.read()
        
        # Vérifier la taille (max 10MB)
        if len(file_content) > 10 * 1024 * 1024:
            raise ValidationError(_("Fichier trop volumineux (max 10MB)"))
        
        # Vérifier l'extension et le type MIME
        filename = file.filename.lower()
        allowed_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.webp']
        
        if not any(filename.endswith(ext) for ext in allowed_extensions):
            raise ValidationError(_("Extension non autorisée"))
        
        # Vérifier le type MIME avec mimetypes
        mime_type, _ = mimetypes.guess_type(filename)
        if mime_type:
            allowed_types = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
            if mime_type not in allowed_types:
                raise ValidationError(_("Type de fichier non autorisé"))
        
        # Vérification basique du contenu (signatures de fichiers)
        if len(file_content) >= 2:
            # JPEG signature: FF D8 FF
            if file_content[:2] == b'\xff\xd8':
                pass  # JPEG valide
            # PNG signature: 89 50 4E 47
            elif file_content[:4] == b'\x89PNG':
                pass  # PNG valide
            # GIF signature: 47 49 46 38
            elif file_content[:4] in [b'GIF8', b'GIF9']:
                pass  # GIF valide
            # WebP signature: 52 49 46 46 ... 57 45 42 50
            elif file_content[:4] == b'RIFF' and file_content[8:12] == b'WEBP':
                pass  # WebP valide
            else:
                raise ValidationError(_("Format de fichier non reconnu"))
        
        # Convertir en base64
        try:
            return base64.b64encode(file_content).decode('utf-8')
        except Exception:
            raise ValidationError(_("Erreur lors du traitement du fichier"))

    # ============================================================================
    # MÉTHODES DE CRÉATION
    # ============================================================================

    @api.model
    def create_agrandissement(self, data):
        """
        Crée un agrandissement avec validation
        
        Args:
            data (dict): Données de l'agrandissement
            
        Returns:
            recordset: Agrandissement créé
        """
        # Valider les données
        validated_data = self.validate_configuration(data)
        
        # Pré-traiter et valider les images uploadées (obligatoire)
        validated_images = []
        if 'user_images' in data:
            images = data.get('user_images') or []
            for f in images:
                try:
                    img_b64 = self.validate_image_upload(f)
                    validated_images.append({'filename': f.filename, 'data': img_b64})
                except ValidationError as e:
                    _logger.warning(f"Image rejetée durant la validation initiale: {getattr(f, 'filename', 'unknown')} - {e}")

        if not validated_images:
            raise ValidationError(_('Au moins une image utilisateur valide est requise pour enregistrer l\'agrandissement.'))

        # Créer l'agrandissement
        agrandissement_vals = {
            'design_id': int(validated_data['design_id']),
            'dimension_id': int(validated_data['dimension_id']),
            'support_id': int(validated_data['support_id']),
            'texte_personnalise': validated_data.get('texte_personnalise', ''),
            'state': 'configured',
        }

        agrandissement = self.env['agrandissement'].create(agrandissement_vals)

        # Créer les enregistrements d'images validées
        for img in validated_images:
            try:
                self.env['photo.agrandissement.image'].create({
                    'name': img['filename'],
                    'image': img['data'],
                    'agrandissement_id': agrandissement.id,
                })
            except Exception as e:
                # Journaliser mais ne pas annuler la création de l'agrandissement
                _logger.exception(f"Impossible de sauver l'image {img['filename']} pour agrandissement {agrandissement.id}: {e}")

        return agrandissement

    @api.model
    def _process_uploaded_images(self, agrandissement, images):
        """
        Traite les images uploadées pour un agrandissement
        
        Args:
            agrandissement: Agrandissement cible
            images: Liste d'images uploadées
        """
        for img in images:
            if img and img.filename:
                try:
                    # Valider et convertir l'image
                    img_data = self.validate_image_upload(img)
                    
                    # Créer l'enregistrement d'image
                    self.env['photo.agrandissement.image'].create({
                        'name': img.filename,
                        'image': img_data,
                        'agrandissement_id': agrandissement.id,
                    })
                except ValidationError as e:
                    _logger.warning(f"Image rejetée {img.filename}: {e}")
                    continue

    # ============================================================================
    # MÉTHODES DE CALCUL
    # ============================================================================

    @api.model
    def calculate_price(self, dimension_id, support_id):
        """
        Calcule le prix pour une combinaison dimension/support
        
        Args:
            dimension_id (int): ID de la dimension
            support_id (int): ID du support
            
        Returns:
            float: Prix calculé
        """
        prix_record = self.env['photo.prix'].search([
            ('dimension_id', '=', dimension_id),
            ('support_id', '=', support_id),
            ('active', '=', True)
        ], limit=1)
        
        return prix_record.prix if prix_record else 0.0

    @api.model
    def get_price_matrix(self):
        """
        Récupère la matrice complète des prix
        
        Returns:
            dict: Matrice des prix
        """
        prix_records = self.env['photo.prix'].search([('active', '=', True)])
        matrix = {}
        
        for prix in prix_records:
            key = f"({prix.dimension_id.id}, {prix.support_id.id})"
            matrix[key] = prix.prix
        
        return matrix

    # ============================================================================
    # MÉTHODES DE SÉCURITÉ
    # ============================================================================

    @api.model
    def check_user_permissions(self, user=None):
        """
        Vérifie les permissions de l'utilisateur
        
        Args:
            user: Utilisateur à vérifier (défaut: utilisateur courant)
            
        Returns:
            bool: True si autorisé
            
        Raises:
            AccessError: Si non autorisé
        """
        if user is None:
            user = self.env.user
        
        # Vérifier si l'utilisateur est connecté
        if not user.has_group('base.group_user'):
            raise AccessError(_("Utilisateur non connecté"))
        
        # Vérifier les permissions spécifiques au module
        if not user.has_group('agrandissement_photo.group_user'):
            raise AccessError(_("Permissions insuffisantes"))
        
        return True 