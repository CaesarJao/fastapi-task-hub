<script setup>
defineProps({
  open: { type: Boolean, default: false },
  title: { type: String, default: '确认操作' },
  message: { type: String, default: '' },
  confirmText: { type: String, default: '确认删除' },
  loading: { type: Boolean, default: false },
})

const emit = defineEmits(['cancel', 'confirm'])
</script>

<template>
  <div v-if="open" class="modal-backdrop" @click.self="emit('cancel')">
    <div class="modal-card" style="max-width: 400px">
      <div class="modal-header">
        <h3>{{ title }}</h3>
        <button type="button" class="btn btn-ghost" @click="emit('cancel')">×</button>
      </div>
      <div class="modal-body">
        <p class="confirm-text">{{ message }}</p>
      </div>
      <div class="modal-footer">
        <button type="button" class="btn btn-secondary" :disabled="loading" @click="emit('cancel')">
          取消
        </button>
        <button type="button" class="btn btn-danger" :disabled="loading" @click="emit('confirm')">
          {{ loading ? '处理中...' : confirmText }}
        </button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.confirm-text {
  margin: 0;
  color: var(--text-secondary);
  line-height: 1.6;
}
</style>
