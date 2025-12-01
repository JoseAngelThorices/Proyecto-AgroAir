<template>
  <a
    class="whatsapp"
    :href="href"
    target="_blank"
    rel="noopener"
    aria-label="WhatsApp"
    @click="$emit('close')"
  >
    <img src="/media/icon/whatsapp.png" alt="WhatsApp" />
  </a>
</template>

<script setup>
defineProps({ href: String })
defineEmits(['close'])
</script>
