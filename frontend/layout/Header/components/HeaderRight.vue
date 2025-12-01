<template>
  <div class="navbar-right">
    <button
      class="header-icon-btn"
      @click="$emit('header-icon-click')"
      :title="useCameraIcon ? 'Tomar foto' : 'AgroAir'"
    >
      <span v-if="useCameraIcon">
        <img :src="cameraIcon" alt="Cámara" class="camera-icon" />
      </span>

      <span v-else>
        <router-link :to="{ name: 'home' }" class="navbar-brand">
          <img :src="agroairIcon" alt="AgroAir" />
        </router-link>
      </span>
    </button>
  </div>
</template>

<script setup>
const agroairIcon = '/media/icon/agroair.png'
const cameraIcon = '/media/icon/camera.png'

defineProps({
  useCameraIcon: { type: Boolean, required: true }
})

defineEmits(['header-icon-click'])
</script>
