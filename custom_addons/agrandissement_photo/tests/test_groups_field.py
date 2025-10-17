#!/usr/bin/env python3
import sys
sys.path.append('.')
from odoo.tests import TransactionCase
import logging

_logger = logging.getLogger(__name__)

class TestGroups(TransactionCase):
    def setUp(self):
        super().setUp()

    def test_groups_field(self):
        _logger.info("Test de création utilisateur avec groups_id vs group_ids")
        
        # Test avec groups_id
        try:
            user1 = self.env['res.users'].create({
                'name': 'Test User 1',
                'login': 'test_user_1',
                'email': 'test1@example.com',
                'groups_id': [(6, 0, [self.env.ref('base.group_user').id])],
            })
            _logger.info(f"✅ Création avec groups_id réussie: {user1.name} (ID: {user1.id})")
        except Exception as e:
            _logger.error(f"❌ Erreur avec groups_id: {e}")
        
        # Test avec group_ids
        try:
            user2 = self.env['res.users'].create({
                'name': 'Test User 2',
                'login': 'test_user_2',
                'email': 'test2@example.com',
                'group_ids': [(6, 0, [self.env.ref('base.group_user').id])],
            })
            _logger.info(f"✅ Création avec group_ids réussie: {user2.name} (ID: {user2.id})")
        except Exception as e:
            _logger.error(f"❌ Erreur avec group_ids: {e}")