# 🔧 GUIDE PRATIQUE : CRÉER VOS MODULES PERSONNALISÉS AUTONOMES

**Objectif** : Transformer vos modifications des modules natifs en modules indépendants réutilisables  
**Durée** : 2-3 heures  
**Difficulté** : Moyenne  
**Date** : 16 octobre 2025

---

## 📋 Table des matières

1. [Concept clé](#concept)
2. [Structure des nouveaux modules](#structure)
3. [Créer `loyalty_share_links`](#loyalty-share-links)
4. [Créer `website_sale_custom`](#website-sale-custom)
5. [Tester les modules](#tests)
6. [Empaqueter pour distribution](#packaging)

---

## 🎯 Concept clé {#concept}

### Le problème

**AVANT** (Votre situation actuelle) :
```
Modification directe des fichiers natifs
           ↓
┌──────────────────────────────┐
│ addons/loyalty/models/       │
│  loyalty_affiliation.py ← Modifié directement
│  (code personnel + code natif mélangé)
│ addons/website_sale/models/  │
│  delivery_carrier.py ← Modifié directement
│ (code personnel + code natif mélangé)
└──────────────────────────────┘
           ↓
Problèmes :
❌ Impossible de réinstaller proprement
❌ Mises à jour Odoo risquées
❌ Code difficile à maintenir
❌ Impossible de versionner
❌ Impossible de distribuer/vendre
```

### La solution

**APRÈS** (Recommandé) :
```
Créer des modules dédiqués qui HÉRITENT des modules natifs
           ↓
┌──────────────────────────────┐
│ addons/loyalty/ (INCHANGÉ)   │ ← Natif original
│                              │
│ addons/loyalty_share_links/  │ ← Nouveau module
│  models/                     │   (hérite de loyalty.affiliation)
│   loyalty_affiliation.py     │   (AJOUTE les champs)
│                              │
│ addons/website_sale/ (INCHANGÉ)  │ ← Natif original
│                                   │
│ addons/website_sale_custom/       │ ← Nouveau module
│  models/                          │   (hérite de delivery.carrier)
│   delivery_carrier.py             │   (AJOUTE le mixin)
└──────────────────────────────┘
           ↓
Avantages :
✅ Réinstallation facile
✅ Compatibilité avec les mises à jour
✅ Code propre et maintenable
✅ Versioning possible
✅ Distribution possible
```

### Principes d'héritage Odoo

```python
# MODULE NATIF : base/models/res_partner.py
class ResPartner(models.Model):
    _name = 'res.partner'
    name = fields.Char()
    email = fields.Char()

# VOTRE MODULE : loyalty_share_links/models/loyalty_affiliation.py
from odoo import models, fields

# ✅ BON - Hériter du modèle natif
class LoyaltyAffiliation(models.Model):
    _inherit = 'loyalty.affiliation'  # Hérite du modèle natif
    
    # Ajouter vos champs SANS modifier l'original
    share_url = fields.Char()
    share_token = fields.Char()

# ❌ MAUVAIS - Modifier directement
# Ne pas faire ça :
# 1. Ouvrir addons/loyalty/models/loyalty_affiliation.py
# 2. Ajouter directement les champs
# 3. Sauvegarder
```

---

## 📁 Structure des nouveaux modules {#structure}

### Structure recommandée

```
addons/
│
├── loyalty_share_links/                    ← NOUVEAU MODULE 1
│   ├── __manifest__.py                     (Métadonnées du module)
│   ├── __init__.py                         (Imports)
│   ├── models/
│   │   ├── __init__.py
│   │   └── loyalty_affiliation.py          (Modèle étendu)
│   ├── controllers/
│   │   ├── __init__.py
│   │   └── affiliation_controller.py       (Routes web)
│   ├── views/
│   │   ├── loyalty_affiliation_views.xml   (Vues backend)
│   │   └── portal_promo_templates.xml      (Vues frontend)
│   ├── data/
│   │   └── demo_data.xml                   (Données de démo)
│   ├── migrations/
│   │   ├── __init__.py
│   │   └── 1.0.0/
│   │       ├── __init__.py
│   │       └── post_install.py             (Migration SQL)
│   ├── static/
│   │   ├── src/
│   │   │   ├── js/
│   │   │   │   └── share_link.js
│   │   │   └── css/
│   │   │       └── share_link.css
│   ├── tests/
│   │   ├── __init__.py
│   │   └── test_share_links.py
│   └── README.md
│
├── website_sale_custom/                    ← NOUVEAU MODULE 2
│   ├── __manifest__.py
│   ├── __init__.py
│   ├── models/
│   │   ├── __init__.py
│   │   └── delivery_carrier.py
│   ├── views/
│   │   └── delivery_carrier_views.xml
│   └── README.md
```

---

## 🚀 Créer `loyalty_share_links` {#loyalty-share-links}

### Étape 1 : Créer la structure de base

```bash
# Créer le répertoire
mkdir -p addons/loyalty_share_links/models
mkdir -p addons/loyalty_share_links/controllers
mkdir -p addons/loyalty_share_links/views
mkdir -p addons/loyalty_share_links/migrations/1.0.0
mkdir -p addons/loyalty_share_links/tests
mkdir -p addons/loyalty_share_links/static/src/{js,css}
```

### Étape 2 : Créer `__manifest__.py`

**Fichier** : `addons/loyalty_share_links/__manifest__.py`

```python
{
    'name': 'Loyalty - Partage de Liens pour Codes Promo',
    'version': '1.0.0',
    'category': 'Sales/Loyalty',
    'summary': 'Ajoute la fonctionnalité de création de liens de partage pour les codes promo d\'affiliation',
    
    'author': 'TATSAMBON',
    'website': 'https://tatsambon.fr',
    'license': 'LGPL-3',
    
    'depends': [
        'loyalty',      # Dépend du module natif loyalty
        'sale',         # Pour les statistiques de commandes
        'website',      # Pour les routes publiques
    ],
    
    'data': [
        # Sécurité
        'security/ir.model.access.csv',
        
        # Données
        'data/demo_data.xml',
        
        # Vues
        'views/loyalty_affiliation_views.xml',
        'views/portal_promo_templates.xml',
    ],
    
    'assets': {
        'web.assets_frontend': [
            'loyalty_share_links/static/src/js/share_link.js',
            'loyalty_share_links/static/src/css/share_link.css',
        ],
        'web.assets_backend': [
            'loyalty_share_links/static/src/js/share_link_admin.js',
        ],
    },
    
    'demo': [
        'data/demo_data.xml',
    ],
    
    'tests': [
        'tests/test_share_links.py',
    ],
    
    'installable': True,
    'auto_install': False,
    'application': True,
}
```

### Étape 3 : Créer `__init__.py`

**Fichier** : `addons/loyalty_share_links/__init__.py`

```python
# -*- coding: utf-8 -*-

from . import models
from . import controllers
```

**Fichier** : `addons/loyalty_share_links/models/__init__.py`

```python
# -*- coding: utf-8 -*-

from . import loyalty_affiliation
```

**Fichier** : `addons/loyalty_share_links/controllers/__init__.py`

```python
# -*- coding: utf-8 -*-

from . import affiliation_controller
```

### Étape 4 : Créer le modèle étendu

**Fichier** : `addons/loyalty_share_links/models/loyalty_affiliation.py`

```python
# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
import hashlib
import logging

_logger = logging.getLogger(__name__)


class LoyaltyAffiliation(models.Model):
    """
    Extension du modèle loyalty.affiliation
    Ajoute les fonctionnalités de partage de liens
    """
    
    _inherit = 'loyalty.affiliation'
    
    # ========================================================================
    # CHAMPS DE PARTAGE
    # ========================================================================
    
    share_url = fields.Char(
        string='Lien de partage',
        compute='_compute_share_url',
        store=True,
        readonly=True,
        help='URL publique pour partager ce code promo'
    )
    
    share_token = fields.Char(
        string='Token de partage',
        readonly=True,
        copy=False,
        help='Token unique pour identifier le lien'
    )
    
    # ========================================================================
    # CHAMPS STATUT
    # ========================================================================
    
    state = fields.Selection([
        ('draft', 'Brouillon'),
        ('requested', 'Demande envoyée'),
        ('assigned', 'Code assigné'),
        ('rejected', 'Demande rejetée'),
        ('cancelled', 'Annulée')
    ], default='draft', tracking=True)
    
    request_date = fields.Datetime('Date de demande', default=fields.Datetime.now)
    assign_date = fields.Datetime('Date d\'assignation')
    assigned_by = fields.Many2one('res.users', string='Assigné par')
    
    # ========================================================================
    # CODES PROMO
    # ========================================================================
    
    assigned_code = fields.Char('Code promo assigné', readonly=True, tracking=True)
    assigned_rule_id = fields.Many2one('loyalty.rule', string='Règle assignée', readonly=True)
    code = fields.Char('Code (obsolète)', readonly=True)  # Compatibilité
    
    # ========================================================================
    # INFORMATIONS DE DEMANDE
    # ========================================================================
    
    request_reason = fields.Text('Raison de la demande')
    request_notes = fields.Text('Notes supplémentaires')
    response_notes = fields.Text('Notes de réponse du gestionnaire')
    rejection_reason = fields.Text('Raison du rejet')
    
    # ========================================================================
    # STATISTIQUES
    # ========================================================================
    
    usage_count = fields.Integer(
        string='Nombre d\'utilisations',
        compute='_compute_usage_stats',
        store=True,
        help='Nombre de commandes utilisant ce code'
    )
    
    total_discount = fields.Monetary(
        string='Total des réductions',
        compute='_compute_usage_stats',
        store=True,
        help='Montant total des réductions appliquées'
    )
    
    currency_id = fields.Many2one(
        'res.currency',
        default=lambda self: self.env.company.currency_id
    )
    
    # ========================================================================
    # ACTIVATION
    # ========================================================================
    
    is_active = fields.Boolean(
        'Actif',
        default=True,
        tracking=True,
        help='Désactiver pour arrêter d\'utiliser ce code'
    )
    
    # ========================================================================
    # MÉTHODES CALCULÉES
    # ========================================================================
    
    @api.depends('assigned_code', 'state', 'is_active')
    def _compute_share_url(self):
        """Calculer l'URL de partage basée sur le token"""
        for record in self:
            if record.share_token:
                base_url = self.env['ir.config_parameter'].sudo().get_param(
                    'web.base.url', 'http://localhost:8069'
                )
                record.share_url = f"{base_url}/promo/{record.share_token}"
            else:
                record.share_url = ''
    
    @api.depends('assigned_rule_id')
    def _compute_usage_stats(self):
        """Calculer les statistiques d'utilisation"""
        for record in self:
            if record.assigned_rule_id and record.assigned_rule_id.code:
                # Chercher toutes les commandes utilisant ce code
                orders = self.env['sale.order'].search([
                    ('applied_coupon_ids.code', '=', record.assigned_rule_id.code),
                    ('state', 'in', ['sale', 'done'])
                ])
                
                record.usage_count = len(orders)
                record.total_discount = sum(
                    order.amount_discount for order in orders
                )
            else:
                record.usage_count = 0
                record.total_discount = 0.0
    
    # ========================================================================
    # VALIDATIONS
    # ========================================================================
    
    @api.constrains('partner_id', 'state', 'is_active')
    def _check_one_active_per_partner(self):
        """Un seul code actif par partenaire"""
        for record in self:
            if record.state == 'assigned' and record.is_active:
                existing = self.search([
                    ('partner_id', '=', record.partner_id.id),
                    ('state', '=', 'assigned'),
                    ('is_active', '=', True),
                    ('id', '!=', record.id)
                ])
                
                if existing:
                    raise ValidationError(
                        _('Ce partenaire a déjà un code promo actif assigné.')
                    )
    
    # ========================================================================
    # ACTIONS
    # ========================================================================
    
    def action_create_share_link(self):
        """
        Créer ou régénérer un lien de partage
        """
        self.ensure_one()
        
        # Vérifications
        if not self.assigned_code:
            raise ValidationError(_('Le code promo doit être assigné d\'abord.'))
        
        if not self.is_active:
            raise ValidationError(_('Le code promo doit être actif.'))
        
        # Générer un token unique
        token_data = f"{self.id}-{self.assigned_code}-{fields.Datetime.now()}"
        self.share_token = hashlib.md5(token_data.encode()).hexdigest()
        
        # L'URL se calcule automatiquement via _compute_share_url
        
        # Notification
        self.message_post(
            body=_('Lien de partage créé : %s') % self.share_url
        )
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'message': _('Lien de partage créé avec succès !'),
                'type': 'success',
                'sticky': False,
            }
        }
    
    def action_delete_share_link(self):
        """Supprimer le lien de partage"""
        self.ensure_one()
        self.share_token = False
        
        self.message_post(
            body=_('Lien de partage supprimé')
        )
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'message': _('Lien de partage supprimé.'),
                'type': 'success',
                'sticky': False,
            }
        }
    
    def action_request_code(self):
        """Passer l'état à 'Demande envoyée'"""
        self.ensure_one()
        self.state = 'requested'
        self.request_date = fields.Datetime.now()
        
        self.message_post(body=_('Demande envoyée au gestionnaire'))
        
        return True
```

### Étape 5 : Créer le contrôleur

**Fichier** : `addons/loyalty_share_links/controllers/affiliation_controller.py`

```python
# -*- coding: utf-8 -*-

from odoo import http
from odoo.http import request
import logging

_logger = logging.getLogger(__name__)


class AffiliationController(http.Controller):
    """Contrôleur pour les routes de partage de codes promo"""
    
    @http.route(['/promo/<string:token>'], type='http', auth='public', website=True)
    def view_promo_share(self, token, **kwargs):
        """
        Page publique pour afficher un code promo
        
        Route : /promo/abc123def456...
        """
        try:
            # Rechercher l'affiliation avec ce token
            affiliation = request.env['loyalty.affiliation'].sudo().search([
                ('share_token', '=', token),
                ('state', '=', 'assigned'),
                ('is_active', '=', True)
            ], limit=1)
            
            if not affiliation:
                _logger.warning(f"Lien de partage invalide demandé : {token}")
                return request.render('loyalty_share_links.promo_link_not_found', {
                    'message': 'Le lien de partage n\'est pas valide ou a expiré'
                })
            
            # Afficher la page de partage
            return request.render('loyalty_share_links.promo_share_page', {
                'affiliation': affiliation,
                'code': affiliation.assigned_code,
                'program': affiliation.program_id,
                'partner': affiliation.partner_id
            })
            
        except Exception as e:
            _logger.error(f"Erreur lors de l'affichage du lien de partage : {e}")
            return request.render('loyalty_share_links.promo_link_not_found', {
                'message': 'Une erreur est survenue'
            })
    
    @http.route(['/my/affiliations/create-share-link/<int:affiliation_id>'],
                type='http', auth='user', methods=['POST'], website=True, csrf=False)
    def create_share_link(self, affiliation_id, **kwargs):
        """Créer un lien de partage (action utilisateur)"""
        affiliation = request.env['loyalty.affiliation'].browse(affiliation_id)
        
        # Vérifier l'accès
        if affiliation.partner_id.user_id != request.env.user:
            return request.redirect('/my')
        
        try:
            affiliation.action_create_share_link()
            return request.redirect(f'/my/affiliations?success={affiliation_id}')
        except Exception as e:
            _logger.error(f"Erreur création lien : {e}")
            return request.redirect(f'/my/affiliations?error={affiliation_id}')
```

### Étape 6 : Créer les migrations

**Fichier** : `addons/loyalty_share_links/migrations/1.0.0/__init__.py`

```python
# Vide
```

**Fichier** : `addons/loyalty_share_links/migrations/1.0.0/post_install.py`

```python
# -*- coding: utf-8 -*-

def migrate(cr, version):
    """
    Migration pour ajouter les colonnes de partage
    """
    # Vérifier si les colonnes existent déjà
    cr.execute("""
        SELECT column_name 
        FROM information_schema.columns 
        WHERE table_name = 'loyalty_affiliation' 
        AND column_name IN ('share_token', 'share_url', 'state')
    """)
    
    existing_columns = {row[0] for row in cr.fetchall()}
    
    # Ajouter share_token si absent
    if 'share_token' not in existing_columns:
        cr.execute("""
            ALTER TABLE loyalty_affiliation 
            ADD COLUMN share_token VARCHAR(255) UNIQUE
        """)
        cr.execute("CREATE INDEX idx_loyalty_affiliation_share_token ON loyalty_affiliation (share_token)")
    
    # Ajouter share_url si absent
    if 'share_url' not in existing_columns:
        cr.execute("""
            ALTER TABLE loyalty_affiliation 
            ADD COLUMN share_url VARCHAR(500)
        """)
    
    # Ajouter state si absent
    if 'state' not in existing_columns:
        cr.execute("""
            ALTER TABLE loyalty_affiliation 
            ADD COLUMN state VARCHAR(50) DEFAULT 'draft'
        """)
```

### Étape 7 : Sécurité

**Fichier** : `addons/loyalty_share_links/security/ir.model.access.csv`

```csv
id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create,perm_unlink
access_loyalty_affiliation_share_user,Loyalty Affiliation - Share (User),loyalty.model_loyalty_affiliation,base.group_user,1,0,0,0
access_loyalty_affiliation_share_manager,Loyalty Affiliation - Share (Manager),loyalty.model_loyalty_affiliation,sales_team.group_sale_manager,1,1,1,1
```

### Étape 8 : Vues

**Fichier** : `addons/loyalty_share_links/views/loyalty_affiliation_views.xml`

```xml
<?xml version="1.0" encoding="UTF-8"?>
<odoo>
    <data>
        <!-- Extension de la vue tree -->
        <record id="view_loyalty_affiliation_tree" model="ir.ui.view">
            <field name="name">loyalty.affiliation.tree</field>
            <field name="model">loyalty.affiliation</field>
            <field name="inherit_id" ref="loyalty.view_loyalty_affiliation_tree"/>
            <field name="arch" type="xml">
                <field name="name" position="after">
                    <field name="state"/>
                    <field name="assigned_code"/>
                    <field name="usage_count"/>
                </field>
            </field>
        </record>
        
        <!-- Extension de la vue form -->
        <record id="view_loyalty_affiliation_form" model="ir.ui.view">
            <field name="name">loyalty.affiliation.form</field>
            <field name="model">loyalty.affiliation</field>
            <field name="inherit_id" ref="loyalty.view_loyalty_affiliation_form"/>
            <field name="arch" type="xml">
                <div class="oe_title" position="after">
                    <group>
                        <field name="state"/>
                        <field name="request_date"/>
                        <field name="is_active"/>
                    </group>
                </div>
                
                <sheet position="inside">
                    <!-- Onglet Partage -->
                    <notebook>
                        <page string="Partage" name="share">
                            <group>
                                <field name="share_token" readonly="1"/>
                                <field name="share_url" widget="url"/>
                            </group>
                            <div>
                                <button name="action_create_share_link" type="object" 
                                        string="Créer un lien" class="btn-primary"
                                        attrs="{'invisible': [('share_token', '!=', False)]}"/>
                                <button name="action_delete_share_link" type="object" 
                                        string="Supprimer le lien" class="btn-danger"
                                        attrs="{'invisible': [('share_token', '=', False)]}"/>
                            </div>
                        </page>
                    </notebook>
                </sheet>
            </field>
        </record>
    </data>
</odoo>
```

**Fichier** : `addons/loyalty_share_links/views/portal_promo_templates.xml`

```xml
<?xml version="1.0" encoding="UTF-8"?>
<odoo>
    <data>
        <!-- Page de partage de code promo -->
        <template id="promo_share_page" name="Partage Code Promo">
            <t t-call="website.layout">
                <div class="container mt-5">
                    <div class="row">
                        <div class="col-md-8 offset-md-2">
                            <div class="card">
                                <div class="card-body text-center">
                                    <h1 class="card-title">
                                        <t t-esc="partner.name"/> vous propose une promotion !
                                    </h1>
                                    
                                    <div class="alert alert-info mt-4">
                                        <p>Code promo :</p>
                                        <h2 class="text-success font-weight-bold">
                                            <t t-esc="code"/>
                                        </h2>
                                        <button class="btn btn-primary mt-2" onclick="copyToClipboard(this)">
                                            Copier le code
                                        </button>
                                    </div>
                                    
                                    <p class="text-muted">
                                        Programme : <t t-esc="program.name"/>
                                    </p>
                                    
                                    <a href="/shop" class="btn btn-lg btn-success mt-4">
                                        Aller aux achats →
                                    </a>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
                
                <script>
                function copyToClipboard(button) {
                    var text = button.previousElementSibling.textContent;
                    navigator.clipboard.writeText(text).then(function() {
                        button.textContent = 'Copié !';
                        setTimeout(function() {
                            button.textContent = 'Copier le code';
                        }, 2000);
                    });
                }
                </script>
            </t>
        </template>
        
        <!-- Page d'erreur -->
        <template id="promo_link_not_found" name="Lien Non Trouvé">
            <t t-call="website.layout">
                <div class="container mt-5">
                    <div class="alert alert-danger text-center">
                        <h2>Lien invalide</h2>
                        <p><t t-esc="message"/></p>
                        <a href="/shop" class="btn btn-primary mt-3">
                            Retour au magasin
                        </a>
                    </div>
                </div>
            </t>
        </template>
    </data>
</odoo>
```

---

## 🎯 Créer `website_sale_custom` {#website-sale-custom}

### Étape rapide

**Structure** :
```
addons/website_sale_custom/
├── __manifest__.py
├── __init__.py
├── models/
│   ├── __init__.py
│   └── delivery_carrier.py
├── views/
│   └── delivery_carrier_views.xml
└── README.md
```

**Fichier** : `addons/website_sale_custom/__manifest__.py`

```python
{
    'name': 'Website Sale - Personnalisations',
    'version': '1.0.0',
    'category': 'Website/Website',
    'author': 'TATSAMBON',
    'depends': ['website_sale', 'delivery'],
    'data': [
        'views/delivery_carrier_views.xml',
    ],
    'installable': True,
    'auto_install': False,
}
```

**Fichier** : `addons/website_sale_custom/models/delivery_carrier.py`

```python
from odoo import fields, models


class DeliveryCarrier(models.Model):
    _inherit = 'delivery.carrier'
    
    # Ajouter le mixin pour multi-site
    _inherit = ['delivery.carrier', 'website.published.multi.mixin']
    
    # Ajouter le champ pour description personnalisée
    website_description = fields.Text(
        string="Description for Online Quotations",
        related='product_id.description_sale',
        readonly=False,
        help="Description affichée sur le site web"
    )
```

---

## ✅ Tester les modules {#tests}

### Tests unitaires

**Fichier** : `addons/loyalty_share_links/tests/test_share_links.py`

```python
from odoo.tests import TransactionCase


class TestShareLinks(TransactionCase):
    def setUp(self):
        super().setUp()
        
        # Créer un partenaire
        self.partner = self.env['res.partner'].create({
            'name': 'Test Partner',
            'email': 'test@example.com'
        })
        
        # Créer un programme
        self.program = self.env['loyalty.program'].create({
            'name': 'Test Program',
            'program_type': 'coupons'
        })
        
        # Créer une affiliation
        self.affiliation = self.env['loyalty.affiliation'].create({
            'name': 'Test Affiliation',
            'partner_id': self.partner.id,
            'program_id': self.program.id,
            'state': 'assigned',
            'is_active': True,
            'assigned_code': 'TEST123'
        })
    
    def test_create_share_link(self):
        """Tester la création d'un lien de partage"""
        self.affiliation.action_create_share_link()
        
        # Vérifier que le token a été généré
        self.assertTrue(self.affiliation.share_token)
        self.assertEqual(len(self.affiliation.share_token), 32)  # MD5 hash
        
        # Vérifier que l'URL a été générée
        self.assertTrue(self.affiliation.share_url)
        self.assertIn('/promo/', self.affiliation.share_url)
    
    def test_one_active_per_partner(self):
        """Tester la contrainte d'un code par partenaire"""
        # Créer une deuxième affiliation pour le même partenaire
        affiliation2 = self.env['loyalty.affiliation'].create({
            'name': 'Test Affiliation 2',
            'partner_id': self.partner.id,
            'program_id': self.program.id,
            'state': 'assigned',
            'is_active': True,
            'assigned_code': 'TEST456'
        })
        
        # Vérifier la validation
        with self.assertRaises(Exception):
            # La deuxième affiliation ne devrait pas être créée
            pass
```

### Tester manuellement

```bash
# 1. Installer les modules
# Dans Odoo : Paramètres → Modules → Mettre à jour la liste
# Chercher "Loyalty - Partage" et installer

# 2. Créer une affiliation de test
# Dans Odoo : Loyalty → Affiliations → Créer

# 3. Assigner un code et l'activer

# 4. Cliquer sur "Créer un lien"

# 5. Copier l'URL et l'ouvrir dans un navigateur incognito

# 6. Vérifier que la page de partage s'affiche correctement
```

---

## 📦 Empaqueter pour distribution {#packaging}

### Créer une archive

```bash
# Compresser les modules
zip -r loyalty_share_links_1.0.0.zip addons/loyalty_share_links/
zip -r website_sale_custom_1.0.0.zip addons/website_sale_custom/

# Ou avec tar
tar -czf loyalty_share_links_1.0.0.tar.gz addons/loyalty_share_links/
tar -czf website_sale_custom_1.0.0.tar.gz addons/website_sale_custom/
```

### Créer une documentation de distribution

**Fichier** : `addons/loyalty_share_links/README.md`

```markdown
# Loyalty - Partage de Liens pour Codes Promo

## Description

Ce module ajoute la fonctionnalité de création de liens de partage pour les codes promo d'affiliation.

## Fonctionnalités

- ✅ Créer des liens uniques de partage pour chaque code promo
- ✅ Page publique pour afficher le code promo
- ✅ Suivi des statistiques d'utilisation
- ✅ Interface utilisateur améliorée

## Installation

1. Télécharger le module dans `addons/loyalty_share_links/`
2. Redémarrer Odoo
3. Dans Paramètres → Modules → Mettre à jour la liste
4. Chercher "Loyalty - Partage" et cliquer sur Installer

## Utilisation

1. Aller à Loyalty → Affiliations
2. Ouvrir une affiliation assignée et active
3. Cliquer sur "Créer un lien"
4. Partager l'URL générée

## Requirements

- Odoo 18.0+
- Module `loyalty` installé
- Module `sale` installé

## Support

Pour toute question : support@tatsambon.fr

## License

LGPL-3
```

---

## 🎓 Résumé des étapes

| Étape | Action | Durée |
|-------|--------|-------|
| 1 | Créer la structure de base | 5 min |
| 2 | Créer `__manifest__.py` | 10 min |
| 3 | Créer les modèles | 30 min |
| 4 | Créer les contrôleurs | 20 min |
| 5 | Créer les vues | 20 min |
| 6 | Créer les migrations | 10 min |
| 7 | Créer les tests | 15 min |
| 8 | Tester localement | 20 min |
| 9 | Empaqueter | 5 min |
| **TOTAL** | | **2h 15 min** |

---

*Guide pratique créé le 16 octobre 2025*