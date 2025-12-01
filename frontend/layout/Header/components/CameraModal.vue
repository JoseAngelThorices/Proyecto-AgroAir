<template>
  <teleport to="body">
    <div v-if="modalOpen" class="camera-modal" @click="close">
      <div class="camera-content" @click.stop>

        <!-- Selección zona -->
        <div class="zone-selector">
          <label for="zoneSelectHeader">Seleccionar zona:</label>
          <select id="zoneSelectHeader" v-model="selectedZoneId">
            <option value="" disabled>-- Selecciona una zona --</option>
            <option v-for="z in zones" :key="z.id" :value="z.id">
              Zona {{ z.id }} - {{ z.name || z.code }}
            </option>
          </select>
        </div>

        <!-- Error -->
        <div v-if="showZoneError" class="zone-error-message">
          <el-icon><WarningFilled /></el-icon>
          <span>Por favor, selecciona una zona antes de tomar la foto.</span>
        </div>

        <!-- Video + Botón cambiar cámara -->
        <div class="video-container">
          <video
            v-show="!previewImage"
            ref="video"
            autoplay
            playsinline
            muted
            class="camera-video"
          ></video>

          <button
            v-if="devices.length > 1"
            v-show="!previewImage"
            @click="changeCamera"
            class="change-camera-btn"
            title="Cambiar Cámara"
          >
            <img :src="cambiarCamaraIcon" alt="Cambiar cámara" class="change-camera-icon" />
          </button>
        </div>

        <input
          ref="fileCapture"
          type="file"
          accept="image/*"
          capture="environment"
          style="display:none"
          @change="onFileSelected"
        />

        <canvas ref="canvas" style="display:none;"></canvas>

        <!-- Slider tipo foto -->
        <div v-show="!previewImage" class="photo-type-slider">
          <div class="slider-container">
            <div
              class="slider-background"
              :class="{ 'slider-right': photoType === 'counter' }"
            ></div>
            <button
              @click="photoType = 'evolution'"
              class="slider-option"
              :class="{ 'active': photoType === 'evolution' }"
            >
              Cultivo
            </button>
            <button
              @click="photoType = 'counter'"
              class="slider-option"
              :class="{ 'active': photoType === 'counter' }"
            >
              Contador
            </button>
          </div>
        </div>

        <!-- Botones acción -->
        <div v-show="!previewImage" class="camera-action-buttons">
          <button @click="takePhoto" class="take-btn">Tomar Foto</button>
          <button @click="close" class="cancel-btn">Cancelar</button>
        </div>

        <!-- Previsualización -->
        <div v-if="previewImage" class="preview">
          <img :src="previewImage" alt="Previsualización" class="preview-img" />
          <div class="preview-info">
            <p><strong>Zona:</strong> {{ getSelectedZoneName() }}</p>
            <p>
              <strong>Tipo:</strong>
              {{ photoType === 'evolution' ? 'Cobertura vegetal' : 'Contador' }}
            </p>
          </div>
          <div class="preview-controls">
            <button @click="cancelPhoto" class="cancel-btn">✗ Repetir</button>
            <button @click="confirmPhoto" class="confirm-btn" :disabled="!selectedZoneId">
              ✓ Guardar
            </button>
          </div>
        </div>

      </div>
    </div>
  </teleport>
</template>

<script setup>
import { WarningFilled } from '@element-plus/icons-vue';
import {
  ref, nextTick
} from 'vue'

import useCameraModal from '@/composables/ui/useCameraModal'

const {
  modalOpen,
  video,
  canvas,
  fileCapture,
  previewImage,
  selectedZoneId,
  photoType,
  showZoneError,
  devices,
  zones,
  open,
  close,
  takePhoto,
  cancelPhoto,
  confirmPhoto,
  onFileSelected,
  changeCamera,
  getSelectedZoneName
} = useCameraModal()

const cambiarCamaraIcon = '/media/icon/cambiarcamara.png'
</script>
