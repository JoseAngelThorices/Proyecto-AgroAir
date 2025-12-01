<template>
  <div :class="[sidebarOpen ? 'sidebar-open' : 'sidebar-closed' ]"
       class="site-wrapper">

    <nav :style="{ display: showAdmin }"
         class="sidebar">
      <div class="responsive-control"
           @click="setSidebar(!sidebarOpen)"><i class="icon icon-arrow-left"></i></div>
      <slot name="sidebar">
      </slot>
    </nav>

    <main class="content">
      <slot name="content">
      </slot>
    </main>
  </div>
</template>

<script setup>
import { onBeforeMount, ref } from 'vue';

// State
const sidebarOpen = ref(false);
const showAdmin = ref('none !important');

// Lifecycle
onBeforeMount(() => {
  const str = window.location.href;
  const substr = 'admin';
  const is_included = str.includes(substr);
  // Mostrar sidebar en páginas normales, ocultar solo en admin
  if (is_included) {
    showAdmin.value = 'none !important';
  } else {
    showAdmin.value = 'block';
  }
});

// Methods
const setSidebar = (value) => {
  sidebarOpen.value = value;
};

// Expose methods for parent components
defineExpose({
  setSidebar
});
</script>
