# -*- coding: utf-8 -*-

{
    'name': 'Khối lượng tinh trên lô hàng',
    'version': '19.0.1.0.0',
    'summary': 'Theo dõi khối lượng tinh trên lô/serial',
    'category': 'Supply Chain/Inventory',
    'author': 'Trần Nhật Quang',
    'license': 'LGPL-3',
    'depends': ['stock'],
    'data': [
        'security/security.xml',
        'views/stock_lot_views.xml',
    ],
    'installable': True,
    'application': False,
}
