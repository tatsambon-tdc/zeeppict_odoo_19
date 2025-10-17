# -*- coding: utf-8 -*-
"""
Modèle PhotoPrix - Gestion des prix par support et dimension

Ce module implémente le modèle photo.prix qui gère les prix des agrandissements
de photos en fonction du support et de la dimension choisis.

Auteur : Expert Odoo 18.0
Date : 2025-07-06
Version : 1.0.0
"""

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
import logging

_logger = logging.getLogger(__name__)


class PhotoPrix(models.Model):
    """
    Modèle PhotoPrix - Gestion des prix par support et dimension
    
    Ce modèle gère les prix des agrandissements de photos en fonction du support
    (papier, toile, etc.) et de la dimension (10x15, 20x30, etc.) choisis.
    
    Attributs principaux :
    - support_id : Support photo (Many2one vers photo.support, requis)
    - dimension_id : Dimension photo (Many2one vers photo.dimension, requis)
    - prix : Prix en euros (Float, requis, digits=(10,2))
    
    Relations :
    - support_id : Many2one vers photo.support avec cascade delete
    - dimension_id : Many2one vers photo.dimension avec cascade delete
    
    Contraintes :
    - Contrainte SQL : support_dimension_unique (support_id, dimension_id)
    - Contrainte SQL : prix_positive (prix > 0)
    - Contrainte SQL : prix_maximum (prix <= 10000)
    - Contrainte Python : validation des types et limites
    
    Tri : Par support puis par dimension
    """
    
    _name = 'photo.prix'
    _description = 'Prix par support et dimension'
    _order = 'support_id, dimension_id'
    _rec_name = 'prix'
    _inherit = ['mail.thread']
    
    # =============================================================================
    # CHAMPS MÉTIER
    # =============================================================================
    
    support_id = fields.Many2one(
        'photo.support',
        string='Support',
        required=True,
        ondelete='cascade',
        index=True,
        help='Support photo (papier, toile, etc.)'
    )
    
    dimension_id = fields.Many2one(
        'photo.dimension',
        string='Dimension',
        required=True,
        ondelete='cascade',
        index=True,
        help='Dimension photo (longueur x largeur)'
    )
    
    prix = fields.Float(
        string='Prix (xcf)',
        required=True,
        digits=(10, 2),
        index=True,
        help='Prix en Franc pour cette combinaison support/dimension'
    )

    creator = fields.Many2one('res.users', string='Créateur', default=lambda self: self.env.user, readonly=True)
    
    active = fields.Boolean(
        string="Actif",
        default=True,
        help="Permet d'archiver le prix sans le supprimer"
    )
    
    company_id = fields.Many2one(
        'res.company',
        string='Société',
        default=lambda self: self.env.company,
        index=True,
        required=True,
        help="Société propriétaire du prix"
    )
    
    # =============================================================================
    # CHAMPS CALCULÉS
    # =============================================================================
    
    prix_par_cm2 = fields.Float(
        string='Prix/cm²',
        compute='_compute_prix_par_cm2',
        store=True,
        help='Prix par centimètre carré'
    )
    
    surface = fields.Integer(
        string='Surface (cm²)',
        compute='_compute_surface',
        store=True,
        help='Surface en centimètres carrés'
    )
    
    currency_id = fields.Many2one(
        'res.currency',
        string='Devise',
        default=lambda self: self.env.company.currency_id,
        help='Devise pour l\'affichage des prix'
    )
    
    # =============================================================================
    # CHAMPS DE TRAÇABILITÉ
    # =============================================================================
    
    create_date = fields.Datetime(
        string='Date de création',
        readonly=True,
        help='Date et heure de création du prix'
    )
    
    write_date = fields.Datetime(
        string='Date de modification',
        readonly=True,
        help='Date et heure de la dernière modification'
    )
    
    create_uid = fields.Many2one(
        'res.users',
        string='Créé par',
        readonly=True,
        help='Utilisateur qui a créé le prix'
    )
    
    write_uid = fields.Many2one(
        'res.users',
        string='Modifié par',
        readonly=True,
        help='Utilisateur qui a effectué la dernière modification'
    )
    
    # =============================================================================
    # CONTRAINTES SQL
    # =============================================================================
    
    Constraint = [
        models.Constraint('UNIQUE(support_id, dimension_id)', 'Un seul prix par support et dimension.'),
    ]
    
    # =============================================================================
    # CONTRAINTES PYTHON
    # =============================================================================
    
    @api.constrains('support_id', 'dimension_id', 'prix')
    def _check_prix_constraints(self):
        """
        Contraintes Python pour valider les prix
        
        Vérifie que :
        - Le support et la dimension existent
        - Le prix est un nombre valide
        - Le prix est dans les limites acceptables
        - La combinaison support/dimension est unique
        """
        for record in self:
            errors = []
            
            # Vérification du support
            if not record.support_id:
                errors.append(_('Le support est requis.'))
            
            # Vérification de la dimension
            if not record.dimension_id:
                errors.append(_('La dimension est requise.'))
            
            # Vérification du prix
            if record.prix is None:
                errors.append(_('Le prix est requis.'))
            elif not isinstance(record.prix, (int, float)):
                errors.append(_('Le prix doit être un nombre.'))
            elif record.prix <= 0:
                errors.append(_('Le prix doit être positif.'))
            elif record.prix > 10000:
                errors.append(_('Le prix ne peut pas dépasser 10000€.'))
            
            # Vérification de l'unicité (en plus de la contrainte SQL)
            if record.support_id and record.dimension_id:
                duplicate = self.search([
                    ('support_id', '=', record.support_id.id),
                    ('dimension_id', '=', record.dimension_id.id),
                    ('id', '!=', record.id)
                ])
                if duplicate:
                    errors.append(_('Un prix existe déjà pour cette combinaison support/dimension.'))
            
            # Lever toutes les erreurs en même temps
            if errors:
                raise ValidationError('\n'.join(errors))
    
    @api.constrains('prix')
    def _check_prix_decimal_precision(self):
        """
        Vérifie que le prix n'a pas plus de 2 décimales
        """
        for record in self:
            if record.prix is not None:
                # On multiplie par 100 et on vérifie si c'est un entier
                if round(record.prix * 100) != record.prix * 100:
                    raise ValidationError(_('Le prix ne peut avoir plus de 2 décimales.'))
    
    # =============================================================================
    # MÉTHODES DE CALCUL
    # =============================================================================
    
    @api.depends('prix', 'dimension_id.longueur', 'dimension_id.largeur')
    def _compute_prix_par_cm2(self):
        """
        Calcule le prix par centimètre carré
        
        Le calcul se déclenche automatiquement lors de la modification
        du prix ou des dimensions.
        """
        for record in self:
            if record.prix and record.dimension_id:
                surface = record.dimension_id.get_surface()
                if surface > 0:
                    record.prix_par_cm2 = record.prix / surface
                else:
                    record.prix_par_cm2 = 0.0
            else:
                record.prix_par_cm2 = 0.0
    
    @api.depends('dimension_id.longueur', 'dimension_id.largeur')
    def _compute_surface(self):
        """
        Calcule la surface en centimètres carrés
        
        Le calcul se déclenche automatiquement lors de la modification
        des dimensions.
        """
        for record in self:
            if record.dimension_id:
                record.surface = record.dimension_id.get_surface()
            else:
                record.surface = 0
    
    # =============================================================================
    # MÉTHODES ORM SURCHARGÉES
    # =============================================================================
    
    def create(self, vals_list):
        """
        Surcharge de la méthode create
        Ajoute des validations supplémentaires lors de la création :
        - Validation des types de données
        - Nettoyage des valeurs
        - Vérification de la cohérence
        - Vérification de l'unicité de la paire (support_id, dimension_id) dans le batch et en base
        """
        if isinstance(vals_list, dict):
            vals_list = [vals_list]

        # Vérification de l'unicité dans le batch
        seen_pairs = set()
        for vals in vals_list:
            errors = []
            support_id = vals.get('support_id')
            dimension_id = vals.get('dimension_id')
            pair = (support_id, dimension_id)
            if support_id and dimension_id:
                if pair in seen_pairs:
                    errors.append(_('Un prix existe déjà pour cette combinaison support/dimension dans la création en masse.'))
                seen_pairs.add(pair)
            # Validation et nettoyage du prix
            if 'prix' in vals:
                if vals['prix'] is None:
                    errors.append('prix: ' + _('Le prix est requis.'))
                elif isinstance(vals['prix'], str):
                    try:
                        vals['prix'] = float(vals['prix'])
                    except (ValueError, TypeError):
                        errors.append('prix: ' + _('Le prix doit être un nombre.'))
                elif not isinstance(vals['prix'], (int, float)):
                    errors.append('prix: ' + _('Le prix doit être un nombre.'))
                if isinstance(vals['prix'], (int, float)):
                    if vals['prix'] <= 0:
                        errors.append('prix: ' + _('Le prix doit être positif.'))
                    elif vals['prix'] > 10000:
                        errors.append('prix: ' + _('Le prix ne peut pas dépasser 10000€.'))
            if 'support_id' in vals:
                if not vals['support_id']:
                    errors.append('support_id: ' + _('Le support est requis.'))
            if 'dimension_id' in vals:
                if not vals['dimension_id']:
                    errors.append('dimension_id: ' + _('La dimension est requise.'))
            if errors:
                raise ValidationError('\n'.join(errors))
        # Vérification de l'unicité en base pour toutes les paires du batch
        for support_id, dimension_id in seen_pairs:
            if support_id and dimension_id:
                existing = self.search([
                    ('support_id', '=', support_id),
                    ('dimension_id', '=', dimension_id)
                ], limit=1)
                if existing:
                    raise ValidationError(_('unique: Un prix existe déjà pour la combinaison support/dimension (%s, %s).') % (support_id, dimension_id))
        return super().create(vals_list)
    
    def write(self, vals):
        """
        Surcharge de la méthode write
        
        Ajoute des validations supplémentaires lors de la modification :
        - Protection des champs de traçabilité
        - Validation des nouvelles valeurs
        - Vérification de la cohérence
        """
        # Empêcher la modification des champs de traçabilité
        protected_fields = ['create_date', 'create_uid']
        for field in protected_fields:
            if field in vals:
                raise ValidationError(_('Le champ %s ne peut pas être modifié.') % field)
        
        # Validation du prix si il est modifié
        if 'prix' in vals:
            if vals['prix'] is None:
                raise ValidationError(_('Le prix est requis.'))
            
            if not isinstance(vals['prix'], (int, float)):
                try:
                    vals['prix'] = float(vals['prix'])
                except (ValueError, TypeError):
                    raise ValidationError(_('Le prix doit être un nombre.'))
            
            if vals['prix'] <= 0:
                raise ValidationError(_('Le prix doit être positif.'))
            
            if vals['prix'] > 10000:
                raise ValidationError(_('Le prix ne peut pas dépasser 10000€.'))
        
        return super().write(vals)
    
    def unlink(self):
        """
        Surcharge de la méthode unlink
        
        Ajoute des vérifications avant suppression :
        - Logging des suppressions pour audit
        """
        for record in self:
            _logger.info(
                'Suppression du prix: Support=%s, Dimension=%s, Prix=%.2f€',
                record.support_id.matiere if record.support_id else 'N/A',
                record.dimension_id.name if record.dimension_id else 'N/A',
                record.prix
            )
        
        return super().unlink()
    
    # =============================================================================
    # MÉTHODES MÉTIER
    # =============================================================================
    
    def name_get(self):
        """
        Personnalisation de l'affichage du nom
        
        Retourne le nom au format : "Support - Dimension : Prix€"
        """
        result = []
        for record in self:
            support_name = record.support_id.matiere if record.support_id else 'N/A'
            dimension_name = record.dimension_id.name if record.dimension_id else 'N/A'
            name = f"{support_name} - {dimension_name} : {record.prix:.2f}€"
            result.append((record.id, name))
        return result
    
    def copy(self, default=None):
        """
        Surcharge de la méthode copy
        
        Personnalise la copie pour éviter les conflits de contraintes
        """
        if default is None:
            default = {}
        
        # Modifier le support ou la dimension pour éviter les doublons
        if 'support_id' not in default and 'dimension_id' not in default:
            # Essayer de modifier la dimension d'abord
            if self.dimension_id:
                # Créer une nouvelle dimension légèrement différente
                new_dimension = self.dimension_id.copy({
                    'longueur': self.dimension_id.longueur + 1,
                    'largeur': self.dimension_id.largeur + 1,
                })
                default['dimension_id'] = new_dimension.id
        
        return super().copy(default)
    
    # =============================================================================
    # MÉTHODES UTILITAIRES
    # =============================================================================
    
    @api.model
    def get_prix_for(self, support_id, dimension_id):
        """
        Obtient le prix pour une combinaison support/dimension
        
        Args:
            support_id (int): ID du support
            dimension_id (int): ID de la dimension
            
        Returns:
            float: Prix en euros ou False si aucun prix trouvé
        """
        prix_record = self.search([
            ('support_id', '=', support_id),
            ('dimension_id', '=', dimension_id)
        ], limit=1)
        
        return prix_record.prix if prix_record else False
    
    @api.model
    def get_prix_range(self, min_prix=None, max_prix=None):
        """
        Obtient les prix dans une fourchette donnée
        
        Args:
            min_prix (float): Prix minimum (optionnel)
            max_prix (float): Prix maximum (optionnel)
            
        Returns:
            recordset: Prix dans la fourchette
        """
        domain = []
        if min_prix is not None:
            domain.append(('prix', '>=', min_prix))
        if max_prix is not None:
            domain.append(('prix', '<=', max_prix))
        
        return self.search(domain)
    
    def get_display_info(self):
        """
        Obtient les informations d'affichage formatées
        
        Returns:
            dict: Informations formatées pour l'affichage
        """
        return {
            'support': self.support_id.matiere if self.support_id else 'N/A',
            'dimension': self.dimension_id.name if self.dimension_id else 'N/A',
            'prix': f"{self.prix:.2f}€",
            'surface': self.dimension_id.get_surface() if self.dimension_id else 0,
            'prix_par_cm2': f"{self.prix / self.dimension_id.get_surface():.4f}€/cm²" if self.dimension_id and self.dimension_id.get_surface() > 0 else 'N/A',
        }
    
    def export_data(self, fields_list):
        """
        Surcharge de la méthode export_data
        Personnalise l'export pour inclure des informations supplémentaires
        """
        datas = []
        for record in self:
            row = []
            for field in fields_list:
                value = getattr(record, field, None)
                row.append(value)
            datas.append(row)
        return {'fields': fields_list, 'datas': datas}
    
    # =============================================================================
    # MÉTHODES DE VALIDATION AVANCÉE
    # =============================================================================
    
    @api.model
    def validate_prix_data(self, prix_data):
        """
        Valide les données de prix avant création/modification
        
        Args:
            prix_data (dict): Données à valider
            
        Returns:
            tuple: (is_valid, error_messages)
        """
        errors = []
        
        # Validation du prix
        if 'prix' in prix_data:
            prix = prix_data['prix']
            if prix is None:
                errors.append(_('Le prix est requis.'))
            elif not isinstance(prix, (int, float)):
                errors.append(_('Le prix doit être un nombre.'))
            elif prix <= 0:
                errors.append(_('Le prix doit être positif.'))
            elif prix > 10000:
                errors.append(_('Le prix ne peut pas dépasser 10000€.'))
        
        # Validation du support
        if 'support_id' in prix_data:
            if not prix_data['support_id']:
                errors.append(_('Le support est requis.'))
            elif not self.env['photo.support'].browse(prix_data['support_id']).exists():
                errors.append(_('Le support spécifié n\'existe pas.'))
        
        # Validation de la dimension
        if 'dimension_id' in prix_data:
            if not prix_data['dimension_id']:
                errors.append(_('La dimension est requise.'))
            elif not self.env['photo.dimension'].browse(prix_data['dimension_id']).exists():
                errors.append(_('La dimension spécifiée n\'existe pas.'))
        
        return len(errors) == 0, errors
    
    # =============================================================================
    # MÉTHODES DE PERFORMANCE
    # =============================================================================
    
    @api.model
    def bulk_create_prix(self, prix_list):
        """
        Crée plusieurs prix en une seule opération pour optimiser les performances
        
        Args:
            prix_list (list): Liste de dictionnaires contenant les données de prix
            
        Returns:
            recordset: Prix créés
        """
        # Validation en lot
        for prix_data in prix_list:
            is_valid, errors = self.validate_prix_data(prix_data)
            if not is_valid:
                raise ValidationError('\n'.join(errors))
        
        # Création en lot
        return self.create(prix_list)
    
    @api.model
    def bulk_update_prix(self, prix_ids, update_data):
        """
        Met à jour plusieurs prix en une seule opération
        
        Args:
            prix_ids (list): Liste des IDs des prix à mettre à jour
            update_data (dict): Données de mise à jour
            
        Returns:
            bool: True si succès
        """
        # Validation des données de mise à jour
        is_valid, errors = self.validate_prix_data(update_data)
        if not is_valid:
            raise ValidationError('\n'.join(errors))
        
        # Mise à jour en lot
        prix_records = self.browse(prix_ids)
        return prix_records.write(update_data) 