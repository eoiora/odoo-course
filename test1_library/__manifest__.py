{
    'name': 'Test1 Library',
    'version': '19.0.1.0.0',
    'summary': 'Облік книжок — навчальний модуль',
    'author': 'Ora',
    'category': 'Tutorials',
    'license': 'LGPL-3',
    'depends': ['base'],
    'data': [
        'security/ir.model.access.csv',
        'views/library_book_views.xml',
    ],
    'application': True,
    'installable': True,
}