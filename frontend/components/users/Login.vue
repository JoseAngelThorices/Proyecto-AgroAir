<template>
  <div class="login-page">
    <section class="login-section">
      <div class="duotone">
        <div class="logo">
          <img :src="logoIcon" alt="Logo" />
        </div>
      </div>

      <div class="mask">
        <div class="mask-top"></div>
        <div class="mask-center"></div>
        <div class="mask-bottom"></div>
      </div>

      <div class="login-form">
        <form @submit.prevent="login">
          <!-- errores -->
          <el-alert
            v-for="key in loginErrors"
            :key="key"
            :title="errorTitle[key]"
            :description="errors[key].join('. ')"
            :closable="false"
            class="login-error"
            type="error"
            show-icon
          />

          <!-- usuario -->
          <div class="form-group">
            <input
              v-model="input.username"
              :placeholder="$t('Username')"
              :class="{ invalid: hasError('username') }"
              class="form-control"
              type="text"
              name="username"
              autocomplete="username"
            />
          </div>

          <!-- contraseña con botón -->
          <div class="form-group password-group">
            <input
              v-model="input.password"
              :placeholder="$t('Password')"
              :class="{ invalid: hasError('password') }"
              class="form-control password-input"
              :type="showPassword ? 'text' : 'password'"
              name="password"
              autocomplete="current-password"
            />

            <button
              type="button"
              class="toggle-pass"
              @click="showPassword = !showPassword"
              :aria-label="showPassword ? $t('Hide password') : $t('Show password')"
              :title="showPassword ? $t('Hide password') : $t('Show password')"
            >
              <span v-if="!showPassword">🚫​</span>
              <span v-else>👁️</span>
            </button>
          </div>

          <!-- botón submit -->
          <button type="submit" class="btn btn-primary">
            {{ $t('Login') }}
          </button>
        </form>
      </div>
    </section>
  </div>
</template>

<script setup>
import AuthenticationService from '@/services/authentication'
import { ElAlert } from 'element-plus'
import { computed, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRouter } from 'vue-router'

// Imagen desde public
const logoIcon = '/media/icon/logo_AgroAir_white.png'

// Composables
const router = useRouter()
const { t } = useI18n()

// Reactive data
const input = ref({
  username: '',
  password: ''
})
const showPassword = ref(false)
const errors = ref({})

// Computed properties
const errorTitle = computed(() => ({
  password: t('Password'),
  username: t('Username'),
  non_field_errors: t('Authentication error')
}))

const loginErrors = computed(() => Object.keys(errors.value))

// Methods
const login = async () => {
  try {
    await AuthenticationService.login(input.value)
    
    // Asegurar que el token esté guardado antes de navegar
    await new Promise(resolve => setTimeout(resolve, 100))
    
    // Obtener información del usuario (incluye is_staff)
    try {
      const userInfo = await AuthenticationService.getUserInfo()
    } catch (userInfoError) {
      console.error('❌ Error loading user info:', userInfoError)
      console.error('Response:', userInfoError.response?.data)
      // Continuar de todos modos, el usuario puede iniciar sesión
    }
    
    // Verificar que el token esté en localStorage
    const token = localStorage.getItem('jwt_token')
    if (!token) {
      throw new Error('Token no guardado correctamente')
    }
    
    router.push({ name: 'home' })
  } catch (err) {
    console.error('❌ Login error:', err)
    errors.value = err.response?.data || { non_field_errors: [err.message] }
  }
}

const hasError = (field) => {
  return (
    errors.value.hasOwnProperty(field) ||
    errors.value.hasOwnProperty('non_field_errors')
  )
}
</script>
