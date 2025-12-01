from unittest import TestCase

from farmlands.models import Farmland, Node, Sensor, SensorType, Loin


class TestAccounts(TestCase):

    def setUp(self):
        self.farmland = Farmland.objects.create(code='Valdeojo',
                                                name='Valdeojo',
                                                frequency=20,
                                                cold_hour_threshold=15.0)

        self.node = Node.objects.create(farmland=self.farmland,
                                        code='999',
                                        name='Nodo')

        self.sensortypes = [
            SensorType.objects.create(farmland=self.farmland,
                                      sensor_type='temperature',
                                      name='Temperatura',
                                      units='ºC')
        ]

        self.sensors = [
            Sensor.objects.create(node=self.node,
                                  code='temperature',
                                  sensor_type=self.sensortypes[0]),
        ]

        self.loin = Loin.objects.create(name='test',
                                        width=9.3,
                                        heigth=8.5,
                                        depth=15.0)

    def test_farmland_str(self):
        assert str(self.farmland) == self.farmland.code

    def test_node_str(self):
        assert str(self.node) == '{} ({})'.format(self.node.code,
                                                  self.node.farmland.code)

    def test_sensortype_str(self):
        assert str(self.sensortypes[0]
                   ) == self.sensortypes[0].get_sensor_type_display()

    def test_sensor_str(self):
        assert str(self.sensors[0]) == '{} ({})'.format(
            self.sensors[0].sensor_type, self.sensors[0].node)

    def test_loin_str(self):
        assert str(self.loin) == self.loin.name
