import json
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils.translation import ugettext_lazy as _
from farmlands.models import Farmland, Node, Sensor, SensorType
from farmlands.tests.mock import (
    test_kpi_cold_data, test_kpi_et_data_1h_irradiance,
    test_kpi_et_data_1h_temp, test_kpi_precipitation_data,
    test_kpis_map_data_a_today, test_kpis_map_data_a_yesterday,
    test_kpis_map_data_b_today, test_sensor_comparative_data,
    test_sensor_data_view_data, test_sensor_data_view_salt_data)
from farmlands.tests.response import (test_kpis_map_response,
                                      test_sensor_comparative_response,
                                      test_sensor_data_view_ok_response,
                                      test_sensor_data_view_salt_response)
from farmlands.types import Col
from rest_framework import status

user = {
    'username': 'user',
    'password': 'pass',
    'email': 'user@test.com',
    'is_active': True
}


class TestListFarmlandsView(TestCase):

    def setUp(self):
        """
        Create 1 Farmland and several nodes
        """
        self.farmland = Farmland.objects.create(code='Valdeojo',
                                                frequency=20,
                                                cold_hour_threshold=7.0)

        self.nodes = [
            Node.objects.create(farmland=self.farmland,
                                code='034',
                                name='Sandía'),
            Node.objects.create(farmland=self.farmland,
                                code='126',
                                name='Tomate'),
            Node.objects.create(farmland=self.farmland,
                                code='16A',
                                name='Estación Agroclimática',
                                weather_station=True),
            Node.objects.create(farmland=self.farmland,
                                code='999',
                                name='Inactive Node',
                                active=False),
        ]

    def test_list_farmlands_no_auth(self):
        response = self.client.get(reverse('api:farmlands:farmlands'))
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_list_farmlands_ok(self):
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        response = self.client.get(reverse('api:farmlands:farmlands'))
        assert response.status_code == status.HTTP_200_OK

    def test_list_farmlands_list_no_farmlands(self):
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        response = self.client.get(reverse('api:farmlands:farmlands'))
        assert response.status_code == status.HTTP_200_OK

        assert len(response.data) == 0

    def test_list_farmlands_list_user(self):
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        self.farmland.users.set([db_user])
        self.farmland.save()

        response = self.client.get(reverse('api:farmlands:farmlands'))
        assert response.status_code == status.HTTP_200_OK

        assert len(response.data) == 1
        assert response.data[0]['code'] == 'Valdeojo'
        assert response.data[0]['node_count'] == 3
        assert response.data[0]['frequency'] == 20


class TestFarmlandView(TestCase):

    def setUp(self):
        """
        Create 1 Farmland
        """
        self.farmland = Farmland.objects.create(code='Valdeojo',
                                                name='Valdeojo',
                                                frequency=10,
                                                cold_hour_threshold=7.0)

    def test_farmland_view_no_auth(self):
        response = self.client.get(
            reverse('api:farmlands:farmland-info', kwargs={'name':
                                                           'Valdeojo'}))
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_farmland_view_unauth_farmland(self):
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        response = self.client.get(
            reverse('api:farmlands:farmland-info', kwargs={'name':
                                                           'Valdeojo'}))
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_farmland_view_ok(self):
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        self.farmland.users.set([db_user])
        self.farmland.save()

        response = self.client.get(
            reverse('api:farmlands:farmland-info', kwargs={'name':
                                                           'Valdeojo'}))
        assert response.status_code == status.HTTP_200_OK

    def test_farmland_view_data(self):
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        self.farmland.users.set([db_user])

        response = self.client.get(
            reverse('api:farmlands:farmland-info', kwargs={'name':
                                                           'Valdeojo'}))
        assert response.status_code == status.HTTP_200_OK

        assert response.data['code'] == 'Valdeojo'

    def test_farmland_non_existent(self):
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        self.farmland.users.set([db_user])

        response = self.client.get(
            reverse('api:farmlands:farmland-info', kwargs={'name':
                                                           'Invented'}))
        assert response.status_code == status.HTTP_403_FORBIDDEN


class TestListNodesView(TestCase):

    def setUp(self):
        """
        Create 1 Farmland several nodes
        """
        self.farmland = Farmland.objects.create(code='Valdeojo',
                                                name='Valdeojo',
                                                frequency=10,
                                                cold_hour_threshold=7.0)

        self.nodes = [
            Node.objects.create(farmland=self.farmland,
                                code='034',
                                name='Sandía'),
            Node.objects.create(farmland=self.farmland,
                                code='126',
                                name='Tomate'),
            Node.objects.create(farmland=self.farmland,
                                code='16A',
                                name='Estación Agroclimática',
                                weather_station=True),
            Node.objects.create(farmland=self.farmland,
                                code='999',
                                name='Inactive Node',
                                active=False),
        ]

    def test_list_nodes_view_no_auth(self):
        response = self.client.get(
            reverse('api:farmlands:farmland-nodes',
                    kwargs={'name': 'Valdeojo'}))
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_list_nodes_view_unauth_farmland(self):
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        response = self.client.get(
            reverse('api:farmlands:farmland-nodes',
                    kwargs={'name': 'Valdeojo'}))
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_list_nodes_view_ok(self):
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        self.farmland.users.set([db_user])
        self.farmland.save()

        response = self.client.get(
            reverse('api:farmlands:farmland-nodes',
                    kwargs={'name': 'Valdeojo'}))
        assert response.status_code == status.HTTP_200_OK

    def test_list_nodes_view_data(self):
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        self.farmland.users.set([db_user])

        response = self.client.get(
            reverse('api:farmlands:farmland-nodes',
                    kwargs={'name': 'Valdeojo'}))
        assert response.status_code == status.HTTP_200_OK

        assert len(response.data) == 3

        assert response.data[0]['name'] == 'Sandía (034)'
        assert response.data[1]['name'] == 'Tomate (126)'
        assert response.data[2]['name'] == 'Estación Agroclimática (16A)'


