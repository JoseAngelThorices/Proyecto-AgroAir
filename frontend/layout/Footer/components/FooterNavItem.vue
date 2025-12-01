<template>
  <li class="nav-item">

    <router-link
      v-if="enabled"
      :to="to"
      class="nav-link"
    >
      <div class="footer-icon-link">
        <img :src="icon" class="footer-icon" :alt="label" />
        <span>{{ label }}</span>
      </div>
    </router-link>

    <span
      v-else
      class="nav-link disabled"
      role="link"
      aria-disabled="true"
    >
      <div class="footer-icon-link">
        <img :src="icon" class="footer-icon" :alt="label" />
        <span>{{ label }}</span>
      </div>
    </span>

  </li>
</template>

<script setup>
defineProps({
  label: String,
  to: [String, Object],
  icon: String,
  enabled: Boolean
})
</script>
