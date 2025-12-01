import axios from 'axios';
import settings from '../globals';
import { useFarmlandsStore } from '../stores/farmlands';
import { formatString } from '../utils';

export default {
  fetchAllFarmlands() {
    return new Promise((resolve, reject) => {
      const farmlandsStore = useFarmlandsStore();
      if (farmlandsStore.hasFarmlands) {
        resolve(true);
      } else {
        this.getFarmlands()
          .then((response) => {
            farmlandsStore.setFarmlands(response.data);
            resolve(true);
          })
          .catch((err) => {

            reject(err);
        });
      }
    });
  },
  fetchFarmland(code) {
    return new Promise((resolve, reject) => {
      const farmlandsStore = useFarmlandsStore();
      const index = farmlandsStore.farmlands.map(f => f.code)
        .indexOf(code);
      if (index > -1) {
        this.getFarmlandNodes(code)
          .then((response) => {
            farmlandsStore.setSelectedFarmland({
              index,
              code
            });
            farmlandsStore.setFarmlandNodes(response.data);
            this.getFarmlandZones(code)
              .then((response) => {
                farmlandsStore.setFarmlandZones(response.data);
                this.getFarmlandGroups(code)
                  .then((response) => {
                    farmlandsStore.setFarmlandGroups(response.data);
                    this.getFarmlandNodesAdmin(code)
                      .then((response) => {
                        farmlandsStore.setFarmlandNodesAdmin(response.data);
                        resolve(true);
                      })
                      .catch((err) => {
                        reject(err);
                    });
                  })
                  .catch((err) => {
                    reject(err);
                  });
              })
              .catch((err) => {
                reject(err);
              });
          })
          .catch((err) => {
            reject(err);
          });
      } else {
        reject(new Error('The farmland code is not in the farmlands list.'));
      }
    });
  },
  getFarmlands() {
    const url = 'farmlands/';
    return axios.get(url).then(response => {
      return response;
    });
  },
  getFarmlandInfo(farmland) {
    const url = formatString('farmlands/{farmland}/', { farmland });
    return axios.get(url);
  },
  getFarmlandNodes(farmland) {
    const url = formatString('farmlands/{farmland}/nodes/', { farmland });
    return axios.get(url);
  },
  getFarmlandNodesAdmin(farmland) {
    const url = formatString('farmlands/{farmland}/nodes_admin/', { farmland });
    return axios.get(url);
  },
  getFarmlandZones(farmland) {
    const url = formatString('farmlands/{farmland}/zones/', { farmland });
    return axios.get(url);
  },
  getFarmlandGroups(farmland) {
    const url = formatString('farmlands/{farmland}/groups/', { farmland });
    return axios.get(url);
  },
  getFarmlandReports(farmland) {
    const url = formatString('farmlands/{farmland}/reports/', { farmland });
    return axios.get(url);
  },
  getFarmlandIrrigation(farmland, zone) {
    const url = formatString('farmlands/{farmland}/zones/{zone}/irrigations', { farmland, zone });
    return axios.get(url);
  },
  getFarmlandIndicator(farmland, zone, type) {
    let url;

    if (type === 1) {
      url = formatString(settings.URLS.API.INDICATOR_DATA_DAILY, { farmland, zone });
    } else if (type === 2) {
      url = formatString(settings.URLS.API.INDICATOR_DATA_WEEKLY, { farmland, zone });
    } else {
      url = formatString(settings.URLS.API.INDICATOR_DATA_CAMPAIGN, { farmland, zone });
    }

    return axios.get(url);
  }
};
