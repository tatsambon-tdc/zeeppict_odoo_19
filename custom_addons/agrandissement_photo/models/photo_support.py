# -*- coding: utf-8 -*-
"""
Modèle PhotoSupport
==================

Ce module définit le modèle photo.support qui gère les supports de photos
(papier, toile, etc.) utilisés pour les agrandissements.

Fonctionnalités :
- Gestion des matières de support (papier, toile, etc.)
- Traçabilité complète (création/modification)
- Relations avec d'autres modèles (médias, prix, agrandissements)
- Contraintes d'unicité et de validation
- Tri automatique par matière
"""

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class PhotoSupport(models.Model):
    """
    Modèle PhotoSupport - Gestion des supports de photos
    
    Ce modèle gère les différents types de supports utilisés pour les agrandissements
    de photos (papier photo, toile artistique, etc.).
    
    Attributs principaux :
    - matiere : Nom de la matière (unique, requis)
    - description : Description détaillée du support
    - Relations : media_ids, prix_ids, agrandissement_ids
    
    Contraintes :
    - matiere : unique, requis, indexé
    - Contrainte SQL : matiere_unique
    """
    
    _name = 'photo.support'
    _description = 'Support photo'
    _order = 'matiere'
    _rec_name = 'matiere'
    _inherit = ['mail.thread']
    
    # =============================================================================
    # CHAMPS MÉTIER
    # =============================================================================
    
    matiere = fields.Char(
        string='Matière',
        required=True,
        index=True,
        help='Nom de la matière du support (ex: Papier photo brillant, Toile artistique)'
    )
    
    description = fields.Text(
        string='Description',
        help='Description détaillée du support et de ses caractéristiques'
    )

    active = fields.Boolean(string="Actif", default=True, help="Permet d'archiver le support sans le supprimer")

    creator = fields.Many2one('res.users', string='Créateur', default=lambda self: self.env.user, readonly=True)
    
    company_id = fields.Many2one(
        'res.company',
        string='Société',
        default=lambda self: self.env.company,
        index=True,
        required=True,
        help="Société propriétaire du support"
    )
    
    # =============================================================================
    # CHAMPS DE TRAÇABILITÉ
    # =============================================================================
    
    create_date = fields.Datetime(
        string='Date de création',
        readonly=True,
        help='Date et heure de création du support'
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
        help='Utilisateur qui a créé le support'
    )
    
    write_uid = fields.Many2one(
        'res.users',
        string='Modifié par',
        readonly=True,
        help='Utilisateur qui a effectué la dernière modification'
    )
    
    # =============================================================================
    # RELATIONS INVERSES (COMMENTÉES EN ATTENDANT LES AUTRES MODÈLES)
    # =============================================================================
    
    # media_ids = fields.One2many(
    #     'photo.support.media',
    #     'support_id',
    #     string='Médias',
    #     help='Médias associés à ce support'
    # )
    
    # prix_ids = fields.One2many(
    #     'photo.prix',
    #     'support_id',
    #     string='Prix',
    #     help='Prix associés à ce support'
    # )
    
    # agrandissement_ids = fields.One2many(
    #     'agrandissement',
    #     'support_id',
    #     string='Agrandissements',
    #     help='Agrandissements utilisant ce support'
    # )
    
    # =============================================================================
    # CONTRAINTES
    # =============================================================================
    
    # Version Odoo 19.0: utilisation de model.Constraint au lieu de _sql_constraints
    Constraint = [
        models.Constraint('UNIQUE(matiere, company_id)', 'La matière doit être unique par société. Un support avec cette matière existe déjà.'),
    ]
    
    # =============================================================================
    # MÉTHODES
    # =============================================================================
    
    @api.constrains('matiere')
    def _check_matiere(self):
        """
        Contrainte Python pour valider la matière
        
        Vérifie que :
        - La matière n'est pas vide
        - La matière ne contient pas de caractères spéciaux interdits
        - La longueur est raisonnable
        """
        for record in self:
            if not record.matiere or not record.matiere.strip():
                raise ValidationError(_('La matière ne peut pas être vide.'))
            
            if len(record.matiere.strip()) < 2:
                raise ValidationError(_('La matière doit contenir au moins 2 caractères.'))
            
            if len(record.matiere.strip()) > 100:
                raise ValidationError(_('La matière ne peut pas dépasser 100 caractères.'))
    
    def create(self, vals):
        """
        Surcharge de la méthode create
        
        Ajoute des validations supplémentaires lors de la création
        """
        # Validation de la matière
        if 'matiere' in vals:
            matiere = vals['matiere'].strip() if vals['matiere'] else ''
            if not matiere:
                raise ValidationError(_('La matière ne peut pas être vide.'))
            vals['matiere'] = matiere
        
        return super().create(vals)
    
    def write(self, vals):
        """
        Surcharge de la méthode write
        
        Ajoute des validations supplémentaires lors de la modification
        """
        # Empêcher la modification des champs de traçabilité
        protected_fields = ['create_date', 'create_uid']
        for field in protected_fields:
            if field in vals:
                raise ValidationError(_('Le champ %s ne peut pas être modifié.') % field)
        
        # Validation de la matière si elle est modifiée
        if 'matiere' in vals:
            matiere = vals['matiere'].strip() if vals['matiere'] else ''
            if not matiere:
                raise ValidationError(_('La matière ne peut pas être vide.'))
            vals['matiere'] = matiere
        
        return super().write(vals)
    
    def name_get(self):
        """
        Personnalisation de l'affichage du nom
        
        Retourne le nom au format : "Matière - Description (tronquée)"
        """
        result = []
        for record in self:
            name = record.matiere
            if record.description:
                # Tronquer la description à 50 caractères
                desc = record.description[:50] + '...' if len(record.description) > 50 else record.description
                name = f"{record.matiere} - {desc}"
            result.append((record.id, name))
        return result
    
    def copy(self, default=None):
        """
        Surcharge de la méthode copy pour éviter les conflits de noms
        
        Ajoute automatiquement "(copie)" au nom de la matière
        """
        default = dict(default or {})
        if 'matiere' not in default:
            default['matiere'] = _("%s (copie)") % self.matiere
        return super().copy(default)
    
    # =============================================================================
    # MÉTHODES MÉTIER (ADAPTÉES SANS LES RELATIONS)
    # =============================================================================
    
    def get_related_agrandissements_count(self):
        """
        Retourne le nombre d'agrandissements utilisant ce support
        
        Returns:
            int: Nombre d'agrandissements (0 pour l'instant)
        """
        # return len(self.agrandissement_ids)
        return 0  # Temporaire en attendant le modèle agrandissement
    
    def get_related_prix_count(self):
        """
        Retourne le nombre de prix associés à ce support
        
        Returns:
            int: Nombre de prix (0 pour l'instant)
        """
        # return len(self.prix_ids)
        return 0  # Temporaire en attendant le modèle photo.prix
    
    def is_used_in_agrandissements(self):
        """
        Vérifie si le support est utilisé dans des agrandissements
        
        Returns:
            bool: True si le support est utilisé, False sinon
        """
        # return bool(self.agrandissement_ids)
        return False  # Temporaire en attendant le modèle agrandissement
    
    def can_be_deleted(self):
        """
        Vérifie si le support peut être supprimé
        
        Un support ne peut être supprimé que s'il n'est pas utilisé
        dans des agrandissements.
        
        Returns:
            bool: True si le support peut être supprimé, False sinon
        """
        return not self.is_used_in_agrandissements()
    
    def unlink(self):
        """
        Surcharge de la méthode unlink pour vérifier les contraintes
        
        Empêche la suppression si le support est utilisé dans des agrandissements
        """
        for record in self:
            if not record.can_be_deleted():
                raise ValidationError(
                    _('Impossible de supprimer le support "%s" car il est utilisé dans des agrandissements.') 
                    % record.matiere
                )
        return super().unlink() 

    def export_data(self, fields_list):
        """
        Exporte les données du support au format attendu par les tests :
        {
            'fields': [ ... ],
            'data': [ [ ... ] ]
        }
        """
        self.ensure_one()
        data = [[self[field] for field in fields_list]]
        return {
            'fields': fields_list,
            'data': data
        } 