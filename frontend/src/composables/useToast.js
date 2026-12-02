import { reactive } from 'vue'

const state = reactive({
  toasts: [],
})

let seed = 1

export function useToast() {
  function show(message, type = 'info', duration = 3200) {
    const id = seed++
    state.toasts.push({ id, message, type })
    window.setTimeout(() => {
      dismiss(id)
    }, duration)
  }

  function dismiss(id) {
    const idx = state.toasts.findIndex((item) => item.id === id)
    if (idx !== -1) state.toasts.splice(idx, 1)
  }

  return {
    toasts: state.toasts,
    dismiss,
    success: (msg) => show(msg, 'success'),
    error: (msg) => show(msg, 'error', 4200),
    info: (msg) => show(msg, 'info'),
  }
}
