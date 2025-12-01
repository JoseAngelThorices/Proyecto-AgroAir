# Componentes Agrícolas - AgroAir Platform

Este directorio contiene una suite completa de componentes Vue 3 especializados para la gestión agrícola en la plataforma AgroAir. Los componentes están diseñados para proporcionar una interfaz intuitiva y rica en funcionalidades para agricultores y gestores de fincas.

## 📁 Estructura de Componentes

```
components/
├── base/                          # Componentes base reutilizables
│   ├── BaseCard.vue
│   ├── BaseBadge.vue
│   ├── BaseButton.vue
│   └── BaseAlert.vue
├── features/                      # Componentes específicos del negocio agrícola
│   ├── farmlands/
│   │   └── FarmCard.vue          # Visualización de fincas
│   ├── sensors/
│   │   └── SensorCard.vue        # Monitoreo de sensores
│   ├── soil/
│   │   └── SoilAnalysisCard.vue  # Análisis de suelo
│   ├── crops/
│   │   └── CropStatusWidget.vue  # Estado de cultivos
│   └── weather/
│       ├── WeatherWidget.vue     # Información meteorológica
│       ├── icons/                # Iconos meteorológicos SVG
│       └── index.js              # Exportaciones de iconos
└── examples/
    └── AgriculturalDashboard.vue # Ejemplo de uso completo
```

## 🚀 Componentes Disponibles

### 1. FarmCard
**Ubicación:** `features/farmlands/FarmCard.vue`

Visualiza información completa de una finca agrícola incluyendo:
- Estado general de la finca
- Resumen de sensores instalados
- Estado del sistema de riego
- Análisis de suelo más reciente
- Área y ubicación
- Tipo de cultivo principal

**Props principales:**
- `farm`: Objeto con datos de la finca
- `sensors`: Array de sensores asociados
- `irrigationStatus`: Estado del sistema de riego
- `soilAnalysis`: Último análisis de suelo

**Eventos:**
- `view-details`: Ver detalles completos
- `manage-irrigation`: Gestionar riego
- `view-analytics`: Ver análisis y métricas

### 2. SensorCard
**Ubicación:** `features/sensors/SensorCard.vue`

Muestra el estado y lecturas de sensores IoT:
- Nivel de batería y estado de conexión
- Últimas lecturas (temperatura, humedad, etc.)
- Estado de calibración
- Alertas activas
- Tendencias de datos

**Props principales:**
- `sensor`: Información del sensor
- `readings`: Lecturas actuales y estadísticas
- `alerts`: Alertas activas del sensor

**Eventos:**
- `view-details`: Ver detalles del sensor
- `calibrate`: Iniciar calibración
- `view-history`: Ver historial de lecturas

### 3. SoilAnalysisCard
**Ubicación:** `features/soil/SoilAnalysisCard.vue`

Presenta análisis completos del suelo con:
- Escala visual de pH interactiva
- Estado de nutrientes principales
- Textura del suelo
- Materia orgánica
- Conductividad eléctrica
- Recomendaciones personalizadas

**Props principales:**
- `analysis`: Datos del análisis de suelo
- `recommendations`: Recomendaciones basadas en el análisis

**Eventos:**
- `view-details`: Ver análisis completo
- `apply-recommendations`: Aplicar recomendaciones
- `schedule-analysis`: Programar nuevo análisis

### 4. CropStatusWidget
**Ubicación:** `features/crops/CropStatusWidget.vue`

Muestra el estado detallado de cultivos:
- Progreso del ciclo de crecimiento
- Condiciones ambientales actuales
- Alertas y tareas pendientes
- Estadísticas de riego y crecimiento
- Información nutricional

**Props principales:**
- `cropType`: Tipo de cultivo
- `plantingDate`: Fecha de siembra
- `expectedHarvestDate`: Fecha esperada de cosecha
- `currentConditions`: Condiciones ambientales
- `alerts`: Alertas activas
- `upcomingTasks`: Tareas programadas

**Eventos:**
- `view-details`: Ver detalles del cultivo
- `manage`: Gestionar cultivo
- `view-analytics`: Ver análisis del cultivo

### 5. WeatherWidget
**Ubicación:** `features/weather/WeatherWidget.vue`

Proporciona información meteorológica agrícola:
- Condiciones actuales con iconos
- Pronóstico por horas
- Alertas meteorológicas
- Impacto agrícola (riego, heladas, sequía)
- Recomendaciones basadas en el clima

**Props principales:**
- `currentWeather`: Datos meteorológicos actuales
- `hourlyForecast`: Pronóstico por horas
- `alerts`: Alertas meteorológicas
- `recommendations`: Recomendaciones agrícolas

**Eventos:**
- `view-forecast`: Ver pronóstico extendido
- `refresh`: Actualizar datos
- `view-details`: Ver detalles meteorológicos

