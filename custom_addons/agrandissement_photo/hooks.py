import logging
from odoo import api, SUPERUSER_ID

_logger = logging.getLogger(__name__)

REQUIRED_DEPENDENCIES = [
    'website_sale',
    'website',
    'sale',
    'product',
    'mail',
    'stock',
    'payment',
]

def post_init_check_dependencies(cr, registry):
    env = api.Environment(cr, SUPERUSER_ID, {})
    missing = []
    for module in REQUIRED_DEPENDENCIES:
        module_obj = env['ir.module.module'].search([('name', '=', module)])
        if not module_obj or module_obj.state != 'installed':
            missing.append(module)
    if missing:
        _logger.error(f"[AGRANDISSEMENT_PHOTO] Modules Odoo manquants ou non installés : {', '.join(missing)}. Le module ne fonctionnera pas correctement tant que ces dépendances ne sont pas installées.")
