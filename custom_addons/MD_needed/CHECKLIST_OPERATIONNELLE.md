# ✅ CHECKLIST OPÉRATIONNELLE - REFACTORISATION ODOO 18.0

**Projet** : Zeeppict - Odoo 18.0  
**Date de démarrage** : __________  
**Responsable** : __________  
**Status** : 🔴 Pas commencé | 🟡 En cours | ✅ Complété

---

## 📚 PHASE 1 : PRÉPARATION (30 minutes)

### Documents et compréhension
- [ ] Lire RESUME_EXECUTIF.md (5 min)
- [ ] Lire MODIFICATIONS_MODULES_NATIFS_COMPLET.md sections 1-2 (10 min)
- [ ] Lire GUIDE_PRATIQUE_REFACTORISATION.md sections 1-2 (10 min)
- [ ] Comprendre le concept d'héritage Odoo (5 min)

### Préparation technique
- [ ] Accès SSH au serveur de développement
- [ ] Accès à la base de données PostgreSQL
- [ ] Git configuré et commitable
- [ ] Éditeur de texte/IDE configuré

### Sauvegardes
- [ ] Sauvegarde complète de la base de données
  ```bash
  pg_dump zeeppict > zeeppict_backup_$(date +%Y%m%d_%H%M%S).sql
  ```
- [ ] Sauvegarde du répertoire addons
  ```bash
  tar -czf addons_backup_$(date +%Y%m%d_%H%M%S).tar.gz addons/
  ```
- [ ] Stocker les sauvegardes en lieu sûr
- [ ] Vérifier l'intégrité des sauvegardes

---

## 🚀 PHASE 2 : CRÉATION DU MODULE 1 - loyalty_share_links (2 heures)

### 2.1 Structure de base
- [ ] Créer le répertoire `addons/loyalty_share_links/`
- [ ] Créer sous-répertoires :
  - [ ] `models/`
  - [ ] `controllers/`
  - [ ] `views/`
  - [ ] `migrations/1.0.0/`
  - [ ] `tests/`
  - [ ] `static/src/{js,css}/`

### 2.2 Fichiers de configuration
- [ ] Créer `__manifest__.py` (référence : GUIDE_PRATIQUE section Étape 2)
- [ ] Créer `__init__.py` (racine)
- [ ] Créer `models/__init__.py`
- [ ] Créer `controllers/__init__.py`
- [ ] Vérifier la syntaxe du manifest
  ```bash
  python -m py_compile addons/loyalty_share_links/__manifest__.py
  ```

### 2.3 Modèle étendu
- [ ] Créer `models/loyalty_affiliation.py`
- [ ] Copier le code depuis GUIDE_PRATIQUE section Étape 4
- [ ] Adapter les imports si nécessaire
- [ ] Vérifier la syntaxe
  ```bash
  python -m py_compile addons/loyalty_share_links/models/loyalty_affiliation.py
  ```

### 2.4 Contrôleur
- [ ] Créer `controllers/affiliation_controller.py`
- [ ] Copier le code depuis GUIDE_PRATIQUE section Étape 5
- [ ] Vérifier les routes HTTP
- [ ] Vérifier les authentifications

### 2.5 Migrations
- [ ] Créer `migrations/1.0.0/__init__.py`
- [ ] Créer `migrations/1.0.0/post_install.py`
- [ ] Copier le code depuis GUIDE_PRATIQUE section Étape 6
- [ ] Tester la migration en DEV

### 2.6 Sécurité
- [ ] Créer `security/ir.model.access.csv`
- [ ] Copier le contenu depuis GUIDE_PRATIQUE
- [ ] Vérifier les groupes d'accès

### 2.7 Vues
- [ ] Créer `views/loyalty_affiliation_views.xml`
- [ ] Créer `views/portal_promo_templates.xml`
- [ ] Copier le code depuis GUIDE_PRATIQUE
- [ ] Valider le XML
  ```bash
  xmllint --noout addons/loyalty_share_links/views/*.xml
  ```

### 2.8 Tests
- [ ] Créer `tests/test_share_links.py`
- [ ] Copier le code depuis GUIDE_PRATIQUE
- [ ] Vérifier la syntaxe

### 2.9 Validation locale
- [ ] Module s'importe sans erreur
  ```bash
  cd /chemin/vers/odoo
  python -c "import addons.loyalty_share_links"
  ```
- [ ] Pas d'erreurs de syntaxe Python
- [ ] XML valide
- [ ] Manifest valide

**Status de loyalty_share_links** : 🔴 Pas commencé | 🟡 En cours | ✅ Complété

---

## 🚀 PHASE 3 : CRÉATION DU MODULE 2 - website_sale_custom (30 minutes)

### 3.1 Structure de base
- [ ] Créer le répertoire `addons/website_sale_custom/`
- [ ] Créer sous-répertoires :
  - [ ] `models/`
  - [ ] `views/`

### 3.2 Fichiers de configuration
- [ ] Créer `__manifest__.py` (référence : GUIDE_PRATIQUE)
- [ ] Créer `__init__.py`
- [ ] Créer `models/__init__.py`