class TestNodeView(TestCase):

    def setUp(self):
        """
        Create 1 Farmland several nodes
        """
        self.farmland = Farmland.objects.create(code='Valdeojo',
                                                name='Valdeojo',
                                                frequency=10,
                                                cold_hour_threshold=7.0)

        self.nodes = [
            Node.objects.create(farmland=self.farmland,
                                code='034',
                                name='Sandía'),
            Node.objects.create(farmland=self.farmland,
                                code='126',
                                name='Tomate'),
            Node.objects.create(farmland=self.farmland,
                                code='16A',
                                name='Estación Agroclimática',
                                weather_station=True),
        ]

    def test_node_view_no_auth(self):
        response = self.client.get(
            reverse('api:farmlands:farmland-node-info',
                    kwargs={
                        'name': 'Valdeojo',
                        'node_id': '034'
                    }))
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_node_view_unauth_farmland(self):
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        response = self.client.get(
            reverse('api:farmlands:farmland-node-info',
                    kwargs={
                        'name': 'Valdeojo',
                        'node_id': '034'
                    }))
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_node_view_ok(self):
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        self.farmland.users.set([db_user])
        self.farmland.save()

        response = self.client.get(
            reverse('api:farmlands:farmland-node-info',
                    kwargs={
                        'name': 'Valdeojo',
                        'node_id': '034'
                    }))
        assert response.status_code == status.HTTP_200_OK

    def test_node_view_data(self):
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        self.farmland.users.set([db_user])

        response = self.client.get(
            reverse('api:farmlands:farmland-node-info',
                    kwargs={
                        'name': 'Valdeojo',
                        'node_id': '034'
                    }))
        assert response.status_code == status.HTTP_200_OK

        assert response.data['name'] == 'Sandía (034)'
        assert response.data['code'] == '034'

    def test_no_exist_node_view(self):
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        self.farmland.users.set([db_user])

        response = self.client.get(
            reverse('api:farmlands:farmland-node-info',
                    kwargs={
                        'name': 'Valdeojo',
                        'node_id': '999'
                    }))
        assert response.status_code == status.HTTP_404_NOT_FOUND


class TestListSensorsView(TestCase):

    def setUp(self):
        """
        Create 1 Farmland, 1 node and several sensors in it
        """
        self.farmland = Farmland.objects.create(code='Valdeojo',
                                                name='Valdeojo',
                                                frequency=10,
                                                cold_hour_threshold=7.0)

        self.node = Node.objects.create(farmland=self.farmland,
                                        code='141',
                                        name='Pimiento')

        self.sensortypes = [
            SensorType.objects.create(farmland=self.farmland,
                                      sensor_type='humidity',
                                      name='Humedad en suelo',
                                      units='%'),
            SensorType.objects.create(farmland=self.farmland,
                                      sensor_type='temperature',
                                      name='Temperatura',
                                      units='ºC')
        ]

        self.sensors = [
            Sensor.objects.create(node=self.node,
                                  code='humidity_0',
                                  sensor_type=self.sensortypes[0]),
            Sensor.objects.create(node=self.node,
                                  code='temperature',
                                  sensor_type=self.sensortypes[1]),
        ]

    def test_list_sensors_no_auth(self):
        response = self.client.get(
            reverse('api:farmlands:farmland-node-sensors',
                    kwargs={
                        'name': 'Valdeojo',
                        'node_id': '141'
                    }))
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_list_sensors_unauth_farmland(self):
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        response = self.client.get(
            reverse('api:farmlands:farmland-node-sensors',
                    kwargs={
                        'name': 'Valdeojo',
                        'node_id': '141'
                    }))
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_list_sensors_ok(self):
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        self.farmland.users.set([db_user])
        self.farmland.save()

        response = self.client.get(
            reverse('api:farmlands:farmland-node-sensors',
                    kwargs={
                        'name': 'Valdeojo',
                        'node_id': '141'
                    }))
        assert response.status_code == status.HTTP_200_OK

    def test_list_sensors_data(self):
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        self.farmland.users.set([db_user])

        response = self.client.get(
            reverse('api:farmlands:farmland-node-sensors',
                    kwargs={
                        'name': 'Valdeojo',
                        'node_id': '141'
                    }))
        assert response.status_code == status.HTTP_200_OK

        assert len(response.data) == 2

    def test_no_exist_list_sensors(self):
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        self.farmland.users.set([db_user])

        response = self.client.get(
            reverse('api:farmlands:farmland-node-sensors',
                    kwargs={
                        'name': 'Valdeojo',
                        'node_id': '999'
                    }))
        assert response.status_code == status.HTTP_404_NOT_FOUND


