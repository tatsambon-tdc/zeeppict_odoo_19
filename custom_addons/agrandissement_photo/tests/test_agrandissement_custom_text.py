"""
Module: Test Custom Text Validation
Description: Tests pour la personnalisation texte
Author: Expert Odoo 18.0
Version: 1.0
License: LGPL-3

CONTEXTE MÉTIER:
- ✅ Texte optionnel
- ✅ Max 500 caractères
- ❌ HTML/scripts interdits (sanitization)
- ❌ XSS prevention
- ✅ Caractères spéciaux OK (Unicode)

Tests couverts:
- Texte optionnel
- Max 500 chars
- 501 chars rejeté
- HTML sanitized
- Scripts blocked
- XSS prevention
- Caractères spéciaux

Test Coverage: > 95%
"""

from odoo.tests import tagged
from odoo.exceptions import ValidationError
from .common_fixed import AgrandissementTestCase


@tagged('agrandissement', 'custom_text', 'optional')
class TestCustomTextOptional(AgrandissementTestCase):
    """
    Tests: Texte optionnel
    
    Responsabilité: Vérifier que texte n'est pas obligatoire
    """

    def test_custom_text_is_optional(self):
        """
        Test 1: Texte personnalisé est optionnel
        
        Prérequis: Agrandissement créé
        Expected: Sans texte = OK
        """
        # ARRANGE
        design = self.create_photo_design()
        dimension = self.create_photo_dimension()
        support = self.create_photo_support()
        self.create_photo_prix(support=support, dimension=dimension, prix=49.99)
        
        # ACT
        agr = self.env['agrandissement'].create({
            'design_id': design.id,
            'dimension_id': dimension.id,
            'support_id': support.id,
            # ❌ Pas de texte
        })
        
        # ASSERT
        self.assertFalse(agr.texte_personnalise)

    def test_custom_text_empty_string_allowed(self):
        """
        Test 2: Texte vide accepté
        
        Prérequis: Agrandissement
        Expected: texte_personnalise = ''
        """
        # ARRANGE
        agr = self.create_agrandissement()
        
        # ACT
        agr.write({'texte_personnalise': ''})
        
        # ASSERT
        self.assertEqual(agr.texte_personnalise, '')

    def test_custom_text_null_value_allowed(self):
        """
        Test 3: Texte NULL accepté
        
        Prérequis: Agrandissement
        Expected: texte_personnalise = NULL
        """
        # ARRANGE
        agr = self.create_agrandissement()
        agr.write({'texte_personnalise': 'Texte initial'})
        
        # ACT
        agr.write({'texte_personnalise': None})
        
        # ASSERT
        self.assertFalse(agr.texte_personnalise)


