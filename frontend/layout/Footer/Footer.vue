<template>
  <footer class="site-footer">
    <FooterNav
      :icons="icons"
      :canGoZones="canGoZones"
      :canGoSensors="canGoSensors"
      :canGoRiego="canGoRiego"
      :farmland="farmland"
      :riegoPath="riegoPath"
      :t="t"
    />
  </footer>
</template>

<script setup>
import FooterNav from './components/FooterNav.vue'
import useFooter from '@/composables/ui/useFooter.js'

const {
  t,
  icons,
  farmland,
  canGoZones,
  canGoSensors,
  canGoRiego,
  riegoPath
} = useFooter()
</script>
