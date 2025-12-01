<template>
  <nav class="menu">
    <ul>
      <!-- Home -->
      <li>
        <router-link :to="{ name: 'home' }" @click="$emit('goHome')">Fincas</router-link>
      </li>

      <!-- Zonas -->
      <SidebarMenuItem
        label="Zonas"
        :enabled="hasFarmland"
        :to="{ name: 'farmland', params: { farmland: farmlandCode } }"
        @close="$emit('close')"
        @disabledClick="$emit('disabledClick')"
      />

      <!-- Sensores -->
      <SidebarMenuItem
        label="Sensores"
        :enabled="hasFarmland"
        :to="{ name: 'sensors', params: { farmland: farmlandCode } }"
        @close="$emit('close')"
        @disabledClick="$emit('disabledClick')"
      />

      <!-- Riego -->
      <SidebarMenuItem
        label="Riego"
        :enabled="hasRiego"
        :to="{ name: 'farmland-zone-indicator', params: { farmland: farmlandCode, zone: firstZoneId } }"
        @close="$emit('close')"
        @disabledClick="$emit('disabledClick')"
      />

      <!-- Logout -->
      <li>
        <router-link :to="{ name: 'logout' }" @click="$emit('close')">Cerrar sesión</router-link>
      </li>
    </ul>
  </nav>
</template>

<script setup>
import SidebarMenuItem from './SidebarMenuItem.vue'

defineProps({
  hasFarmland: Boolean,
  hasRiego: Boolean,
  farmlandCode: [String, null],
  firstZoneId: [String, Number]
})

defineEmits(['goHome', 'disabledClick', 'close'])
</script>
