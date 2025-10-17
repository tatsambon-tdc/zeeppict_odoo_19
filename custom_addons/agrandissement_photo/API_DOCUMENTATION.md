# API REST - Module Agrandissement Photo

## Vue d'ensemble

L'API REST du module `agrandissement_photo` permet d'interagir avec tous les modèles du module via des endpoints HTTP. L'API est sécurisée et nécessite une authentification utilisateur.

## Authentification

Tous les endpoints nécessitent une authentification utilisateur Odoo. L'utilisateur doit avoir les droits d'accès appropriés.

## Endpoints disponibles

### 1. Catégories de photos

#### GET /api/agrandissement_photo/categories
Récupère la liste des catégories.

**Paramètres de requête :**
- `name` (optionnel) : Filtre par nom de catégorie

**Exemple :**
```bash
GET /api/agrandissement_photo/categories?name=Nature
```

**Réponse :**
```json
{
    "success": true,
    "count": 1,
    "data": [
        {
            "id": 1,
            "name": "Nature",
            "description": "Designs inspirés de la nature",
            "active": true,
            "company_id": {"id": 1, "name": "Ma Société"},
            "creator": {"id": 1, "name": "Admin"},
            "create_date": "2024-01-01T10:00:00",
            "write_date": "2024-01-01T10:00:00"
        }
    ]
}
```

#### POST /api/agrandissement_photo/categories
Crée une nouvelle catégorie.

**Corps de la requête :**
```json
{
    "name": "Nouvelle Catégorie",
    "description": "Description de la catégorie",
    "active": true
}
```

**Réponse :**
```json
{
    "success": true,
    "message": "Catégorie créée avec succès",
    "data": {
        "id": 2,
        "name": "Nouvelle Catégorie",
        "description": "Description de la catégorie",
        "active": true
    }
}
```

#### GET /api/agrandissement_photo/categories/{id}
Récupère une catégorie spécifique.

#### PUT /api/agrandissement_photo/categories/{id}
Met à jour une catégorie.

#### DELETE /api/agrandissement_photo/categories/{id}
Supprime une catégorie.

### 2. Designs

#### GET /api/agrandissement_photo/designs
Récupère la liste des designs.

**Paramètres de requête :**
- `name` (optionnel) : Filtre par nom de design
- `category_id` (optionnel) : Filtre par catégorie

#### POST /api/agrandissement_photo/designs
Crée un nouveau design.

**Corps de la requête :**
```json
{
    "name": "Nouveau Design",
    "image": "base64_encoded_image_data",
    "category_id": 1,
    "image_illustration": "base64_encoded_illustration",
    "active": true
}
```

### 3. Dimensions

#### GET /api/agrandissement_photo/dimensions
Récupère la liste des dimensions.

**Paramètres de requête :**
- `longueur` (optionnel) : Filtre par longueur
- `largeur` (optionnel) : Filtre par largeur

#### POST /api/agrandissement_photo/dimensions
Crée une nouvelle dimension.

**Corps de la requête :**
```json
{
    "longueur": 20,
    "largeur": 30,
    "active": true
}
```

### 4. Supports

#### GET /api/agrandissement_photo/supports
Récupère la liste des supports.

**Paramètres de requête :**
- `matiere` (optionnel) : Filtre par matière

#### POST /api/agrandissement_photo/supports
Crée un nouveau support.

**Corps de la requête :**
```json
{
    "matiere": "Papier Photo",
    "description": "Papier photo de qualité",
    "active": true
}
```

### 5. Prix

#### GET /api/agrandissement_photo/prix
Récupère la liste des prix.

**Paramètres de requête :**
- `support_id` (optionnel) : Filtre par support
- `dimension_id` (optionnel) : Filtre par dimension
- `min_prix` (optionnel) : Prix minimum
- `max_prix` (optionnel) : Prix maximum

#### POST /api/agrandissement_photo/prix
Crée un nouveau prix.

**Corps de la requête :**
```json
{
    "support_id": 1,
    "dimension_id": 1,
    "prix": 25.50,
    "active": true
}
```

### 6. Agrandissements

#### GET /api/agrandissement_photo/agrandissements
Récupère la liste des agrandissements.

**Paramètres de requête :**
- `state` (optionnel) : Filtre par état (draft, configured, ordered, approved, in_production, shipped, cancelled)
- `design_id` (optionnel) : Filtre par design
- `support_id` (optionnel) : Filtre par support
- `dimension_id` (optionnel) : Filtre par dimension
- `creator_id` (optionnel) : Filtre par créateur

