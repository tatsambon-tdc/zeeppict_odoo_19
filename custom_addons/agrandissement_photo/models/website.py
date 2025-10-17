# -*- coding: utf-8 -*-

from odoo import models

class Website(models.Model):
    _inherit = 'website'

    def _send_abandoned_cart_email(self):
        # Méthode vide pour éviter l'erreur
        pass 