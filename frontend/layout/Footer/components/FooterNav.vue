<template>
  <nav class="navbar w-100">
    <ul class="nav">

      <!-- Fincas -->
      <FooterNavItem
        label="Fincas"
        :icon="icons.map"
        :to="{ name: 'home' }"
        :enabled="true"
      />

      <!-- Zonas -->
      <FooterNavItem
        label="Zonas"
        :icon="icons.zonas"
        :to="{ name: 'farmland', params: { farmland: farmland.code } }"
        :enabled="canGoZones"
      />

      <!-- Riego -->
      <FooterNavItem
        label="Riego"
        :icon="icons.logout"
        :to="riegoPath"
        :enabled="canGoRiego"
      />

      <!-- Sensores -->
      <FooterNavItem
        :label="t('Sensors')"
        :icon="icons.sensor"
        :to="{ name: 'sensors', params: { farmland: farmland.code } }"
        :enabled="canGoSensors"
      />

    </ul>
  </nav>
</template>

<script setup>
import FooterNavItem from './FooterNavItem.vue'

defineProps({
  icons: Object,
  farmland: Object,
  canGoZones: Boolean,
  canGoSensors: Boolean,
  canGoRiego: Boolean,
  riegoPath: [String, Object],
  t: Function
})
</script>
