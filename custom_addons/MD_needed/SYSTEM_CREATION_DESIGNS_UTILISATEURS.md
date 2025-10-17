# 🎨 SYSTÈME DE CRÉATION DE DESIGNS PAR LES UTILISATEURS

## Vue d'ensemble
Le module `agrandissement_photo` inclut **un système complet de création de designs par les utilisateurs** accessible via un portal sécurisé.

---

## 🏗️ ARCHITECTURE DU SYSTÈME

### Flux de Création

```
Utilisateur Connecté
        ↓
Portal Client (/my/creations)
        ↓
Formulaire Upload Design
        ↓
Validation + Création
        ↓
Design Stocké + Suivi Statistiques
```

### Contrôles d'Accès
- ✅ **Obligatoire** : Utilisateur doit être connecté
- ✅ **Portail sécurisé** : `/my/creations` pour les clients
- ✅ **Données isolées** : Chaque utilisateur ne voit que ses designs
- ✅ **Traçabilité** : Créateur enregistré automatiquement

---

## 📋 FONCTIONNALITÉS PRINCIPALES

### 1. **Dashboard des Créations** (`/my/creations`)

**Fonctionnalités** :
- ✅ Liste tous les designs créés par l'utilisateur
- ✅ Filtrage par catégorie
- ✅ Recherche par nom ou description
- ✅ Statistiques en temps réel pour chaque design
- ✅ Affichage du nombre de commandes par design

**Exemple de données affichées** :
```python
dashboard_data = [
    {
        'design': Design,
        'categorie': 'Paysages',
        'note': 4.5,
        'commandes_agrandissements': 15,  # Nombre de produits commandés
        'has_agrandissement_access': True
    },
    # ... autres designs
]
```

**Filtres Disponibles** :
- Par catégorie (dropdown)
- Par recherche (texte libre)
- Tri optionnel

### 2. **Upload/Création de Design** (`/my/creations/upload`)

**Fonctionnalité** :
- Formulaire accessible pour créer un nouveau design

**Champs Obligatoires** :
- `name` : Nom du design
- `category_id` : Catégorie (dropdown)
- `image` : Image du design (fichier binaire)

**Champs Optionnels** :
- `description` : Description détaillée
- `image_illustration` : Image d'illustration

**Validation côté Backend** :
```python
# Validation stricte
if not name or not name.strip():
    raise ValidationError('Le champ name est obligatoire')

if not category_id:
    raise ValidationError('La catégorie est obligatoire')

if not image_data:
    raise ValidationError('L\'image est obligatoire')

# Vérification taille image
if len(image_data) < 100:
    raise ValidationError('Image trop petite')
```

### 3. **Soumission de Design** (`/my/creations/upload/submit`)

**Process** :
1. Validation des données du formulaire
2. Traitement de l'image (upload binaire → base64)
3. Création du design avec champs de traçabilité
4. Redirection vers dashboard

**Données Créées Automatiquement** :
```python
design_vals = {
    'name': name,
    'category_id': category_id,
    'creator': request.env.user.id,  # Auteur
    'active': True,
    'description': description,
    'image': image_data,  # Base64 encodée
    'company_id': company.id,  # Multi-company
    'create_date': now(),  # Timestamp
    'create_uid': user.id  # Audit
}
```

### 4. **Détail du Design** (`/my/creations/design/<design_id>`)

**Affiche** :
- Informations complètes du design
- Image du design
- Tous les agrandissements utilisant ce design
- Statistiques d'utilisation

**Sécurité** : Seul le créateur peut voir le détail

### 5. **Détail de l'Agrandissement** (`/my/creations/agrandissement/<agrandissement_id>`)

**Affiche** :
- Configuration de l'agrandissement
- État et historique
- Lien à la commande

---

## 🔐 SÉCURITÉ ET PERMISSIONS

### Authentification
```python
@http.route(['/my/creations'], auth="public", website=True)
def portal_my_creations(self, page=1, **kw):
    # Vérifier que l'utilisateur est connecté
    if request.env.user._is_public():
        return request.redirect('/my')
```

