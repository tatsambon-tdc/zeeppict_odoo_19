# 🚀 QUICK START - TÂCHES IMMÉDIATES

**Date:** 16 octobre 2025  
**Urgence:** 🔴 CRITIQUE  
**Deadline:** 29 octobre 2025 (13 jours)

---

## 📋 TÂCHES À FAIRE IMMÉDIATEMENT

### ✅ DÉJÀ FAIT
```
✅ 1. Module structure créé
✅ 2. Manifest version 19.0.1.0.0
✅ 3. Scripts migration (pre + post)
✅ 4. 119 tests unitaires créés
✅ 5. Documentation audit complète
```

---

## 🔴 FAIRE MAINTENANT (AUJOURD'HUI - 16 oct)

### Task #1: SQL Constraints (Phase 2 - 1h)
**Fichier:** `agrandissement_photo/models/photo_dimension.py`

**Action:**
```python
# AJOUTER dans PhotoDimension model:

@api.constrains('width', 'height')
def _check_dimensions(self):
    for record in self:
        if record.width <= 0 or record.height <= 0:
            raise ValidationError(_("Width and height must be > 0"))

# Dans _sql_constraints ajouter:
_sql_constraints = [
    ('width_positive', 'CHECK(width > 0)', 'Width must be positive'),
    ('height_positive', 'CHECK(height > 0)', 'Height must be positive'),
]
```

**Vérification:** Essayer créer dimension avec width=0 (doit être rejeté)

**Statut:** 🔴 À FAIRE

---

### Task #2: Image Min 1 Validation (Phase 2 - 1h)
**Fichier:** `agrandissement_photo/models/photo_agrandissement.py`

**Action:**
```python
# AJOUTER dans PhotoAgrandissement model:

@api.constrains('agrandissement_image_ids')
def _check_min_one_image(self):
    for record in self:
        if not record.agrandissement_image_ids:
            raise ValidationError(_("At least 1 image is required"))

# Protéger suppression dernière image:
@api.ondelete(at='before')
def _protect_last_image(self):
    for image in self:
        agr = image.agrandissement_id
        if agr and len(agr.agrandissement_image_ids) == 1:
            raise ValidationError(_("Cannot delete last image"))
```

**Vérification:** Tester créer agrandissement sans image (doit être rejeté)

**Statut:** 🔴 À FAIRE

---

### Task #3: Workflow Transition Tests (Phase 2 - 2h)
**Fichier:** CRÉER `agrandissement_photo/tests/test_workflow_transitions.py`

**Contenu:**
```python
from odoo.tests import TransactionCase
from odoo.exceptions import ValidationError

class TestWorkflowTransitions(TransactionCase):
    
    def setUp(self):
        super().setUp()
        self.design = self.env['photo_design'].create({
            'name': 'Test Design',
        })
        self.dimension = self.env['photo_dimension'].create({
            'width': 100,
            'height': 100,
        })
        self.support = self.env['photo_support'].create({
            'name': 'Test Support',
        })
        # Créer prix
        self.env['photo.prix'].create({
            'support_id': self.support.id,
            'dimension_id': self.dimension.id,
            'prix_ht': 10.0,
        })
        
    def test_draft_to_configured(self):
        """Test transition draft → configured"""
        agr = self.env['agrandissement'].create({
            'design_id': self.design.id,
            'user_id': self.env.user.id,
        })
        self.assertEqual(agr.state, 'draft')
        agr.action_configure()
        self.assertEqual(agr.state, 'configured')
    
    def test_invalid_skip_state(self):
        """Test impossible de passer draft → ordered"""
        agr = self.env['agrandissement'].create({
            'design_id': self.design.id,
            'user_id': self.env.user.id,
        })
        with self.assertRaises(Exception):
            agr.state = 'ordered'
    
    def test_cancel_from_any_state(self):
        """Test cancel fonctionne de n'importe quel état"""
        agr = self.env['agrandissement'].create({
            'design_id': self.design.id,
            'user_id': self.env.user.id,
        })
        # From draft
        agr.action_cancel()
        self.assertEqual(agr.state, 'cancelled')
        
        # Create new and try from configured
        agr2 = self.env['agrandissement'].create({
            'design_id': self.design.id,
            'user_id': self.env.user.id,
        })
        agr2.action_configure()
        agr2.action_cancel()
        self.assertEqual(agr2.state, 'cancelled')
```

