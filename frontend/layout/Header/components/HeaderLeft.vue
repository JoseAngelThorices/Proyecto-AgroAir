<template>
  <div class="navbar-left">
    <button
      type="button"
      class="menu-btn"
      @click="$emit('open-sidebar')"
      aria-label="Abrir menú"
    >
      <img :src="menuIcon" alt="Menú" class="menu-icon" />
    </button>
  </div>
</template>

<script setup>
const menuIcon = '/media/icon/menu.png'
</script>
