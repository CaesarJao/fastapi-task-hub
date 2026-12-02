<script setup>
import { reactive, ref, watch } from 'vue'

const props = defineProps({
  open: { type: Boolean, default: false },
  item: { type: Object, default: null },
  submitting: { type: Boolean, default: false },
})

const emit = defineEmits(['close', 'submit'])

const form = reactive({
  title: '',
  description: '',
  priority: 2,
  status: 'PENDING',
})

const titleError = ref('')

watch(
  () => [props.open, props.item],
  ([isOpen]) => {
    if (!isOpen) return
    titleError.value = ''
    if (props.item) {
      form.title = props.item.title || ''
      form.description = props.item.description || ''
      form.priority = Number(props.item.priority || 1)
      form.status = props.item.status || 'PENDING'
    } else {
      form.title = ''
      form.description = ''
      form.priority = 2
      form.status = 'PENDING'
    }
  },
  { immediate: true },
)

function handleSubmit() {
  if (!form.title.trim()) {
    titleError.value = '请输入标题'
    return
  }
  titleError.value = ''
  const payload = {
    title: form.title.trim(),
    description: form.description.trim() || null,
    priority: Number(form.priority),
  }
  if (props.item) {
    payload.status = form.status
  }
  emit('submit', payload)
}
</script>

<template>
  <div v-if="open" class="modal-backdrop" @click.self="emit('close')">
    <div class="modal-card">
      <div class="modal-header">
        <h3>{{ item ? '编辑项目' : '新建项目' }}</h3>
        <button type="button" class="btn btn-ghost" @click="emit('close')">×</button>
      </div>

      <form @submit.prevent="handleSubmit">
        <div class="modal-body">
          <div class="field">
            <label for="item-title">标题 *</label>
            <input
              id="item-title"
              v-model="form.title"
              type="text"
              class="input"
              placeholder="例如：实现 POST /api/items 接口"
              maxlength="200"
              autofocus
            />
            <span v-if="titleError" class="field-error">{{ titleError }}</span>
          </div>

          <div class="field">
            <label for="item-desc">详细描述</label>
            <textarea
              id="item-desc"
              v-model="form.description"
              class="textarea"
              placeholder="补充任务细节、验收标准或备注（可选）"
            />
          </div>

          <div class="form-row">
            <div class="field">
              <label for="item-priority">优先级</label>
              <select id="item-priority" v-model.number="form.priority" class="select">
                <option :value="1">1 - 低</option>
                <option :value="2">2 - 中</option>
                <option :value="3">3 - 高</option>
              </select>
            </div>

            <div v-if="item" class="field">
              <label for="item-status">状态</label>
              <select id="item-status" v-model="form.status" class="select">
                <option value="PENDING">待处理 (PENDING)</option>
                <option value="IN_PROGRESS">进行中 (IN_PROGRESS)</option>
                <option value="COMPLETED">已完成 (COMPLETED)</option>
              </select>
            </div>
          </div>
        </div>

        <div class="modal-footer">
          <button type="button" class="btn btn-secondary" :disabled="submitting" @click="emit('close')">
            取消
          </button>
          <button type="submit" class="btn btn-primary" :disabled="submitting">
            {{ submitting ? '保存中...' : item ? '保存修改' : '立即创建' }}
          </button>
        </div>
      </form>
    </div>
  </div>
</template>

<style scoped>
.form-row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 14px;
}
</style>
