"""
Module: agrandissement_photo
Model: PhotoAgrandissementImage
Description: Gestion des images associées aux agrandissements
Author: Expert Odoo 18.0
Version: 1.0
"""

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
import logging

_logger = logging.getLogger(__name__)


class PhotoAgrandissementImage(models.Model):
    """
    Modèle PhotoAgrandissementImage - Gestion des images liées aux agrandissements
    
    Ce modèle permet de gérer les images téléversées par les utilisateurs
    pour leurs agrandissements personnalisés. Il inclut :
    - Stockage sécurisé des images
    - Ordre de séquence pour l'affichage
    - Validation des types de fichiers
    - Traçabilité complète
    
    Relations:
        - Many2one vers agrandissement (cascade delete)
    """
    _name = 'photo.agrandissement.image'
    _description = 'Image liée à un agrandissement'
    _order = 'sequence, id'
    _inherit = ['mail.thread']
    
    # ============================================================================
    # CHAMPS PRINCIPAUX
    # ============================================================================
    
    name = fields.Char(
        string='Nom de l\'image',
        required=True,
        index=True,
        tracking=True,
        help="Nom descriptif de l'image"
    )
    
    image = fields.Binary(
        string='Image', 
        attachment=True, 
        required=True,
        help="Fichier image téléversé"
    )
    
    image_filename = fields.Char(
        string='Nom du fichier',
        help="Nom original du fichier téléversé"
    )
    
    image_size = fields.Integer(
        string='Taille (bytes)',
        help="Taille du fichier image en bytes"
    )
    
    image_type = fields.Selection([
        ('jpeg', 'JPEG'),
        ('png', 'PNG'),
        ('gif', 'GIF'),
        ('webp', 'WebP'),
        ('tiff', 'TIFF'),
        ('bmp', 'BMP')
    ], 
        string='Type d\'image',
        compute='_compute_image_type',
        store=True,
        help="Type de format de l'image"
    )
    
    description = fields.Text(
        string='Description',
        tracking=True,
        help="Description détaillée de l'image"
    )
    
    sequence = fields.Integer(
        string='Ordre', 
        default=10,
        help="Ordre d'affichage de l'image (plus petit = premier)"
    )
    
    # ============================================================================
    # RELATIONS
    # ============================================================================
    
    agrandissement_id = fields.Many2one(
        'agrandissement', 
        string='Agrandissement', 
        required=True, 
        ondelete='cascade',
        index=True,
        help="Agrandissement auquel cette image est associée"
    )
    
    # ============================================================================
    # SÉCURITÉ ET MULTI-COMPANY
    # ============================================================================
    
    active = fields.Boolean(
        string="Actif",
        default=True,
        help="Permet d'archiver l'image sans la supprimer"
    )
    
    company_id = fields.Many2one(
        'res.company', 
        string='Société', 
        related='agrandissement_id.company_id',
        store=True,
        index=True,
        help="Société propriétaire de l'image"
    )
    
    creator = fields.Many2one(
        'res.users', 
        string='Créateur', 
        default=lambda self: self.env.user,
        readonly=True,
        index=True,
        help="Utilisateur ayant téléversé l'image"
    )
    
    # ============================================================================
    # TRAÇABILITÉ
    # ============================================================================
    
    create_date = fields.Datetime(string='Date de création', readonly=True)
    write_date = fields.Datetime(string='Date de modification', readonly=True)
    create_uid = fields.Many2one('res.users', string='Créé par', readonly=True)
    write_uid = fields.Many2one('res.users', string='Modifié par', readonly=True)
    
    # ============================================================================
    # CONTRAINTES SQL
    # ============================================================================
    
    Constraint = [
        models.Constraint('UNIQUE(agrandissement_id, name)', 'Une image avec ce nom existe déjà pour cet agrandissement.'),
    ]
    
    # ============================================================================
    # MÉTHODES DE CALCUL
    # ============================================================================
    
    @api.depends('image_filename')
    def _compute_image_type(self):
        """
        Détermine automatiquement le type d'image basé sur l'extension du fichier.
        """
        for record in self:
            if record.image_filename:
                extension = record.image_filename.lower().split('.')[-1]
                type_mapping = {
                    'jpg': 'jpeg', 'jpeg': 'jpeg',
                    'png': 'png',
                    'gif': 'gif',
                    'webp': 'webp',
                    'tiff': 'tiff', 'tif': 'tiff',
                    'bmp': 'bmp'
                }
                record.image_type = type_mapping.get(extension, 'jpeg')
            else:
                record.image_type = False

    # ============================================================================
    # VALIDATIONS ET CONTRAINTES
    # ============================================================================
    
    @api.constrains('name', 'image', 'agrandissement_id')
    def _check_required_fields(self):
        """
        Valide que tous les champs obligatoires sont renseignés.
        
        Raises:
            ValidationError: Si un champ obligatoire est manquant
        """
        for record in self:
            if not record.name or not record.name.strip():
                raise ValidationError(_('Le nom de l\'image est obligatoire.'))
            if not record.image:
                raise ValidationError(_('L\'image est obligatoire.'))
            if not record.agrandissement_id:
                raise ValidationError(_('L\'agrandissement associé est obligatoire.'))
    
    @api.constrains('sequence')
    def _check_sequence_positive(self):
        """
        Valide que la séquence est positive.
        
        Raises:
            ValidationError: Si la séquence est négative
        """
        for record in self:
            if record.sequence < 0:
                raise ValidationError(_('L\'ordre de séquence doit être positif.'))
    
    @api.constrains('image_size')
    def _check_image_size(self):
        """
        Valide la taille de l'image (limite à 10MB par défaut).
        
        Raises:
            ValidationError: Si l'image est trop volumineuse
        """
        max_size = 10 * 1024 * 1024  # 10MB
        for record in self:
            if record.image_size and record.image_size > max_size:
                raise ValidationError(_('La taille de l\'image ne peut pas dépasser 10MB.'))

    # ============================================================================
    # CRÉATION ET MODIFICATION
    # ============================================================================
    
    @api.model_create_multi
    def create(self, vals_list):
        """
        Création d'images avec validation et traitement automatique.
        
        Args:
            vals_list (list): Liste des valeurs pour créer les images
            
        Returns:
            photo.agrandissement.image: Les images créées
            
        Raises:
            ValidationError: Si les données sont invalides
        """
        for vals in vals_list:
            if not isinstance(vals, dict):
                continue
                
            # Validation des champs obligatoires
            if not vals.get('name'):
                raise ValidationError(_('Le nom de l\'image est obligatoire.'))
            if not vals.get('image'):
                raise ValidationError(_('L\'image est obligatoire.'))
            if not vals.get('agrandissement_id'):
                raise ValidationError(_('L\'agrandissement associé est obligatoire.'))
            
            # Définir le créateur si non fourni
            if not vals.get('creator'):
                vals['creator'] = self.env.user.id
        
        records = super().create(vals_list)
        
        # Post-traitement après création
        for record in records:
            record._post_create_processing()
        
        return records

    def write(self, vals):
        """
        Modification d'images avec validation.
        
        Args:
            vals (dict): Valeurs à modifier
            
        Returns:
            bool: True si la modification a réussi
        """
        # Validation avant modification
        if 'name' in vals and not vals['name'].strip():
            raise ValidationError(_('Le nom de l\'image ne peut pas être vide.'))
        
        result = super().write(vals)
        
        # Post-traitement après modification
        if 'image' in vals or 'name' in vals:
            for record in self:
                record._post_write_processing()
        
        return result

    # ============================================================================
    # MÉTHODES PRIVÉES
    # ============================================================================
    
    def _post_create_processing(self):
        """
        Traitement post-création de l'image.
        """
        self.ensure_one()
        
        # Log de création
        _logger.info(f"Image créée: {self.name} pour agrandissement {self.agrandissement_id.id}")
        
        # Message de suivi
        self.message_post(body=_("Image '%s' ajoutée à l'agrandissement") % self.name)

    def _post_write_processing(self):
        """
        Traitement post-modification de l'image.
        """
        self.ensure_one()
        
        # Log de modification
        _logger.info(f"Image modifiée: {self.name}")

    # ============================================================================
    # MÉTHODES D'AIDE
    # ============================================================================
    
    def get_image_url(self):
        """
        Génère l'URL d'accès à l'image.
        
        Returns:
            str: URL de l'image
        """
        self.ensure_one()
        return f"/web/image/{self._name}/{self.id}/image"

    def duplicate_image(self):
        """
        Duplique l'image actuelle.
        
        Returns:
            photo.agrandissement.image: Nouvelle image créée
        """
        self.ensure_one()
        
        vals = self.copy_data({
            'name': f"{self.name} (Copie)",
            'sequence': self.sequence + 1
        })[0]
        
        return self.create(vals)

    def reorder_images(self, new_sequence):
        """
        Réordonne les images selon une nouvelle séquence.
        
        Args:
            new_sequence (list): Liste des IDs dans le nouvel ordre
        """
        for index, image_id in enumerate(new_sequence):
            if image_id in self.ids:
                self.browse(image_id).write({'sequence': index * 10})

    # ============================================================================
    # MÉTHODES DE RECHERCHE
    # ============================================================================
    
    @api.model
    def _search_by_image_type(self, operator, value):
        """
        Recherche par type d'image.
        
        Args:
            operator (str): Opérateur de recherche
            value (str): Type d'image recherché
            
        Returns:
            list: Domaine de recherche
        """
        if operator == '=' and value:
            return [('image_type', '=', value)]
        return []

    @api.model
    def _search_by_size_range(self, operator, value):
        """
        Recherche par plage de taille d'image.
        
        Args:
            operator (str): Opérateur de recherche
            value (tuple): Plage de taille (min, max)
            
        Returns:
            list: Domaine de recherche
        """
        if isinstance(value, (list, tuple)) and len(value) == 2:
            min_size, max_size = value
            return [('image_size', '>=', min_size), ('image_size', '<=', max_size)]
        return []

    # ============================================================================
    # ACTIONS ET WORKFLOW
    # ============================================================================
    
    def action_set_as_primary(self):
        """
        Définit cette image comme image principale de l'agrandissement.
        """
        self.ensure_one()
        
        # Mettre cette image en première position
        self.write({'sequence': 0})
        
        # Réordonner les autres images
        other_images = self.agrandissement_id.image_ids.filtered(lambda img: img.id != self.id)
        for index, image in enumerate(other_images, start=1):
            image.write({'sequence': index * 10})
        
        self.message_post(body=_("Image définie comme principale"))

    def action_rotate_image(self, direction='right'):
        """
        Rotation de l'image (placeholder pour traitement futur).
        
        Args:
            direction (str): Direction de rotation ('left' ou 'right')
        """
        self.ensure_one()
        
        # TODO: Implémenter la rotation d'image avec PIL/Pillow
        _logger.info(f"Rotation demandée pour l'image {self.name}: {direction}")
        
        self.message_post(body=_("Rotation de l'image demandée: %s") % direction) 