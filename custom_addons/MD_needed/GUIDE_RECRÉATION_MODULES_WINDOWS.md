# 🚀 GUIDE PRATIQUE - RECRÉER LES MODULES PERSONNALISÉS EN ADDON

**Pour** : Installation ultérieure sur d'autres instances  
**Plateforme** : Windows PowerShell  
**Odoo** : 18.0

---

## 📋 TABLE DES MATIÈRES

1. [Préparation](#préparation)
2. [Créer la Structure](#créer-la-structure)
3. [Développer Chaque Module](#développer-chaque-module)
4. [Tester](#tester)
5. [Packager](#packager)
6. [Installer Ailleurs](#installer-ailleurs)

---

## 🔧 PRÉPARATION

### Pré-requis
- ✅ Odoo 18.0 installé
- ✅ Python 3.10+
- ✅ Git (optionnel)
- ✅ Un dossier pour les nouveaux addons

### Créer le Répertoire de Travail

```powershell
# Windows PowerShell
mkdir e:\custom_addons
cd e:\custom_addons
```

---

## 🏗️ CRÉER LA STRUCTURE

### Étape 1 : Créer les Répertoires

```powershell
# Structure pour loyalty_extensions
mkdir loyalty_extensions\models
mkdir loyalty_extensions\views
mkdir loyalty_extensions\controllers
mkdir loyalty_extensions\templates
mkdir loyalty_extensions\security
mkdir loyalty_extensions\data

# Structure pour sale_extensions
mkdir sale_extensions\models
mkdir sale_extensions\views
mkdir sale_extensions\controllers
```

### Étape 2 : Créer Fichiers `__init__.py`

```powershell
# Fichiers vides Python
@"
# -*- coding: utf-8 -*-
"@ | Out-File loyalty_extensions\__init__.py
@"
# -*- coding: utf-8 -*-
"@ | Out-File loyalty_extensions\models\__init__.py
@"
# -*- coding: utf-8 -*-
"@ | Out-File loyalty_extensions\controllers\__init__.py
```

---

## 📦 DÉVELOPPER CHAQUE MODULE

### MODULE 1 : loyalty_extensions

#### 1.1 Manifest

**Fichier** : `loyalty_extensions/__manifest__.py`

```python
# -*- coding: utf-8 -*-
{
    'name': 'Loyalty Extensions - Custom Codes',
    'version': '1.0.0',
    'category': 'Sales/CRM',
    'summary': 'Codes promo uniques et système d\'affiliation',
    'description': """
    Extension du module loyauté standard avec :
    - Codes promo personnalisés uniques
    - Système d'affiliation complet
    - Portal affilié privé
    - Suivi performances temps réel
    - Sécurité renforcée
    """,
    'author': 'Votre Société',
    'website': 'https://www.votresite.com',
    'license': 'LGPL-3',
    
    'depends': [
        'base',
        'loyalty',
        'website',
        'portal',
        'mail',
    ],
    
    'data': [
        # Sécurité (IMPORTANT : avant les vues)
        'security/loyalty_security.xml',
        'security/ir.model.access.csv',
        
        # Données de base
        'data/loyalty_demo.xml',
        
        # Vues admin
        'views/loyalty_rule_views.xml',
        'views/loyalty_affiliation_views.xml',
        'views/res_partner_views.xml',
        'views/loyalty_program_views.xml',
        
        # Templates web (portal)
        'templates/portal_affiliation_templates.xml',
    ],
    
    'external_dependencies': {
        'python': ['requests'],
    },
    
    'installable': True,
    'application': False,
    'auto_install': False,
    'post_init_hook': 'post_init_hook',
}
```

#### 1.2 Fichiers Modèles

**Fichier** : `loyalty_extensions/models/__init__.py`

```python
# -*- coding: utf-8 -*-
from . import loyalty_rule_extensions
from . import loyalty_affiliation
from . import res_partner_extensions
```

**Fichier** : `loyalty_extensions/models/loyalty_rule_extensions.py`

```python
# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError

class LoyaltyRuleExtensions(models.Model):
    """Étendre le modèle loyauté.rule avec codes uniques"""
    _inherit = 'loyalty.rule'
    
    # Nouveau champ pour code promo personnalisé
    code = fields.Char(
        string='Promo Code',
        help='Code promo unique. Laissez vide pour automatique.',
        tracking=True
    )
    
    mode = fields.Selection([
        ('auto', 'Automatique'),
        ('with_code', 'Avec Code Promo'),
    ], string='Mode Application', compute='_compute_mode', store=True)
    
    # Statistiques
    usage_count = fields.Integer(
        string='Times Used',
        compute='_compute_usage_count',
        store=True
    )
    
    _sql_constraints = [
        ('code_unique', 'UNIQUE(code)', 'Le code promo doit être unique'),
    ]
    
    @api.depends('code')
    def _compute_mode(self):
        """Détermine le mode basé sur le code"""
        for rule in self:
            rule.mode = 'with_code' if rule.code else 'auto'
    
    @api.constrains('code')
    def _validate_code(self):
        """Valider le code promo"""
        for rule in self:
            if rule.code:
                # Vérifier unicité
                existing = self.search([
                    ('code', '=', rule.code),
                    ('id', '!=', rule.id)
                ])
                if existing:
                    raise ValidationError(
                        _('Code "%s" already used', rule.code)
                    )
                
                # Vérifier longueur
                if len(rule.code) < 3:
                    raise ValidationError(
                        _('Code must be at least 3 characters')
                    )
                
                # Vérifier alphanumeric
                if not rule.code.replace('_', '').replace('-', '').isalnum():
                    raise ValidationError(
                        _('Code must be alphanumeric')
                    )
    
    def _compute_usage_count(self):
        """Compter utilisations du code"""
        for rule in self:
            if rule.code:
                count = self.env['sale.order'].search_count([
                    ('applied_promo_code', '=', rule.code)
                ])
                rule.usage_count = count
            else:
                rule.usage_count = 0
```

**Fichier** : `loyalty_extensions/models/loyalty_affiliation.py`

```python
# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError
import secrets
import string

class LoyaltyAffiliation(models.Model):
    """Modèle d'affiliation pour codes promo"""
    _name = 'loyalty.affiliation'
    _description = 'Loyalty Affiliation'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'create_date desc'
    
    # Champs principaux
    partner_id = fields.Many2one(
        'res.partner',
        string='Affiliate',
        required=True,
        ondelete='cascade',
        tracking=True
    )
    
    program_id = fields.Many2one(
        'loyalty.program',
        string='Program',
        required=True,
        ondelete='cascade'
    )
    
    code = fields.Char(
        string='Affiliate Code',
        unique=True,
        required=True,
        default='',
        readonly=True,
        copy=False,
        help='Code unique pour l\'affilié'
    )
    
    state = fields.Selection([
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('suspended', 'Suspended'),
    ], default='active', tracking=True)
    
    # Statistiques
    total_orders = fields.Integer(
        string='Total Orders',
        compute='_compute_statistics',
        store=True
    )
    
    total_revenue = fields.Float(
        string='Total Revenue',
        compute='_compute_statistics',
        store=True
    )
    
    total_commission = fields.Float(
        string='Total Commission',
        compute='_compute_statistics',
        store=True
    )
    
    commission_rate = fields.Float(
        string='Commission Rate (%)',
        default=5.0,
        help='Pourcentage de commission sur les ventes'
    )
    
    # Traçabilité
    created_date = fields.Datetime(readonly=True, default=fields.Datetime.now)
    activated_date = fields.Datetime(readonly=True)
    
    @api.model
    def create(self, vals):
        """Créer affiliation avec code unique"""
        if not vals.get('code'):
            # Générer code aléatoire
            code = self._generate_unique_code()
            vals['code'] = code
        
        result = super().create(vals)
        
        # Envoyer notification
        result.message_post(
            body=_('Affiliation created: %s', result.code)
        )
        
        return result
    
    @staticmethod
    def _generate_unique_code():
        """Générer code unique"""
        chars = string.ascii_uppercase + string.digits
        while True:
            code = 'AFF_' + ''.join(secrets.choice(chars) for _ in range(8))
            if not LoyaltyAffiliation.env['loyalty.affiliation'].search([
                ('code', '=', code)
            ]):
                return code
    
    @api.depends('partner_id', 'program_id')
    def _compute_statistics(self):
        """Calculer les statistiques"""
        for aff in self:
            # Trouver les commandes utilisant ce code
            orders = self.env['sale.order'].search([
                ('applied_promo_code', '=', aff.code),
                ('state', 'in', ['sale', 'done'])
            ])
            
            aff.total_orders = len(orders)
            aff.total_revenue = sum(o.amount_total for o in orders)
            aff.total_commission = aff.total_revenue * (aff.commission_rate / 100)
    
    def action_activate(self):
        """Activer l'affiliation"""
        self.write({
            'state': 'active',
            'activated_date': fields.Datetime.now()
        })
    
    def action_suspend(self):
        """Suspendre l'affiliation"""
        self.write({'state': 'suspended'})
    
    def action_inactivate(self):
        """Désactiver l'affiliation"""
        self.write({'state': 'inactive'})
```

**Fichier** : `loyalty_extensions/models/res_partner_extensions.py`

```python
# -*- coding: utf-8 -*-
from odoo import api, fields, models

class ResPartnerExtensions(models.Model):
    """Étendre res.partner avec données d'affiliation"""
    _inherit = 'res.partner'
    
    affiliation_ids = fields.One2many(
        'loyalty.affiliation',
        'partner_id',
        string='Affiliations'
    )
    
    is_affiliate = fields.Boolean(
        string='Is Affiliate',
        compute='_compute_is_affiliate',
        store=True
    )
    
    total_affiliate_revenue = fields.Float(
        string='Affiliate Revenue',
        compute='_compute_affiliate_stats'
    )
    
    @api.depends('affiliation_ids')
    def _compute_is_affiliate(self):
        """Vérifier si le partenaire est affilié"""
        for partner in self:
            partner.is_affiliate = bool(partner.affiliation_ids)
    
    @api.depends('affiliation_ids.total_commission')
    def _compute_affiliate_stats(self):
        """Calculer stats affiliations"""
        for partner in self:
            partner.total_affiliate_revenue = sum(
                aff.total_commission for aff in partner.affiliation_ids
                if aff.state == 'active'
            )
```

#### 1.3 Fichiers Vues XML

**Fichier** : `loyalty_extensions/views/loyalty_affiliation_views.xml`

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <!-- Vue Tree (Liste) -->
    <record id="view_loyalty_affiliation_tree" model="ir.ui.view">
        <field name="name">loyalty.affiliation.tree</field>
        <field name="model">loyalty.affiliation</field>
        <field name="arch" type="xml">
            <tree>
                <field name="partner_id" />
                <field name="code" />
                <field name="program_id" />
                <field name="state" />
                <field name="total_orders" />
                <field name="total_revenue" />
                <field name="total_commission" />
            </tree>
        </field>
    </record>
    
    <!-- Vue Form (Détail) -->
    <record id="view_loyalty_affiliation_form" model="ir.ui.view">
        <field name="name">loyalty.affiliation.form</field>
        <field name="model">loyalty.affiliation</field>
        <field name="arch" type="xml">
            <form>
                <header>
                    <button name="action_activate" string="Activate"
                            type="object" class="btn-primary"
                            attrs="{'invisible': [('state', '!=', 'inactive')]}"/>
                    <button name="action_suspend" string="Suspend"
                            type="object"
                            attrs="{'invisible': [('state', '!=', 'active')]}"/>
                    <field name="state" widget="statusbar"/>
                </header>
                <sheet>
                    <group>
                        <field name="partner_id" />
                        <field name="program_id" />
                        <field name="code" />
                        <field name="commission_rate" />
                    </group>
                    <notebook>
                        <page string="Statistics">
                            <group>
                                <field name="total_orders" />
                                <field name="total_revenue" />
                                <field name="total_commission" />
                            </group>
                        </page>
                        <page string="Dates">
                            <group>
                                <field name="created_date" />
                                <field name="activated_date" />
                            </group>
                        </page>
                    </notebook>
                </sheet>
                <div class="oe_chatter">
                    <field name="message_ids" widget="mail_thread" />
                </div>
            </form>
        </field>
    </record>
    
    <!-- Action pour menu -->
    <record id="action_loyalty_affiliation" model="ir.actions.act_window">
        <field name="name">Affiliations</field>
        <field name="res_model">loyalty.affiliation</field>
        <field name="view_mode">tree,form</field>
        <field name="help" type="html">
            <p class="o_view_nocontent_smiling_face">
                Gérer les affiliations pour les programmes de loyauté
            </p>
        </field>
    </record>
</odoo>
```

#### 1.4 Contrôleur Web

**Fichier** : `loyalty_extensions/controllers/__init__.py`

```python
# -*- coding: utf-8 -*-
from . import affiliation_controller
```

**Fichier** : `loyalty_extensions/controllers/affiliation_controller.py`

```python
# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal

class AffiliationPortal(CustomerPortal):
    """Portal pour affiliés"""
    
    @http.route(['/my/affiliation'], auth='user', website=True)
    def my_affiliation(self):
        """Dashboard affilié"""
        user = request.env.user
        
        # Récupérer affiliations de l'utilisateur
        affiliations = request.env['loyalty.affiliation'].search([
            ('partner_id', '=', user.partner_id.id),
            ('state', '=', 'active')
        ])
        
        values = {
            'affiliations': affiliations,
        }
        
        return request.render(
            'loyalty_extensions.portal_my_affiliation',
            values
        )
    
    @http.route(['/my/affiliation/<int:affiliation_id>'], 
                auth='user', website=True)
    def affiliation_detail(self, affiliation_id):
        """Détail affiliation"""
        aff = request.env['loyalty.affiliation'].browse(affiliation_id)
        
        # Vérifier propriété
        if aff.partner_id.id != request.env.user.partner_id.id:
            return request.redirect('/my/affiliation')
        
        # Récupérer commandes
        orders = request.env['sale.order'].search([
            ('applied_promo_code', '=', aff.code),
            ('state', 'in', ['sale', 'done'])
        ])
        
        values = {
            'affiliation': aff,
            'orders': orders,
        }
        
        return request.render(
            'loyalty_extensions.affiliation_detail',
            values
        )
```

#### 1.5 Sécurité

**Fichier** : `loyalty_extensions/security/loyalty_security.xml`

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <!-- Groupe : Gestionnaire d'affiliation -->
    <record id="group_affiliation_manager" model="res.groups">
        <field name="name">Affiliation Manager</field>
        <field name="implied_ids" eval="[(4, ref('base.group_user'))]"/>
    </record>
    
    <!-- Droits d'accès -->
    <record id="model_loyalty_affiliation_access_user" model="ir.model.access">
        <field name="name">loyalty.affiliation / User</field>
        <field name="model_id" ref="model_loyalty_affiliation"/>
        <field name="group_id" ref="base.group_user"/>
        <field name="perm_read">1</field>
        <field name="perm_create">0</field>
        <field name="perm_write">0</field>
        <field name="perm_unlink">0</field>
    </record>
    
    <record id="model_loyalty_affiliation_access_manager" model="ir.model.access">
        <field name="name">loyalty.affiliation / Manager</field>
        <field name="model_id" ref="model_loyalty_affiliation"/>
        <field name="group_id" ref="group_affiliation_manager"/>
        <field name="perm_read">1</field>
        <field name="perm_create">1</field>
        <field name="perm_write">1</field>
        <field name="perm_unlink">1</field>
    </record>
</odoo>
```

**Fichier** : `loyalty_extensions/security/ir.model.access.csv`

```csv
id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create,perm_unlink
model_loyalty_affiliation_user,loyalty.affiliation.user,model_loyalty_affiliation,base.group_user,1,0,0,0
model_loyalty_affiliation_manager,loyalty.affiliation.manager,model_loyalty_affiliation,group_affiliation_manager,1,1,1,1
```

#### 1.6 Données Demo

**Fichier** : `loyalty_extensions/data/loyalty_demo.xml`

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <!-- Codes promo démo -->
    <record id="loyalty_rule_promo_2024" model="loyalty.rule">
        <field name="program_id" ref="loyalty.loyalty_program_demo"/>
        <field name="code">PROMO2024</field>
        <field name="reward_point_amount">10</field>
        <field name="reward_point_mode">order</field>
    </record>
    
    <!-- Affiliation démo -->
    <record id="loyalty_affiliation_demo" model="loyalty.affiliation">
        <field name="partner_id" ref="base.partner_demo"/>
        <field name="program_id" ref="loyalty.loyalty_program_demo"/>
        <field name="code">AFF_DEMO001</field>
        <field name="commission_rate">5.0</field>
    </record>
</odoo>
```

#### 1.7 Templates Portal

**Fichier** : `loyalty_extensions/templates/portal_affiliation_templates.xml`

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <template id="portal_my_affiliation" name="My Affiliation">
        <t t-call="portal.portal_layout">
            <div class="container">
                <h2>Mon Affiliation</h2>
                
                <div class="row">
                    <t t-foreach="affiliations" t-as="aff">
                        <div class="col-md-4 mb-3">
                            <div class="card">
                                <div class="card-body">
                                    <h5 class="card-title" t-field="aff.program_id.name"/>
                                    <p class="card-text">
                                        Code: <strong t-field="aff.code"/>
                                    </p>
                                    <div class="stats">
                                        <span>Commandes: <strong t-field="aff.total_orders"/></span>
                                        <span>Commission: <strong t-field="aff.total_commission" widget="monetary"/></span>
                                    </div>
                                    <a t-attf-href="/my/affiliation/#{aff.id}" class="btn btn-primary">
                                        Voir détails
                                    </a>
                                </div>
                            </div>
                        </div>
                    </t>
                </div>
            </div>
        </t>
    </template>
</odoo>
```

---

## ✅ TESTER

### Vérifier l'Installation

```powershell
# Démarrer Odoo en mode développement
cd e:\Zeeppict\odoo-18.0
.\odoo-bin -d test_db -c odoo.conf --addons-path=.,e:\custom_addons --dev=all
```

### Points de Vérification

- [ ] Module s'installe sans erreur
- [ ] Pas d'erreur dans les logs
- [ ] Menu "Affiliations" apparaît
- [ ] Peut créer une affiliation
- [ ] Portal affilié accessible
- [ ] Tests passent

---

## 📦 PACKAGER

### Créer ZIP pour Distribution

```powershell
# Compresser le module
Compress-Archive -Path loyalty_extensions -DestinationPath loyalty_extensions.zip

# Vérifier
Get-Item loyalty_extensions.zip
```

---

## 🔄 INSTALLER AILLEURS

### Sur Nouvelle Instance

```bash
# 1. Décompresser l'addon
unzip loyalty_extensions.zip -d /chemin/vers/addons

# 2. Redémarrer Odoo
# 3. Aller à Applications
# 4. Installer "Loyalty Extensions"
```

---

*Guide généré : 16 octobre 2025*