<template>
  <transition name="slide">
    <aside v-if="visible" class="barra-lateral" role="dialog" aria-modal="true">

      <!-- Header -->
      <SidebarHeader :logo="logoAgroairRef" />

      <!-- Menu -->
      <SidebarMenu
        :hasFarmland="hasFarmland"
        :hasRiego="hasRiego"
        :farmlandCode="farmlandCode"
        :firstZoneId="firstZoneId"
        @goHome="onGoHome"
        @disabledClick="notifySelectFarm"
        @close="closeSidebar"
      />

      <!-- Botón WhatsApp -->
      <Sidebarwhatsapp :href="whatsHref" @close="closeSidebar" />

      <!-- Botón Cerrar -->
      <SidebarCloseButton @close="closeSidebar" /> 

    </aside>
  </transition>
</template>

<script setup>
import { SidebarHeader, SidebarMenu, Sidebarwhatsapp, SidebarCloseButton } from './components'
import useSidebar from '@/composables/ui/useSidebar.js'

// Props / Emits
const props = defineProps({ visible: Boolean })
const emit = defineEmits(['close'])

// Toda la lógica viene del composable
const {
  logoAgroairRef,
  whatsHref,
  hasFarmland,
  farmlandCode,
  firstZoneId,
  hasRiego,
  onGoHome,
  notifySelectFarm,
  closeSidebar
} = useSidebar(emit)
</script>
