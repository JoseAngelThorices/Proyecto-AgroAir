import { defineStore } from 'pinia'
import Swal from 'sweetalert2'
import 'sweetalert2/dist/sweetalert2.min.css'

export const useNotificationsStore = defineStore('notifications', {
  state: () => ({ list: [] }),
  actions: {
    toast(title, icon='success', ms=2500){ return Swal.fire({ title, icon, toast:true, position:'top-end', showConfirmButton:false, timer:ms })},
    success(t, text=''){ return Swal.fire({ icon:'success', title:t, text })},
    error(t, text=''){ return Swal.fire({ icon:'error', title:t, text })},
    warning(t, text=''){ return Swal.fire({ icon:'warning', title:t, text })},
    info(t, text=''){ return Swal.fire({ icon:'info', title:t, text })},
    async confirm(t='¿Confirmar?', text=''){ const r = await Swal.fire({ title:t, text, icon:'question', showCancelButton:true, confirmButtonText:'Sí', cancelButtonText:'Cancelar' }); return r.isConfirmed }
  }
})
