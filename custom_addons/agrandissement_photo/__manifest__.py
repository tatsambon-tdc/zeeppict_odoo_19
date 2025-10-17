{
    'name': 'Agrandissement Photo E-commerce',
    'version': '19.0.1.0.0',
    'summary': "E-commerce pour agrandissements photos personnalisés",
    'description': """
Module e-commerce pour la vente d'agrandissements photos personnalisés.
Permet aux clients de :
- Parcourir le catalogue de designs
- Configurer leur agrandissement (dimension, support, texte personnalisé)
- Ajouter au panier et commander
- Suivre leur commande
    """,
    'author': 'TATSAMBON',
    'category': 'Website/Website',
    'depends': [
        'base', 
        'mail', 
        'sale', 
        'website', 
        'website_sale', 
        'product',
        'stock',
        'payment'
    ],
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'data/base_data.xml',
        'views/photo_category_views.xml',
        'views/photo_design_views.xml',
        'views/photo_dimension_views.xml',
        'views/photo_support_views.xml',
        'views/photo_prix_views.xml',
        'views/photo_agrandissement_views.xml',
        'views/photo_agrandissement_image_views.xml',
        'views/sale_order_views.xml',
        'views/product_template_views.xml',
        'views/website_agrandissement_templates.xml',
        'views/portal_creations_templates.xml',
        'views/limited_user_assignment_views.xml',

        'data/demo_data.xml',
    ],
    'assets': {
        'web.assets_frontend': [
            'agrandissement_photo/static/src/css/website_agrandissement.css',
            'agrandissement_photo/static/src/js/website_agrandissement.js',
        ],
        'web.assets_backend': [
        ],
    },
    'post_init_hook': 'post_init_check_dependencies',
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',
} 