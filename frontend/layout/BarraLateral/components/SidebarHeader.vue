<template>
  <div class="side-header">
    <img :src="logo" alt="AgroAir" class="brand" />
  </div>
</template>

<script setup>
defineProps({ logo: String })
</script>