### Isolation des Données
```python
# Domaine de recherche - chaque utilisateur voit ONLY ses designs
domain = [('creator', '=', request.env.user.id)]

# Récupérer les designs UNIQUEMENT créés par cet utilisateur
design = request.env['photo.design'].search([
    ('id', '=', design_id),
    ('creator', '=', request.env.user.id)
])

# Si aucun match = accès non autorisé
if not design:
    return request.redirect('/my/creations')
```

### Modèle de Sécurité
```
Utilisateur Public → Pas d'accès aux créations
        ↓
Utilisateur Connecté → Accès ONLY ses propres designs
        ↓
Administrateur → Accès complet (via backend)
```

---

## 📊 MODÈLE DE DONNÉES

### Champs du Design Créé

```python
class Design(models.Model):
    _name = 'photo.design'
    
    # Métier
    name = fields.Char(required=True)
    description = fields.Text()
    image = fields.Binary(required=True)
    image_illustration = fields.Binary()
    category_id = fields.Many2one('photo.category', required=True)
    rating = fields.Float(default=4.5)
    
    # Traçabilité
    creator = fields.Many2one('res.users', default=lambda self: self.env.user)
    create_date = fields.Datetime(readonly=True)
    write_date = fields.Datetime(readonly=True)
    create_uid = fields.Many2one('res.users', readonly=True)
    
    # Activité
    active = fields.Boolean(default=True)
    
    # Multi-company
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)
    
    # Statistiques
    agrandissement_count = fields.Integer(compute='_compute_agrandissement_count')
```

### Constraints SQL
```sql
-- Garantit l'unicité du nom par société
UNIQUE (name, company_id)

-- Validations obligatoires
- name : NOT NULL, non vide
- image : Binary obligatoire, > 100 bytes
- category_id : Foreign key obligatoire
- creator : Défaut utilisateur courant
```

---

## 📈 STATISTIQUES EN TEMPS RÉEL

### Calcul du Nombre de Commandes

**Query SQL Optimisée** :
```sql
SELECT a.design_id, COALESCE(SUM(sol.product_uom_qty), 0) as count
FROM agrandissement a
LEFT JOIN product_product pp ON a.product_id = pp.id
LEFT JOIN sale_order_line sol ON pp.id = sol.product_id
LEFT JOIN sale_order so ON sol.order_id = so.id
WHERE a.design_id = ANY(%s) 
AND a.active = true
AND so.state IN ('sale', 'done')
GROUP BY a.design_id
```

**Optimisations** :
- ✅ Requête unique pour tous les designs (batch)
- ✅ Calcul en temps réel (pas de cache)
- ✅ Compte les PRODUITS commandés (pas les agrandissements)
- ✅ Filtre sur commandes confirmées/livrées

---

## 🔄 FLUX COMPLET D'UTILISATION

### Scénario 1: Créer et Partager un Design

**1. Utilisateur accède au portal**
```
https://site.com/my/creations
```

**2. Clique sur "Créer un design"**
```
Redirection → /my/creations/upload
```

**3. Remplit le formulaire**
```
- Nom: "Coucher de soleil sur la mer"
- Catégorie: "Paysages"
- Image: upload file.jpg
- Description: "Beau coucher à la plage"
```

**4. Soumet**
```
POST /my/creations/upload/submit
- Validation des données
- Upload image → Base64
- Création design
- Redirection → /my/creations?success=design_created
```

**5. Design visible dans dashboard**
```
- Affichage dans liste
- Stats mises à jour
- Utilisateur peut partager le lien produit
```

### Scénario 2: Suivre les Ventes d'un Design

**1. Utilisateur voit dans dashboard**
```
Design "Coucher de soleil" → 15 commandes d'agrandissements
```

**2. Clique sur design pour détails**
```
/my/creations/design/123
- Affiche tous les agrandissements
- Historique modifications
- Gain potentiel (si système commission)
```

**3. Peut activer/désactiver le design**
```
- Champ 'active' toggle
- Retire du catalogue si désiré
```

---

## 🛠️ SYSTÈME D'API REST

Le module expose aussi une **API REST** pour la création de designs programmatiquement :

### Créer un Design via API
```bash
POST /api/agrandissement_photo/designs
Content-Type: application/json
Authorization: Bearer token

{
  "name": "Mon Design API",
  "image": "base64_data_here",
  "category_id": 1,
  "rating": 4.5
}
```