### 3.3 Modèle étendu
- [ ] Créer `models/delivery_carrier.py`
- [ ] Copier le code depuis GUIDE_PRATIQUE section 3
- [ ] Vérifier la syntaxe

### 3.4 Vues (optionnel)
- [ ] Créer `views/delivery_carrier_views.xml` (si nécessaire)

### 3.5 Validation locale
- [ ] Module s'importe sans erreur
- [ ] Pas d'erreurs de syntaxe

**Status de website_sale_custom** : 🔴 Pas commencé | 🟡 En cours | ✅ Complété

---

## 🔧 PHASE 4 : TESTS EN DÉVELOPPEMENT (2 heures)

### 4.1 Environnement de test
- [ ] Arrêter le serveur Odoo
  ```bash
  sudo systemctl stop odoo
  ```
- [ ] Vérifier l'état
  ```bash
  sudo systemctl status odoo
  ```

### 4.2 Installation des modules
- [ ] Redémarrer Odoo
  ```bash
  sudo systemctl start odoo
  ```
- [ ] Attendre 30 secondes pour le démarrage
- [ ] Accéder à http://localhost:8069
- [ ] Aller à Paramètres → Modules → Mettre à jour la liste
- [ ] Chercher "loyalty"
  - [ ] Installer `loyalty_share_links`
  - [ ] Confirmer l'installation
- [ ] Chercher "website"
  - [ ] Installer `website_sale_custom`
  - [ ] Confirmer l'installation
- [ ] Attendre la fin de l'installation (peut prendre 2-5 min)

### 4.3 Vérifier l'installation
- [ ] Accéder à Loyalty → Affiliations
  - [ ] Les nouveaux champs apparaissent-ils ?
  - [ ] Les boutons d'action apparaissent-ils ?
- [ ] Accéder à Ventes → Configuration → Transporteurs
  - [ ] Les nouveaux champs apparaissent-ils ?

### 4.4 Tests fonctionnels simples
- [ ] Créer une affiliation de test
- [ ] Remplir les informations
- [ ] Sauvegarder
- [ ] Cliquer sur "Créer un lien"
  - [ ] Un token est-il généré ?
  - [ ] Une URL est-elle générée ?
- [ ] Copier l'URL et l'ouvrir dans un navigateur incognito
  - [ ] La page de partage s'affiche-t-elle ?
  - [ ] Les informations sont-elles correctes ?

### 4.5 Tests de sécurité
- [ ] Essayer d'accéder avec URL incorrecte → Erreur 404
- [ ] Essayer d'accéder en tant qu'utilisateur non connecté → Pas d'accès
- [ ] Vérifier que les données sensibles ne sont pas exposées

### 4.6 Tests de migration
- [ ] Vérifier les colonnes de la base de données
  ```sql
  SELECT column_name FROM information_schema.columns 
  WHERE table_name = 'loyalty_affiliation' 
  ORDER BY column_name;
  ```
- [ ] Les nouvelles colonnes sont-elles présentes ?
  - [ ] `share_token`
  - [ ] `share_url`
  - [ ] `state`

### 4.7 Tests de performance
- [ ] Créer 10 affiliations
- [ ] Charger la liste → Temps acceptable ?
- [ ] Créer des liens pour chacune → Pas d'erreur ?
- [ ] Pas de ralentissement observable

### 4.8 Logs Odoo
- [ ] Vérifier qu'il n'y a pas d'erreurs critiques
  ```bash
  tail -100 /var/log/odoo/odoo.log | grep -i error
  ```
- [ ] Corriger tout erreur trouvée

**Status tests DEV** : 🔴 Pas commencé | 🟡 En cours | ✅ Complété

---

## 🧪 PHASE 5 : TESTS UNITAIRES (30 minutes)

### 5.1 Préparer les tests
- [ ] Créer les tests selon GUIDE_PRATIQUE
- [ ] Tests pour `action_create_share_link()`
- [ ] Tests pour contrainte `_check_one_active_per_partner()`
- [ ] Tests pour calcul `_compute_usage_stats()`

### 5.2 Exécuter les tests
- [ ] Tests passent sans erreur
  ```bash
  python manage.py test loyalty_share_links
  ```
- [ ] Couverture de code acceptable (>80%)
- [ ] Pas d'avertissements

### 5.3 Tests manuels supplémentaires
- [ ] [ ] Editer une affiliation existante
- [ ] [ ] Archiver une affiliation
- [ ] [ ] Dupliquer une affiliation
- [ ] [ ] Exporter/Importer des affiliations

**Status tests unitaires** : 🔴 Pas commencé | 🟡 En cours | ✅ Complété

---

## 📊 PHASE 6 : TESTS D'INTÉGRATION (1 heure)

### 6.1 Interaction avec modules natifs
- [ ] loyalty : Les affiliations normales fonctionnent-elles toujours ?
- [ ] website_sale : Les transporteurs normaux fonctionnent-ils ?
- [ ] sale : Les commandes se créent-elles correctement ?