**Vérification:** `python -m pytest agrandissement_photo/tests/test_workflow_transitions.py -v`

**Statut:** 🔴 À FAIRE

---

### Task #4: Portal Record Rules (Phase 3 - 1.5h)
**Fichier:** `agrandissement_photo/security/ir.model.access.csv`

**Action:** Ajouter lignes:
```csv
id,name,model_id/id,group_id/id,perm_read,perm_write,perm_create,perm_unlink
access_agrandissement_portal_user,Agrandissement Portal,model_agrandissement,portal.group_portal_user,1,0,1,0
access_agrandissement_image_portal_user,Agrandissement Image Portal,model_agrandissement_image,portal.group_portal_user,1,0,1,0
```

**Action:** CRÉER `agrandissement_photo/security/security.xml` si absent:
```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <!-- Portal User Record Rules -->
    <record id="agrandissement_portal_rule" model="ir.rule">
        <field name="name">Agrandissement - Own Records Only</field>
        <field name="model_id" ref="model_agrandissement"/>
        <field name="domain_force">[('user_id', '=', user.id)]</field>
        <field name="groups" eval="[(4, ref('portal.group_portal_user'))]"/>
        <field name="perm_read" eval="True"/>
        <field name="perm_write" eval="False"/>
        <field name="perm_create" eval="False"/>
        <field name="perm_unlink" eval="False"/>
    </record>
</odoo>
```

**Vérification:** Portal user ne voit que ses agrandissements

**Statut:** 🔴 À FAIRE

---

### Task #5: Email Templates (Phase 4 - 1h)
**Fichier:** `agrandissement_photo/data/email_templates.xml`

**Action:** CRÉER fichier avec templates:
```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <!-- Confirmation Email Template -->
    <record id="email_template_agrandissement_confirmation" model="mail.template">
        <field name="name">Agrandissement Confirmation</field>
        <field name="model_id" ref="model_agrandissement"/>
        <field name="subject">Votre agrandissement #${object.name}</field>
        <field name="body_html"><![CDATA[
<p>Bonjour ${object.user_id.name},</p>
<p>Votre agrandissement a bien été enregistré:</p>
<ul>
    <li><strong>Design:</strong> ${object.design_id.name}</li>
    <li><strong>Dimension:</strong> ${object.dimension_id.name}</li>
    <li><strong>Support:</strong> ${object.support_id.name}</li>
    <li><strong>Prix:</strong> ${object.prix_total} €</li>
</ul>
<p>Status: <strong>${object.state}</strong></p>
<p>Merci!</p>
        ]]></field>
    </record>
</odoo>
```

**Ajout dans __manifest__.py data:**
```python
'data': [
    ...
    'data/email_templates.xml',
],
```

**Vérification:** Tester envoi email après création agrandissement

**Statut:** 🔴 À FAIRE

---

## 🟡 FAIRE DEMAIN (17 oct)

### Task #6: Permission Checks - State-based Edit (Phase 4 - 2h)
```python
# Dans photo_agrandissement.py

def write(self, vals):
    # Empêcher modification certains champs en état shipped/cancelled
    readonly_states = ['shipped', 'cancelled']
    for record in self:
        if record.state in readonly_states:
            readonly_fields = ['design_id', 'dimension_id', 'support_id']
            for field in vals:
                if field in readonly_fields:
                    raise ValidationError(
                        f"Cannot edit {field} in state {record.state}"
                    )
    return super().write(vals)
```

**Statut:** 🟡 À FAIRE

---

### Task #7: Manager Approval Permission (Phase 4 - 1h)
```python
# Dans photo_agrandissement.py

def action_approve(self):
    if not self.env.user.has_group('agrandissement_photo.group_photo_manager'):
        raise AccessError(_("Only managers can approve"))
    return self.write({'state': 'approved'})
```

