import logging
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

_logger = logging.getLogger(__name__)

class Design(models.Model):
    _name = 'photo.design'
    _description = 'Design/Template'
    _order = 'name'
    _inherit = ['mail.thread']

    # Champs métier
    name = fields.Char(string='Nom', required=True, index=True, translate=True)
    creator = fields.Many2one('res.users', string='Créateur', default=lambda self: self.env.user, readonly=True)
    description = fields.Text(string='Description', help='Description détaillée du design')
    image = fields.Binary(string='Image du design', required=True, attachment=True)
    
    @api.constrains('image')
    def _check_image_required(self):
        """Vérifier qu'une image est obligatoire"""
        for record in self:
            if not record.image:
                raise ValidationError(_('Une image est obligatoire pour créer un design.'))
    image_illustration = fields.Binary(string="Image d'illustration", attachment=True)
    category_id = fields.Many2one('photo.category', string='Catégorie', required=True, ondelete='restrict')
    note_moyenne = fields.Float(string='Note moyenne', compute='_compute_note_moyenne', store=True)
    rating = fields.Float(string='Note', default=4.5, help='Note du design (1-5)')
    active = fields.Boolean(string='Actif', default=True)
    
    # Statistiques pour les utilisateurs limités
    agrandissement_count = fields.Integer(
        string="Orders using this design",
        compute='_compute_agrandissement_count',
        store=False,
        help="Number of orders (products) using this design"
    )

    @api.model
    def _auto_init(self):
        """Initialisation automatique pour les données existantes"""
        res = super()._auto_init()
        # Mettre à jour les designs existants sans rating
        designs_without_rating = self.search([('rating', '=', 0)])
        if designs_without_rating:
            designs_without_rating.write({'rating': 4.5})
            _logger.info(f"Migration: {len(designs_without_rating)} designs mis à jour avec rating par défaut")
        return res

    # Pour le support multi-company (testé)
    company_id = fields.Many2one('res.company', string='Société', default=lambda self: self.env.company, index=True, required=True)

    # Traçabilité
    create_date = fields.Datetime(string='Date de création', readonly=True)
    write_date = fields.Datetime(string='Date de modification', readonly=True)
    create_uid = fields.Many2one('res.users', string='Créé par', readonly=True)
    write_uid = fields.Many2one('res.users', string='Modifié par', readonly=True)

    # Relations inverses
    # photo_user_ids = fields.One2many('photo.user', 'design_id', string='Photos utilisateur')  # Modèle absent
    # agrandissement_ids = fields.One2many('agrandissement', 'design_id', string='Agrandissements', ondelete='cascade')  # Modèle absent
    # promo_rule_ids = fields.Many2many('promo.rule', 'promo_rule_design_rel',
    #                                   'design_id', 'promo_rule_id',
    #                                   string='Règles promotionnelles')  # Modèle absent

    company_id = fields.Many2one('res.company', string='Société', default=lambda self: self.env.company, index=True)

    # Version Odoo 19.0: utilisation de model.Constraint
    Constraint = [
        models.Constraint('UNIQUE(name, company_id)', 'Le nom du design doit être unique par société.'),
    ]

    # @api.depends('agrandissement_ids.note')
    # def _compute_note_moyenne(self):
    #     """Calcule la note moyenne à partir des agrandissements liés."""
    #     for record in self:
    #         notes = record.agrandissement_ids.mapped('note')
    #         # On ignore les notes nulles ou None
    #         notes = [n for n in notes if n is not None]
    #         record.note_moyenne = sum(notes) / len(notes) if notes else 0.0

    def _compute_agrandissement_count(self):
        """Compute on the fly from confirmed sale.order.line quantities."""
        for record in self:
            self.env.cr.execute(
                """
                SELECT COALESCE(SUM(sol.product_uom_qty), 0)
                FROM agrandissement a
                JOIN product_product pp ON a.product_id = pp.id
                JOIN sale_order_line sol ON pp.id = sol.product_id
                JOIN sale_order so ON sol.order_id = so.id
                WHERE a.design_id = %s AND a.active = TRUE AND so.state IN ('sale','done')
                """,
                (record.id,),
            )
            result = self.env.cr.fetchone()
            record.agrandissement_count = int(result[0]) if result else 0

    def get_agrandissement_count_realtime(self):
        """
        MÉCANISME DE CACHE INTELLIGENT - Récupère le nombre d'agrandissements en temps réel
        avec cache pour optimiser les performances
        """
        self.ensure_one()
        
        # Vérifier si on a un cache récent (moins de 5 minutes)
        cache_key = f'agrandissement_count_{self.id}'
        cache_timeout = 300  # 5 minutes
        
        # Essayer de récupérer depuis le cache
        cached_data = self.env['ir.cache'].get(cache_key)
        if cached_data and (fields.Datetime.now() - cached_data['timestamp']).total_seconds() < cache_timeout:
            return cached_data['count']
        
        # Calculer en temps réel
        count = self.env['agrandissement'].search_count([
            ('design_id', '=', self.id),
            ('active', '=', True),
            '|',
            ('order_line_id', '!=', False),
            ('state', 'in', ['ordered', 'in_production', 'shipped'])
        ])
        
        # Mettre en cache
        cache_data = {
            'count': count,
            'timestamp': fields.Datetime.now()
        }
        self.env['ir.cache'].set(cache_key, cache_data, timeout=cache_timeout)
        
        return count

    def invalidate_agrandissement_cache(self):
        """
        Invalide le cache pour ce design
        """
        self.ensure_one()
        cache_key = f'agrandissement_count_{self.id}'
        self.env['ir.cache'].delete(cache_key)

    @api.constrains('name', 'creator', 'image', 'category_id', 'company_id')
    def _check_required_fields(self):
        for record in self:
            # Validation explicite sur 'name' pour éviter NotNullViolation SQL
            if not record.name or not isinstance(record.name, str) or not record.name.strip():
                raise ValidationError(_('Le champ name est obligatoire et ne peut pas être vide.'))
            if not record.creator or not record.image or not record.category_id or not record.company_id:
                raise ValidationError(_('Tous les champs obligatoires doivent être renseignés.'))

    # def unlink(self):
    #     # Protection contre la suppression si des photos utilisateurs existent
    #     for record in self:
    #         if record.photo_user_ids:
    #             raise ValidationError(_('Impossible de supprimer un design lié à des photos utilisateur.'))
    #     return super().unlink()


    @api.model_create_multi
    def create(self, vals_list):
        # Validation stricte sur tous les champs obligatoires AVANT toute insertion SQL (batch/import inclus)
        for vals in vals_list:
            if not isinstance(vals, dict):
                continue
            # name obligatoire (non vide, string)
            name = vals.get('name')
            if not name or not isinstance(name, str) or not name.strip():
                raise ValidationError(_('Le champ name est obligatoire et ne peut pas être vide.'))
            # creator automatique si non fourni
            if not vals.get('creator'):
                vals['creator'] = self.env.user.id
            # image obligatoire (non vide)
            image = vals.get('image')
            if not image:
                raise ValidationError(_('Le champ image est obligatoire et ne peut pas être vide.'))
            # category_id obligatoire (non vide)
            cat = vals.get('category_id')
            if not cat:
                raise ValidationError(_('Le champ category_id est obligatoire et ne peut pas être vide.'))
            # company_id obligatoire (non vide)
            company = vals.get('company_id')
            if not company:
                vals['company_id'] = self.env.company.id
        # Conversion Many2one : accepter recordset, BaseModel, dict, int, str, list, tuple (import/export inclus)
        for vals in vals_list:
            cat = vals.get('category_id')
            if cat and hasattr(cat, 'id'):
                vals['category_id'] = cat.id
            elif cat and isinstance(cat, models.BaseModel):
                vals['category_id'] = cat.id
            elif cat and isinstance(cat, dict) and 'id' in cat and isinstance(cat['id'], (int, str)):
                try:
                    vals['category_id'] = int(cat['id'])
                except Exception:
                    vals['category_id'] = False
            elif cat and isinstance(cat, (list, tuple)) and cat and hasattr(cat[0], 'id'):
                vals['category_id'] = cat[0].id
            elif cat and isinstance(cat, int):
                vals['category_id'] = cat
            elif cat and isinstance(cat, str):
                try:
                    vals['category_id'] = int(cat)
                except Exception:
                    vals['category_id'] = False
            else:
                vals['category_id'] = False
            # company_id conversion (Many2one): accepter recordset, BaseModel, dict, int, str
            company = vals.get('company_id')
            if company and hasattr(company, 'id'):
                vals['company_id'] = company.id
            elif company and isinstance(company, models.BaseModel):
                vals['company_id'] = company.id
            elif company and isinstance(company, dict) and 'id' in company and isinstance(company['id'], (int, str)):
                try:
                    vals['company_id'] = int(company['id'])
                except Exception:
                    vals['company_id'] = self.env.company.id
            elif company and isinstance(company, int):
                vals['company_id'] = company
            elif company and isinstance(company, str):
                try:
                    vals['company_id'] = int(company)
                except Exception:
                    vals['company_id'] = self.env.company.id
            else:
                vals['company_id'] = self.env.company.id
        return super().create(vals_list)
