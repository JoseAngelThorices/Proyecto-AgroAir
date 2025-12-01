<template>
  <div class="kpi-card"
       @click="onClick">
    <div class="left">
      <div v-if="icon"
           class="kpi-icon">
        <i :class="icon"></i>
      </div>
      <div class="kpi-info">
        <div class="kpi-title">{{ title }}</div>
        <div class="kpi-description">{{ description }}</div>
      </div>
    </div>
    <div class="right">
      <div v-if="unit"
           class="kpi-unit">{{ unit }}</div>
      <div class="kpi-value"
           v-html="value"></div>
    </div>
  </div>
</template>

<script setup>
// Props
defineProps({
  title: {
    type: String,
    required: true
  },
  description: {
    type: String,
    required: true
  },
  unit: {
    type: String,
    default: null
  },
  value: {
    type: [String, Number],
    default: 0.0
  },
  icon: {
    type: String,
    default: null
  }
});

// Emits
const emit = defineEmits(['onClick']);

// Methods
const onClick = () => {
  emit('onClick');
};
</script>
