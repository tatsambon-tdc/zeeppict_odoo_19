# 🧪 GUIDE PRATIQUE TDD - AGRANDISSEMENT_PHOTO
## Mettre en œuvre le TDD étape par étape

---

## 📚 Table des Matières
1. Setup TDD
2. Exemple complet test-first
3. Patterns et Anti-patterns
4. Troubleshooting

---

## 🔧 SETUP TDD COMPLET

### 1. Installation Dépendances

```bash
# Windows PowerShell
cd e:\Zeeppict\odoo-18.0

# Installer pytest
pip install pytest pytest-cov pytest-odoo odoo-test-helper

# Installer outils qualité
pip install pylint black flake8

# Vérifier
pytest --version
```

### 2. Structure du Répertoire

```
agrandissement_photo/
├── models/
│   ├── __init__.py
│   ├── photo_design.py
│   ├── agrandissement.py
│   └── services/
│       ├── __init__.py
│       ├── design_service.py
│       ├── agrandissement_service.py
│       └── pricing_service.py
├── validators/
│   ├── __init__.py
│   ├── design_validator.py
│   └── agrandissement_validator.py
├── helpers/
│   ├── __init__.py
│   ├── image_helper.py
│   └── pricing_helper.py
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_photo_design.py
│   ├── test_agrandissement.py
│   ├── services/
│   │   ├── test_design_service.py
│   │   └── test_pricing_service.py
│   ├── validators/
│   │   ├── test_design_validator.py
│   │   └── test_agrandissement_validator.py
│   └── integration/
│       ├── test_create_to_order_flow.py
│       └── test_portal_workflow.py
└── static/
    ├── css/
    └── js/
```

### 3. Configuration pytest

**`tests/conftest.py`**
```python
import pytest
from odoo.tests import TransactionCase
from odoo.tests.common import HttpCase
import logging

_logger = logging.getLogger(__name__)

@pytest.fixture
def env():
    """Fixture pour accéder l'environnement Odoo"""
    from odoo import api
    return api.Environment(odoo.registry.cursor(), odoo.uid, {})

@pytest.fixture
def photo_category(env):
    """Fixture catégorie test"""
    return env['photo.category'].create({
        'name': 'Test Category',
        'active': True,
    })

@pytest.fixture
def photo_design(env, photo_category):
    """Fixture design test"""
    return env['photo.design'].create({
        'name': 'Test Design',
        'category_id': photo_category.id,
        'image': b'fake_image_data',
        'creator': env.user.id,
        'active': True,
    })

@pytest.fixture
def photo_dimension(env):
    """Fixture dimension test"""
    return env['photo.dimension'].create({
        'name': '20x30',
        'width': 20,
        'height': 30,
        'active': True,
    })

@pytest.fixture
def photo_support(env):
    """Fixture support test"""
    return env['photo.support'].create({
        'name': 'Canvas',
        'matiere': 'Toile',
        'prix_base': 50.0,
        'active': True,
    })

@pytest.fixture
def photo_prix(env, photo_dimension, photo_support):
    """Fixture prix test"""
    return env['photo.prix'].create({
        'dimension_id': photo_dimension.id,
        'support_id': photo_support.id,
        'prix': 99.99,
        'active': True,
    })
```

### 4. Configuration pytest.ini

**`pytest.ini`** (racine du projet)
```ini
[pytest]
DJANGO_SETTINGS_MODULE = odoo.settings
python_files = test_*.py
python_classes = Test*
python_functions = test_*
testpaths = addons/agrandissement_photo/tests
addopts = 
    --cov=addons/agrandissement_photo
    --cov-report=html
    --cov-report=term-missing
    -v
    --tb=short
markers =
    slow: tests qui prennent du temps
    integration: tests d'intégration
    security: tests de sécurité
```

---

## 📝 EXEMPLE COMPLET TEST-FIRST

### Cas d'Usage: Créer un Design

#### ❌ AVANT: Sans tests (mauvais)
```python
# Développeur écrit le code d'abord
class Design(models.Model):
    _name = 'photo.design'
    
    name = fields.Char()
    image = fields.Binary()
    
    def create(self, vals):
        # Pas de validation claire
        result = super().create(vals)
        # Effets de bord non testés
        return result
```

