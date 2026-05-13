{
    'name': 'Quản lý Thư viện Portal',
    'version': '1.0',
    'summary': 'Module quản lý sách và cho phép khách mượn sách qua website',
    'category': 'Services',
    'author': 'My Company',
    'depends': ['base', 'web'], 
    'data': [
        'security/ir.model.access.csv',
        'views/templates.xml',
    ],
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}