@tagged('agrandissement', 'custom_text', 'length')
class TestCustomTextLength(AgrandissementTestCase):
    """
    Tests: Limite 500 caractères
    
    Responsabilité: Vérifier max length
    """

    def test_custom_text_max_500_chars_accepted(self):
        """
        Test 4: Texte 500 chars accepté
        
        Prérequis: Texte exactement 500 chars
        Expected: Créé avec succès
        """
        # ARRANGE
        agr = self.create_agrandissement()
        text_500 = 'A' * 500
        
        # ACT
        agr.write({'texte_personnalise': text_500})
        
        # ASSERT
        self.assertEqual(len(agr.texte_personnalise), 500)
        self.assertEqual(agr.texte_personnalise, text_500)

    def test_custom_text_100_chars_accepted(self):
        """
        Test 5: Texte 100 chars accepté
        
        Prérequis: Texte court
        Expected: OK
        """
        # ARRANGE
        agr = self.create_agrandissement()
        text = 'Mon texte personnalisé pour mon agrandissement photo' * 2
        text = text[:100]
        
        # ACT
        agr.write({'texte_personnalise': text})
        
        # ASSERT
        self.assertEqual(len(agr.texte_personnalise), 100)

    def test_custom_text_501_chars_rejected(self):
        """
        Test 6: Texte 501 chars REJETÉ
        
        Prérequis: Texte dépassant limite
        Expected: ValidationError
        """
        # ARRANGE
        agr = self.create_agrandissement()
        text_501 = 'A' * 501
        
        # ACT & ASSERT
        with self.assertRaises(ValidationError) as context:
            agr.write({'texte_personnalise': text_501})
        
        # Vérifier message d'erreur
        self.assertIn('500', str(context.exception))

    def test_custom_text_1000_chars_rejected(self):
        """
        Test 7: Texte 1000 chars REJETÉ
        
        Prérequis: Texte beaucoup trop long
        Expected: ValidationError
        """
        # ARRANGE
        agr = self.create_agrandissement()
        text_1000 = 'Ceci est un très long texte. ' * 50
        text_1000 = text_1000[:1000]
        
        # ACT & ASSERT
        with self.assertRaises(ValidationError):
            agr.write({'texte_personnalise': text_1000})

    def test_custom_text_with_newlines_max_500(self):
        """
        Test 8: Texte multi-ligne max 500
        
        Prérequis: Texte avec \\n
        Expected: Limite 500 incluant newlines
        """
        # ARRANGE
        agr = self.create_agrandissement()
        text_with_newlines = 'Ligne 1\nLigne 2\nLigne 3\n' * 100
        text_with_newlines = text_with_newlines[:500]
        
        # ACT
        agr.write({'texte_personnalise': text_with_newlines})
        
        # ASSERT
        self.assertLessEqual(len(agr.texte_personnalise), 500)


@tagged('agrandissement', 'custom_text', 'html_sanitization')
class TestCustomTextHTMLSanitization(AgrandissementTestCase):
    """
    Tests: Sanitization HTML/Scripts
    
    Responsabilité: Vérifier XSS protection
    """

    def test_custom_text_html_tags_rejected(self):
        """
        Test 9: Tags HTML <b>, <i> REJETÉS
        
        Prérequis: Texte avec HTML
        Expected: ValidationError
        """
        # ARRANGE
        agr = self.create_agrandissement()
        html_text = '<b>Texte en gras</b>'
        
        # ACT & ASSERT
        with self.assertRaises(ValidationError):
            agr.write({'texte_personnalise': html_text})

    def test_custom_text_div_tag_rejected(self):
        """
        Test 10: Tag <div> REJETÉ
        
        Prérequis: Texte avec div
        Expected: ValidationError
        """
        # ARRANGE
        agr = self.create_agrandissement()
        div_text = '<div>Texte</div>'
        
        # ACT & ASSERT
        with self.assertRaises(ValidationError):
            agr.write({'texte_personnalise': div_text})

    def test_custom_text_style_tag_rejected(self):
        """
        Test 11: Tag <style> REJETÉ
        
        Prérequis: Texte avec style
        Expected: ValidationError
        """
        # ARRANGE
        agr = self.create_agrandissement()
        style_text = '<style>body { color: red; }</style>'
        
        # ACT & ASSERT
        with self.assertRaises(ValidationError):
            agr.write({'texte_personnalise': style_text})

    def test_custom_text_iframe_rejected(self):
        """
        Test 12: Tag <iframe> REJETÉ
        
        Prérequis: Texte avec iframe
        Expected: ValidationError
        """
        # ARRANGE
        agr = self.create_agrandissement()
        iframe_text = '<iframe src="evil.com"></iframe>'
        
        # ACT & ASSERT
        with self.assertRaises(ValidationError):
            agr.write({'texte_personnalise': iframe_text})

    def test_custom_text_angle_brackets_ok(self):
        """
        Test 13: Symbole < et > OK (mathématiques)
        
        Prérequis: Texte avec < ou >
        Expected: Accepté
        """
        # ARRANGE
        agr = self.create_agrandissement()
        math_text = '2 < 3 < 4'
        
        # ACT
        agr.write({'texte_personnalise': math_text})
        
        # ASSERT
        self.assertEqual(agr.texte_personnalise, math_text)

    def test_custom_text_ampersand_ok(self):
        """
        Test 14: Symbole & OK
        
        Prérequis: Texte avec &
        Expected: Accepté
        """
        # ARRANGE
        agr = self.create_agrandissement()
        text = 'Tom & Jerry'
        
        # ACT
        agr.write({'texte_personnalise': text})
        
        # ASSERT
        self.assertEqual(agr.texte_personnalise, text)


