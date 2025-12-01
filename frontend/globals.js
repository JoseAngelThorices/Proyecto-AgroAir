export default {
  URLS: {
    BASE_URL: import.meta.env.VITE_API_BASE_URL,
    API: {
      // En desarrollo (sin VITE_API_BASE_URL), usa rutas relativas para el proxy
      // En producción (con VITE_API_BASE_URL), usa la URL completa con dominio
      BASE: import.meta.env.VITE_API_BASE_URL 
        ? import.meta.env.VITE_API_BASE_URL + '/api/'
        : '/api/',
      LOGIN: 'users/login/',
      LOGIN_REFRESH: 'users/login/refresh/',
      LOGIN_VERIFY: 'users/login/verify/',
      LOGOUT_ALL: 'users/logout/all/',
      USER_INFO: 'users/view/',
      FARMLANDS: 'farmlands/',
      FARMLAND_INFO: 'farmlands/{ farmland }/',
      FARMLAND_NODES: 'farmlands/{ farmland }/nodes/',
      FARMLAND_NODES_ADMIN: 'farmlands/{ farmland }/nodes_admin/',
      FARMLAND_ZONES: 'farmlands/{ farmland }/zones/',
      FARMLAND_GROUPS: 'farmlands/{ farmland }/groups/',
      FARMLAND_GROUP_NODES: 'farmlands/{ farmland }/groups/Soil/nodes/',
      FARMLAND_REPORTS: 'farmlands/{ farmland }/reports/',
      NODE_INFO: 'farmlands/{ farmland }/nodes/{ node }/',
      NODE_SENSORS: 'farmlands/{ farmland }/nodes/{ node }/sensors/',
      SENSOR_INFO: 'farmlands/{ farmland }/nodes/{ node }/sensors/{ sensor }/',
      SENSOR_DATA: 'farmlands/{ farmland }/sensors/data/',
      SENSOR_DATA_FULL: 'farmlands/{ farmland }/sensors_full/data/',
      IRRIGATION_DATA: 'farmlands/{ farmland }/zones/{ zone }/irrigations',
      INDICATOR_DATA_DAILY: 'farmlands/{ farmland }/zones/{ zone }/daily',
      INDICATOR_DATA_WEEKLY: 'farmlands/{ farmland }/zones/{ zone }/weekly',
      INDICATOR_DATA_CAMPAIGN: 'farmlands/{ farmland }/zones/{ zone }/campaign',
      SENSOR_COMPARATIVE: 'farmlands/{ farmland }/sensors/comparative/',
      KPI_EVAPOTRANSPIRATION: 'farmlands/{ farmland }/kpi/evapotranspiration/',
      KPI_PRECIPITATION: 'farmlands/{ farmland }/kpi/precipitation/',
      KPI_COLD: 'farmlands/{ farmland }/kpi/cold/',
      KPIS_MAP: 'farmlands/{ farmland }/kpis/map/'
    }
  },
  TEXT_DATE_FORMAT: 'DD/MM/YYYY HH:mm', // 'YYYY-MM-DD HH:mm',
  CHART_DATE_FORMAT: 'DD/MM/YYYY',
  CHART_TIME_FORMAT: 'HH:mm',
  REQUEST_TIME_FORMAT: 'X',
  JWT_STORAGE_NAME: 'jwt_token',
  ELEMENT_DATE_FORMAT: 'dd/MM/yyyy HH:mm', // 'yyyy-MM-dd HH:mm',
  MOMENT_DATE_FORMAT: 'DD/MM/YYYY HH:mm', // 'YYYY-MM-DD HH:mm',
  REAL_TIME_INTERVAL_HOURS: 24, // in hours
  COLOR_PALETTE: ['#31b678ff', '#594bf6ff', '#00A885', '#9365B8', '#2969B0', '#54ACD2', '#28324E', '#C1D96F', '#A38F84', '#387785']
};