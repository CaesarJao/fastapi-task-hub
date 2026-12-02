<script setup>
import { useToast } from '../composables/useToast'

const { toasts, dismiss } = useToast()
</script>

<template>
  <div class="toast-stack" aria-live="polite">
    <div
      v-for="item in toasts"
      :key="item.id"
      class="toast-item"
      :class="`toast-${item.type}`"
      @click="dismiss(item.id)"
    >
      <span class="toast-text">{{ item.message }}</span>
      <button type="button" class="toast-close" aria-label="关闭">×</button>
    </div>
  </div>
</template>

<style scoped>
.toast-stack {
  position: fixed;
  top: 20px;
  right: 20px;
  display: flex;
  flex-direction: column;
  gap: 10px;
  z-index: 2000;
  max-width: 360px;
}

.toast-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 12px 16px;
  border-radius: 10px;
  color: #fff;
  font-size: 14px;
  box-shadow: 0 10px 25px rgba(15, 23, 42, 0.18);
  cursor: pointer;
}

.toast-success {
  background: #15803d;
}

.toast-error {
  background: #dc2626;
}

.toast-info {
  background: #334155;
}

.toast-close {
  border: none;
  background: transparent;
  color: rgba(255, 255, 255, 0.85);
  font-size: 18px;
  line-height: 1;
  cursor: pointer;
  padding: 0;
}
</style>
