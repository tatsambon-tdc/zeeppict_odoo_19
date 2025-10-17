# 🧪 GUIDE D'EXÉCUTION DES TESTS - PHASE 1-2

**Date:** 16 Octobre 2025  
**Objectif:** Valider et exécuter les 170+ tests créés  
**Audience:** Développeur/DevOps  

---

## ⚡ DÉMARRAGE RAPIDE (5 min)

```bash
# 1. Aller au répertoire Odoo
cd e:\Zeeppict\odoo-18.0

# 2. Exécuter TOUS les tests
python -m pytest addons/agrandissement_photo/tests/ -v

# 3. Voir résultat (tous doivent être ✅ PASSED)
```

---

## 📋 PRÉ-REQUIS

### ✅ Vérifier Environnement

```bash
# Vérifier pytest installé
pip list | grep pytest
# Doit afficher: pytest, pytest-cov, pytest-odoo

# Vérifier Python version
python --version
# Doit être >= 3.8

# Vérifier Odoo accessible
python -c "import odoo; print(odoo.__version__)"
# Doit afficher: 18.0.x.x
```

### ❌ Si besoin d'installer

```bash
# Installer dépendances
pip install pytest pytest-cov pytest-odoo

# Vérifier installation
pytest --version
```

---

## 🎯 CAS D'USAGE COURANTS

### 1️⃣ EXÉCUTER TOUS LES TESTS

**Objectif:** Vérifier que tous les 170+ tests passent

```bash
cd e:\Zeeppict\odoo-18.0
python -m pytest addons/agrandissement_photo/tests/ -v
```

**Résultat attendu:**
```
collected 170+ items

test_photo_category_professional.py::TestPhotoCategory... PASSED
test_photo_design_professional.py::TestPhotoDesign... PASSED
...
===================== 170+ passed in XX.XXs =====================
```

---

### 2️⃣ EXÉCUTER UN SEUL FICHIER DE TEST

**Exemple:** Tester uniquement les catégories

```bash
python -m pytest addons/agrandissement_photo/tests/test_photo_category_professional.py -v
```

**Résultat attendu:**
```
collected 21 items
test_photo_category_professional.py::TestPhotoCategoryCreation... PASSED [5%]
test_photo_category_professional.py::TestPhotoCategoryValidation... PASSED [10%]
...
===================== 21 passed in XX.XXs =====================
```

---

### 3️⃣ EXÉCUTER UNE CLASSE DE TEST

**Exemple:** Tester la création de designs

```bash
python -m pytest addons/agrandissement_photo/tests/test_photo_design_professional.py::TestPhotoDesignCreation -v
```

**Résultat attendu:**
```
collected 3 items
test_photo_design_professional.py::TestPhotoDesignCreation::test_create_design_minimal_valid PASSED
...
===================== 3 passed in XX.XXs =====================
```

---

### 4️⃣ EXÉCUTER UN SEUL TEST

**Exemple:** Tester la création minimale de catégorie

```bash
python -m pytest addons/agrandissement_photo/tests/test_photo_category_professional.py::TestPhotoCategoryCreation::test_create_minimal_category -v
```

**Résultat attendu:**
```
collected 1 item
test_photo_category_professional.py::TestPhotoCategoryCreation::test_create_minimal_category PASSED [100%]
```

---

### 5️⃣ VOIR LA COUVERTURE DE CODE

**Objectif:** Mesurer quel % du code est testé

```bash
python -m pytest addons/agrandissement_photo/tests/ --cov=addons/agrandissement_photo --cov-report=term-missing
```

**Résultat attendu:**
```
Name                                    Stmts   Miss  Cover   Missing
---------------------------------------------------------------------
addons/agrandissement_photo/__init__.py     1      0   100%
addons/agrandissement_photo/models/__init__.py  8      0   100%
addons/agrandissement_photo/models/photo_category.py  45  2   95%    47,52
...
addons/agrandissement_photo/controllers/__init__.py  1  0   100%
---------------------------------------------------------------------
TOTAL                                     542     27   95%
```

---

### 6️⃣ GÉNÉRER RAPPORT HTML DE COUVERTURE

**Objectif:** Voir visuellement les lignes couvertes

```bash
python -m pytest addons/agrandissement_photo/tests/ --cov=addons/agrandissement_photo --cov-report=html

# Ouvrir le rapport
start htmlcov/index.html
```

**Résultat:** Ouvre un rapport interactif HTML montrant couverture ligne par ligne

---

### 7️⃣ EXÉCUTER TESTS AVEC OUTPUT

**Objectif:** Voir les print() et logs d'exécution

```bash
python -m pytest addons/agrandissement_photo/tests/ -v -s
```

**Résultat:** Affiche tous les print() et stderr pendant tests

---

### 8️⃣ ARRÊTER AU PREMIER ÉCHEC

**Objectif:** Déboguer rapidement les erreurs

```bash
python -m pytest addons/agrandissement_photo/tests/ -x
```

**Résultat:** S'arrête au premier test échoué

---

### 9️⃣ EXÉCUTER TESTS ÉCHOUÉS UNIQUEMENT

**Objectif:** Rejouer seulement les tests qui ont échoué

```bash
python -m pytest addons/agrandissement_photo/tests/ --lf
```

---

### 🔟 DEBUG: VOIR TRACEBACK COMPLET

**Objectif:** Voir l'erreur complète en cas d'échec

```bash
python -m pytest addons/agrandissement_photo/tests/ -v --tb=long
```

---

## 🔧 TROUBLESHOOTING

### ❌ Erreur: "ModuleNotFoundError: No module named 'odoo'"

**Cause:** PYTHONPATH n'inclut pas Odoo

