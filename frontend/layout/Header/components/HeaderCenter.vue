<template>
  <div class="navbar-center">
    <h1 class="page-title">{{ pageTitle }}</h1>
  </div>
</template>

<script setup>
defineProps({
  pageTitle: { type: String, required: true }
})
</script>
