<template>
  <li>
    <router-link
      v-if="enabled"
      :to="to"
      @click="$emit('close')"
    >
      {{ label }}
    </router-link>

    <button
      v-else
      class="disabled-link"
      :aria-disabled="true"
      @click="$emit('disabledClick')"
    >
      {{ label }}
    </button>
  </li>
</template>

<script setup>
defineProps({
  label: String,
  enabled: Boolean,
  to: Object
})
defineEmits(['close', 'disabledClick'])
</script>
