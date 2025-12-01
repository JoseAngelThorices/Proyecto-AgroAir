import { ref, nextTick, onBeforeUnmount, onMounted, computed } from 'vue'
import axios from 'axios'
import { useRoute } from 'vue-router'
import { useFarmlandsStore } from '@/stores/farmlands'

export default function useCameraModal() {
  const route = useRoute()
  const farmlandsStore = useFarmlandsStore()

  // REFS DOM
  const video = ref(null)
  const canvas = ref(null)
  const fileCapture = ref(null)

  // STATE
  const modalOpen = ref(false)
  const stream = ref(null)
  const previewImage = ref(null)
  const selectedZoneId = ref('')
  const photoType = ref('evolution')
  const showZoneError = ref(false)
  const devices = ref([])
  const zones = computed(() => farmlandsStore.zones || [])

  // -----------------------------------------------
  // LISTENERS
  // -----------------------------------------------
  onMounted(() => {
    window.addEventListener('open-camera-modal', handleOpenEvent)
  })

  onBeforeUnmount(() => {
    window.removeEventListener('open-camera-modal', handleOpenEvent)
    stopCamera()
  })

  // -----------------------------------------------
  // Evento global enviado desde useHeader
  // -----------------------------------------------
  const handleOpenEvent = () => {
    const farmlandCode =
      farmlandsStore.selectedFarmland?.code ||
      route.params?.farmland ||
      null

    if (!farmlandCode) {
      console.warn("Intento de usar cámara fuera de una finca")
      return
    }

    open()
  }

  // -----------------------------------------------
  // CAMERA CONTROLS
  // -----------------------------------------------
  const stopCamera = () => {
    if (stream.value) {
      stream.value.getTracks().forEach(t => t.stop())
      stream.value = null
    }
  }

  const startStream = async (constraints) => {
    stopCamera()

    stream.value = await navigator.mediaDevices.getUserMedia(constraints)
    const el = video.value
    el.srcObject = stream.value
    await el.play().catch(() => {})
  }

  // -----------------------------------------------
  // OPEN MODAL
  // -----------------------------------------------
  const open = async () => {
    modalOpen.value = true
    document.body.classList.add('modal-open')

    previewImage.value = null
    selectedZoneId.value = ''
    showZoneError.value = false
    devices.value = []

    await nextTick()

    try {
      await startStream({ video: { facingMode: 'environment' } })

      const list = await navigator.mediaDevices.enumerateDevices()
      devices.value = list.filter(d => d.kind === 'videoinput')
    } catch (err) {
      fileCapture.value?.click()
    }
  }

  // -----------------------------------------------
  // CLOSE MODAL
  // -----------------------------------------------
  const close = () => {
    stopCamera()

    modalOpen.value = false
    document.body.classList.remove('modal-open')

    previewImage.value = null
    selectedZoneId.value = ''
    showZoneError.value = false
    photoType.value = 'evolution'
    devices.value = []

    if (fileCapture.value) fileCapture.value.value = ''
  }

  // -----------------------------------------------
  // TAKE PHOTO
  // -----------------------------------------------
  const takePhoto = () => {
    if (!selectedZoneId.value) {
      showZoneError.value = true
      setTimeout(() => (showZoneError.value = false), 3000)
      return
    }

    const c = canvas.value
    const ctx = c.getContext('2d')

    c.width = video.value.videoWidth
    c.height = video.value.videoHeight

    ctx.drawImage(video.value, 0, 0)

    previewImage.value = c.toDataURL('image/jpeg')
  }

  const cancelPhoto = () => {
    previewImage.value = null
  }

  // -----------------------------------------------
  // SUBIR FOTO
  // -----------------------------------------------
  const confirmPhoto = async () => {
    const farmlandCode =
      farmlandsStore.selectedFarmland?.code ||
      route.params?.farmland ||
      null

    if (!farmlandCode) {
      alert("Finca no identificada, imposible subir.")
      return
    }

    const canvasEl = canvas.value

    canvasEl.toBlob(
      async (blob) => {
        try {
          const formData = new FormData()
          formData.append('photo', blob, 'photo.jpg')

          const zoneId = selectedZoneId.value

          if (zoneId) {
            const url = `farmlands/${encodeURIComponent(
              farmlandCode
            )}/zones/${zoneId}/upload/${photoType.value}/`

            const response = await axios.post(url, formData, {
              headers: { 'Content-Type': 'multipart/form-data' }
            })

            window.dispatchEvent(
              new CustomEvent('camera-uploaded', {
                detail: {
                  success: true,
                  zoneId,
                  photoType: photoType.value,
                  response: response.data
                }
              })
            )

            close()
          } else {
            alert('No hay zona seleccionada')
          }
        } catch (error) {
          let message = 'Error al subir la foto'

          if (error?.response) {
            if (error.response.status === 400) message = 'Error de validación'
            else if (error.response.status === 413) message = 'Foto demasiado grande'
            else if (error.response.status === 500) message = 'Error del servidor'
            else
              message =
                error.response.data?.detail ||
                error.response.data?.message ||
                error.message
          }

          window.dispatchEvent(
            new CustomEvent('camera-uploaded', {
              detail: { success: false, error }
            })
          )

          alert(message)
        }
      },
      'image/jpeg',
      0.8
    )
  }

  // -----------------------------------------------
  // Archivo de entrada
  // -----------------------------------------------
  const onFileSelected = (e) => {
    const file = e.target.files?.[0]
    if (!file) return close()

    const reader = new FileReader()
    reader.onload = () => {
      previewImage.value = reader.result
    }
    reader.readAsDataURL(file)
  }

  // -----------------------------------------------
  // Cambiar cámara  
  // -----------------------------------------------
  const changeCamera = async () => {
    if (devices.value.length <= 1) return

    const currentTrack = stream.value?.getVideoTracks()[0]
    const currentDeviceId = currentTrack?.getSettings()?.deviceId

    const currentIndex = devices.value.findIndex(
      d => d.deviceId === currentDeviceId
    )

    const nextIndex = (currentIndex + 1) % devices.value.length

    await startStream({
      video: { deviceId: { exact: devices.value[nextIndex].deviceId } }
    })
  }

  const getSelectedZoneName = () => {
    const zone = zones.value.find(z => z.id == selectedZoneId.value)
    return zone ? zone.name || zone.code : 'Ninguna'
  }

  // -----------------------------------------------
  // EXPORT
  // -----------------------------------------------
  return {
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
  }
}