**Ajouter groupe dans security.xml:**
```xml
<record id="group_photo_manager" model="res.groups">
    <field name="name">Photo Manager</field>
</record>
```

**Statut:** 🟡 À FAIRE

---

### Task #8: Integration Test - Full Checkout (Phase 6 - 3h)
**Fichier:** CRÉER `agrandissement_photo/tests/test_integration_checkout.py`

**Contenu:** Test end-to-end (design → cart → order)

**Statut:** 🟡 À FAIRE

---

## 🔴 BLOCKERS À RÉSOUDRE

| # | Blocker | Impact | Solution | ETA |
|---|---------|--------|----------|-----|
| 1 | Constraints SQL | Data integrity | Add CHECK constraints | TODAY |
| 2 | Image min 1 | Core feature | Add @api.constrains | TODAY |
| 3 | Workflow tests | Business logic | Create test file | TODAY |
| 4 | Portal rules | Security | Add record rules | TODAY |
| 5 | Email setup | Communication | Create templates | TODAY |

---

## 📊 EFFORT ESTIMATE

```
Task #1 (Constraints):       1h  (TODAY)
Task #2 (Image validation):  1h  (TODAY)
Task #3 (Workflow tests):    2h  (TODAY)
Task #4 (Portal rules):      1.5h (TODAY)
Task #5 (Email):             1h  (TODAY)
─────────────────────────────
SUBTOTAL TODAY:              6.5 HOURS

Task #6 (Permission):        2h  (TOMORROW)
Task #7 (Manager):           1h  (TOMORROW)
Task #8 (Integration):       3h  (TOMORROW)
─────────────────────────────
SUBTOTAL TOMORROW:           6 HOURS

TOTAL 2 DAYS:                12.5 HOURS
```

---

## ✅ VALIDATION AFTER EACH TASK

### After Task #1
```bash
cd agrandissement_photo
python -m py_compile models/photo_dimension.py
# Try create dimension with width=0 → must reject
```

### After Task #2
```bash
python -m pytest tests/test_agrandissement_images_validation.py::TestAgrandissementImageMinimumRequired -v
# All tests must PASS
```

### After Task #3
```bash
python -m pytest tests/test_workflow_transitions.py -v
# All transitions tests must PASS
```

### After Task #4
```bash
# Login as portal user
# Try access other user's agrandissement
# Must be FORBIDDEN
```

### After Task #5
```bash
# Create agrandissement
# Check email sent
# Must receive confirmation email
```

---

## 🎯 SUCCESS CRITERIA

- [x] Task #1 SQL Constraints PASS
- [ ] Task #2 Image validation PASS
- [ ] Task #3 Workflow tests PASS
- [ ] Task #4 Portal rules WORK
- [ ] Task #5 Emails SENT
- [ ] 0 errors in logs
- [ ] All 119 tests PASS
- [ ] Ready for staging

---

## 📞 QUESTIONS?

**Task #1 unclear?** → Voir photo_dimension.py docstrings  
**Task #2 failing?** → Check test_agrandissement_images_validation.py  
**Task #3 errors?** → Vérifier syntax avec py_compile  
**Task #4 not working?** → Check ir.model.access.csv format  
**Task #5 emails?** → Verify mail.template création  

---

## 📝 COMMIT GUIDELINES

After each task:
```bash
git add agrandissement_photo/
git commit -m "Task #X: Description courte"
git push origin V1_Prod
```

---

## 🚀 NEXT MILESTONE

**When Tasks #1-5 COMPLETE (16-17 oct):**
→ Start Phase 5: E-commerce Integration  
→ 70% → 80% progress  
→ On-track for 29 oct deadline

---

**Created:** 16 Oct 2025  
**Urgency:** 🔴 CRITICAL  
**Effort:** 12.5 hours (2 days)  
**Status:** 🔴 NOT STARTED - START IMMEDIATELY!
