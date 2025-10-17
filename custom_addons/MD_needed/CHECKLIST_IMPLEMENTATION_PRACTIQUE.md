# ✅ CHECKLIST D'IMPLÉMENTATION - RECRÉER LES MODULES EN ADDON

**Pour** : Windows PowerShell  
**Odoo** : 18.0  
**Durée estimée** : 2-3 heures

---

## PHASE 1 : PRÉPARATION (30 min)

### Étape 1.1 : Vérifier l'Environnement
- [ ] Odoo 18.0 installé et fonctionnel
- [ ] Python 3.10+ disponible
- [ ] PowerShell accessible
- [ ] Dossier racine Odoo identifié
- [ ] Base de données test créée

**Commande** :
```powershell
# Vérifier Odoo
cd e:\Zeeppict\odoo-18.0
.\odoo-bin --version
```

### Étape 1.2 : Préparer Espace de Travail
- [ ] Créer dossier `custom_addons`
- [ ] Créer sous-dossier `loyalty_extensions`
- [ ] Créer sous-dossier `sale_extensions`

**Commandes PowerShell** :
```powershell
mkdir e:\custom_addons
mkdir e:\custom_addons\loyalty_extensions
mkdir e:\custom_addons\sale_extensions
cd e:\custom_addons
```

### Étape 1.3 : Créer Structure Répertoires
- [ ] `loyalty_extensions/models/`
- [ ] `loyalty_extensions/views/`
- [ ] `loyalty_extensions/controllers/`
- [ ] `loyalty_extensions/templates/`
- [ ] `loyalty_extensions/security/`
- [ ] `loyalty_extensions/data/`

**Commande** :
```powershell
# Pour loyalty_extensions
mkdir loyalty_extensions\models, loyalty_extensions\views, loyalty_extensions\controllers
mkdir loyalty_extensions\templates, loyalty_extensions\security, loyalty_extensions\data
```

---

## PHASE 2 : CRÉER LOYALTY_EXTENSIONS (1 heure)

### Étape 2.1 : Fichiers de Base
- [ ] Créer `__init__.py` (racine)
- [ ] Créer `__init__.py` (models/)
- [ ] Créer `__init__.py` (controllers/)
- [ ] Créer `__manifest__.py`

**Fichier `__manifest__.py`** :
```python
{
    'name': 'Loyalty Extensions',
    'version': '1.0.0',
    'depends': ['loyalty', 'website', 'portal'],
    'data': [
        'security/loyalty_security.xml',
        'views/loyalty_affiliation_views.xml',
    ],
    'installable': True,
}
```

### Étape 2.2 : Modèles
- [ ] Créer `models/loyalty_affiliation.py`
- [ ] Créer `models/loyalty_rule_extensions.py`
- [ ] Créer `models/res_partner_extensions.py`
- [ ] Mettre à jour `models/__init__.py`

**Checklist modèles** :
- [ ] Tous les champs créés
- [ ] Toutes les validations présentes
- [ ] Toutes les méthodes implémentées
- [ ] Pas de syntaxe Python erreurs

**Test rapide** :
```powershell
# Vérifier syntaxe Python
python -m py_compile models\loyalty_affiliation.py
```

### Étape 2.3 : Vues XML
- [ ] Créer `views/loyalty_affiliation_views.xml`
- [ ] Créer `views/loyalty_rule_views.xml`
- [ ] Valider XML bien formé

**Vérification XML** :
```powershell
# Vérifier structure XML
[xml]$xml = Get-Content views\loyalty_affiliation_views.xml
```

### Étape 2.4 : Sécurité
- [ ] Créer `security/loyalty_security.xml`
- [ ] Créer `security/ir.model.access.csv`
- [ ] Vérifier permissions cohérentes

### Étape 2.5 : Contrôleurs
- [ ] Créer `controllers/affiliation_controller.py`
- [ ] Vérifier routes correctes
- [ ] Tester routes accessibles

### Étape 2.6 : Templates
- [ ] Créer `templates/portal_affiliation_templates.xml`
- [ ] Vérifier syntaxe QWeb
- [ ] Tester templates renderent

