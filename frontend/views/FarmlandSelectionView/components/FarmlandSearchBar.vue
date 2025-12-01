<template>
  <div class="input-group mb-3 search-bar">
    <div class="search-wrapper">
      <img :src="icon" alt="Buscar" class="search-icon-in" />
      <input
        ref="inputRef"
        class="search-input"
        :value="modelValue"
        :placeholder="placeholder"
        @input="$emit('update:modelValue', $event.target.value.trimStart())"
        aria-label="Buscar fincas"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick } from 'vue'
const DEFAULT_ICON = '/media/icon/lupabuscar.png'

const props = defineProps({
  modelValue: { type: String, default: '' },
  placeholder: { type: String, default: '' },
  icon: { type: String, default: DEFAULT_ICON },
})
const emit = defineEmits(['update:modelValue', 'clear'])
const inputRef = ref(null)
function clear () {
  emit('update:modelValue', '')
  emit('clear')
  nextTick(() => inputRef.value?.focus?.())
}
</script>