#### ✅ APRÈS: TDD (bon)

**ÉTAPE 1: Écrire le test**
```python
# tests/test_photo_design.py
import pytest
from odoo.exceptions import ValidationError

class TestPhotoDesignCreation:
    """Tests création design - TDD approach"""
    
    def test_create_design_minimal_valid(self, env, photo_category):
        """Test 1: Création minimale valide"""
        # ARRANGE
        values = {
            'name': 'Beautiful Sunset',
            'category_id': photo_category.id,
            'image': b'fake_image_data_here',
        }
        
        # ACT
        design = env['photo.design'].create(values)
        
        # ASSERT
        assert design.id > 0
        assert design.name == 'Beautiful Sunset'
        assert design.category_id.id == photo_category.id
        assert design.creator.id == env.user.id  # Auto-assign
        assert design.active == True  # Default
        
    def test_create_design_with_description(self, env, photo_category):
        """Test 2: Création avec description"""
        # ARRANGE
        description = "A beautiful sunset over the ocean"
        values = {
            'name': 'Ocean Sunset',
            'category_id': photo_category.id,
            'image': b'image_data',
            'description': description,
        }
        
        # ACT
        design = env['photo.design'].create(values)
        
        # ASSERT
        assert design.description == description
        
    def test_create_design_without_name_fails(self, env, photo_category):
        """Test 3: Création sans nom → Erreur"""
        # ARRANGE
        values = {
            'name': '',  # ❌ Vide
            'category_id': photo_category.id,
            'image': b'image_data',
        }
        
        # ACT & ASSERT
        with pytest.raises(ValidationError) as exc_info:
            env['photo.design'].create(values)
        
        assert 'name' in str(exc_info.value).lower()
        
    def test_create_design_without_image_fails(self, env, photo_category):
        """Test 4: Création sans image → Erreur"""
        # ARRANGE
        values = {
            'name': 'My Design',
            'category_id': photo_category.id,
            'image': None,  # ❌ Pas d'image
        }
        
        # ACT & ASSERT
        with pytest.raises(ValidationError) as exc_info:
            env['photo.design'].create(values)
        
        assert 'image' in str(exc_info.value).lower()
        
    def test_create_design_without_category_fails(self, env):
        """Test 5: Création sans catégorie → Erreur"""
        # ARRANGE
        values = {
            'name': 'My Design',
            'category_id': None,  # ❌ Pas de category
            'image': b'image_data',
        }
        
        # ACT & ASSERT
        with pytest.raises(ValidationError) as exc_info:
            env['photo.design'].create(values)
        
        assert 'category' in str(exc_info.value).lower()
        
    def test_design_name_must_be_unique_per_company(self, env, photo_category):
        """Test 6: Unicité du nom par société"""
        # ARRANGE
        values = {
            'name': 'Unique Design',
            'category_id': photo_category.id,
            'image': b'image_data',
        }
        
        # ACT - Créer le premier
        design1 = env['photo.design'].create(values)
        
        # ASSERT - Deuxième devrait échouer
        with pytest.raises(Exception):  # IntegrityError ou ValidationError
            env['photo.design'].create(values)
```