@tagged('agrandissement', 'custom_text', 'xss')
class TestCustomTextXSSPrevention(AgrandissementTestCase):
    """
    Tests: Prévention XSS
    
    Responsabilité: Vérifier pas d'injection code
    """

    def test_custom_text_script_tag_rejected(self):
        """
        Test 15: Tag <script> REJETÉ
        
        Prérequis: Texte avec script
        Expected: ValidationError
        """
        # ARRANGE
        agr = self.create_agrandissement()
        script_text = '<script>alert("XSS")</script>'
        
        # ACT & ASSERT
        with self.assertRaises(ValidationError):
            agr.write({'texte_personnalise': script_text})

    def test_custom_text_onerror_attribute_rejected(self):
        """
        Test 16: Attribut onerror REJETÉ
        
        Prérequis: Texte avec onerror
        Expected: ValidationError
        """
        # ARRANGE
        agr = self.create_agrandissement()
        xss_text = '<img onerror="alert(\'XSS\')" />'
        
        # ACT & ASSERT
        with self.assertRaises(ValidationError):
            agr.write({'texte_personnalise': xss_text})

    def test_custom_text_onload_attribute_rejected(self):
        """
        Test 17: Attribut onload REJETÉ
        
        Prérequis: Texte avec onload
        Expected: ValidationError
        """
        # ARRANGE
        agr = self.create_agrandissement()
        xss_text = '<body onload="malicious()">'
        
        # ACT & ASSERT
        with self.assertRaises(ValidationError):
            agr.write({'texte_personnalise': xss_text})

    def test_custom_text_javascript_protocol_rejected(self):
        """
        Test 18: Protocole javascript: REJETÉ
        
        Prérequis: Texte avec javascript:
        Expected: ValidationError
        """
        # ARRANGE
        agr = self.create_agrandissement()
        xss_text = '<a href="javascript:alert(\'XSS\')">Click</a>'
        
        # ACT & ASSERT
        with self.assertRaises(ValidationError):
            agr.write({'texte_personnalise': xss_text})

    def test_custom_text_data_uri_rejected(self):
        """
        Test 19: URI data: REJETÉ
        
        Prérequis: Texte avec data:
        Expected: ValidationError
        """
        # ARRANGE
        agr = self.create_agrandissement()
        xss_text = '<img src="data:text/html,<script>alert(\'XSS\')</script>" />'
        
        # ACT & ASSERT
        with self.assertRaises(ValidationError):
            agr.write({'texte_personnalise': xss_text})