### Étape 2.7 : Données
- [ ] Créer `data/loyalty_demo.xml`
- [ ] Ajouter données de démonstration

---

## PHASE 3 : TESTER LOYALTY_EXTENSIONS (45 min)

### Étape 3.1 : Installation Module
- [ ] Démarrer Odoo avec custom_addons
- [ ] Module apparaît en liste applications
- [ ] Aucune erreur dans console

**Commande** :
```powershell
cd e:\Zeeppict\odoo-18.0
.\odoo-bin -d test_db -c odoo.conf --addons-path=.,e:\custom_addons --dev=all
```

### Étape 3.2 : Validation Installation
- [ ] Installer le module (Modules → Installer)
- [ ] Pas d'erreur lors installation
- [ ] Menu apparaît dans Ventes

### Étape 3.3 : Tests Fonctionnels
- [ ] Créer une affiliation
  - [ ] Remplir form
  - [ ] Soumettre
  - [ ] Vérifier dans BD
  
- [ ] Créer code promo
  - [ ] Code unique généré
  - [ ] Code non dupliquable
  - [ ] Validations appliquées

- [ ] Portal affilié
  - [ ] `/my/affiliation` accessible
  - [ ] Affichage stats
  - [ ] Boutons fonctionnent

### Étape 3.4 : Tests Sécurité
- [ ] Permissions appliquées
  - [ ] User normal : read only
  - [ ] Manager : full access
  
- [ ] Isolation données
  - [ ] Affilié voit ONLY ses données
  - [ ] Admin voit tout

### Étape 3.5 : Vérification BD
- [ ] Tables créées : ✅
  - `loyalty_affiliation`
  - `loyalty_rule` (modifié)
  - `res_partner` (modifié)

- [ ] Champs présents : ✅
  - `code`
  - `state`
  - `commission_rate`

---

## PHASE 4 : CRÉER SALE_EXTENSIONS (30 min)

### Étape 4.1 : Structure
- [ ] Créer répertoires (models/, views/, controllers/)
- [ ] Créer fichiers `__init__.py`
- [ ] Créer `__manifest__.py`

### Étape 4.2 : Modèles
- [ ] Créer `models/sale_order.py` (extension)
- [ ] Ajouter champs codes promo
- [ ] Ajouter validations

### Étape 4.3 : Vues
- [ ] Créer `views/sale_order_views.xml`
- [ ] Ajouter champs codes promo
- [ ] Ajouter onglets

### Étape 4.4 : Tests
- [ ] Installer module
- [ ] Créer commande
- [ ] Appliquer code promo
- [ ] Vérifier réduction

---

## PHASE 5 : VALIDATION COMPLÈTE (30 min)

### Étape 5.1 : Tests Intégration
- [ ] loyalty_extensions → sale_extensions OK
- [ ] Code promo appliqué → réduction OK
- [ ] Affiliation → commande OK
- [ ] Flux complet OK

### Étape 5.2 : Performance
- [ ] Chargement pages < 2s
- [ ] Pas de requêtes N+1
- [ ] Pas de memory leak

### Étape 5.3 : Erreurs
- [ ] Aucune erreur log WARNING
- [ ] Aucune erreur SQL
- [ ] Aucune exception Python

### Étape 5.4 : Documentation
- [ ] Commenter le code Python
- [ ] Documenter les modèles
- [ ] Créer README

---

## PHASE 6 : PACKAGING (15 min)

### Étape 6.1 : Préparer Distribution
- [ ] Vérifier tous fichiers présents
- [ ] Vérifier pas de fichiers temporaires
- [ ] Vérifier pas de `.pyc`

**Nettoyer** :
```powershell
# Supprimer fichiers temporaires
Remove-Item loyalty_extensions\__pycache__ -Recurse -Force
Remove-Item loyalty_extensions\*.pyc
```

### Étape 6.2 : Créer Archives ZIP
- [ ] Compresser loyalty_extensions
- [ ] Compresser sale_extensions
- [ ] Tester archives s'extraient bien