**ÉTAPE 2: Écrire le code pour passer les tests**
```python
# models/photo_design.py
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class Design(models.Model):
    _name = 'photo.design'
    _description = 'Design/Template'
    _order = 'name'
    
    # CHAMPS
    name = fields.Char(
        string='Nom',
        required=True,
        index=True,
        translate=True
    )
    image = fields.Binary(
        string='Image du design',
        required=True,
        attachment=True
    )
    category_id = fields.Many2one(
        'photo.category',
        string='Catégorie',
        required=True,
        ondelete='restrict'
    )
    description = fields.Text(
        string='Description'
    )
    creator = fields.Many2one(
        'res.users',
        string='Créateur',
        default=lambda self: self.env.user,
        readonly=True
    )
    active = fields.Boolean(
        string='Actif',
        default=True
    )
    company_id = fields.Many2one(
        'res.company',
        string='Société',
        default=lambda self: self.env.company,
        index=True,
        required=True
    )
    
    # CONSTRAINTS
    _sql_constraints = [
        ('name_uniq', 'unique(name, company_id)', 
         _('Le nom du design doit être unique par société.')),
    ]
    
    # VALIDATIONS
    @api.constrains('name')
    def _check_name(self):
        """Valider le nom"""
        for record in self:
            if not record.name or not record.name.strip():
                raise ValidationError(
                    _('Le nom du design est obligatoire et ne peut pas être vide.')
                )
    
    @api.constrains('image')
    def _check_image(self):
        """Valider l'image"""
        for record in self:
            if not record.image:
                raise ValidationError(
                    _('L\'image du design est obligatoire.')
                )
    
    @api.constrains('category_id')
    def _check_category(self):
        """Valider la catégorie"""
        for record in self:
            if not record.category_id:
                raise ValidationError(
                    _('La catégorie est obligatoire.')
                )
    
    @api.model_create_multi
    def create(self, vals_list):
        """Création avec validations"""
        for vals in vals_list:
            # Validation nom
            name = vals.get('name', '').strip() if vals.get('name') else ''
            if not name:
                raise ValidationError(
                    _('Le nom du design est obligatoire.')
                )
            
            # Validation image
            if not vals.get('image'):
                raise ValidationError(
                    _('L\'image du design est obligatoire.')
                )
            
            # Validation catégorie
            if not vals.get('category_id'):
                raise ValidationError(
                    _('La catégorie est obligatoire.')
                )
            
            # Auto-assign creator
            if not vals.get('creator'):
                vals['creator'] = self.env.user.id
            
            # Auto-assign company
            if not vals.get('company_id'):
                vals['company_id'] = self.env.company.id
        
        return super().create(vals_list)
```

**ÉTAPE 3: Exécuter les tests**
```bash
cd e:\Zeeppict\odoo-18.0
pytest addons/agrandissement_photo/tests/test_photo_design.py::TestPhotoDesignCreation -v
```

**Résultat attendu**
```
test_create_design_minimal_valid PASSED
test_create_design_with_description PASSED
test_create_design_without_name_fails PASSED
test_create_design_without_image_fails PASSED
test_create_design_without_category_fails PASSED
test_design_name_must_be_unique_per_company PASSED

====== 6 passed in 0.45s ======
```

---

## 🎯 PATTERNS TDD ESSENTIELS

### Pattern 1: AAA (Arrange-Act-Assert)
```python
def test_something():
    # ARRANGE - Préparer les données
    category = create_category()
    values = {'name': 'Test', 'category_id': category.id}
    
    # ACT - Exécuter l'action
    design = env['photo.design'].create(values)
    
    # ASSERT - Vérifier le résultat
    assert design.name == 'Test'
```

### Pattern 2: Given-When-Then (BDD)
```python
def test_design_rating():
    # GIVEN - Un design avec rating
    design = create_design(rating=4.5)
    
    # WHEN - On met à jour le rating
    design.rating = 5.0
    design.save()
    
    # THEN - Le rating doit être 5.0
    assert design.rating == 5.0
```

### Pattern 3: Fixtures Réutilisables
```python
@pytest.fixture
def design_with_agrandissements(env, photo_design):
    """Un design avec 5 agrandissements"""
    for i in range(5):
        env['agrandissement'].create({
            'design_id': photo_design.id,
            'dimension_id': create_dimension().id,
            'support_id': create_support().id,
        })
    return photo_design

def test_design_count(design_with_agrandissements):
    # Utiliser la fixture
    count = design_with_agrandissements.agrandissement_count
    assert count == 5
```

### Pattern 4: Parameterized Tests
```python
@pytest.mark.parametrize('rating,expected', [
    (1.0, True),
    (5.0, True),
    (0.5, False),  # Trop bas
    (5.5, False),  # Trop haut
])
def test_design_rating_validation(env, rating, expected):
    try:
        design = env['photo.design'].create({
            'name': 'Test',
            'rating': rating,
            # ...
        })
        result = True
    except ValidationError:
        result = False
    
    assert result == expected
```