**Solution:**
```bash
# Sur PowerShell:
$env:PYTHONPATH = "e:\Zeeppict\odoo-18.0;$env:PYTHONPATH"
python -m pytest addons/agrandissement_photo/tests/ -v
```

---

### ❌ Erreur: "No database found"

**Cause:** Odoo n'est pas lancé ou BD non accessible

**Solutions:**
```bash
# Option 1: Lancer Odoo en background
start /b python e:\Zeeppict\odoo-18.0\odoo-bin -d zeeppict-dev

# Option 2: Utiliser BD test
python -m pytest addons/agrandissement_photo/tests/ -v --database test

# Option 3: Attendre quelques secondes
timeout /t 5
python -m pytest addons/agrandissement_photo/tests/ -v
```

---

### ❌ Erreur: "ImportError: cannot import name 'common_fixed'"

**Cause:** common_fixed.py pas renommé en common.py

**Solution:**
```bash
cd e:\Zeeppict\odoo-18.0\addons\agrandissement_photo\tests\
ren common_fixed.py common.py

# Puis réexécuter tests
cd e:\Zeeppict\odoo-18.0
python -m pytest addons/agrandissement_photo/tests/ -v
```

---

### ❌ Erreur: "FAILED test_... AssertionError"

**Solution:**
```bash
# 1. Voir l'erreur complète
python -m pytest <test_file> -v --tb=long

# 2. Relancer le test en debug avec prints
python -m pytest <test_file> -v -s

# 3. Si toujours pas compris, relancer tous les tests du fichier
python -m pytest <test_file> -v
```

---

## 📊 MÉTRIQUES À VÉRIFIER

### ✅ Tous les tests PASSED

```bash
python -m pytest addons/agrandissement_photo/tests/ -v
# Résultat: "170+ passed in XX.XXs" ✅
```

### ✅ Couverture >= 95%

```bash
python -m pytest addons/agrandissement_photo/tests/ --cov=addons/agrandissement_photo
# Résultat: "TOTAL ... 95%" ou plus ✅
```

### ✅ Pas d'avertissements

```bash
python -m pytest addons/agrandissement_photo/tests/ -v
# Résultat: Zéro "WARNINGS" ✅
```

### ✅ Exécution < 2 minutes

```bash
python -m pytest addons/agrandissement_photo/tests/ -v
# Résultat: "XX.XXs" idéalement < 120s ✅
```

---

## 📅 CHECKLIST D'EXÉCUTION

### Avant d'Exécuter

- [ ] Odoo est lancé ou BD est accessible
- [ ] common_fixed.py a été renommé → common.py
- [ ] Dépendances installées (pytest, pytest-cov, pytest-odoo)
- [ ] Python >= 3.8
- [ ] Branch V1_Prod à jour

### Exécution

- [ ] Lancer tous les tests
- [ ] Vérifier tous les tests PASSED (170+)
- [ ] Vérifier couverture >= 95%
- [ ] Vérifier pas d'avertissements
- [ ] Vérifier temps exécution acceptable

### Après Exécution

- [ ] Documenter résultats (nombre passés, couverture %)
- [ ] Générer rapport HTML couverture
- [ ] Créer rapport d'exécution
- [ ] Commit résultats + rapport
- [ ] Push vers V1_Prod

---

## 📝 TEMPLATE RAPPORT EXÉCUTION

```
DATE: [2025-10-XX]
BRANCH: V1_Prod
ENVIRONMENT: e:\Zeeppict\odoo-18.0

RÉSULTATS:
- Total tests: 170+
- Tests passés: ___
- Tests échoués: ___
- Tests ignorés: ___
- Couverture: ___%
- Temps exécution: ___s

ERREURS (si any):
- [Error 1]
- [Error 2]

NOTES:
- [Note 1]
- [Note 2]

SIGNATURE:
[Developer Name]
[Date]
```

---

## 🎯 OBJECTIFS VALIDÉS

Après exécution complète:

- ✅ Tous les 170+ tests doivent PASSER
- ✅ Couverture >= 95% requise
- ✅ Temps exécution < 2 minutes
- ✅ 0 avertissements
- ✅ Logique métier validée
- ✅ Sécurité testée
- ✅ Workflow complet testé

Si tous les critères verts ✅ → READY FOR PHASE 3!

---

## 🚀 APRÈS LES TESTS

### Si Tous Passent ✅

1. Documenter couverture
2. Créer rapport
3. Commit: "Test suite PHASE 1-2 validated - 170+ tests passing"
4. Push vers V1_Prod
5. Planifier PHASE 3

### Si Certains Échouent ❌

1. Analyser erreurs
2. Déboguer cas échoués
3. Valider logique métier
4. Corriger tests ou code
5. Relancer tests
6. Itérer jusqu'au succès

---

## 💡 TIPS & TRICKS

### Exécuter rapidement pendant développement

```bash
# Uniquement la classe de test
pytest test_photo_category_professional.py::TestPhotoCategoryCreation -v

# Un seul test avec output
pytest test_photo_category_professional.py::TestPhotoCategoryCreation::test_create_minimal_category -v -s

# Arrêter au premier échec
pytest test_photo_category_professional.py -x
```

### Générer rapport couverture beautifully

```bash
# Terminal output
pytest addons/agrandissement_photo/tests/ --cov --cov-report=term-missing --cov-report=html

# Ouvrir rapport
start htmlcov/index.html
```

### Exécution parallèle (accélère tests)

```bash
pip install pytest-xdist
pytest addons/agrandissement_photo/tests/ -n auto
```

---

**Ready to Test! 🚀**

*Version: Test Execution Guide v1.0*
*Dernière mise à jour: 16 Octobre 2025*