#### POST /api/agrandissement_photo/agrandissements
Crée un nouvel agrandissement.

**Corps de la requête :**
```json
{
    "design_id": 1,
    "dimension_id": 1,
    "support_id": 1,
    "texte_personnalise": "Texte personnalisé",
    "state": "draft"
}
```

#### POST /api/agrandissement_photo/agrandissements/{id}/action/{action}
Exécute une action sur un agrandissement.

**Actions disponibles :**
- `configure` : Configure l'agrandissement
- `order` : Passe en commande
- `approve` : Approuve l'agrandissement
- `production` : Met en production
- `ship` : Expédie l'agrandissement
- `cancel` : Annule l'agrandissement
- `reset_to_draft` : Remet en brouillon

### 7. Images d'agrandissement

#### GET /api/agrandissement_photo/agrandissements/{id}/images
Récupère les images d'un agrandissement.

#### POST /api/agrandissement_photo/agrandissements/{id}/images
Ajoute une image à un agrandissement.

**Corps de la requête :**
```json
{
    "name": "Image 1",
    "image": "base64_encoded_image_data",
    "description": "Description de l'image",
    "sequence": 10
}
```

### 8. Utilitaires

#### POST /api/agrandissement_photo/calculate_price
Calcule le prix d'un agrandissement.

**Corps de la requête :**
```json
{
    "support_id": 1,
    "dimension_id": 1
}
```

**Réponse :**
```json
{
    "success": true,
    "prix": 25.50,
    "support": {
        "id": 1,
        "name": "Papier Photo"
    },
    "dimension": {
        "id": 1,
        "name": "20x30"
    }
}
```

#### GET /api/agrandissement_photo/stats
Récupère les statistiques du module.

**Réponse :**
```json
{
    "success": true,
    "data": {
        "categories_count": 4,
        "designs_count": 10,
        "dimensions_count": 5,
        "supports_count": 3,
        "prix_count": 15,
        "agrandissements_count": 25,
        "agrandissements_by_state": {
            "draft": 5,
            "configured": 3,
            "ordered": 8,
            "approved": 4,
            "in_production": 2,
            "shipped": 2,
            "cancelled": 1
        }
    }
}
```

## Gestion des erreurs

Toutes les erreurs sont retournées au format JSON avec le code de statut HTTP approprié :

```json
{
    "error": true,
    "message": "Description de l'erreur",
    "timestamp": "2024-01-01T10:00:00"
}
```

## Codes de statut HTTP

- `200` : Succès
- `201` : Créé avec succès
- `400` : Requête invalide
- `401` : Non autorisé
- `404` : Ressource non trouvée
- `500` : Erreur serveur interne

## Exemples d'utilisation

### Exemple avec cURL

```bash
# Récupérer toutes les catégories
curl -X GET "http://localhost:8069/api/agrandissement_photo/categories" \
  -H "Content-Type: application/json" \
  -u "admin:password"

# Créer une nouvelle catégorie
curl -X POST "http://localhost:8069/api/agrandissement_photo/categories" \
  -H "Content-Type: application/json" \
  -u "admin:password" \
  -d '{
    "name": "Nouvelle Catégorie",
    "description": "Description de la catégorie"
  }'

# Calculer un prix
curl -X POST "http://localhost:8069/api/agrandissement_photo/calculate_price" \
  -H "Content-Type: application/json" \
  -u "admin:password" \
  -d '{
    "support_id": 1,
    "dimension_id": 1
  }'
```

### Exemple avec JavaScript

```javascript
// Récupérer les agrandissements
async function getAgrandissements() {
    const response = await fetch('/api/agrandissement_photo/agrandissements', {
        method: 'GET',
        headers: {
            'Content-Type': 'application/json',
        },
        credentials: 'include'
    });
    
    const data = await response.json();
    return data;
}

// Créer un agrandissement
async function createAgrandissement(agrandissementData) {
    const response = await fetch('/api/agrandissement_photo/agrandissements', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        credentials: 'include',
        body: JSON.stringify(agrandissementData)
    });
    
    const data = await response.json();
    return data;
}
```

## Sécurité

- Tous les endpoints nécessitent une authentification utilisateur
- Les droits d'accès sont vérifiés selon les règles de sécurité Odoo
- Les données sensibles sont protégées
- Validation des données d'entrée

## Performance

- Pagination automatique pour les grandes listes
- Filtrage côté serveur
- Mise en cache des requêtes fréquentes
- Optimisation des requêtes de base de données 