# Module Agrandissement Photo - Odoo 18.0

## 📋 Description

Le module `agrandissement_photo` est une solution complète pour la gestion d'agrandissements photos personnalisés dans Odoo 18.0. Il permet aux utilisateurs de créer, configurer et commander des agrandissements photos avec des designs personnalisés, différentes dimensions et supports.

## 🚀 Fonctionnalités Principales

### ✅ Gestion des Designs
- Création et gestion de designs/templates photos
- Support multi-company
- Catégorisation des designs
- Système de notation et évaluation

### ✅ Configuration des Agrandissements
- Sélection de design, dimension et support
- Calcul automatique des prix
- Texte personnalisé
- Gestion des images utilisateur

### ✅ Workflow Complet
- États : Brouillon → Configuré → Commandé → Approuvé → En production → Expédié
- Actions automatisées à chaque étape
- Traçabilité complète avec suivi des modifications

### ✅ Intégration E-commerce
- Création automatique de produits Odoo
- Intégration avec les commandes de vente
- Support multi-company

## 🏗️ Architecture Technique

### Modèles Principaux

#### 1. `design` (Design/Template)
```python
_name = 'design'
_description = 'Design/Template'
_inherit = ['mail.thread']
```

**Champs principaux :**
- `name` : Nom du design
- `image` : Image du design
- `category_id` : Catégorie associée
- `creator` : Créateur du design
- `company_id` : Société propriétaire

#### 2. `agrandissement` (Agrandissement personnalisé)
```python
_name = 'agrandissement'
_description = 'Agrandissement personnalisé'
_inherit = ['mail.thread', 'mail.activity.mixin']
```

**Champs principaux :**
- `design_id` : Design sélectionné
- `dimension_id` : Dimension choisie
- `support_id` : Support matériel
- `prix_calcule` : Prix automatiquement calculé
- `state` : État dans le workflow
- `product_id` : Produit Odoo associé

#### 3. `photo.agrandissement.image` (Images utilisateur)
```python
_name = 'photo.agrandissement.image'
_description = 'Image liée à un agrandissement'
_inherit = ['mail.thread']
```

**Champs principaux :**
- `image` : Fichier image
- `agrandissement_id` : Agrandissement associé
- `sequence` : Ordre d'affichage
- `image_type` : Type de format

### Modèles de Support

#### 4. `photo.category` (Catégories)
- Organisation hiérarchique des designs
- Support multi-company

#### 5. `photo.dimension` (Dimensions)
- Gestion des tailles d'agrandissement
- Intégration avec le système de prix

#### 6. `photo.support` (Supports matériels)
- Types de supports (papier, toile, etc.)
- Propriétés spécifiques par support

#### 7. `photo.prix` (Grille tarifaire)
- Calcul automatique des prix
- Association support/dimension

## 🔧 Installation et Configuration

### Prérequis
- Odoo 18.0
- Module `sale` activé
- Module `product` activé

### Installation
1. Copier le module dans le dossier `addons/`
2. Mettre à jour la liste des modules dans Odoo
3. Installer le module `agrandissement_photo`
4. Configurer les données initiales

### Configuration Initiale
1. **Créer les catégories** : Accéder à Configuration > Catégories
2. **Définir les dimensions** : Configuration > Dimensions
3. **Configurer les supports** : Configuration > Supports
4. **Établir la grille tarifaire** : Configuration > Prix

## 📊 Workflow Utilisateur

### 1. Création d'un Agrandissement
```
Brouillon → Configuré → Commandé → Approuvé → En production → Expédié
```

### 2. Actions Disponibles
- **Configurer** : Valider la configuration
- **Commander** : Créer le produit et passer en commande
- **Approuver** : Valider la commande
- **Production** : Lancer la production
- **Expédier** : Marquer comme expédié
- **Annuler** : Annuler l'agrandissement

### 3. Intégration Commande
- Création automatique de produit Odoo
- Association avec ligne de commande
- Calcul automatique des prix

## 🔒 Sécurité et Permissions

### Règles d'Accès
- **Lecture** : Utilisateurs autorisés
- **Création** : Utilisateurs avec droits de création
- **Modification** : Créateur ou administrateur
- **Suppression** : Administrateur uniquement

### Contraintes Métier
- Protection contre suppression d'agrandissements en cours
- Validation des champs obligatoires
- Contrôle des états de workflow

## 🎯 Fonctionnalités Avancées

### 1. Calcul Automatique des Prix
```python
@api.depends('support_id', 'dimension_id')
def _compute_prix_calcule(self):
    # Recherche automatique dans la grille tarifaire
    prix = self.env['photo.prix'].search([
        ('support_id', '=', self.support_id.id),
        ('dimension_id', '=', self.dimension_id.id)
    ], limit=1)
    self.prix_calcule = prix.prix if prix else 0.0
```

### 2. Création Automatique de Produits
```python
def _create_product(self):
    product_vals = {
        'name': self.name,
        'list_price': self.prix_calcule,
        'type': self.product_type,
        'default_code': f"AGR-{self.id:06d}",
        'sale_ok': True,
        'purchase_ok': False,
    }
    return self.env['product.product'].create(product_vals)
```

### 3. Traçabilité Complète
- Suivi des modifications avec `mail.thread`
- Historique des actions utilisateur
- Messages de suivi automatiques

## 🧪 Tests et Qualité

### Tests Unitaires
- Validation des contraintes
- Calcul des prix
- Workflow des états
- Création de produits

### Tests d'Intégration
- Intégration avec les commandes
- Multi-company
- Permissions utilisateur

## 📈 Performance et Optimisation

### Optimisations Implémentées
- Index sur les champs de recherche
- Préchargement des relations (`auto_join`)
- Calculs stockés pour les performances
- Contraintes SQL pour la cohérence

### Bonnes Pratiques
- Utilisation des méthodes `@api.depends`
- Validation des données avec `@api.constrains`
- Gestion des erreurs avec exceptions appropriées
- Documentation complète du code

## 🔄 Maintenance et Évolutions

### Mises à Jour
- Compatibilité Odoo 18.0
- Évolutions des fonctionnalités
- Corrections de bugs

### Extensions Possibles
- Intégration avec d'autres modules
- API REST pour applications externes
- Rapports et analyses avancées
- Workflow personnalisable

## 📞 Support et Contact

### Documentation Technique
- Code source documenté
- Exemples d'utilisation
- Guide de développement

### Support Utilisateur
- Guide d'installation
- FAQ
- Formation utilisateur

---

**Version :** 1.0  
**Compatibilité :** Odoo 18.0  
**Auteur :** Expert Odoo 18.0  
**Licence :** LGPL-3.0 