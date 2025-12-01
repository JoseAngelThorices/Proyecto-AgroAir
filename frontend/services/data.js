import axios from 'axios';
import settings from '../globals';
import { formatString } from '../utils';

export default {
  requestZoneIndicator(zone, date) {
    // /data/zone/<zone_id>/indicator/<date>/
    const url = `farmlands/data/zone/${zone}/indicator/${date}/`;
    return axios.get(url);
  },
    requestZoneWeeklyIndicators(farmland, zone) {
      // /farmlands/<farmland>/zones/<zone>/weekly
      const url = `farmlands/${farmland}/zones/${zone}/weekly`;
      return axios.get(url);
    },
    requestSensorData(farmland, payload) {
    const url = formatString(settings.URLS.API.SENSOR_DATA, { farmland });
    return axios.post(url, payload);
  },
  requestSensorDataFull(farmland, payload) {
    const url = formatString(settings.URLS.API.SENSOR_DATA_FULL, { farmland });
    return axios.post(url, payload);
  },
  requestEvapotranspirationKPI(farmland, payload) {
    const url = formatString(settings.URLS.API.KPI_EVAPOTRANSPIRATION, { farmland });
    return axios.post(url, payload);
  },
  requestColdHoursKPI(farmland) {
    const url = formatString(settings.URLS.API.KPI_COLD, { farmland });
    return axios.post(url);
  },
  requestPrecipitations(farmland) {
    const url = formatString(settings.URLS.API.KPI_PRECIPITATION, { farmland });
    return axios.post(url);
  },
  requestSensorComparative(farmland, payload) {
    const url = formatString(settings.URLS.API.SENSOR_COMPARATIVE, { farmland });
    return axios.post(url, payload);
  },
  requestMapKPIs(farmland) {
    const url = formatString(settings.URLS.API.KPIS_MAP, { farmland });
    return axios.get(url);
  },
  requestHydroponicEfficiency(farmland) {
    const url = `farmlands/${farmland}/hydroponic-efficiency/`;
    return axios.get(url);
  }
};
