<template>
  <div class="kpi-temperature"
       @click="onClick">
    <div class="left">
      <div class="max-min">
        <div class="kpi-max">{{ max }}</div>
        <div class="kpi-min">{{ min }}</div>
        <div class="kpi-description">{{ minMaxDescription }}</div>
      </div>
      <div class="kpi-info">
        <div class="kpi-value">{{ value }}</div>
        <div class="kpi-description">{{ description }}</div>
      </div>
    </div>
    <div class="right">
      <div class="kpi-icon"><i class="icon icon-temperature"></i></div>
    </div>
  </div>
</template>

<script setup>
// Props
defineProps({
  description: {
    type: String,
    required: true
  },
  minMaxDescription: {
    type: String,
    required: true
  },
  value: {
    type: String,
    required: true
  },
  min: {
    type: String,
    required: true
  },
  max: {
    type: String,
    required: true
  }
});

// Emits
const emit = defineEmits(['onClick']);

// Methods
const onClick = () => {
  emit('onClick');
};
</script>