class TestSensorView(TestCase):

    def setUp(self):
        """
        Create 1 Farmland, 1 node and several sensors in it
        """
        self.farmland = Farmland.objects.create(code='Valdeojo',
                                                name='Valdeojo',
                                                frequency=10,
                                                cold_hour_threshold=7.0)

        self.node = Node.objects.create(farmland=self.farmland,
                                        code='141',
                                        name='Pimiento')

        self.sensortypes = [
            SensorType.objects.create(farmland=self.farmland,
                                      sensor_type='humidity',
                                      name='Humedad en suelo',
                                      units='%'),
            SensorType.objects.create(farmland=self.farmland,
                                      sensor_type='temperature',
                                      name='Temperatura',
                                      units='ºC')
        ]

        self.sensors = [
            Sensor.objects.create(node=self.node,
                                  code='humidity_0',
                                  sensor_type=self.sensortypes[0]),
            Sensor.objects.create(node=self.node,
                                  code='temperature',
                                  sensor_type=self.sensortypes[1]),
        ]

    def test_sensor_view_no_auth(self):
        response = self.client.get(
            reverse('api:farmlands:farmland-node-sensor-info',
                    kwargs={
                        'name': 'Valdeojo',
                        'node_id': '141',
                        'sensor_id': self.sensors[0].id
                    }))
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_sensor_view_unauth_farmland(self):
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        response = self.client.get(
            reverse('api:farmlands:farmland-node-sensor-info',
                    kwargs={
                        'name': 'Valdeojo',
                        'node_id': '141',
                        'sensor_id': self.sensors[0].id
                    }))
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_sensor_view_ok(self):
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        self.farmland.users.set([db_user])
        self.farmland.save()

        response = self.client.get(
            reverse('api:farmlands:farmland-node-sensor-info',
                    kwargs={
                        'name': 'Valdeojo',
                        'node_id': '141',
                        'sensor_id': self.sensors[0].id
                    }))
        assert response.status_code == status.HTTP_200_OK

    def test_sensor_view_data(self):
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        self.farmland.users.set([db_user])

        response = self.client.get(
            reverse('api:farmlands:farmland-node-sensor-info',
                    kwargs={
                        'name': 'Valdeojo',
                        'node_id': '141',
                        'sensor_id': self.sensors[0].id
                    }))
        assert response.status_code == status.HTTP_200_OK

        assert response.data['code'] == 'humidity_0'

    def test_sensor_view_no_node(self):
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        self.farmland.users.set([db_user])

        response = self.client.get(
            reverse('api:farmlands:farmland-node-sensor-info',
                    kwargs={
                        'name': 'Valdeojo',
                        'node_id': '999',
                        'sensor_id': self.sensors[0].id
                    }))
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_sensor_view_no_sensor(self):
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        self.farmland.users.set([db_user])

        response = self.client.get(
            reverse('api:farmlands:farmland-node-sensor-info',
                    kwargs={
                        'name': 'Valdeojo',
                        'node_id': '141',
                        'sensor_id': 999
                    }))
        assert response.status_code == status.HTTP_404_NOT_FOUND


class TestSensorDataView(TestCase):

    def setUp(self):
        """
        Create 1 Farmland, 2 nodes and several sensors
        """
        self.farmland = Farmland.objects.create(code='Valdeojo',
                                                name='Valdeojo',
                                                frequency=10,
                                                cold_hour_threshold=7.0)

        self.nodes = [
            Node.objects.create(farmland=self.farmland,
                                code='141',
                                name='Pimiento'),
            Node.objects.create(farmland=self.farmland,
                                code='034',
                                name='Sandía'),
            Node.objects.create(farmland=self.farmland,
                                code='155',
                                name='Calabaza')
        ]

        self.sensortypes = [
            SensorType.objects.create(farmland=self.farmland,
                                      sensor_type='humidity',
                                      name='Humedad en suelo',
                                      units='%'),
            SensorType.objects.create(farmland=self.farmland,
                                      sensor_type='temperature',
                                      name='Temperatura',
                                      units='ºC'),
            SensorType.objects.create(farmland=self.farmland,
                                      sensor_type='salt',
                                      name='Concentración de sales',
                                      units='mg/l')
        ]

        self.sensors = [
            Sensor.objects.create(node=self.nodes[0],
                                  code='humidity_0',
                                  sensor_type=self.sensortypes[0]),
            Sensor.objects.create(node=self.nodes[0],
                                  code='temperature',
                                  sensor_type=self.sensortypes[1]),
            Sensor.objects.create(node=self.nodes[1],
                                  code='humidity_0',
                                  sensor_type=self.sensortypes[0]),
            Sensor.objects.create(node=self.nodes[2],
                                  code='salt',
                                  sensor_type=self.sensortypes[2])
        ]

    def test_sensor_data_view_no_auth(self):
        response = self.client.post(
            reverse('api:farmlands:farmland-sensors-data',
                    kwargs={'name': 'Valdeojo'}))
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_sensor_data_view_unauth_farmland(self):
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        response = self.client.post(
            reverse('api:farmlands:farmland-sensors-data',
                    kwargs={'name': 'Valdeojo'}))
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_sensor_data_view_no_get_allowed(self):
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        self.farmland.users.set([db_user])

        response = self.client.get(
            reverse('api:farmlands:farmland-sensors-data',
                    kwargs={'name': 'Valdeojo'}))
        assert response.status_code == status.HTTP_405_METHOD_NOT_ALLOWED

    def test_sensor_data_view_no_post_nodes(self):
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        self.farmland.users.set([db_user])

        response = self.client.post(
            reverse('api:farmlands:farmland-sensors-data',
                    kwargs={'name': 'Valdeojo'}))
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_sensor_data_view_wrong_from_date(self):
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        self.farmland.users.set([db_user])

        nodes = {
            'nodes': [{
                'id': '034',
                'sensors': [self.sensors[0].id, self.sensors[1].id],
                'from_date': 1529409600,
                'to_date': 1529438400
            }, {
                'id': '141',
                'sensors': [self.sensors[0].id, self.sensors[1].id],
                'from_date': 1529409612,
                'to_date': 1529438400
            }]
        }

        response = self.client.post(
            reverse('api:farmlands:farmland-sensors-data',
                    kwargs={'name': 'Valdeojo'}),
            json.dumps(nodes),
            content_type='application/json')
        assert response.status_code == status.HTTP_412_PRECONDITION_FAILED
        assert response.data['error'] == _(
            'All date interval should be the same (from_date, to_date)')

    def test_sensor_data_view_wrong_to_date(self):
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        self.farmland.users.set([db_user])

        nodes = {
            'nodes': [{
                'id': '034',
                'sensors': [self.sensors[2].id],
                'from_date': 1529409600,
                'to_date': 1529438400
            }, {
                'id': '141',
                'sensors': [self.sensors[0].id, self.sensors[1].id],
                'from_date': 1529409600,
                'to_date': 1529438499
            }]
        }

        response = self.client.post(
            reverse('api:farmlands:farmland-sensors-data',
                    kwargs={'name': 'Valdeojo'}),
            json.dumps(nodes),
            content_type='application/json')
        assert response.status_code == status.HTTP_412_PRECONDITION_FAILED
        assert response.data['error'] == _(
            'All date interval should be the same (from_date, to_date)')

    @patch('botocore.client.BaseClient._make_api_call')
    def test_sensor_data_view_ok(self, mock_dynamo_call):
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        self.farmland.users.set([db_user])

        mock_dynamo_call.side_effect = [{
            'Count':
            12,
            'Items':
            test_sensor_data_view_data.items_0
        }, {
            'Count':
            12,
            'Items':
            test_sensor_data_view_data.items_1
        }]

        nodes = {
            'nodes': [{
                'id': '034',
                'sensors': [self.sensors[2].id],
                'from_date': 1540508400,
                'to_date': 1540515600
            }, {
                'id': '141',
                'sensors': [self.sensors[0].id, self.sensors[1].id],
                'from_date': 1540508400,
                'to_date': 1540515600
            }]
        }

        response = self.client.post(
            reverse('api:farmlands:farmland-sensors-data',
                    kwargs={'name': 'Valdeojo'}),
            json.dumps(nodes),
            content_type='application/json')

        assert response.data == test_sensor_data_view_ok_response.dict_response


