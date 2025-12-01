<!-- Design System Components Example -->
<template>
  <div class="design-system-demo">
    <BaseCard title="Design System Components" subtitle="Ejemplos de uso de los componentes base">
      <div class="demo-section">
        <h4>Botones (BaseButton)</h4>
        <div class="button-examples">
          <BaseButton variant="primary">Primary</BaseButton>
          <BaseButton variant="secondary">Secondary</BaseButton>
          <BaseButton variant="success">Success</BaseButton>
          <BaseButton variant="danger">Danger</BaseButton>
          <BaseButton variant="warning">Warning</BaseButton>
          <BaseButton variant="info">Info</BaseButton>
          <BaseButton variant="outline-primary">Outline</BaseButton>
          <BaseButton variant="link">Link</BaseButton>
          <BaseButton variant="primary" loading loading-text="Cargando...">Loading</BaseButton>
        </div>
      </div>

      <div class="demo-section">
        <h4>Alertas (BaseAlert)</h4>
        <BaseAlert variant="success" title="Éxito" dismissible>
          Operación completada correctamente
        </BaseAlert>
        <BaseAlert variant="danger" title="Error">
          Ha ocurrido un error inesperado
        </BaseAlert>
        <BaseAlert variant="warning" title="Advertencia">
          Esta acción no se puede deshacer
        </BaseAlert>
        <BaseAlert variant="info">
          Información importante para el usuario
        </BaseAlert>
      </div>

      <div class="demo-section">
        <h4>Badges (BaseBadge)</h4>
        <div class="badge-examples">
          <BaseBadge variant="primary">Primary</BaseBadge>
          <BaseBadge variant="success" pill>Success Pill</BaseBadge>
          <BaseBadge variant="danger" outlined>Danger Outlined</BaseBadge>
          <BaseBadge variant="warning" size="large">Large Warning</BaseBadge>
        </div>
      </div>

      <div class="demo-section">
        <h4>Spinner (BaseSpinner)</h4>
        <div class="spinner-examples">
          <BaseSpinner size="small" />
          <BaseSpinner size="medium" variant="primary" />
          <BaseSpinner size="large" variant="success" />
        </div>
      </div>

      <div class="demo-section">
        <h4>Input (BaseInput)</h4>
        <BaseInput
          label="Nombre"
          placeholder="Ingresa tu nombre"
          help-text="Este campo es obligatorio"
        />
        <BaseInput
          label="Email"
          type="email"
          placeholder="tu@email.com"
          clearable
        />
      </div>

      <div class="demo-section">
        <h4>Select (BaseSelect)</h4>
        <BaseSelect
          label="País"
          placeholder="Selecciona un país"
          :options="countryOptions"
        />
      </div>
    </BaseCard>
  </div>
</template>

<script setup>
import {
    BaseAlert,
    BaseBadge,
    BaseButton,
    BaseCard,
    BaseInput,
    BaseSelect,
    BaseSpinner
} from '@/components/base';
import { ref } from 'vue';

// Datos de ejemplo
const countryOptions = ref([
  { value: 'es', label: 'España' },
  { value: 'mx', label: 'México' },
  { value: 'ar', label: 'Argentina' },
  { value: 'co', label: 'Colombia' },
  { value: 'pe', label: 'Perú' }
])
</script>

<style scoped>
.design-system-demo {
  padding: 2rem;
  max-width: 1200px;
  margin: 0 auto;
}

.demo-section {
  margin-bottom: 2rem;
}

.demo-section h4 {
  margin-bottom: 1rem;
  color: #495057;
  font-size: 1.1rem;
  font-weight: 600;
}

.button-examples,
.badge-examples,
.spinner-examples {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  align-items: center;
}

.spinner-examples {
  gap: 1rem;
}
</style>