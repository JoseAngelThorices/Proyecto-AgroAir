from unittest import TestCase

from farmlands.models import Farmland, Node, Sensor, SensorType
from farmlands.tests.mock import test_utils_all_tenminut_data as tm
from farmlands.tests.mock import test_utils_half_hour_data as hh
from farmlands.tests.mock import test_utils_non_numeric_data as nn
from farmlands.tests.mock import test_utils_utc_millis as um
from farmlands.tests.utils import clean_df, load_df_from_csv
from farmlands.utils import (calculate_node_sensors, calculate_sensors,
                             get_cold_hours, get_dependant_sensors,
                             get_evapotranspiration_df,
                             get_evapotranspiration_kpi, get_sensors_data)
from model_mommy import mommy
from pandas.util.testing import assert_frame_equal


class TestUtils(TestCase):

    def setUp(self):
        """
        Create 1 Farmland and 2 Sensors
        """
        self.sensors = [
            mommy.make(Sensor, code='humidity_0'),
            mommy.make(Sensor, code='temperature'),
        ]

        self.farmland = mommy.make(Farmland,
                                   code='Valdeojo',
                                   frequency=10,
                                   cold_hour_threshold=7.0)

    def test_utils_hour(self):
        from_date = 1529625600  # viernes, 22 de junio de 2018 2:00:00 GMT+02:00 DST
        to_date = 1529629200  # viernes, 22 de junio de 2018 3:00:00 GMT+02:00 DST
        df = get_sensors_data(self.farmland, self.sensors, hh.items, from_date,
                              to_date)

        assert df.equals(hh.expected_df)

    def test_utils_all_tenminut(self):
        from_date = 1529604000  # jueves, 21 de junio de 2018 20:00:00 GMT+02:00 DST
        to_date = 1529611200  # jueves, 21 de junio de 2018 22:00:00 GMT+02:00 DST
        df = get_sensors_data(self.farmland, self.sensors, tm.items, from_date,
                              to_date)

        assert df.equals(tm.expected_df)

    def test_utils_millis(self):
        from_date = 1529625600000  # viernes, 22 de junio de 2018 2:00:00 GMT+02:00 DST
        to_date = 1529629200000  # viernes, 22 de junio de 2018 3:00:00 GMT+02:00 DST
        df = get_sensors_data(self.farmland, self.sensors, hh.items, from_date,
                              to_date)

        assert df.equals(hh.expected_df)

    def test_utils_non_numeric(self):
        from_date = 1529625600000  # viernes, 22 de junio de 2018 2:00:00 GMT+02:00 DST
        to_date = 1529629200000  # viernes, 22 de junio de 2018 3:00:00 GMT+02:00 DST

        sensors = [
            mommy.make(Sensor, code='humidity_0'),
            mommy.make(Sensor, code='temperature'),
            mommy.make(Sensor, code='wind_direction'),
            mommy.make(Sensor, code='wind_alert'),
        ]

        df = get_sensors_data(self.farmland, sensors, nn.items, from_date,
                              to_date)
        assert df.equals(nn.expected_df)

    def test_utils_utc_millis(self):
        from_date = 1529625600  # viernes, 22 de junio de 2018 2:00:00 GMT+02:00 DST
        to_date = 1529629200  # viernes, 22 de junio de 2018 3:00:00 GMT+02:00 DST

        df = get_sensors_data(self.farmland, self.sensors, um.items, from_date,
                              to_date)
        assert df.equals(um.expected_df)

    def test_utils_get_evapotranspiration(self):
        df = clean_df(load_df_from_csv('/mock/csv/test_evapotransp_kpi.csv'))
        kpi = get_evapotranspiration_kpi(df)

        assert kpi == 1.65

    def test_utils_get_evapotranspiration_ko(self):
        df = clean_df(
            load_df_from_csv('/mock/csv/test_evapotransp_kpi_ko.csv'))
        kpi = get_evapotranspiration_kpi(df)

        assert kpi == '-'

    def test_utils_get_evapotranspiration_df_hourly(self):
        df = clean_df(load_df_from_csv('/mock/csv/test_evapotransp_kpi.csv'))
        et_df = get_evapotranspiration_df(df,
                                          'et',
                                          'temperature',
                                          'irradiance',
                                          granularity='H')

        expected_df = clean_df(
            load_df_from_csv(
                '/mock/csv/test_utils_get_et_df_hourly_response.csv'))

        assert_frame_equal(et_df, expected_df, check_dtype=False)

    def test_utils_get_evapotranspiration_df_daily(self):
        df = clean_df(load_df_from_csv('/mock/csv/test_evapotransp_kpi.csv'))
        et_df = get_evapotranspiration_df(df,
                                          'et',
                                          'temperature',
                                          'irradiance',
                                          granularity='D')

        expected_df = clean_df(
            load_df_from_csv(
                '/mock/csv/test_utils_get_et_df_daily_response.csv'))

        assert_frame_equal(et_df, expected_df, check_dtype=False)

    def test_utils_get_cold_hours(self):
        df = clean_df(load_df_from_csv('/mock/csv/test_coldhours_kpi.csv'))
        kpi = get_cold_hours(df, self.farmland.cold_hour_threshold,
                             self.farmland.frequency)

        assert kpi == 2.5

    def test_utils_get_cold_hours_ko(self):
        df = clean_df(load_df_from_csv('/mock/csv/test_coldhours_kpi_ko.csv'))
        kpi = get_cold_hours(df, self.farmland.cold_hour_threshold,
                             self.farmland.frequency)

        assert kpi == '-'

    def test_utils_calculate_sensors(self):
        node = Node.objects.create(
            farmland=self.farmland,
            code='123',
            name='Nodo',
        )
        sensortype = SensorType.objects.create(farmland=self.farmland,
                                               sensor_type='salt',
                                               name='Concentración de sales',
                                               units='mg/l')
        sensor = Sensor.objects.create(node=node,
                                       code='salt',
                                       sensor_type=sensortype)

        df = clean_df(load_df_from_csv('/mock/csv/test_salt_1h.csv'))
        kpi = calculate_sensors(self.farmland, df, [sensor])

        expected_df = clean_df(
            load_df_from_csv('/mock/csv/test_salt_1h_response.csv'))

        assert_frame_equal(kpi, expected_df, check_dtype=False)

    def test_utils_calculate_sensors_no_temp(self):
        node = Node.objects.create(
            farmland=self.farmland,
            code='123',
            name='Nodo',
        )
        sensortype = SensorType.objects.create(farmland=self.farmland,
                                               sensor_type='salt',
                                               name='Concentración de sales',
                                               units='mg/l')
        sensor = Sensor.objects.create(node=node,
                                       code='salt',
                                       sensor_type=sensortype)

        df = clean_df(load_df_from_csv('/mock/csv/test_salt_1h_no_temp.csv'))
        kpi = calculate_sensors(self.farmland, df, [sensor])

        expected_df = clean_df(
            load_df_from_csv('/mock/csv/test_salt_1h_no_temp_response.csv'))

        assert_frame_equal(kpi, expected_df, check_dtype=False)

    def test_f_salt_none(self):
        node = Node.objects.create(
            farmland=self.farmland,
            code='123',
            name='Nodo',
        )
        sensortype = SensorType.objects.create(farmland=self.farmland,
                                               sensor_type='salt',
                                               name='Concentración de sales',
                                               units='mg/l')
        sensor = Sensor.objects.create(node=node,
                                       code='salt',
                                       sensor_type=sensortype)

        df = clean_df(load_df_from_csv('/mock/csv/test_salt_none.csv'))
        kpi = calculate_sensors(self.farmland, df, [sensor])

        expected_df = clean_df(
            load_df_from_csv('/mock/csv/test_salt_none_response.csv'))

        assert_frame_equal(kpi, expected_df, check_dtype=False)

    def test_f_salt_ok(self):
        node = Node.objects.create(
            farmland=self.farmland,
            code='123',
            name='Nodo',
        )
        sensortype = SensorType.objects.create(farmland=self.farmland,
                                               sensor_type='salt',
                                               name='Concentración de sales',
                                               units='mg/l')
        sensor = Sensor.objects.create(node=node,
                                       code='salt',
                                       sensor_type=sensortype)

        df = clean_df(load_df_from_csv('/mock/csv/test_salt_ok.csv'))
        df = calculate_sensors(self.farmland, df, [sensor])

        expected_df = clean_df(
            load_df_from_csv('/mock/csv/test_salt_ok_response.csv'))

        assert_frame_equal(df, expected_df, check_dtype=False)

    def test_f_salt_no_temp(self):
        node = Node.objects.create(
            farmland=self.farmland,
            code='123',
            name='Nodo',
        )
        sensortype = SensorType.objects.create(farmland=self.farmland,
                                               sensor_type='salt',
                                               name='Concentración de sales',
                                               units='mg/l')
        sensor = Sensor.objects.create(node=node,
                                       code='salt',
                                       sensor_type=sensortype)

        df = clean_df(load_df_from_csv('/mock/csv/test_salt_no_temp.csv'))
        df = calculate_sensors(self.farmland, df, [sensor])

        expected_df = clean_df(
            load_df_from_csv('/mock/csv/test_salt_no_temp_response.csv'))

        assert_frame_equal(df, expected_df, check_dtype=False)

    def test_dependant_sensor_salt(self):
        node = Node.objects.create(farmland=self.farmland,
                                   code='123',
                                   name='Nodo')
        sensortypes = [
            SensorType.objects.create(farmland=self.farmland,
                                      sensor_type='salt',
                                      name='Concentración de sales',
                                      units='mg/l'),
            SensorType.objects.create(farmland=self.farmland,
                                      sensor_type='conductivity',
                                      name='Conductividad Eléctrica',
                                      units='S/m')
        ]
        sensor_salt = Sensor.objects.create(node=node,
                                            code='salt',
                                            sensor_type=sensortypes[0])
        sensor_cond = Sensor.objects.create(node=node,
                                            code='conductivity',
                                            sensor_type=sensortypes[1])

        dep_sensors = get_dependant_sensors(self.farmland, sensor_salt)

        assert list(dep_sensors) == [sensor_cond]

    def test_dependant_sensor_et(self):
        node = Node.objects.create(farmland=self.farmland,
                                   code='123',
                                   name='Nodo')
        sensortypes = [
            SensorType.objects.create(farmland=self.farmland,
                                      sensor_type='et',
                                      name='Evapotranspiración',
                                      units='mm'),
            SensorType.objects.create(farmland=self.farmland,
                                      sensor_type='temperature',
                                      name='Temperatura',
                                      units='ºC'),
            SensorType.objects.create(farmland=self.farmland,
                                      sensor_type='irradiance',
                                      name='Radiación',
                                      units='W/m²')
        ]
        sensor_et = Sensor.objects.create(node=node,
                                          code='et',
                                          sensor_type=sensortypes[0])
        sensor_temp = Sensor.objects.create(node=node,
                                            code='temperature',
                                            sensor_type=sensortypes[1])
        sensor_irr = Sensor.objects.create(node=node,
                                           code='irradiance',
                                           sensor_type=sensortypes[2])

        dep_sensors = get_dependant_sensors(self.farmland, sensor_et)

        assert sensor_temp in dep_sensors
        assert sensor_irr in dep_sensors

    def test_dependant_sensor_ko(self):
        node = Node.objects.create(farmland=self.farmland,
                                   code='123',
                                   name='Nodo')
        sensortype = SensorType.objects.create(farmland=self.farmland,
                                               sensor_type='temperature',
                                               name='Temperatura',
                                               units='ºC')
        sensor_salt = Sensor.objects.create(node=node,
                                            code='temperature',
                                            sensor_type=sensortype)
        dep_sensor = get_dependant_sensors(self.farmland, sensor_salt)
        assert not dep_sensor

    def test_calculate_node_sensors(self):
        node_a = Node.objects.create(farmland=self.farmland,
                                     code='A',
                                     name='Nodo')
        node_b = Node.objects.create(farmland=self.farmland,
                                     code='B',
                                     name='Nodo')
        sensortypes = [
            SensorType.objects.create(farmland=self.farmland,
                                      sensor_type='et',
                                      name='Evapotranspiración',
                                      units='mm'),
            SensorType.objects.create(farmland=self.farmland,
                                      sensor_type='temperature',
                                      name='Temperatura',
                                      units='ºC'),
            SensorType.objects.create(farmland=self.farmland,
                                      sensor_type='irradiance',
                                      name='Radiación',
                                      units='W/m²')
        ]
        sensor_et = Sensor.objects.create(node=node_a,
                                          code='et',
                                          sensor_type=sensortypes[0],
                                          is_real=False)
        sensor_temp = Sensor.objects.create(node=node_b,
                                            code='temperature',
                                            sensor_type=sensortypes[1])
        sensor_irr = Sensor.objects.create(node=node_b,
                                           code='irradiance',
                                           sensor_type=sensortypes[2])

        nodes = [{
            'id': 'A',
            'sensors': [sensor_et.id],
            'from_date': 1542106800,
            'to_date': 1542114000
        }]
        final_nodes, real_sensors, calc_sensors, remove_sensors = calculate_node_sensors(
            self.farmland, nodes)

        # Node B in final nodes
        assert node_b in final_nodes

        # Temp sensor as real and to remove sensor
        assert sensor_temp in real_sensors
        assert sensor_temp in remove_sensors

        # Irradiance sensor as real and to remove sensor
        assert sensor_irr in real_sensors
        assert sensor_irr in remove_sensors

        # ET as calculated sensors
        assert sensor_et in calc_sensors
