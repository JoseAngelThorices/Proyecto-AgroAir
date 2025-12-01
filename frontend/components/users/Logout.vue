<template>
  <div></div>
</template>

<script setup>
import AuthenticationService from '@/services/authentication'
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'

// Composables
const router = useRouter()

// Lifecycle
onMounted(() => {
  AuthenticationService.logout()
  router.push({ name: 'login' })
})
</script>
