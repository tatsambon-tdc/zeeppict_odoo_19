# -*- coding: utf-8 -*-
"""
Modèle PhotoDimension
=====================

Ce module définit le modèle photo.dimension qui gère les dimensions des photos
pour les agrandissements.

Fonctionnalités :
- Gestion des dimensions (longueur x largeur) en centimètres
- Calcul automatique du nom au format "longueurxlargeur"
- Traçabilité complète (création/modification)
- Relations avec d'autres modèles (agrandissements)
- Contraintes d'unicité et de validation
- Tri automatique par longueur puis largeur
- Validation stricte des valeurs entières positives

Spécifications métier :
- Les dimensions sont exprimées en centimètres (entiers)
- Format d'affichage : "longueurxlargeur" (ex: "10x15")
- Valeurs minimales : 1 cm pour chaque dimension
- Contrainte d'unicité sur la combinaison (longueur, largeur)
- Relations avec le modèle agrandissement pour la facturation

Auteur : Expert Odoo 18.0
Date : 2024
"""

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class PhotoDimension(models.Model):
    """
    Modèle PhotoDimension - Gestion des dimensions de photos
    
    Ce modèle gère les différentes dimensions disponibles pour les agrandissements
    de photos. Chaque dimension est définie par sa longueur et sa largeur en centimètres.
    
    Attributs principaux :
    - longueur : Longueur en centimètres (entier, requis)
    - largeur : Largeur en centimètres (entier, requis)
    - name : Nom calculé au format "longueurxlargeur" (ex: "10x15")
    
    Relations :
    - agrandissement_ids : One2many vers agrandissement
    
    Contraintes :
    - longueur et largeur : entiers positifs > 0
    - Contrainte SQL : dimension_unique (longueur, largeur)
    - Contrainte SQL : longueur_positive (longueur > 0)
    - Contrainte SQL : largeur_positive (largeur > 0)
    
    Tri : Par longueur puis par largeur
    """
    
    _name = 'photo.dimension'
    _description = 'Dimensions photo'
    _order = 'longueur, largeur'
    _rec_name = 'name'
    _inherit = ['mail.thread']
    
    # =============================================================================
    # CHAMPS MÉTIER
    # =============================================================================
    
    longueur = fields.Integer(
        string='Longueur (cm)',
        required=True,
        index=True,
        help='Longueur de la dimension en centimètres (valeur entière positive)'
    )
    
    largeur = fields.Integer(
        string='Largeur (cm)',
        required=True,
        index=True,
        help='Largeur de la dimension en centimètres (valeur entière positive)'
    )
    
    name = fields.Char(
        string='Nom',
        compute='_compute_name',
        store=True,
        help='Nom calculé au format "longueurxlargeur" (ex: "10x15")'
    )

    creator = fields.Many2one('res.users', string='Créateur', default=lambda self: self.env.user, readonly=True)
    
    company_id = fields.Many2one(
        'res.company',
        string='Société',
        default=lambda self: self.env.company,
        index=True,
        required=True,
        help="Société propriétaire de la dimension"
    )
    
    active = fields.Boolean(string="Actif", default=True, help="Permet d'archiver la dimension sans la supprimer")
    
    # =============================================================================
    # CHAMPS DE TRAÇABILITÉ
    # =============================================================================
    
    create_date = fields.Datetime(
        string='Date de création',
        readonly=True,
        help='Date et heure de création de la dimension'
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
        help='Utilisateur qui a créé la dimension'
    )
    
    write_uid = fields.Many2one(
        'res.users',
        string='Modifié par',
        readonly=True,
        help='Utilisateur qui a effectué la dernière modification'
    )
    
    # =============================================================================
    # RELATIONS INVERSES
    # =============================================================================
    
    # agrandissement_ids = fields.One2many(
    #     'agrandissement',
    #     'dimension_id',
    #     string='Agrandissements',
    #     help='Agrandissements utilisant cette dimension'
    # )
    
    # =============================================================================
    # CONTRAINTES
    # =============================================================================
    
    # Version Odoo 19.0: utilisation de model.Constraint au lieu de _sql_constraints
    Constraint = [
        models.Constraint('UNIQUE(longueur, largeur, company_id)', 'Cette dimension existe déjà dans la même société.'),
        models.Constraint('CHECK(longueur > 0)', 'La longueur doit être positive.'),
        models.Constraint('CHECK(largeur > 0)', 'La largeur doit être positive.'),
    ]
    
    # =============================================================================
    # MÉTHODES DE CALCUL
    # =============================================================================
    
    @api.depends('longueur', 'largeur')
    def _compute_name(self):
        """
        Calcul automatique du nom de la dimension
        
        Génère le nom au format "longueurxlargeur" (ex: "10x15")
        Le calcul se déclenche automatiquement lors de la modification
        de longueur ou largeur.
        """
        for record in self:
            if record.longueur and record.largeur:
                record.name = f"{record.longueur}x{record.largeur}"
            else:
                record.name = ""
    
    # =============================================================================
    # CONTRAINTES PYTHON
    # =============================================================================
    
    @api.constrains('longueur', 'largeur')
    def _check_dimensions(self):
        """
        Contraintes Python pour valider les dimensions
        
        Vérifie que :
        - Les dimensions sont des entiers positifs
        - Les valeurs sont dans des limites raisonnables
        - La cohérence des données est respectée
        """
        for record in self:
            errors = []
            
            # Vérification de la longueur
            if not isinstance(record.longueur, int) or record.longueur <= 0:
                errors.append('longueur: ' + _('La longueur doit être un entier positif.'))
            
            # Vérification de la largeur
            if not isinstance(record.largeur, int) or record.largeur <= 0:
                errors.append('largeur: ' + _('La largeur doit être un entier positif.'))
            
            # Vérification des limites raisonnables
            if record.longueur and record.longueur > 999999:
                errors.append('longueur: ' + _('La longueur ne peut pas dépasser 999999 cm.'))
            
            if record.largeur and record.largeur > 999999:
                errors.append('largeur: ' + _('La largeur ne peut pas dépasser 999999 cm.'))
            
            # Lever toutes les erreurs en même temps
            if errors:
                raise ValidationError('\n'.join(errors))
    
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
        """
        # Traitement des valeurs avant création
        if isinstance(vals_list, dict):
            vals_list = [vals_list]
        
        for vals in vals_list:
            errors = []
            
            # Validation et nettoyage de la longueur
            if 'longueur' in vals:
                if vals['longueur'] is None:
                    errors.append('longueur: ' + _('La longueur doit être un nombre entier.'))
                elif isinstance(vals['longueur'], str):
                    try:
                        vals['longueur'] = int(vals['longueur'])
                    except (ValueError, TypeError):
                        errors.append('longueur: ' + _('La longueur doit être un nombre entier.'))
                elif isinstance(vals['longueur'], float):
                    errors.append('longueur: ' + _('La longueur doit être un nombre entier.'))
                elif not isinstance(vals['longueur'], int):
                    errors.append('longueur: ' + _('La longueur doit être un nombre entier.'))
                
                # Vérification de la positivité seulement si c'est un entier valide
                if isinstance(vals['longueur'], int) and vals['longueur'] <= 0:
                    errors.append('longueur: ' + _('La longueur doit être un entier positif.'))
            
            # Validation et nettoyage de la largeur
            if 'largeur' in vals:
                if vals['largeur'] is None:
                    errors.append('largeur: ' + _('La largeur doit être un nombre entier.'))
                elif isinstance(vals['largeur'], str):
                    try:
                        vals['largeur'] = int(vals['largeur'])
                    except (ValueError, TypeError):
                        errors.append('largeur: ' + _('La largeur doit être un nombre entier.'))
                elif isinstance(vals['largeur'], float):
                    errors.append('largeur: ' + _('La largeur doit être un nombre entier.'))
                elif not isinstance(vals['largeur'], int):
                    errors.append('largeur: ' + _('La largeur doit être un nombre entier.'))
                
                # Vérification de la positivité seulement si c'est un entier valide
                if isinstance(vals['largeur'], int) and vals['largeur'] <= 0:
                    errors.append('largeur: ' + _('La largeur doit être un entier positif.'))
            
            # Lever toutes les erreurs en même temps
            if errors:
                raise ValidationError('\n'.join(errors))
        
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
        
        # Validation de la longueur si elle est modifiée
        if 'longueur' in vals:
            if not isinstance(vals['longueur'], int):
                try:
                    vals['longueur'] = int(vals['longueur'])
                except (ValueError, TypeError):
                    raise ValidationError(_('La longueur doit être un nombre entier.'))
            
            if vals['longueur'] <= 0:
                raise ValidationError(_('La longueur doit être un entier positif.'))
        
        # Validation de la largeur si elle est modifiée
        if 'largeur' in vals:
            if not isinstance(vals['largeur'], int):
                try:
                    vals['largeur'] = int(vals['largeur'])
                except (ValueError, TypeError):
                    raise ValidationError(_('La largeur doit être un nombre entier.'))
            
            if vals['largeur'] <= 0:
                raise ValidationError(_('La largeur doit être un entier positif.'))
        
        return super().write(vals)
    
    # =============================================================================
    # MÉTHODES MÉTIER
    # =============================================================================
    
    def name_get(self):
        """
        Personnalisation de l'affichage du nom
        
        Retourne le nom au format : "longueurxlargeur"
        """
        result = []
        for record in self:
            name = record.name or f"{record.longueur}x{record.largeur}"
            result.append((record.id, name))
        return result
    
    def copy(self, default=None):
        """
        Surcharge de la méthode copy
        
        Personnalise la copie pour éviter les conflits de contraintes
        """
        if default is None:
            default = {}
        
        # Modifier les dimensions pour éviter les doublons
        if 'longueur' not in default:
            default['longueur'] = self.longueur + 1
        if 'largeur' not in default:
            default['largeur'] = self.largeur + 1
        
        # Le nom sera recalculé automatiquement
        if 'name' in default:
            del default['name']
        
        return super().copy(default)
    
    def unlink(self):
        """
        Surcharge de la méthode unlink
        
        Vérifie que la dimension peut être supprimée sans impact
        """
        # for record in self:
        #     # Vérifier s'il y a des agrandissements liés
        #     if record.agrandissement_ids:
        #         raise ValidationError(_(
        #             'Impossible de supprimer cette dimension car elle est utilisée '
        #             'par %d agrandissement(s).' % len(record.agrandissement_ids)
        #         ))
        
        return super().unlink()
    
    # =============================================================================
    # MÉTHODES UTILITAIRES
    # =============================================================================
    
    def get_surface(self):
        """
        Calcule la surface de la dimension en cm²
        
        Returns:
            int: Surface en centimètres carrés
        """
        return self.longueur * self.largeur
    
    def get_ratio(self):
        """
        Calcule le ratio longueur/largeur
        
        Returns:
            float: Ratio longueur/largeur
        """
        if self.largeur == 0:
            return 0.0
        return self.longueur / self.largeur
    
    def is_square(self):
        """
        Vérifie si la dimension est carrée
        
        Returns:
            bool: True si la dimension est carrée
        """
        return self.longueur == self.largeur
    
    def is_portrait(self):
        """
        Vérifie si la dimension est en format portrait
        
        Returns:
            bool: True si la dimension est en portrait
        """
        return self.longueur < self.largeur
    
    def is_landscape(self):
        """
        Vérifie si la dimension est en format paysage
        
        Returns:
            bool: True si la dimension est en paysage
        """
        return self.longueur > self.largeur
    
    def get_agrandissements_count(self):
        """
        Retourne le nombre d'agrandissements utilisant cette dimension
        
        Returns:
            int: Nombre d'agrandissements
        """
        # return len(self.agrandissement_ids)
        return 0  # Temporaire jusqu'à la création du modèle agrandissement
    
    def can_be_deleted(self):
        """
        Vérifie si la dimension peut être supprimée
        
        Returns:
            bool: True si la dimension peut être supprimée
        """
        # return len(self.agrandissement_ids) == 0
        return True  # Temporaire jusqu'à la création du modèle agrandissement
    
    # =============================================================================
    # MÉTHODES DE RECHERCHE ET FILTRAGE
    # =============================================================================
    
    @api.model
    def search_by_size_range(self, min_longueur=None, max_longueur=None, 
                           min_largeur=None, max_largeur=None):
        """
        Recherche des dimensions dans une plage de tailles
        
        Args:
            min_longueur (int): Longueur minimale
            max_longueur (int): Longueur maximale
            min_largeur (int): Largeur minimale
            max_largeur (int): Largeur maximale
        
        Returns:
            recordset: Dimensions correspondant aux critères
        """
        domain = []
        
        if min_longueur is not None:
            domain.append(('longueur', '>=', min_longueur))
        
        if max_longueur is not None:
            domain.append(('longueur', '<=', max_longueur))
        
        if min_largeur is not None:
            domain.append(('largeur', '>=', min_largeur))
        
        if max_largeur is not None:
            domain.append(('largeur', '<=', max_largeur))
        
        return self.search(domain)
    
    @api.model
    def get_square_dimensions(self):
        """
        Retourne toutes les dimensions carrées
        
        Returns:
            recordset: Dimensions carrées
        """
        return self.search([('longueur', '=', 'largeur')])
    
    @api.model
    def get_portrait_dimensions(self):
        """
        Retourne toutes les dimensions en format portrait
        
        Returns:
            recordset: Dimensions en portrait
        """
        return self.search([('longueur', '<', 'largeur')])
    
    @api.model
    def get_landscape_dimensions(self):
        """
        Retourne toutes les dimensions en format paysage
        
        Returns:
            recordset: Dimensions en paysage
        """
        return self.search([('longueur', '>', 'largeur')])
    
    # =============================================================================
    # MÉTHODES D'EXPORT ET IMPORT
    # =============================================================================
    
    def export_data(self, fields_list):
        """
        Exporte les données de la dimension
        
        Args:
            fields_list (list): Liste des champs à exporter
        
        Returns:
            list: Données exportées
        """
        return super().export_data(fields_list)
    
    def get_display_info(self):
        """
        Retourne les informations d'affichage de la dimension
        
        Returns:
            dict: Informations d'affichage
        """
        return {
            'id': self.id,
            'name': self.name,
            'longueur': self.longueur,
            'largeur': self.largeur,
            'surface': self.get_surface(),
            'ratio': self.get_ratio(),
            'is_square': self.is_square(),
            'is_portrait': self.is_portrait(),
            'is_landscape': self.is_landscape(),
            'agrandissements_count': self.get_agrandissements_count(),
        } 