class TestSensorDataViewException(TestCase):

    def setUp(self):
        """
        Create 1 Farmland, 2 nodes and several sensors
        """
        self.farmland = Farmland.objects.create(code='Valdeojo',
                                                name='Valdeojo',
                                                frequency=10,
                                                cold_hour_threshold=7.0)

        self.nodes = [
            Node.objects.create(farmland=self.farmland,
                                code='141',
                                name='Pimiento'),
            Node.objects.create(farmland=self.farmland,
                                code='034',
                                name='Sandía'),
        ]

        self.sensortypes = [
            SensorType.objects.create(farmland=self.farmland,
                                      sensor_type='humidity',
                                      name='Humedad en suelo',
                                      units='%'),
            SensorType.objects.create(farmland=self.farmland,
                                      sensor_type='temperature',
                                      name='Temperatura',
                                      units='ºC')
        ]

        self.sensors = [
            Sensor.objects.create(node=self.nodes[0],
                                  code='humidity_0',
                                  sensor_type=self.sensortypes[0]),
            Sensor.objects.create(node=self.nodes[0],
                                  code='temperature',
                                  sensor_type=self.sensortypes[1]),
        ]

    @patch('botocore.client.BaseClient._make_api_call')
    def test_sensor_data_view_exception(self, mock_dynamo_call):
        """
        Exception in calling
        :param mock_dynamo_call:
        :return:
        """
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        self.farmland.users.set([db_user])

        mock_dynamo_call.return_value = Exception()

        nodes = {
            'nodes': [{
                'id': '034',
                'sensors': [self.sensors[0].id, self.sensors[1].id],
                'from_date': 1529409600,
                'to_date': 1529438400
            }, {
                'id': '141',
                'sensors': [self.sensors[0].id, self.sensors[1].id],
                'from_date': 1529409600,
                'to_date': 1529438400
            }]
        }

        response = self.client.post(
            reverse('api:farmlands:farmland-sensors-data',
                    kwargs={'name': 'Valdeojo'}),
            json.dumps(nodes),
            content_type='application/json')

        assert response.status_code == status.HTTP_200_OK
        assert response.data == {'measures': []}


class TestSensorDataSaltView(TestCase):

    def setUp(self):
        """
        Create 1 Farmland, 2 nodes and several sensors
        """
        self.farmland = Farmland.objects.create(code='Valdeojo',
                                                name='Valdeojo',
                                                frequency=20,
                                                cold_hour_threshold=7.0)

        self.nodes = [
            Node.objects.create(farmland=self.farmland,
                                code='155',
                                name='Calabaza')
        ]

        self.sensortypes = [
            SensorType.objects.create(farmland=self.farmland,
                                      sensor_type='salt',
                                      name='Concentración de sales',
                                      units='mg/l'),
            SensorType.objects.create(farmland=self.farmland,
                                      sensor_type='conductivity',
                                      name='Conductividad Eléctrica',
                                      units='S/m')
        ]

        self.sensors = [
            Sensor.objects.create(node=self.nodes[0],
                                  code='salt',
                                  sensor_type=self.sensortypes[0],
                                  is_real=False),
            Sensor.objects.create(node=self.nodes[0],
                                  code='conductivity',
                                  sensor_type=self.sensortypes[1],
                                  is_real=True)
        ]

    @patch('botocore.client.BaseClient._make_api_call')
    def test_sensor_data_view_salt(self, mock_dynamo_call):
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        self.farmland.users.set([db_user])

        mock_dynamo_call.return_value = {
            'Count': 9,
            'Items': test_sensor_data_view_salt_data.items
        }

        nodes = {
            'nodes': [{
                'id': '155',
                'sensors': [self.sensors[0].id],  # salt
                'from_date': 1540720800,
                'to_date': 1540728000
            }]
        }

        response = self.client.post(
            reverse('api:farmlands:farmland-sensors-data',
                    kwargs={'name': 'Valdeojo'}),
            json.dumps(nodes),
            content_type='application/json')

        assert response.data == test_sensor_data_view_salt_response.dict_response