**Réponse** :
```json
{
  "success": true,
  "message": "Design créé avec succès",
  "data": {
    "id": 456,
    "name": "Mon Design API",
    "creator": {"id": 1, "name": "Jean"}
  }
}
```

---

## ✅ VALIDATIONS APPLIQUÉES

### Côté Frontend (HTML)
```html
<form method="post" action="/my/creations/upload/submit" enctype="multipart/form-data">
    <input name="name" required placeholder="Nom du design" />
    <select name="category_id" required>
        <option value="">Sélectionner une catégorie</option>
    </select>
    <input type="file" name="image" required accept="image/*" />
    <textarea name="description" placeholder="Description..."></textarea>
    <button type="submit">Créer le design</button>
</form>
```

### Côté Backend (Python)
```python
def portal_submit_design(self, **kw):
    # 1. Vérif user connecté
    if request.env.user._is_public():
        return request.redirect('/my')
    
    # 2. Récupération données
    name = kw.get('name', '').strip()
    category_id = int(kw.get('category_id', 0))
    image_file = kw.get('image')
    
    # 3. Validations
    if not name:
        return redirect('...?error=no_name')
    if not category_id:
        return redirect('...?error=no_category')
    if not image_file:
        return redirect('...?error=no_image')
    
    # 4. Traitement image
    image_data = base64.b64encode(image_file.read()).decode()
    if len(image_data) < 100:
        return redirect('...?error=invalid_image_size')
    
    # 5. Création
    design = request.env['photo.design'].create({
        'name': name,
        'category_id': category_id,
        'image': image_data,
        'creator': request.env.user.id
    })
    
    # 6. Redirection
    return request.redirect('/my/creations?success=design_created')
```

---

## 📊 EXEMPLE DE STATISTIQUES

Pour un utilisateur avec 3 designs :

```python
dashboard_data = [
    {
        'design': <photo.design(456)>,  # ID 456
        'categorie': 'Paysages',
        'note': 4.5,
        'commandes_agrandissements': 127,  # Les plus populaire
    },
    {
        'design': <photo.design(457)>,  # ID 457
        'categorie': 'Portraits',
        'note': 4.2,
        'commandes_agrandissements': 42,
    },
    {
        'design': <photo.design(458)>,  # ID 458
        'categorie': 'Abstrait',
        'note': 3.8,
        'commandes_agrandissements': 18,
    }
]

# Total commandes : 187
# Design le plus populaire : Paysages (127 commandes)
```

---

## 🎯 CAS D'USAGE MÉTIER

### Pour les Photographes
1. ✅ Upload leurs photos comme designs
2. ✅ Suivi des ventes en temps réel
3. ✅ Gain potentiel par photo

### Pour les Influenceurs
1. ✅ Créer des designs de marque
2. ✅ Partager le lien produit
3. ✅ Tracker les commandes

### Pour les Clients
1. ✅ Parcourir designs créés par communauté
2. ✅ Configurer agrandissements
3. ✅ Commander avec custom texte

---

## 🔧 MAINTENANCE ET DEBUG

### Logs Disponibles
```python
# Dans portal_my_creations:
_logger.info(f"Designs trouvés: {len(designs)}")
_logger.info(f"Design IDs: {design_ids}")
_logger.info(f"Comptages d'agrandissements: {agrandissement_counts}")

# Exemple output:
# Designs trouvés: 3
# Design IDs: [456, 457, 458]
# Comptages d'agrandissements: {456: 127, 457: 42, 458: 18}
```

### Gestion des Erreurs
- ✅ Validation stricte inputs
- ✅ Messages d'erreur clairs
- ✅ Redirection intelligente
- ✅ Logging complet

---

## 📝 RÉSUMÉ

| Aspect | Détail |
|--------|--------|
| **Création** | ✅ Oui, full featured |
| **Utilisateurs** | Public + Connectés |
| **Sécurité** | ✅ Authentification + Isolation données |
| **Statistiques** | ✅ Temps réel, optimisées |
| **API** | ✅ REST + Web portal |
| **Traçabilité** | ✅ Créateur, dates, audit trail |
| **Escalabilité** | ✅ Requêtes optimisées SQL |

---

*Document généré le 16 octobre 2025*