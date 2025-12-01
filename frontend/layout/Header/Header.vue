<template>
  <header class="site-header">
    <nav class="navbar">

      <HeaderLeft @open-sidebar="$emit('open-sidebar')" />

      <HeaderCenter :pageTitle="pageTitle" />

      <HeaderRight
        :useCameraIcon="useCameraIcon"
        @header-icon-click="onHeaderIconClick"
      />

      <CameraModal />
    </nav>
  </header>
</template>

<script setup>
import { HeaderLeft, HeaderCenter, HeaderRight, CameraModal } from './components'
import useHeader from '@/composables/ui/useHeader'

const emit = defineEmits(['open-sidebar'])

const {
  pageTitle,
  useCameraIcon,
  onHeaderIconClick
} = useHeader()
</script>