class TestSensorComparativeView(TestCase):

    def setUp(self):
        """
        Create 1 Farmland, 1 nodes and several sensors
        """
        self.farmland = Farmland.objects.create(code='Valdeojo',
                                                name='Valdeojo',
                                                frequency=20,
                                                cold_hour_threshold=7.0)

        self.node = Node.objects.create(farmland=self.farmland,
                                        code='126',
                                        name='Tomate')

        self.sensortypes = [
            SensorType.objects.create(farmland=self.farmland,
                                      sensor_type='humidity',
                                      name='Humedad en suelo',
                                      units='%')
        ]

        self.sensors = [
            Sensor.objects.create(node=self.node,
                                  code='humidity_0',
                                  sensor_type=self.sensortypes[0]),
            Sensor.objects.create(node=self.node,
                                  code='humidity_1',
                                  sensor_type=self.sensortypes[0])
        ]

    def test_sensor_comparative_view_no_auth(self):
        response = self.client.post(
            reverse('api:farmlands:farmland-sensor-comparative',
                    kwargs={'name': 'Valdeojo'}))
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_sensor_comparative_view_unauth_farmland(self):
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        response = self.client.post(
            reverse('api:farmlands:farmland-sensor-comparative',
                    kwargs={'name': 'Valdeojo'}))
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_sensor_comparative_view_no_get_allowed(self):
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        self.farmland.users.set([db_user])

        response = self.client.get(
            reverse('api:farmlands:farmland-sensor-comparative',
                    kwargs={'name': 'Valdeojo'}))
        assert response.status_code == status.HTTP_405_METHOD_NOT_ALLOWED

    def test_sensor_comparative_view_date_diff_ko(self):
        """
        De diff between the two dates must be the same (i.e. 1 day, 1h, 30 mins...)
        :return:
        """
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        self.farmland.users.set([db_user])

        nodes = {
            'nodes': [{
                'id': '126',
                'sensors': [self.sensors[0].id, self.sensors[1].id],
                'from_date': 1540728000,
                'to_date': 1540731600
            }, {
                'id': '126',
                'sensors': [self.sensors[0].id, self.sensors[1].id],
                'from_date': 1540731600,
                'to_date': 1540735400
            }]
        }

        response = self.client.post(reverse(
            'api:farmlands:farmland-sensor-comparative',
            kwargs={'name': 'Valdeojo'}),
                                    json.dumps(nodes),
                                    content_type='application/json')
        assert response.status_code == status.HTTP_412_PRECONDITION_FAILED
        assert response.data['error'] == _(
            'All date interval should have the same length')

    @patch('botocore.client.BaseClient._make_api_call')
    def test_sensor_comparative_view_ok(self, mock_dynamo_call):
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        self.farmland.users.set([db_user])

        mock_dynamo_call.side_effect = [
            {
                'Count': 4,
                'Items': test_sensor_comparative_data.items_0
            },
            {
                'Count': 4,
                'Items': test_sensor_comparative_data.items_1
            },
        ]

        nodes = {
            'nodes': [{
                'id': '126',
                'sensors': [self.sensors[0].id, self.sensors[1].id],
                'from_date': 1540728000,
                'to_date': 1540731600
            }, {
                'id': '126',
                'sensors': [self.sensors[0].id, self.sensors[1].id],
                'from_date': 1540731600,
                'to_date': 1540735200
            }]
        }

        response = self.client.post(reverse(
            'api:farmlands:farmland-sensor-comparative',
            kwargs={'name': 'Valdeojo'}),
                                    json.dumps(nodes),
                                    content_type='application/json')
        assert response.data == test_sensor_comparative_response.dict_response

    def test_sensor_comparative_view_nodes_ko(self):
        """
        Test only 1 node per calling (126 <> 199)
        :return:
        """
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        self.farmland.users.set([db_user])

        nodes = {
            'nodes': [{
                'id': '126',
                'sensors': [self.sensors[0].id, self.sensors[1].id],
                'from_date': 1540728000,
                'to_date': 1540731600
            }, {
                'id': '999',
                'sensors': [self.sensors[0].id, self.sensors[1].id],
                'from_date': 1540731600,
                'to_date': 1540735200
            }]
        }

        response = self.client.post(reverse(
            'api:farmlands:farmland-sensor-comparative',
            kwargs={'name': 'Valdeojo'}),
                                    json.dumps(nodes),
                                    content_type='application/json')
        assert response.status_code == status.HTTP_412_PRECONDITION_FAILED
        assert response.data['error'] == _(
            'Only 1 node per comparative calling')

    def test_sensor_comparative_view_sensors_ko(self):
        """
        Test all sensor groups [1, 2] <> [3, 4]
        :return:
        """
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        self.farmland.users.set([db_user])

        nodes = {
            'nodes': [{
                'id': '126',
                'sensors': [1, 2],
                'from_date': 1540728000,
                'to_date': 1540731600
            }, {
                'id': '126',
                'sensors': [3, 4],
                'from_date': 1540731600,
                'to_date': 1540735200
            }]
        }

        response = self.client.post(reverse(
            'api:farmlands:farmland-sensor-comparative',
            kwargs={'name': 'Valdeojo'}),
                                    json.dumps(nodes),
                                    content_type='application/json')
        assert response.status_code == status.HTTP_412_PRECONDITION_FAILED
        assert response.data['error'] == _(
            'There should be the same sensors in each date range / node')


class TestSensorComparativeViewException(TestCase):

    def setUp(self):
        """
        Create 1 Farmland, 1 nodes and several sensors
        """
        self.farmland = Farmland.objects.create(code='Valdeojo',
                                                name='Valdeojo',
                                                frequency=20,
                                                cold_hour_threshold=7.0)

        self.node = Node.objects.create(farmland=self.farmland,
                                        code='126',
                                        name='Tomate')

        self.sensortypes = [
            SensorType.objects.create(farmland=self.farmland,
                                      sensor_type='humidity',
                                      name='Humedad en suelo',
                                      units='%')
        ]

        self.sensors = [
            Sensor.objects.create(node=self.node,
                                  code='humidity_0',
                                  sensor_type=self.sensortypes[0]),
            Sensor.objects.create(node=self.node,
                                  code='humidity_1',
                                  sensor_type=self.sensortypes[0])
        ]

    @patch('botocore.client.BaseClient._make_api_call')
    def test_sensor_comparative_view_exception(self, mock_dynamo_call):
        """
        Exception thrown in dynamo
        :param mock_dynamo_call:
        :return:
        """
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        self.farmland.users.set([db_user])

        mock_dynamo_call.side_effect = [Exception, Exception]

        nodes = {
            'nodes': [{
                'id': '126',
                'sensors': [self.sensors[0].id, self.sensors[1].id],
                'from_date': 1540728000,
                'to_date': 1540731600
            }, {
                'id': '126',
                'sensors': [self.sensors[0].id, self.sensors[1].id],
                'from_date': 1540731600,
                'to_date': 1540735200
            }]
        }

        response = self.client.post(reverse(
            'api:farmlands:farmland-sensor-comparative',
            kwargs={'name': 'Valdeojo'}),
                                    json.dumps(nodes),
                                    content_type='application/json')
        assert response.status_code == status.HTTP_200_OK
        assert response.data == {'measures': []}