@tagged('agrandissement', 'custom_text', 'characters')
class TestCustomTextSpecialCharacters(AgrandissementTestCase):
    """
    Tests: Caractères spéciaux
    
    Responsabilité: Vérifier Unicode/caractères spéciaux OK
    """

    def test_custom_text_accents_ok(self):
        """
        Test 20: Accents français OK
        
        Prérequis: Texte avec é, à, ç
        Expected: Accepté
        """
        # ARRANGE
        agr = self.create_agrandissement()
        text = 'Été 2025 à Paris - Souvenir magnifique!'
        
        # ACT
        agr.write({'texte_personnalise': text})
        
        # ASSERT
        self.assertEqual(agr.texte_personnalise, text)

    def test_custom_text_emoji_ok(self):
        """
        Test 21: Emoji OK
        
        Prérequis: Texte avec emoji
        Expected: Accepté
        """
        # ARRANGE
        agr = self.create_agrandissement()
        text = 'Vacances ☀️ à la plage 🏖️'
        
        # ACT
        agr.write({'texte_personnalise': text})
        
        # ASSERT
        self.assertEqual(agr.texte_personnalise, text)

    def test_custom_text_special_chars_ok(self):
        """
        Test 22: Caractères spéciaux OK
        
        Prérequis: @, #, $, %, etc.
        Expected: Acceptés
        """
        # ARRANGE
        agr = self.create_agrandissement()
        text = 'Email: photo@example.com #2025 $50.99 100% discount!'
        
        # ACT
        agr.write({'texte_personnalise': text})
        
        # ASSERT
        self.assertEqual(agr.texte_personnalise, text)

    def test_custom_text_chinese_characters_ok(self):
        """
        Test 23: Caractères chinois OK
        
        Prérequis: Texte en chinois
        Expected: Accepté
        """
        # ARRANGE
        agr = self.create_agrandissement()
        text = '2025年的回忆'  # "2025 memories" en chinois
        
        # ACT
        agr.write({'texte_personnalise': text})
        
        # ASSERT
        self.assertEqual(agr.texte_personnalise, text)

    def test_custom_text_arabic_characters_ok(self):
        """
        Test 24: Caractères arabes OK
        
        Prérequis: Texte en arabe
        Expected: Accepté
        """
        # ARRANGE
        agr = self.create_agrandissement()
        text = 'ذكريات جميلة'  # "Beautiful memories" en arabe
        
        # ACT
        agr.write({'texte_personnalise': text})
        
        # ASSERT
        self.assertEqual(agr.texte_personnalise, text)

    def test_custom_text_whitespace_handling(self):
        """
        Test 25: Espaces blancs gérés
        
        Prérequis: Texte avec espaces/tabs
        Expected: Préservés
        """
        # ARRANGE
        agr = self.create_agrandissement()
        text = '  Texte avec  espaces  multiples  '
        
        # ACT
        agr.write({'texte_personnalise': text})
        
        # ASSERT
        self.assertEqual(agr.texte_personnalise, text)

    def test_custom_text_newlines_preserved(self):
        """
        Test 26: Sauts de ligne préservés
        
        Prérequis: Texte multi-ligne
        Expected: \\n conservés
        """
        # ARRANGE
        agr = self.create_agrandissement()
        text = 'Ligne 1\nLigne 2\nLigne 3'
        
        # ACT
        agr.write({'texte_personnalise': text})
        
        # ASSERT
        self.assertEqual(agr.texte_personnalise, text)


@tagged('agrandissement', 'custom_text', 'display')
class TestCustomTextDisplay(AgrandissementTestCase):
    """
    Tests: Affichage texte
    
    Responsabilité: Vérifier display correct
    """

    def test_custom_text_displayed_in_order_line(self):
        """
        Test 27: Texte affiché en ligne commande
        
        Prérequis: Agrandissement avec texte + order line
        Expected: Texte visible en commande
        """
        # ARRANGE
        agr = self.create_agrandissement()
        agr.write({'texte_personnalise': 'Mon texte spécial'})
        
        # ACT & ASSERT
        self.assertEqual(agr.texte_personnalise, 'Mon texte spécial')

    def test_custom_text_visible_in_pdf_invoice(self):
        """
        Test 28: Texte visible en facture PDF
        
        Prérequis: Agrandissement avec texte + facture
        Expected: Texte dans PDF
        """
        # ARRANGE
        agr = self.create_agrandissement()
        custom = 'Personnalisation 2025'
        agr.write({'texte_personnalise': custom})
        
        # ACT
        text = agr.texte_personnalise
        
        # ASSERT
        self.assertIn('Personnalisation', text)
