from odoo import models, fields
from odoo.exceptions import ValidationError

class PhotoCategory(models.Model):
    _name = 'photo.category'
    _description = 'Catégorie de photos'
    _order = 'name'
    _inherit = ['mail.thread']

    name = fields.Char(string='Nom', required=True, index=True)
    description = fields.Text(string='Description')
    active = fields.Boolean(string="Actif", default=True, help="Permet d'archiver la catégorie sans la supprimer")

    company_id = fields.Many2one(
        'res.company',
        string='Société',
        default=lambda self: self.env.company,
        index=True,
        required=True,
        help="Société propriétaire de la catégorie"
    )

    creator = fields.Many2one('res.users', string='Créateur', default=lambda self: self.env.user, readonly=True)

    create_date = fields.Datetime(string='Date de création', readonly=True)
    write_date = fields.Datetime(string='Date de modification', readonly=True)
    create_uid = fields.Many2one('res.users', string='Créé par', readonly=True)
    write_uid = fields.Many2one('res.users', string='Modifié par', readonly=True)

    # Version Odoo 19.0: utilisation de model.Constraint
    Constraint = [
        models.Constraint('UNIQUE(name, company_id)', 'Le nom de la catégorie doit être unique par société.'),
    ]