class TestKpiEvapotranspiration(TestCase):

    def setUp(self):
        """
        Create 1 Farmland, 2 weather station and sensors with temperature and irradiance
        """
        self.farmland = Farmland.objects.create(code='Valdeojo',
                                                name='Valdeojo',
                                                frequency=20,
                                                cold_hour_threshold=7.0)

        self.nodes = [
            Node.objects.create(farmland=self.farmland,
                                code='16A',
                                name='Estacion Agroclimática',
                                weather_station=True),
            Node.objects.create(farmland=self.farmland,
                                code='16B',
                                name='Estacion Agroclimática',
                                weather_station=True)
        ]

        self.sensortypes = [
            SensorType.objects.create(farmland=self.farmland,
                                      sensor_type='temperature',
                                      name='Temperatura',
                                      units='ºC'),
            SensorType.objects.create(farmland=self.farmland,
                                      sensor_type='irradiance',
                                      name='Radiación',
                                      units='W/m²')
        ]

        self.sensors = [
            Sensor.objects.create(node=self.nodes[0],
                                  code='temperature',
                                  sensor_type=self.sensortypes[0]),
            Sensor.objects.create(node=self.nodes[1],
                                  code='irradiance',
                                  sensor_type=self.sensortypes[1]),
        ]

    def test_kpi_et_no_auth(self):
        response = self.client.post(
            reverse('api:farmlands:farmland-kpi-et',
                    kwargs={'name': 'Valdeojo'}))
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_kpi_et_unauth_farmland(self):
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        response = self.client.post(
            reverse('api:farmlands:farmland-kpi-et',
                    kwargs={'name': 'Valdeojo'}))
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_kpi_et_no_get_allowed(self):
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        self.farmland.users.set([db_user])

        response = self.client.get(
            reverse('api:farmlands:farmland-kpi-et',
                    kwargs={'name': 'Valdeojo'}))
        assert response.status_code == status.HTTP_405_METHOD_NOT_ALLOWED

    @patch('botocore.client.BaseClient._make_api_call')
    def test_kpi_et_data_1h(self, mock_dynamo_call):
        """
        Correct call with 1h date range
        :param mock_dynamo_call:
        :return:
        """
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        self.farmland.users.set([db_user])

        # First temperature calling, then irradiance
        mock_dynamo_call.side_effect = [{
            'Count': 10,
            'Items': test_kpi_et_data_1h_temp.items
        }, {
            'Count':
            9,
            'Items':
            test_kpi_et_data_1h_irradiance.items
        }]

        dates = {'from_date': 1540454400, 'to_date': 1540461600}

        response = self.client.post(reverse('api:farmlands:farmland-kpi-et',
                                            kwargs={'name': 'Valdeojo'}),
                                    json.dumps(dates),
                                    content_type='application/json')
        assert response.status_code == status.HTTP_200_OK

        expected = {
            'name': _('Evapotranspiration'),
            'value': 0.55,
            'unit': 'mm',
            'code': 'et'
        }

        assert response.data == expected

    @patch('botocore.client.BaseClient._make_api_call')
    def test_kpi_et_data_exception(self, mock_dynamo_call):
        """
        Exception in dynamo
        :param mock_dynamo_call:
        :return:
        """
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        self.farmland.users.set([db_user])

        # First temperature calling, then irradiance
        mock_dynamo_call.side_effect = [Exception, Exception]

        dates = {'from_date': 1540454400, 'to_date': 1540461600}

        response = self.client.post(reverse('api:farmlands:farmland-kpi-et',
                                            kwargs={'name': 'Valdeojo'}),
                                    json.dumps(dates),
                                    content_type='application/json')

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data == {'error': _('Error retrieving KPI')}


class TestKpiEvapotranspirationNoData(TestCase):
    """
    What if the Weather station doen not have all the sensors?
    """

    def setUp(self):
        """
        Create 1 Farmland, 2 weather station and several sensors
        """
        self.farmland = Farmland.objects.create(code='Valdeojo',
                                                name='Valdeojo',
                                                frequency=20,
                                                cold_hour_threshold=7.0)

        self.nodes = [
            Node.objects.create(farmland=self.farmland,
                                code='99A',
                                name='Estacion Agroclimática',
                                weather_station=True),
            Node.objects.create(farmland=self.farmland,
                                code='99B',
                                name='Estacion Agroclimática',
                                weather_station=True)
        ]

        self.sensortypes = [
            SensorType.objects.create(farmland=self.farmland,
                                      sensor_type='temperature',
                                      name='Temperatura',
                                      units='ºC'),
            SensorType.objects.create(farmland=self.farmland,
                                      sensor_type='irradiance',
                                      name='Radiación',
                                      units='W/m²'),
            SensorType.objects.create(farmland=self.farmland,
                                      sensor_type='humidity',
                                      name='Humedad en suelo',
                                      units='%')
        ]

    def test_kpi_et_no_radiation(self):
        """
        Test with weather_station without radiation sensor
        :return:
        """
        Sensor.objects.create(node=self.nodes[0],
                              code='temperature',
                              sensor_type=self.sensortypes[0])
        Sensor.objects.create(node=self.nodes[1],
                              code='humidity',
                              sensor_type=self.sensortypes[2])

        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))
        self.farmland.users.set([db_user])

        dates = {'from_date': 1540454400, 'to_date': 1540461600}

        response = self.client.post(reverse('api:farmlands:farmland-kpi-et',
                                            kwargs={'name': 'Valdeojo'}),
                                    json.dumps(dates),
                                    content_type='application/json')
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data == {'error': _('Error retrieving KPI')}

    def test_kpi_et_no_temp(self):
        """
        Test with weather_station without temperature sensor
        :return:
        """
        Sensor.objects.create(node=self.nodes[0],
                              code='humidity',
                              sensor_type=self.sensortypes[2])
        Sensor.objects.create(node=self.nodes[1],
                              code='irradiance',
                              sensor_type=self.sensortypes[1])

        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))
        self.farmland.users.set([db_user])

        dates = {'from_date': 1540454400, 'to_date': 1540461600}

        response = self.client.post(reverse('api:farmlands:farmland-kpi-et',
                                            kwargs={'name': 'Valdeojo'}),
                                    json.dumps(dates),
                                    content_type='application/json')
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data == {'error': _('Error retrieving KPI')}


