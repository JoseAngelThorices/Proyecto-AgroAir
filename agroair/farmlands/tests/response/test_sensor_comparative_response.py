from django.utils.translation import ugettext_lazy as _

dict_response = {
    'measures': [{
        'name':
        'Tomate (126) - Sensor: Humedad en suelo (humidity_0)',
        'code':
        'humidity',
        'unit':
        '%',
        'showChart':
        True,
        'showTable':
        True,
        'color':
        '',
        'format': {},
        'series': [{
            'name':
            'humidity_0 {} {}'.format(_('Range'), 1),
            'data': [{
                'name': 1540728000,
                'value': [0, 70.63]
            }, {
                'name': 1540729200,
                'value': [1, 70.7]
            }, {
                'name': 1540730400,
                'value': [2, 70.61]
            }, {
                'name': 1540731600,
                'value': [3, 70.77]
            }],
            'thresholds': [None, None],
            'chart_type':
            'line'
        }, {
            'name':
            'humidity_0 {} {}'.format(_('Range'), 2),
            'data': [{
                'name': 1540731600,
                'value': [0, 70.77]
            }, {
                'name': 1540732800,
                'value': [1, 70.57]
            }, {
                'name': 1540734000,
                'value': [2, 70.76]
            }, {
                'name': 1540735200,
                'value': [3, 70.44]
            }],
            'thresholds': [None, None],
            'chart_type':
            'line'
        }]
    }, {
        'name':
        'Tomate (126) - Sensor: Humedad en suelo (humidity_1)',
        'code':
        'humidity',
        'unit':
        '%',
        'showChart':
        True,
        'showTable':
        True,
        'color':
        '',
        'format': {},
        'series': [{
            'name':
            'humidity_1 {} {}'.format(_('Range'), 1),
            'data': [{
                'name': 1540728000,
                'value': [0, 74.25]
            }, {
                'name': 1540729200,
                'value': [1, 74.28]
            }, {
                'name': 1540730400,
                'value': [2, 74.31]
            }, {
                'name': 1540731600,
                'value': [3, 74.38]
            }],
            'thresholds': [None, None],
            'chart_type':
            'line'
        }, {
            'name':
            'humidity_1 {} {}'.format(_('Range'), 2),
            'data': [{
                'name': 1540731600,
                'value': [0, 74.38]
            }, {
                'name': 1540732800,
                'value': [1, 74.45]
            }, {
                'name': 1540734000,
                'value': [2, 74.43]
            }, {
                'name': 1540735200,
                'value': [3, 74.43]
            }],
            'thresholds': [None, None],
            'chart_type':
            'line'
        }]
    }]
}