### 6.2 Interaction entre nouveaux modules
- [ ] loyalty_share_links utilise website_sale_custom sans conflit ?
- [ ] Les permissions se chevauchent-elles ?

### 6.3 Workflow complet
- [ ] Client crée un design (agrandissement_photo)
- [ ] Influenceur crée un code (influencer_system)
- [ ] Code est assigné via loyalty_share_links
- [ ] Lien de partage est créé
- [ ] Client utilise le lien et achète
- [ ] Statistiques sont mises à jour

**Status intégration** : 🔴 Pas commencé | 🟡 En cours | ✅ Complété

---

## 🔄 PHASE 7 : ROLLBACK EN CAS DE PROBLÈME (Préparation)

### 7.1 Si une erreur grave se produit
- [ ] Arrêter Odoo
  ```bash
  sudo systemctl stop odoo
  ```
- [ ] Restaurer la sauvegarde
  ```bash
  psql < zeeppict_backup_YYYYMMDD_HHMMSS.sql
  ```
- [ ] Restaurer les fichiers
  ```bash
  tar -xzf addons_backup_YYYYMMDD_HHMMSS.tar.gz
  ```
- [ ] Redémarrer Odoo
  ```bash
  sudo systemctl start odoo
  ```
- [ ] Vérifier que tout fonctionne

### 7.2 Désinstaller les modules (si nécessaire)
- [ ] Aller à Paramètres → Modules
- [ ] Chercher "loyalty"
- [ ] Cliquer sur le module
- [ ] Cliquer sur "Désinstaller"
- [ ] Faire de même pour website_sale_custom

**Status rollback préparé** : ✅ Oui | ❌ Non

---

## 📚 PHASE 8 : DOCUMENTATION (1 heure)

### 8.1 Documentation technique
- [ ] Créer un README.md pour loyalty_share_links
- [ ] Créer un README.md pour website_sale_custom
- [ ] Documenter les nouveaux champs
- [ ] Documenter les nouvelles routes HTTP
- [ ] Documenter les dépendances

### 8.2 Documentation utilisateur
- [ ] Comment créer une affiliation
- [ ] Comment créer un lien de partage
- [ ] Comment accéder à un lien partagé
- [ ] Dépannage des problèmes courants

### 8.3 Documentation pour l'équipe
- [ ] Architecture des nouveaux modules
- [ ] Comment étendre les modules
- [ ] Plans de migration pour futures versions

**Status documentation** : 🔴 Pas commencé | 🟡 En cours | ✅ Complété

---

## 🚀 PHASE 9 : PRÉPARATION POUR PRODUCTION

### 9.1 Validation finale
- [ ] Tous les tests passent
- [ ] Performance acceptable
- [ ] Sécurité validée
- [ ] Pas d'erreurs dans les logs

### 9.2 Plan de déploiement
- [ ] Script de déploiement préparé
- [ ] Plan de rollback testé
- [ ] Fenêtre de maintenance identifiée
- [ ] Équipe informée

### 9.3 Monitoring
- [ ] Alertes configurées
- [ ] Logs centralisés
- [ ] Métriques à surveiller identifiées

### 9.4 Équipe
- [ ] Support technique formé
- [ ] Documentation partagée
- [ ] Canaux de communication clairs

**Status prêt pour production** : 🔴 Non | 🟡 Partiellement | ✅ Oui

---

## 📋 SIGNATURE ET APPROBATION

### Développement
- [ ] **Développeur** : _________________ Date : _______
- [ ] **Vérification code** : _________________ Date : _______

### QA/Tests
- [ ] **Testeur** : _________________ Date : _______
- [ ] **Lead QA** : _________________ Date : _______

### Production
- [ ] **DevOps** : _________________ Date : _______
- [ ] **Lead technique** : _________________ Date : _______

### Management
- [ ] **Chef de projet** : _________________ Date : _______
- [ ] **Manager** : _________________ Date : _______

---

## 📞 CONTACTS D'URGENCE

**Problème technique** : support@tatsambon.fr  
**Problème de déploiement** : devops@tatsambon.fr  
**Question business** : business@tatsambon.fr  

**Heures de support** : Lun-Ven 9h-17h (GMT+1)  
**Emergency** : +33 1 23 45 67 89 (24/24, 7/7)

---

## 📊 TABLEAU DE BORD FINAL

| Phase | Statut | Date start | Date end | Responsable | Notes |
|-------|--------|-----------|----------|-------------|-------|
| Préparation | 🟡 | | | | |
| Module 1 | 🔴 | | | | |
| Module 2 | 🔴 | | | | |
| Tests DEV | 🔴 | | | | |
| Tests Unit | 🔴 | | | | |
| Intégration | 🔴 | | | | |
| Rollback | 🟡 | | | | |
| Documentation | 🔴 | | | | |
| Prod Ready | 🔴 | | | | |
| **GLOBAL** | **🔴** | | | | |

---

**Checklist créée le 16 octobre 2025**  
**Version 1.0 - À imprimer et utiliser**