class TestKpiEvapotranspirationWeather(TestCase):

    def setUp(self):
        """
        Create 1 Farmland, 1 weather station and 2 sensors: irradiance and temperature
        """
        self.farmland = Farmland.objects.create(code='Valdeojo',
                                                name='Valdeojo',
                                                frequency=20,
                                                cold_hour_threshold=7.0)

        self.node = Node.objects.create(farmland=self.farmland,
                                        code='123',
                                        name='Estacion Agroclimática',
                                        weather_station=True)

        self.sensortypes = [
            SensorType.objects.create(farmland=self.farmland,
                                      sensor_type='temperature',
                                      name='Temperatura',
                                      units='ºC'),
            SensorType.objects.create(farmland=self.farmland,
                                      sensor_type='irradiance',
                                      name='Radiación',
                                      units='W/m²')
        ]

        self.sensors = [
            Sensor.objects.create(node=self.node,
                                  code='temperature',
                                  sensor_type=self.sensortypes[0]),
            Sensor.objects.create(node=self.node,
                                  code='irradiance',
                                  sensor_type=self.sensortypes[1]),
        ]

    @patch('botocore.client.BaseClient._make_api_call')
    def test_kpi_et_data_1h_1ws(self, mock_dynamo_call):
        """
        Correct call with 1h date range and 1 weather station
        :param mock_dynamo_call:
        :return:
        """
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))
        self.farmland.users.set([db_user])

        # First temperature calling, then irradiance
        mock_dynamo_call.side_effect = [{
            'Count': 10,
            'Items': test_kpi_et_data_1h_temp.items
        }, {
            'Count':
            9,
            'Items':
            test_kpi_et_data_1h_irradiance.items
        }]

        dates = {'from_date': 1540454400, 'to_date': 1540461600}

        response = self.client.post(reverse('api:farmlands:farmland-kpi-et',
                                            kwargs={'name': 'Valdeojo'}),
                                    json.dumps(dates),
                                    content_type='application/json')
        assert response.status_code == status.HTTP_200_OK

        expected = {
            'name': _('Evapotranspiration'),
            'value': 0.55,
            'unit': 'mm',
            'code': 'et'
        }

        assert response.data == expected


class TestKpiColdHours(TestCase):

    def setUp(self):
        """
        Create 1 Farmland, 1 weather station and sensors with temperature
        """
        self.farmland = Farmland.objects.create(code='Valdeojo',
                                                name='Valdeojo',
                                                frequency=20,
                                                cold_hour_threshold=15.0)

        self.node = Node.objects.create(farmland=self.farmland,
                                        code='999',
                                        name='Estacion Agroclimática',
                                        weather_station=True)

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

    def test_kpi_cold_no_auth(self):
        response = self.client.post(
            reverse('api:farmlands:farmland-kpi-cold',
                    kwargs={'name': 'Valdeojo'}))
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_kpi_cold_unauth_farmland(self):
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        response = self.client.post(
            reverse('api:farmlands:farmland-kpi-cold',
                    kwargs={'name': 'Valdeojo'}))
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_kpi_cold_no_get_allowed(self):
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        self.farmland.users.set([db_user])

        response = self.client.get(
            reverse('api:farmlands:farmland-kpi-cold',
                    kwargs={'name': 'Valdeojo'}))
        assert response.status_code == status.HTTP_405_METHOD_NOT_ALLOWED

    @patch('botocore.client.BaseClient._make_api_call')
    def test_kpi_cold_data(self, mock_dynamo_call):
        """
        Correct call with 1h date range. Test cold_data with less than 15ºC
        :param mock_dynamo_call:
        :return:
        """
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        self.farmland.users.set([db_user])

        mock_dynamo_call.return_value = {
            'Count': 292,
            'Items': test_kpi_cold_data.items
        }

        response = self.client.post(
            reverse('api:farmlands:farmland-kpi-cold',
                    kwargs={'name': 'Valdeojo'}))
        assert response.status_code == status.HTTP_200_OK

        expected = {
            'name': _('Cold Hours'),
            'value': 22.0,
            'threshold': 15.0,
            'unit': _('Hours'),
            'code': 'cold-hours'
        }

        assert response.data == expected

    @patch('botocore.client.BaseClient._make_api_call')
    def test_kpi_cold_exception(self, mock_dynamo_call):
        """
        Exception in dynamo
        :param mock_dynamo_call:
        :return:
        """
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        self.farmland.users.set([db_user])

        mock_dynamo_call.return_value = Exception

        response = self.client.post(
            reverse('api:farmlands:farmland-kpi-cold',
                    kwargs={'name': 'Valdeojo'}))

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data == {'error': _('Error retrieving KPI')}