### Pattern 5: Mocking (pour services)
```python
from unittest.mock import patch, MagicMock

def test_design_creation_with_mocked_email():
    # MOCK l'envoi email
    with patch('agrandissement_photo.models.design.send_email') as mock_send:
        design = create_design()
        mock_send.assert_called_once()
```

---

## ⚠️ ANTI-PATTERNS À ÉVITER

### ❌ Anti-pattern 1: Tests sans Assertion
```python
# MAUVAIS - Pas de vérification
def test_create_design():
    design = env['photo.design'].create({'name': 'Test'})
    # Oubli de vérifier!
```

**✅ Bon**
```python
def test_create_design():
    design = env['photo.design'].create({'name': 'Test'})
    assert design.id > 0  # Vérifier
```

### ❌ Anti-pattern 2: Tests trop généraux
```python
# MAUVAIS - Teste trop de choses
def test_design():
    design = create_design()
    assert design.id > 0
    assert design.name == 'Test'
    assert design.category_id.id > 0
    assert design.creator.id > 0
    # Trop long, difficile à debugger si échec
```

**✅ Bon**
```python
def test_create_design_returns_valid_id():
    design = create_design()
    assert design.id > 0

def test_create_design_stores_name():
    design = create_design(name='Test')
    assert design.name == 'Test'
```

### ❌ Anti-pattern 3: Dépendances entre tests
```python
# MAUVAIS - Test 2 dépend de Test 1
def test_create():
    global design
    design = create_design()

def test_modify():
    design.name = 'Modified'  # Utilise design du test précédent
    design.save()
    assert design.name == 'Modified'
```

**✅ Bon**
```python
def test_create(env):
    design = create_design()
    assert design.id > 0

def test_modify(env):
    design = create_design()  # Indépendant
    design.name = 'Modified'
    design.save()
    assert design.name == 'Modified'
```

---

## 🔧 COMMANDES PRATIQUES

### Exécuter tous les tests
```bash
pytest addons/agrandissement_photo/tests/ -v
```

### Exécuter un test spécifique
```bash
pytest addons/agrandissement_photo/tests/test_photo_design.py::TestPhotoDesignCreation::test_create_design_minimal_valid -v
```

### Exécuter avec coverage
```bash
pytest addons/agrandissement_photo/tests/ --cov --cov-report=html
# Voir rapport: htmlcov/index.html
```

### Exécuter tests marqués
```bash
pytest addons/agrandissement_photo/tests/ -m integration
pytest addons/agrandissement_photo/tests/ -m security
```

### Debug mode
```bash
pytest addons/agrandissement_photo/tests/test_photo_design.py -v -s
# -s = affiche les print()
```

### Arrêter au premier échec
```bash
pytest addons/agrandissement_photo/tests/ -x
```

---

## 🚀 PROCESSUS TDD EN 3 ÉTAPES

### Jour 1-2: Red Phase (Tests échouent)
```
1. Écrire les tests pour le requirement
2. Lancer les tests
3. Voir tous les tests échouer ❌ (normal!)
```

### Jour 3-4: Green Phase (Tests passent)
```
1. Écrire le code minimal pour passer tests
2. Lancer les tests
3. Voir tous les tests passer ✅
```

### Jour 5: Refactor Phase (Améliorer le code)
```
1. Refactoriser le code (gardant tests verts)
2. Lancer les tests
3. Tous les tests passent ✅
```

### Cycle
```
Red → Green → Refactor → Red → Green → Refactor ...
```

---

## 📊 CHECKLIST QUALITÉ TESTS

- [ ] Chaque test a 1 seule responsabilité
- [ ] Noms tests clairs et descriptifs
- [ ] Tests indépendants les uns des autres
- [ ] Pas de tests qui s'interfèrent
- [ ] Coverage > 85%
- [ ] Tous les chemins critiques testés
- [ ] Erreurs testées (ValidationError, UserError)
- [ ] Cas limites testés (vide, null, max)
- [ ] Performance testée (< 1s par test)
- [ ] Tests rapides (<100ms chacun)

---

*Généré le 16 octobre 2025*