## 🎨 Características de Diseño

### Tema y Estilos
- **Diseño responsivo** para móviles y desktop
- **Soporte para tema oscuro** automático
- **Paleta de colores agrícola** (verdes, azules, tierras)
- **Iconografía SVG** personalizada
- **Animaciones sutiles** para mejor UX

### Componentes Base
Los componentes utilizan una librería base consistente:
- `BaseCard`: Contenedor principal con variantes
- `BaseBadge`: Etiquetas con colores semánticos
- `BaseButton`: Botones con múltiples estilos
- `BaseAlert`: Notificaciones y alertas

## 📊 Datos de Ejemplo

El archivo `examples/AgriculturalDashboard.vue` incluye datos de ejemplo completos para todos los componentes, mostrando cómo integrar la suite completa en un dashboard agrícola.

## 🚀 Uso Básico

```vue
<template>
  <div class="dashboard">
    <!-- Finca -->
    <FarmCard
      :farm="selectedFarm"
      :sensors="farmSensors"
      :irrigation-status="irrigationData"
      :soil-analysis="latestSoilAnalysis"
      @view-details="handleFarmDetails"
    />

    <!-- Sensor -->
    <SensorCard
      :sensor="sensorData"
      :readings="sensorReadings"
      :alerts="sensorAlerts"
      @calibrate="handleCalibration"
    />

    <!-- Análisis de Suelo -->
    <SoilAnalysisCard
      :analysis="soilData"
      :recommendations="soilRecommendations"
      @apply-recommendations="handleRecommendations"
    />

    <!-- Cultivo -->
    <CropStatusWidget
      :crop-type="cropType"
      :planting-date="plantingDate"
      :current-conditions="currentConditions"
      :alerts="cropAlerts"
      @manage="handleCropManagement"
    />

    <!-- Clima -->
    <WeatherWidget
      :current-weather="weatherData"
      :hourly-forecast="forecastData"
      :alerts="weatherAlerts"
      @refresh="refreshWeather"
    />
  </div>
</template>

<script setup>
import {
  FarmCard,
  SensorCard,
  SoilAnalysisCard,
  CropStatusWidget,
  WeatherWidget
} from '@/components/features'
</script>
```

## 🔧 Instalación y Dependencias

### Dependencias Requeridas
```json
{
  "dependencies": {
    "vue": "^3.0.0",
    "date-fns": "^2.29.0"
  }
}
```

### Estructura de Imports
```javascript
// Importar componentes individuales
import FarmCard from '@/components/features/farmlands/FarmCard.vue'
import SensorCard from '@/components/features/sensors/ui/SensorCard.vue'
import SoilAnalysisCard from '@/components/features/soil/SoilAnalysisCard.vue'
import CropStatusWidget from '@/components/features/crops/CropStatusWidget.vue'
import WeatherWidget from '@/components/features/weather/WeatherWidget.vue'

// O importar desde índices (si se crean)
import { FarmCard, SensorCard, SoilAnalysisCard } from '@/components/features'
```

## 🌱 Casos de Uso Agrícolas

### Monitoreo de Fincas
- Visualización de múltiples fincas en dashboard
- Estado en tiempo real de sensores
- Gestión integrada de riego

### Gestión de Cultivos
- Seguimiento del ciclo de crecimiento
- Alertas de condiciones ambientales
- Recomendaciones de riego y fertilización

### Análisis de Suelo
- Interpretación visual de parámetros
- Recomendaciones automáticas
- Historial de análisis

### Meteorología Agrícola
- Impacto del clima en cultivos
- Alertas de condiciones extremas
- Planificación basada en pronósticos

## 🔄 Personalización

Los componentes están diseñados para ser altamente personalizables:

### Variantes de Color
```vue
<FarmCard variant="success" />
<SensorCard variant="warning" />
```

### Comportamiento Interactivo
```vue
<FarmCard :hover="true" :clickable="true" />
```

### Temas
Los componentes soportan automáticamente temas oscuro/claro basados en las preferencias del sistema.

## 📱 Responsive Design

Todos los componentes están optimizados para:
- **Móviles**: Layouts apilados, texto legible
- **Tablets**: Grid de 2 columnas
- **Desktop**: Grid de múltiples columnas
- **Pantallas grandes**: Layouts expansivos

## 🚀 Próximos Pasos

- [ ] Crear componentes de formularios agrícolas
- [ ] Añadir gráficos y visualizaciones avanzadas
- [ ] Implementar notificaciones push
- [ ] Crear componentes de planificación de cultivos
- [ ] Añadir soporte para mapas integrados

---

**Desarrollado para AgroAir Platform** - Gestión agrícola inteligente con tecnología IoT.