<script setup>
import { onMounted, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { login, register } from '../api/auth'
import { checkHealth } from '../api/client'
import { useToast } from '../composables/useToast'

const router = useRouter()
const route = useRoute()
const toast = useToast()

const mode = ref('login') // 'login' | 'register'
const loading = ref(false)
const healthStatus = ref('checking') // 'checking' | 'online' | 'offline'

const form = reactive({
  email: '',
  password: '',
  name: '',
})

const errors = reactive({
  email: '',
  password: '',
})

async function probeBackend() {
  healthStatus.value = 'checking'
  try {
    await checkHealth()
    healthStatus.value = 'online'
  } catch {
    healthStatus.value = 'offline'
  }
}

function switchMode(nextMode) {
  mode.value = nextMode
  errors.email = ''
  errors.password = ''
}

function validate() {
  let ok = true
  errors.email = ''
  errors.password = ''

  const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
  if (!form.email.trim() || !emailPattern.test(form.email.trim())) {
    errors.email = '请输入有效的邮箱地址'
    ok = false
  }
  if (!form.password || form.password.length < 6) {
    errors.password = '密码长度至少为 6 位'
    ok = false
  }
  return ok
}

async function handleSubmit() {
  if (!validate()) return

  loading.value = true
  try {
    if (mode.value === 'login') {
      await login({ email: form.email, password: form.password })
      toast.success('登录成功')
    } else {
      await register({
        email: form.email,
        password: form.password,
        name: form.name,
      })
      toast.success('注册成功，已自动登录')
    }
    const redirect = typeof route.query.redirect === 'string' ? route.query.redirect : '/dashboard'
    router.replace(redirect)
  } catch (err) {
    toast.error(err.message || '操作失败，请检查后端接口')
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  probeBackend()
})
</script>

<template>
  <div class="auth-page">
    <div class="auth-card">
      <div class="auth-top">
        <div class="brand">
          <div class="brand-logo">TF</div>
          <div>
            <h1>TaskFlow</h1>
            <p>全栈项目联调前端 · Vue 3</p>
          </div>
        </div>

        <button
          type="button"
          class="health-pill"
          :class="healthStatus"
          title="点击重新检测 GET /api/health"
          @click="probeBackend"
        >
          <span class="health-dot" />
          <span v-if="healthStatus === 'checking'">检测后端...</span>
          <span v-else-if="healthStatus === 'online'">后端已连通</span>
          <span v-else>后端未连通</span>
        </button>
      </div>

      <div class="tabs">
        <button
          type="button"
          class="tab-btn"
          :class="{ active: mode === 'login' }"
          @click="switchMode('login')"
        >
          登录账号
        </button>
        <button
          type="button"
          class="tab-btn"
          :class="{ active: mode === 'register' }"
          @click="switchMode('register')"
        >
          注册新账号
        </button>
      </div>

      <form @submit.prevent="handleSubmit">
        <div v-if="mode === 'register'" class="field">
          <label for="auth-name">昵称（可选）</label>
          <input
            id="auth-name"
            v-model="form.name"
            type="text"
            class="input"
            placeholder="例如：张三"
          />
        </div>

        <div class="field">
          <label for="auth-email">邮箱 *</label>
          <input
            id="auth-email"
            v-model="form.email"
            type="email"
            class="input"
            placeholder="you@example.com"
            autocomplete="email"
          />
          <span v-if="errors.email" class="field-error">{{ errors.email }}</span>
        </div>

        <div class="field">
          <label for="auth-password">密码 *</label>
          <input
            id="auth-password"
            v-model="form.password"
            type="password"
            class="input"
            placeholder="至少 6 位字符"
            :autocomplete="mode === 'login' ? 'current-password' : 'new-password'"
          />
          <span v-if="errors.password" class="field-error">{{ errors.password }}</span>
        </div>

        <button type="submit" class="btn btn-primary submit-btn" :disabled="loading">
          {{ loading ? '提交中...' : mode === 'login' ? '登录进入工作台' : '注册并登录' }}
        </button>
      </form>

      <div class="auth-tip">
        <p>
          当前调用接口：
          <code>{{ mode === 'login' ? 'POST /api/auth/login' : 'POST /api/auth/register' }}</code>
        </p>
        <p class="tip-sub">前端通过 Vite 代理转发到 <code>http://127.0.0.1:8000</code></p>
      </div>
    </div>
  </div>
</template>

<style scoped>
.auth-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px 16px;
}

.auth-card {
  width: 100%;
  max-width: 440px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 16px;
  padding: 28px;
  box-shadow: var(--shadow);
}

.auth-top {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 24px;
}

.brand {
  display: flex;
  align-items: center;
  gap: 12px;
}

.brand-logo {
  width: 40px;
  height: 40px;
  border-radius: 10px;
  background: var(--primary);
  color: #fff;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
  letter-spacing: 0.5px;
}

.brand h1 {
  margin: 0;
  font-size: 20px;
  line-height: 1.2;
}

.brand p {
  margin: 2px 0 0;
  font-size: 12px;
  color: var(--text-muted);
}

.tabs {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 6px;
  padding: 4px;
  background: var(--surface-muted);
  border: 1px solid var(--border);
  border-radius: 10px;
  margin-bottom: 20px;
}

.tab-btn {
  padding: 8px 12px;
  border: none;
  border-radius: 7px;
  background: transparent;
  color: var(--text-secondary);
  font-weight: 500;
  cursor: pointer;
  transition: all 0.15s ease;
}

.tab-btn.active {
  background: var(--surface);
  color: var(--primary);
  box-shadow: 0 1px 3px rgba(15, 23, 42, 0.08);
}

.submit-btn {
  width: 100%;
  padding: 11px 16px;
  margin-top: 6px;
}

.auth-tip {
  margin-top: 20px;
  padding-top: 16px;
  border-top: 1px dashed var(--border);
  font-size: 12px;
  color: var(--text-muted);
}

.auth-tip p {
  margin: 4px 0;
}

.auth-tip code {
  background: var(--surface-muted);
  padding: 2px 6px;
  border-radius: 4px;
  color: var(--text-secondary);
}
</style>
