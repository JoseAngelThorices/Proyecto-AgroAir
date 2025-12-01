import { defineStore } from 'pinia'

export const useFarmlandsStore = defineStore('farmlands', {
  state: () => ({
    farmlands: [],
    selectedFarmlandIndex: null,
    selectedFarmlandCode: null,
    selectedMeasure: null,
    nodes_admin: [],
    nodes: [],
    zones: [],
    groups: [],
    indicators: []
  }),

  getters: {
    hasFarmlands: (state) => state.farmlands.length > 0,
    selectedFarmland: (state) => state.farmlands[state.selectedFarmlandIndex],
    selectedZone: () => null // Placeholder, as zone selection is handled locally
  },

  actions: {
    setFarmlands(farmlands) {
      this.farmlands = farmlands
    },

    setFarmlandNodesAdmin(nodes_admin) {
      this.nodes_admin = nodes_admin
    },

    setFarmlandNodes(nodes) {
      this.nodes = nodes
    },

    setFarmlandZones(zones) {
      this.zones = zones
    },

    setFarmlandGroups(groups) {
      this.groups = groups
    },

    setZoneIndicators(indicators) {
      this.indicators = indicators
    },

    setSelectedFarmland(data) {
      this.selectedFarmlandIndex = data.index
      this.selectedFarmlandCode = data.code
    },

    setMeasure(measure) {
      this.selectedMeasure = measure
    }
  }
})