import { defineStore } from 'pinia'
export const useEventsStore = defineStore('events', () => {
  const listeners = new Map()
  function on(type, handler){ if(!listeners.has(type)) listeners.set(type,new Set()); listeners.get(type).add(handler); return ()=>off(type,handler) }
  function off(type, handler){ const s=listeners.get(type); if(!s) return; if(!handler){listeners.delete(type);return} s.delete(handler); if(!s.size) listeners.delete(type) }
  function emit(type, payload){ const s=listeners.get(type); if(!s) return; for(const h of Array.from(s)){ try{h(payload)}catch(e){console.error(`[events:${type}]`,e)} } }
  return { on, off, emit }
})