class TestKpiPrecipitation(TestCase):

    def setUp(self):
        """
        Create 1 Farmland, 1 weather station and sensors with precipitation
        """
        self.farmland = Farmland.objects.create(code='Valdeojo',
                                                name='Valdeojo',
                                                frequency=20,
                                                cold_hour_threshold=15.0)

        self.node = Node.objects.create(farmland=self.farmland,
                                        code='999',
                                        name='Estacion Agroclimática',
                                        weather_station=True)

        self.sensortypes = [
            SensorType.objects.create(farmland=self.farmland,
                                      sensor_type='precipitation',
                                      name='Pluviometría',
                                      units='mm')
        ]

        self.sensors = [
            Sensor.objects.create(node=self.node,
                                  code='precipitation',
                                  sensor_type=self.sensortypes[0]),
        ]

    def test_kpi_precipitation_no_auth(self):
        response = self.client.post(
            reverse('api:farmlands:farmland-kpi-precipitation',
                    kwargs={'name': 'Valdeojo'}))
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_kpi_precipitation_unauth_farmland(self):
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        response = self.client.post(
            reverse('api:farmlands:farmland-kpi-precipitation',
                    kwargs={'name': 'Valdeojo'}))
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_kpi_precipitation_no_get_allowed(self):
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        self.farmland.users.set([db_user])

        response = self.client.get(
            reverse('api:farmlands:farmland-kpi-precipitation',
                    kwargs={'name': 'Valdeojo'}))
        assert response.status_code == status.HTTP_405_METHOD_NOT_ALLOWED

    @patch('botocore.client.BaseClient._make_api_call')
    def test_kpi_precipitation_data(self, mock_dynamo_call):
        """
        Correct call
        :param mock_dynamo_call:
        :return:
        """
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        self.farmland.users.set([db_user])

        mock_dynamo_call.return_value = {
            'Count': 100,
            'Items': test_kpi_precipitation_data.items
        }

        response = self.client.post(
            reverse('api:farmlands:farmland-kpi-precipitation',
                    kwargs={'name': 'Valdeojo'}))
        assert response.status_code == status.HTTP_200_OK

        expected = {
            'name': _('Precipitation'),
            'value': 4.41,
            'unit': 'mm',
            'code': Col.precipitation
        }

        self.assertDictEqual(response.data, expected)

    @patch('botocore.client.BaseClient._make_api_call')
    def test_kpi_precipitation_exception(self, mock_dynamo_call):
        """
        Exception in dynamo
        :param mock_dynamo_call:
        :return:
        """
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        self.farmland.users.set([db_user])

        mock_dynamo_call.return_value = Exception

        response = self.client.post(
            reverse('api:farmlands:farmland-kpi-precipitation',
                    kwargs={'name': 'Valdeojo'}))

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data == {'error': _('Error retrieving KPI')}


class TestKpisMap(TestCase):

    def setUp(self):
        """
        Create 1 Farmland, 2 weather station and all sensors needed to get Map Kpis
        """
        self.farmland = Farmland.objects.create(code='Valdeojo',
                                                name='Valdeojo',
                                                frequency=20,
                                                cold_hour_threshold=15.0)

        self.nodes = [
            Node.objects.create(farmland=self.farmland,
                                code='16A',
                                name='Estacion Agroclimática',
                                weather_station=True),
            Node.objects.create(farmland=self.farmland,
                                code='16B',
                                name='Estacion Agroclimática',
                                weather_station=True)
        ]

        self.st_humidity = SensorType.objects.create(
            farmland=self.farmland,
            sensor_type='rel-humidity',
            name='Humedad relativa',
            units='%')
        self.st_temperature = SensorType.objects.create(
            farmland=self.farmland,
            sensor_type='temperature',
            name='Temperatura',
            units='ºC')
        self.st_wind_speed = SensorType.objects.create(
            farmland=self.farmland,
            sensor_type='wind_speed',
            name='Velocidad del viento',
            units='m/s')
        self.st_wind_direction = SensorType.objects.create(
            farmland=self.farmland,
            sensor_type='wind_direction',
            name='Dirección del viento',
            units='')
        self.st_irradiance = SensorType.objects.create(
            farmland=self.farmland,
            sensor_type='irradiance',
            name='Radiación',
            units='W/m²')
        self.st_precipitation = SensorType.objects.create(
            farmland=self.farmland,
            sensor_type='precipitation',
            name='Pluviometría',
            units='mm')

        self.sensors = [
            Sensor.objects.create(node=self.nodes[0],
                                  code='humidity_0',
                                  sensor_type=self.st_humidity),
            Sensor.objects.create(node=self.nodes[0],
                                  code='temperature',
                                  sensor_type=self.st_temperature),
            Sensor.objects.create(node=self.nodes[0],
                                  code='wind_speed',
                                  sensor_type=self.st_wind_speed),
            Sensor.objects.create(node=self.nodes[1],
                                  code='wind_direction',
                                  sensor_type=self.st_wind_direction),
            Sensor.objects.create(node=self.nodes[1],
                                  code='irradiance',
                                  sensor_type=self.st_irradiance),
            Sensor.objects.create(node=self.nodes[1],
                                  code='precipitation',
                                  sensor_type=self.st_precipitation),
        ]

    def test_kpis_map_no_auth(self):
        response = self.client.get(
            reverse('api:farmlands:farmland-kpis-map',
                    kwargs={'name': 'Valdeojo'}))
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_kpis_map_unauth_farmland(self):
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        response = self.client.get(
            reverse('api:farmlands:farmland-kpis-map',
                    kwargs={'name': 'Valdeojo'}))
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_kpis_map_no_post_allowed(self):
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        self.farmland.users.set([db_user])

        response = self.client.post(
            reverse('api:farmlands:farmland-kpis-map',
                    kwargs={'name': 'Valdeojo'}))
        assert response.status_code == status.HTTP_405_METHOD_NOT_ALLOWED

    @patch('botocore.client.BaseClient._make_api_call')
    def test_kpis_map_data(self, mock_dynamo_call):
        """
        :param mock_dynamo_call:
        :return:
        """
        db_user = get_user_model().objects.create_user(**user)
        self.client.login(username=db_user.username,
                          password=user.get('password'))

        self.farmland.users.set([db_user])

        # First today 'a' calling, then 'a' yesterday, then 'b' today
        mock_dynamo_call.side_effect = [{
            'Count':
            42,
            'Items':
            test_kpis_map_data_a_today.items
        }, {
            'Count':
            138,
            'Items':
            test_kpis_map_data_a_yesterday.items
        }, {
            'Count':
            44,
            'Items':
            test_kpis_map_data_b_today.items
        }]

        response = self.client.get(
            reverse('api:farmlands:farmland-kpis-map',
                    kwargs={'name': 'Valdeojo'}))
        assert response.status_code == status.HTTP_200_OK

        assert response.data == test_kpis_map_response.dict_response
