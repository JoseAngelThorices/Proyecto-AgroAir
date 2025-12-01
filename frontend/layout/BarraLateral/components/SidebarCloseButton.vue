<template>
  <button class="close-btn" @click="$emit('close')" aria-label="Cerrar">
    <img src="/media/icon/close.png" alt="Cerrar" />
  </button>
</template>

<script setup>
defineEmits(['close'])
</script>
