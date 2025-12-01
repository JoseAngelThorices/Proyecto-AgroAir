<template>
  <li
    class="farmland-item"
    :class="{ active: selected }"
    @click="$emit('select', farmland.code)"
  >
    <div class="img" :style="bgStyle"></div>
    <div class="title">{{ farmland.name }}</div>
    <div class="description">{{ farmland.description }}</div>
    <div class="info">
      {{ farmland.node_count }} {{ t('nodes') }}
    </div>
  </li>
</template>

<script setup>
import { buildBackgroundStyle } from '@/services/selectionfarmland/farmlandDataAdapter'
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'

const { t } = useI18n()
const props = defineProps({
  farmland: { type: Object, required: true },
  selected: { type: Boolean, default: false },
})
const bgStyle = computed(() => buildBackgroundStyle(props.farmland?.photo))
</script>


