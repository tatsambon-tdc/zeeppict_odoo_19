# ⚡ QUICK START - 5 MINUTES

## Vous êtes pressé? Commencez ICI! ⏰

### ÉTAPE 1: Installation (2 min)
```bash
# PowerShell (Windows)
cd e:\Zeeppict\odoo-18.0
pip install pytest pytest-cov pytest-odoo
```

### ÉTAPE 2: Dossiers (1 min)
```bash
mkdir addons\agrandissement_photo\models\services
mkdir addons\agrandissement_photo\validators
mkdir addons\agrandissement_photo\tests\integration
```

### ÉTAPE 3: Lire (2 min)
→ Ouvrir: **ACTION_ITEMS_START_HERE.md**
→ Section: "À faire Jour 1 - Matin"

### ÉTAPE 4: Créer conftest.py (5 min)
```python
# addons/agrandissement_photo/tests/conftest.py
import pytest

@pytest.fixture
def photo_category(env):
    return env['photo.category'].create({'name': 'Test'})

@pytest.fixture
def photo_design(env, photo_category):
    return env['photo.design'].create({
        'name': 'Test Design',
        'category_id': photo_category.id,
        'image': b'fake_image',
    })
```

### ÉTAPE 5: Créer premier test (10 min)
```python
# addons/agrandissement_photo/tests/test_photo_design.py
import pytest
from odoo.exceptions import ValidationError

def test_create_design_valid(env, photo_category):
    design = env['photo.design'].create({
        'name': 'Test',
        'category_id': photo_category.id,
        'image': b'image_data',
    })
    assert design.id > 0

def test_create_design_without_name_fails(env, photo_category):
    with pytest.raises(ValidationError):
        env['photo.design'].create({
            'name': '',
            'category_id': photo_category.id,
            'image': b'image_data',
        })
```

### ÉTAPE 6: Exécuter (2 min)
```bash
pytest addons/agrandissement_photo/tests/test_photo_design.py -v
```

### ÉTAPE 7: Commit (2 min)
```bash
git add -A
git commit -m "Initial TDD setup"
git push
```

---

## ✅ 30 MIN PLUS TARD... VOUS AVEZ:

- ✅ Environnement TDD setup
- ✅ 2 premiers tests écrivain
- ✅ Coverage initialized
- ✅ Git branch créée

---

## 🎯 SUITE?

Lire la suite du plan dans:
→ **ACTION_ITEMS_START_HERE.md** (Jour 2+)

---

**C'est facile, non? 😎**