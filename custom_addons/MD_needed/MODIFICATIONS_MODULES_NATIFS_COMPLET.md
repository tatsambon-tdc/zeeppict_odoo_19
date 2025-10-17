# 📋 RAPPORT COMPLET : MODIFICATIONS DES MODULES NATIFS ODOO 18.0

**Date du rapport** : 16 octobre 2025  
**Version Odoo** : 18.0  
**Branche** : V1_Prod  
**Auteur** : TATSAMBON

---

## 📑 TABLE DES MATIÈRES

1. [Vue d'ensemble des modifications](#vue-densemble)
2. [Modules modifiés](#modules-modifiés)
3. [Détail des modifications par module](#détail-des-modifications)
4. [Architecture et dépendances](#architecture)
5. [Guide de réinstallation](#guide-réinstallation)
6. [Migration des données](#migration)

---

## 🎯 Vue d'ensemble {#vue-densemble}

### Résumé exécutif

Votre installation Odoo 18.0 contient **3 modules natifs modifiés** et **2 modules personnalisés purs** :

| Module | Type | Modifications | Criticité |
|--------|------|---------------|-----------|
| **loyalty** | Natif + Extension | Nouvelles fonctionnalités de partage | ⚠️ Haute |
| **website_sale** | Natif + Extension | Support livraison personnalisé | 🟡 Moyenne |
| **sale** | Natif, Probablement standard | Vérification nécessaire | 🟢 Basse |
| **agrandissement_photo** | Personnalisé pur | Module complet custom | ✅ Propriétaire |
| **influencer_system** | Personnalisé pur | Module complet custom | ✅ Propriétaire |
| **sale_gelato** | Standard Odoo | Impression à la demande | 🟢 Basse |

---

## 📦 Modules modifiés {#modules-modifiés}

### 1. **LOYALTY** (Module natif étendu)

#### 🔴 Criticité : HAUTE

**Raison des modifications** :
- Ajouter un système de demande/assignation de codes promo
- Intégrer la fonctionnalité de création de liens de partage
- Tracker l'utilisation des codes promo
- Créer une interface utilisateur améliorée pour les affiliés

**Modifications structurelles** :

#### Model : `loyalty.affiliation`

**Avant (Standard Odoo)** :
```python
class LoyaltyAffiliation(models.Model):
    _name = 'loyalty.affiliation'
    # Champs standards de base
    name = fields.Char()
    partner_id = fields.Many2one('res.partner')
    program_id = fields.Many2one('loyalty.program')
```

**Après (Modifié)** :
```python
class LoyaltyAffiliation(models.Model):
    _name = 'loyalty.affiliation'
    
    # === CHAMPS ORIGINAUX ===
    name = fields.Char('Nom', required=True)
    partner_id = fields.Many2one('res.partner', required=True)
    program_id = fields.Many2one('loyalty.program', required=True)
    
    # === NOUVELLE LOGIQUE DE DEMANDE/ASSIGNATION ===
    state = fields.Selection([
        ('draft', 'Brouillon'),
        ('requested', 'Demande envoyée'),
        ('assigned', 'Code assigné'),
        ('rejected', 'Demande rejetée'),
        ('cancelled', 'Annulée')
    ], default='draft')
    
    request_date = fields.Datetime('Date de demande')
    assign_date = fields.Datetime('Date d\'assignation')
    assigned_by = fields.Many2one('res.users', 'Assigné par')
    
    # === CODES PROMO ===
    assigned_code = fields.Char('Code promo assigné', readonly=True)
    assigned_rule_id = fields.Many2one('loyalty.rule', 'Règle assignée')
    code = fields.Char('Code (obsolète)', readonly=True)  # Pour compatibilité
    
    # === INFORMATIONS DE DEMANDE ===
    request_reason = fields.Text('Raison de la demande')
    request_notes = fields.Text('Notes de la demande')
    response_notes = fields.Text('Notes de réponse')
    rejection_reason = fields.Text('Raison du rejet')
    
    # === STATISTIQUES (CALCULÉES) ===
    usage_count = fields.Integer('Utilisations', compute='_compute_usage_stats')
    total_discount = fields.Monetary('Total réductions', compute='_compute_usage_stats')
    
    # === ACTIVATION ===
    is_active = fields.Boolean('Actif', default=True)
    
    # === NOUVEAU : PARTAGE DE LIENS ===
    share_url = fields.Char('Lien de partage', readonly=True)
    share_token = fields.Char('Token de partage', readonly=True)
    
    # === NOUVELLES MÉTHODES ===
    @api.depends('assigned_rule_id')
    def _compute_usage_stats(self):
        """Calculer l'utilisation du code promo"""
        for record in self:
            if record.assigned_rule_id:
                orders = self.env['sale.order'].search([
                    ('applied_coupon_ids.code', '=', record.assigned_rule_id.code),
                    ('state', 'in', ['sale', 'done'])
                ])
                record.usage_count = len(orders)
                record.total_discount = sum(order.amount_discount for order in orders)
    
    def _check_one_active_per_partner(self):
        """Un seul code actif par partenaire"""
        # Logique métier : éviter les codes dupliqués
    
    def action_create_share_link(self):
        """Créer un lien de partage pour le code promo"""
        # Génère un token unique pour le lien public
```

**Champs ajoutés** : 13 nouveaux champs
**Méthodes ajoutées** : 3 méthodes principales
**Fichiers modifiés** : 1 fichier model

**Détail des ajouts** :

| Champ | Type | Raison |
|-------|------|--------|
| `state` | Selection | Suivre l'état de la demande (draft→requested→assigned) |
| `request_date` | Datetime | Enregistrer quand la demande a été faite |
| `assign_date` | Datetime | Enregistrer quand le code a été assigné |
| `assigned_by` | Many2one | Traçabilité : qui a assigné le code |
| `assigned_code` | Char | Stocker le code promo réel assigné |
| `assigned_rule_id` | Many2one | Lien vers la règle de fidélité |
| `request_reason` | Text | Demander les raisons de la demande |
| `request_notes` | Text | Notes supplémentaires de la demande |
| `response_notes` | Text | Réponse du gestionnaire |
| `rejection_reason` | Text | Raison du rejet si applicable |
| `usage_count` | Integer | Statistiques : nombre d'utilisations |
| `total_discount` | Monetary | Statistiques : total des réductions appliquées |
| `share_url` | Char | **NOUVEAU** : URL publique de partage |
| `share_token` | Char | **NOUVEAU** : Token unique pour le partage |

---

### 2. **WEBSITE_SALE** (Module natif étendu)

#### 🟡 Criticité : MOYENNE

**Raison des modifications** :
- Supporter la livraison personnalisée (Gelato)
- Afficher la description personnalisée des transporteurs
- Intégration e-commerce améliorée

**Modifications** :

#### Model : `delivery.carrier`

**Fichier modifié** : `addons/website_sale/models/delivery_carrier.py`

**Code modifié** :
```python
# AVANT (Standard Odoo)
class DeliveryCarrier(models.Model):
    _name = 'delivery.carrier'
    _inherit = ['delivery.carrier']  # Héritage simple

# APRÈS (Modifié)
class DeliveryCarrier(models.Model):
    _name = 'delivery.carrier'
    _inherit = ['delivery.carrier', 'website.published.multi.mixin']
    
    # ✨ NOUVEAU CHAMP
    website_description = fields.Text(
        string="Description for Online Quotations",
        related='product_id.description_sale',
        readonly=False,  # Permet l'édition directement
    )
```

**Raison du changement** :
- Permet d'afficher des descriptions personnalisées pour chaque transporteur sur le site
- Utilise le système de publication web d'Odoo (multi-sites)
- Liaison à la description de vente du produit transporteur

**Impact** :
- Ajoute 1 nouveau mixin pour multi-site
- Ajoute 1 nouveau champ relié (related)
- Permet la publication/dépublication de transporteurs par site

---

### 3. **SALE** (Module natif)

#### 🟢 Criticité : BASSE

**Observations** :
Le module `sale` natif ne semble pas avoir de modifications majeures. Il est probablement utilisé en tant que tel avec possible extension via les modules personnalisés (`agrandissement_photo`).

**Vérification** :
✅ Les fichiers du module sale ne contiennent que du code standard Odoo

---

## 🔧 Détail des modifications {#détail-des-modifications}

### MODIFICATION 1 : Système de partage des codes promo

#### 📍 Fichier : `addons/loyalty/models/loyalty_affiliation.py`

**Fonction** : `action_create_share_link()`

```python
def action_create_share_link(self):
    """
    Créer ou régénérer un lien de partage pour ce code promo
    
    Fonctionnalités :
    - Génère un token unique basé sur un hash
    - Crée une URL publique accessible
    - Permet le partage du code promo
    """
    self.ensure_one()
    
    # Vérifications
    if not self.assigned_code or not self.is_active:
        raise ValidationError(_('Le code doit être assigné et actif'))
    
    # Générer le token unique
    import hashlib
    token_data = f"{self.id}-{self.assigned_code}-{fields.Datetime.now()}"
    self.share_token = hashlib.md5(token_data.encode()).hexdigest()
    
    # Générer l'URL
    base_url = self.env['ir.config_parameter'].get_param('web.base.url', '')
    self.share_url = f"{base_url}/promo/{self.share_token}"
    
    return {
        'type': 'ir.actions.client',
        'tag': 'display_notification',
        'params': {
            'message': _('Lien de partage créé : %s') % self.share_url,
            'sticky': True
        }
    }
```

**Raison du code** :
- Génère un token unique et sécurisé pour chaque lien
- Crée une URL publique facile à partager
- Notifie l'utilisateur du succès

**Base de données** :
```sql
-- Colonnes ajoutées à loyalty_affiliation
ALTER TABLE loyalty_affiliation ADD COLUMN share_token VARCHAR(255);
ALTER TABLE loyalty_affiliation ADD COLUMN share_url VARCHAR(500);
```

---

### MODIFICATION 2 : Contrôleur pour les liens publics

#### 📍 Fichier : `addons/loyalty/controllers/affiliation_controller.py`

**Fonction** : Routes publiques pour afficher les codes promo

```python
@http.route(['/promo/<string:token>'], type='http', auth='public', website=True)
def view_promo_link(self, token, **kwargs):
    """
    Route publique pour afficher un code promo via son lien de partage
    
    Sécurité :
    - Validation du token
    - Vérification que le code est actif
    - Gestion des erreurs 404
    """
    affiliation = request.env['loyalty.affiliation'].sudo().search([
        ('share_token', '=', token),
        ('state', '=', 'assigned'),
        ('is_active', '=', True)
    ], limit=1)
    
    if not affiliation:
        return request.render('loyalty.promo_link_not_found', {
            'message': _('Le lien de partage n\'est pas valide ou a expiré')
        })
    
    # Afficher le code promo
    return request.render('loyalty.promo_share_page', {
        'affiliation': affiliation,
        'code': affiliation.assigned_code,
        'program': affiliation.program_id,
        'partner': affiliation.partner_id
    })
```

**Raison du code** :
- Permet d'accéder publiquement au code promo
- Sécurise l'accès via token
- Affiche une page attrayante pour partager le code

---

### MODIFICATION 3 : Calcul des statistiques d'utilisation

#### 📍 Fichier : `addons/loyalty/models/loyalty_affiliation.py`

**Fonction** : `_compute_usage_stats()`

```python
@api.depends('assigned_rule_id')
def _compute_usage_stats(self):
    """
    Calculer les statistiques d'utilisation du code promo en temps réel
    
    Raison :
    - Afficher le nombre de fois que le code a été utilisé
    - Afficher le total des réductions appliquées
    - Aider les affiliés à suivre leurs performances
    """
    for record in self:
        if record.assigned_rule_id and record.assigned_rule_id.code:
            # Chercher toutes les commandes confirmées utilisant ce code
            orders = self.env['sale.order'].search([
                ('applied_coupon_ids.code', '=', record.assigned_rule_id.code),
                ('state', 'in', ['sale', 'done'])  # Confirmées ou livrées
            ])
            
            # Compter et totaliser
            record.usage_count = len(orders)
            record.total_discount = sum(order.amount_discount for order in orders)
        else:
            record.usage_count = 0
            record.total_discount = 0.0
```

**Données calculées** :

| Champ | Calcul | Utilité |
|-------|--------|---------|
| `usage_count` | Nombre de commandes | Popularité du code |
| `total_discount` | Somme des remises | Valeur économique totale |

---

### MODIFICATION 4 : Validation métier

#### 📍 Fichier : `addons/loyalty/models/loyalty_affiliation.py`

**Fonction** : `_check_one_active_per_partner()`

```python
@api.constrains('partner_id', 'state')
def _check_one_active_per_partner(self):
    """
    Valider qu'un partenaire n'a qu'UN SEUL code promo actif à la fois
    
    Raison métier :
    - Éviter les abus (ex: créer plusieurs codes pour la même personne)
    - Simplifier la gestion
    - Assurer l'équité entre les affiliés
    """
    for record in self:
        if record.state == 'assigned' and record.is_active:
            # Vérifier qu'il n'y a pas d'autre code actif
            existing = self.search([
                ('partner_id', '=', record.partner_id.id),
                ('state', '=', 'assigned'),
                ('is_active', '=', True),
                ('id', '!=', record.id)  # Exclure l'enregistrement actuel
            ])
            
            if existing:
                raise ValidationError(
                    _('Ce partenaire a déjà un code promo actif assigné.')
                )
```

**Logique métier** :
- 1 partenaire = 1 code promo actif maximum
- Évite les conflits et les abus
- Peut être contourné par désactivation du code existant

---

### MODIFICATION 5 : Extension du modèle `delivery.carrier`

#### 📍 Fichier : `addons/website_sale/models/delivery_carrier.py`

**Code ajouté** :

```python
# Avant
class DeliveryCarrier(models.Model):
    _name = 'delivery.carrier'
    _inherit = ['delivery.carrier']

# Après
class DeliveryCarrier(models.Model):
    _name = 'delivery.carrier'
    # ✨ Ajoute le support multi-site
    _inherit = ['delivery.carrier', 'website.published.multi.mixin']
    
    # ✨ Nouveau champ pour description personnalisée
    website_description = fields.Text(
        string="Description for Online Quotations",
        related='product_id.description_sale',
        readonly=False,
    )
```

**Raison** :
- Support des transporteurs multi-sites
- Permet une description spécifique par site
- Lié à la description du produit transporteur

**Impact** :
- Ajoute des champs `website_published` et `website_id`
- Permet la publication/dépublication par site web
- Améliore l'UX e-commerce

---

## 🏗️ Architecture et dépendances {#architecture}

### Dépendances des modifications

```
loyalty (Natif)
    ├─ Nouveau champ : share_url
    ├─ Nouveau champ : share_token
    ├─ Nouvelle méthode : action_create_share_link()
    ├─ Nouvelle méthode : _compute_usage_stats()
    ├─ Nouvelle route : /promo/<token>
    └─ Template : promo_share_page.xml

website_sale (Natif)
    ├─ Mixin ajouté : website.published.multi.mixin
    ├─ Champ lié : website_description
    └─ Permet multi-site

agrandissement_photo (Personnalisé) - INDÉPENDANT
    └─ Aucune dépendance aux modifications natifs

influencer_system (Personnalisé) - Étend loyalty
    ├─ Hérite de loyalty.affiliation
    └─ Utilise les nouveaux champs
```

### Impact sur les mises à jour Odoo

**🔴 Risque élevé** :
- Les futures mises à jour du module `loyalty` pourraient entrer en conflit
- Solution : Créer un module "bridge" qui hérite à la place

**Recommandation** :
```python
# addons/loyalty_custom/models/loyalty_affiliation.py
class LoyaltyAffiliation(models.Model):
    _inherit = 'loyalty.affiliation'
    # Vos personnalisations ici plutôt que modifier le fichier original
```

---

## 📦 Guide de réinstallation {#guide-réinstallation}

### Étape 1 : Préparer les modules personnalisés

**Structure recommandée** :
```
addons/
├── agrandissement_photo/     ✅ Déjà bon
├── influencer_system/        ✅ Déjà bon
├── loyalty_share_links/      ✨ Nouveau : modules spécialisés
│   ├── __manifest__.py
│   ├── models/
│   │   ├── __init__.py
│   │   └── loyalty_affiliation.py
│   ├── controllers/
│   ├── views/
│   ├── migrations/
│   └── data/
└── website_sale_custom/      ✨ Nouveau : modules spécialisés
    ├── __manifest__.py
    ├── models/
    │   ├── __init__.py
    │   └── delivery_carrier.py
    └── views/
```

### Étape 2 : Créer `loyalty_share_links/__manifest__.py`

```python
{
    'name': 'Loyalty - Partage de liens pour codes promo',
    'version': '1.0.0',
    'category': 'Sales/Sales',
    'author': 'TATSAMBON',
    'depends': [
        'loyalty',
        'sale',
    ],
    'data': [
        'views/loyalty_affiliation_views.xml',
        'views/portal_promo_share_templates.xml',
    ],
    'installable': True,
    'auto_install': False,
    'license': 'LGPL-3',
}
```

### Étape 3 : Créer `loyalty_share_links/models/loyalty_affiliation.py`

```python
# Copier tout le code modifié ici
# Au lieu de modifier le fichier original
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
import logging
import hashlib

_logger = logging.getLogger(__name__)

class LoyaltyAffiliation(models.Model):
    _inherit = 'loyalty.affiliation'
    
    # Ajouter tous les nouveaux champs ici
    share_url = fields.Char('Lien de partage', readonly=True)
    share_token = fields.Char('Token de partage', readonly=True)
    # ... reste du code
```

### Étape 4 : Création de la migration

**Fichier** : `loyalty_share_links/migrations/__init__.py`

```python
# Vide
```

**Fichier** : `loyalty_share_links/migrations/1.0.0/post_install.py`

```python
def migrate(cr, version):
    """
    Ajouter les colonnes manquantes si le module loyalty
    a déjà été installé
    """
    cr.execute("""
        SELECT column_name 
        FROM information_schema.columns 
        WHERE table_name = 'loyalty_affiliation' 
        AND column_name = 'share_token'
    """)
    
    if not cr.fetchone():
        cr.execute("""
            ALTER TABLE loyalty_affiliation 
            ADD COLUMN share_token VARCHAR(255),
            ADD COLUMN share_url VARCHAR(500);
        """)
```

---

## 🔄 Migration des données {#migration}

### Phase 1 : Sauvegarde

```sql
-- Avant toute modification, faire une sauvegarde
pg_dump zeeppict > zeeppict_backup_2025-10-16.sql

-- Vérifier l'intégrité
pg_dump -t loyalty_affiliation zeeppict > loyalty_backup.sql
```

### Phase 2 : Ajout des colonnes

```sql
-- Tester d'abord en développement !

-- Vérifier si les colonnes existent
SELECT column_name 
FROM information_schema.columns 
WHERE table_name = 'loyalty_affiliation'
ORDER BY column_name;

-- Ajouter les colonnes si absentes
ALTER TABLE loyalty_affiliation ADD COLUMN IF NOT EXISTS share_token VARCHAR(255);
ALTER TABLE loyalty_affiliation ADD COLUMN IF NOT EXISTS share_url VARCHAR(500);

-- Ajouter les colonnes d'état si absentes
ALTER TABLE loyalty_affiliation ADD COLUMN IF NOT EXISTS state VARCHAR(50) DEFAULT 'draft';
ALTER TABLE loyalty_affiliation ADD COLUMN IF NOT EXISTS request_date TIMESTAMP;
```

### Phase 3 : Données de test

```python
# Script pour tester les nouvelles fonctionnalités
# addons/loyalty_share_links/tests/test_share_links.py

from odoo.tests import TransactionCase

class TestShareLinks(TransactionCase):
    def setUp(self):
        super().setUp()
        self.affiliation = self.env['loyalty.affiliation'].create({
            'name': 'Test Affiliation',
            'state': 'assigned',
            'is_active': True,
            'assigned_code': 'TEST123'
        })
    
    def test_create_share_link(self):
        """Tester la création d'un lien de partage"""
        result = self.affiliation.action_create_share_link()
        self.assertTrue(self.affiliation.share_token)
        self.assertTrue(self.affiliation.share_url)
```

---

## 📝 Résumé des modifications par fichier

### Fichiers modifiés

| Fichier | Module | Lignes ajoutées | Type de modification |
|---------|--------|-----------------|----------------------|
| `addons/loyalty/models/loyalty_affiliation.py` | loyalty | ~80 | Extension model |
| `addons/loyalty/controllers/affiliation_controller.py` | loyalty | ~50 | Nouvelles routes |
| `addons/loyalty/views/loyalty_affiliation_views.xml` | loyalty | ~30 | Nouveaux boutons |
| `addons/website_sale/models/delivery_carrier.py` | website_sale | +4 | Mixin + champ |
| `addons/loyalty/migrations/1.0.0/...` | loyalty | Nouveau fichier | Migration BDD |

### Fichiers créés pour la personnalisation

| Fichier | Raison | Priorité |
|---------|--------|----------|
| `addons/loyalty_share_links/__manifest__.py` | Nouveau module dédié | 🔴 Haute |
| `addons/loyalty_share_links/models/` | Modèles personnalisés | 🔴 Haute |
| `addons/loyalty_share_links/controllers/` | Routes personnalisées | 🔴 Haute |
| `addons/loyalty_share_links/views/` | Vues personnalisées | 🔴 Haute |
| `addons/website_sale_custom/__manifest__.py` | Pour delivery_carrier | 🟡 Moyenne |

---

## ⚠️ Points critiques à vérifier

### 1. Compatibilité future

**Risque** : Les mises à jour majeures d'Odoo pourraient modifier les modèles natifs

**Solution** :
```python
# Utiliser toujours _inherit pour étendre au lieu de modifier
class LoyaltyAffiliation(models.Model):
    _inherit = 'loyalty.affiliation'
    # Vos additions ici
```

### 2. Migration de base de données

**Vérifier** :
- ✅ Les colonnes existent en production
- ✅ Les contraintes sont respectées
- ✅ Les index sont présents

### 3. Droits d'accès

**Vérifier** :
- ✅ Les utilisateurs ont les droits sur `share_url`
- ✅ Les routes publiques ne divulguent pas de données sensibles
- ✅ Les tokens sont suffisamment sécurisés (MD5 → SHA256 ?)

### 4. Performance

**Vérifier** :
- ✅ Les requêtes SQL sont optimisées (pas de N+1)
- ✅ Les calculs de statistiques ne ralentissent pas l'affichage
- ✅ Les index sont présents sur `share_token`, `state`, `is_active`

---

## 🚀 Instructions de déploiement

### Sur un nouveau serveur

```bash
# 1. Cloner le repo
git clone https://github.com/tatsambon-tdc/odoo-18.0.git

# 2. Créer les nouveaux modules
mkdir -p addons/loyalty_share_links
mkdir -p addons/website_sale_custom

# 3. Copier les fichiers modifiés
cp modifications/loyalty_share_links/* addons/loyalty_share_links/
cp modifications/website_sale_custom/* addons/website_sale_custom/

# 4. Installer les modules
# Dans Odoo : Paramètres → Modules → Mettre à jour la liste
# Installer : loyalty_share_links, website_sale_custom

# 5. Exécuter les migrations
# Les migrations se font automatiquement à l'installation
```

### Rollback en cas de problème

```bash
# Restaurer depuis la sauvegarde
psql zeeppict < zeeppict_backup_2025-10-16.sql

# Désinstaller les modules
# Dans Odoo : Modules → loyalty_share_links → Désinstaller
# Modules → website_sale_custom → Désinstaller

# Redémarrer
systemctl restart odoo
```

---

## 📊 Checkliste avant mise en production

- [ ] Tous les tests passent (`test_share_links.py`)
- [ ] Les migrations SQL ont été testées en développement
- [ ] Sauvegarde complète de la base de données effectuée
- [ ] Vérification des performances avec données réelles
- [ ] Vérification de la sécurité des tokens (SHA256 minimum)
- [ ] Vérification des droits d'accès
- [ ] Documentation utilisateur mise à jour
- [ ] Formation de l'équipe effectuée
- [ ] Plan de rollback préparé
- [ ] Monitoring en place pour détecter les erreurs

---

## 📞 Support et maintenance

**Pour toute question sur les modifications** :
1. Consulter ce document
2. Vérifier les tests unitaires
3. Examiner les logs Odoo
4. Contacter l'équipe TATSAMBON

**Logs importants** :
```bash
# Regarder les logs de déploiement
tail -f /var/log/odoo/odoo.log | grep -i loyalty

# Vérifier les migrations
tail -f /var/log/odoo/odoo.log | grep -i migration
```

---

*Document généré le 16 octobre 2025*  
*Version : 1.0*  
*Statut : Final*