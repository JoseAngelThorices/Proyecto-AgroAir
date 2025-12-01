<template>
  <ul class="farmland-selector">
    <FarmlandListItem
      v-for="f in farmlands"
      :key="f.code"
      :farmland="f"
      :selected="selectedFarmlandCode === f.code"
      @select="$emit('select', f.code)"
    />
  </ul>
</template>

<script setup>
import FarmlandListItem from './FarmlandListItem.vue'
defineProps({
  farmlands: { type: Array, default: () => [] },
  selectedFarmlandCode: { type: [String, Number, null], default: null },
})
defineEmits(['select'])
</script>