**Commande** :
```powershell
Compress-Archive -Path loyalty_extensions -DestinationPath loyalty_extensions.zip
Compress-Archive -Path sale_extensions -DestinationPath sale_extensions.zip
```

### Étape 6.3 : Vérifier Archives
- [ ] Taille raisonnable
- [ ] Tous fichiers inclus
- [ ] Test extraction OK

---

## PHASE 7 : INSTALLATION AILLEURS (15 min)

### Étape 7.1 : Préparer Nouvelle Instance
- [ ] Préparer répertoire addons
- [ ] Créer base de données test
- [ ] Démarrer Odoo

### Étape 7.2 : Extraire et Installer
- [ ] Extraire loyaly_extensions.zip
- [ ] Extraire sale_extensions.zip
- [ ] Copier vers addons/

**Commandes** :
```powershell
# Extraire
Expand-Archive -Path loyalty_extensions.zip -DestinationPath C:\odoo\addons
Expand-Archive -Path sale_extensions.zip -DestinationPath C:\odoo\addons
```

### Étape 7.3 : Installer Modules
- [ ] Démarrer Odoo
- [ ] Aller Applications
- [ ] Installer loyalty_extensions
- [ ] Installer sale_extensions
- [ ] Vérifier pas d'erreurs

### Étape 7.4 : Tester
- [ ] Fonctionnalités OK
- [ ] Données existantes OK
- [ ] Performance OK

---

## DÉPANNAGE

### Problème : "ModuleNotFoundError"
**Solution** :
```powershell
# Vérifier addons-path
.\odoo-bin --help | grep addons-path

# Ajouter path
--addons-path=.,e:\custom_addons
```

### Problème : "No module named loyalty_extensions"
**Solution** :
- [ ] Vérifier `__init__.py` présents
- [ ] Vérifier `__manifest__.py` correct
- [ ] Vérifier permissions fichiers

### Problème : "XML not well formed"
**Solution** :
- [ ] Valider XML dans éditeur
- [ ] Vérifier fermeture balises
- [ ] Vérifier caractères spéciaux

### Problème : "Database error"
**Solution** :
- [ ] Vérifier migrations appliquées
- [ ] Vérifier permissions BD
- [ ] Vérifier pas de constraints violation

---

## POINTS D'ATTENTION

⚠️ **AVANT DÉMARRAGE** :
- [ ] Backup base existante
- [ ] Prêt à rollback
- [ ] Logs activés

⚠️ **PENDANT INSTALLATION** :
- [ ] Monitorer les logs
- [ ] Vérifier pas de conflit
- [ ] Tester au fur et à mesure

⚠️ **APRÈS INSTALLATION** :
- [ ] Tester tous les scénarios
- [ ] Vérifier performance
- [ ] Documenter modifications

---

## RESSOURCES UTILES

- Guide fourni : `MODIFICATIONS_MODULES_NATIFS_DETAILLEES.md`
- Guide prakt : `GUIDE_RECRÉATION_MODULES_WINDOWS.md`
- Index complet : `INDEX_RAPPORTS_COMPLET.md`

---

## TIMING ESTIMÉ

```
Phase 1 (Préparation)      : 30 min
Phase 2 (Loyauté Extension): 60 min
Phase 3 (Tests Loyauté)    : 45 min
Phase 4 (Sale Extension)   : 30 min
Phase 5 (Validation)       : 30 min
Phase 6 (Packaging)        : 15 min
Phase 7 (Installation)     : 15 min
─────────────────────────────────────
TOTAL                      : ~3-4 heures
```

---

## SIGNATURE COMPLETION

- [ ] Phase 1 complétée : ___________ (date)
- [ ] Phase 2 complétée : ___________ (date)
- [ ] Phase 3 complétée : ___________ (date)
- [ ] Phase 4 complétée : ___________ (date)
- [ ] Phase 5 complétée : ___________ (date)
- [ ] Phase 6 complétée : ___________ (date)
- [ ] Phase 7 complétée : ___________ (date)

**Validé par** : _________________ (signature)  
**Date** : _______________

---

*Checklist imprimable et lamifiée*  
*Peut être envoyée à l'équipe de développement*