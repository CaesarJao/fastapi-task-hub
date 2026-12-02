<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { fetchMe, logout } from '../api/auth'
import { createItem, deleteItem, listItems, updateItem } from '../api/items'
import ConfirmDialog from '../components/ConfirmDialog.vue'
import ItemModal from '../components/ItemModal.vue'
import { useToast } from '../composables/useToast'

const router = useRouter()
const toast = useToast()

const user = ref(null)
const items = ref([])
const total = ref(0)
const serverStats = ref(null)
const loadingList = ref(false)
const apiError = ref(null)

const filters = reactive({
  status: '',
  search: '',
  page: 1,
  limit: 10,
})

// 弹窗状态
const modalOpen = ref(false)
const editingItem = ref(null)
const savingItem = ref(false)

// 删除确认框状态
const deletingItem = ref(null)
const deletingLoading = ref(false)

const STATUS_META = {
  PENDING: { label: '待处理', badgeClass: 'badge-pending', next: 'IN_PROGRESS', nextText: '开始处理' },
  IN_PROGRESS: { label: '进行中', badgeClass: 'badge-progress', next: 'COMPLETED', nextText: '标记完成' },
  COMPLETED: { label: '已完成', badgeClass: 'badge-completed', next: 'PENDING', nextText: '重新打开' },
}

const PRIORITY_META = {
  1: { label: '低优先级', badgeClass: 'badge-p1' },
  2: { label: '中优先级', badgeClass: 'badge-p2' },
  3: { label: '高优先级', badgeClass: 'badge-p3' },
}

// 顶部统计栏：优先使用后端返回的 data.stats，未实现 stats 时回退为基于当前列表统计
const stats = computed(() => {
  if (serverStats.value) {
    return {
      total: serverStats.value.total ?? total.value,
      pending: serverStats.value.pending ?? 0,
      in_progress: serverStats.value.in_progress ?? 0,
      completed: serverStats.value.completed ?? 0,
    }
  }
  const counts = { total: total.value || items.value.length, pending: 0, in_progress: 0, completed: 0 }
  for (const item of items.value) {
    if (item.status === 'PENDING') counts.pending += 1
    else if (item.status === 'IN_PROGRESS') counts.in_progress += 1
    else if (item.status === 'COMPLETED') counts.completed += 1
  }
  return counts
})

const totalPages = computed(() => Math.max(1, Math.ceil((total.value || 0) / filters.limit)))

function formatDate(iso) {
  if (!iso) return '—'
  const date = new Date(iso)
  if (Number.isNaN(date.getTime())) return String(iso)
  return date.toLocaleString('zh-CN', {
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
  })
}

async function loadUser() {
  try {
    user.value = await fetchMe()
  } catch (err) {
    // 401 会在 client.js 里自动跳回 /login，这里记录其他错误方便调试
    if (err.status !== 401) {
      apiError.value = { endpoint: err.endpoint || 'GET /api/auth/me', message: err.message }
    }
  }
}

async function loadItems() {
  loadingList.value = true
  apiError.value = null
  try {
    const data = await listItems({
      status: filters.status,
      search: filters.search.trim(),
      page: filters.page,
      limit: filters.limit,
    })

    if (Array.isArray(data)) {
      items.value = data
      total.value = data.length
      serverStats.value = null
    } else {
      items.value = data?.items || []
      total.value = data?.total ?? items.value.length
      serverStats.value = data?.stats || null
    }
  } catch (err) {
    apiError.value = {
      endpoint: err.endpoint || 'GET /api/items',
      message: err.message || '加载列表失败',
    }
    toast.error(err.message || '加载列表失败')
  } finally {
    loadingList.value = false
  }
}

function handleFilterChange() {
  filters.page = 1
  loadItems()
}

function handleResetFilters() {
  filters.status = ''
  filters.search = ''
  filters.page = 1
  loadItems()
}

function goToPage(nextPage) {
  if (nextPage < 1 || nextPage > totalPages.value) return
  filters.page = nextPage
  loadItems()
}

function openCreateModal() {
  editingItem.value = null
  modalOpen.value = true
}

function openEditModal(item) {
  editingItem.value = item
  modalOpen.value = true
}

async function handleSaveItem(payload) {
  savingItem.value = true
  try {
    if (editingItem.value) {
      await updateItem(editingItem.value.id, payload)
      toast.success('更新成功')
    } else {
      await createItem(payload)
      toast.success('创建成功')
      filters.page = 1
    }
    modalOpen.value = false
    await loadItems()
  } catch (err) {
    toast.error(err.message || '保存失败')
  } finally {
    savingItem.value = false
  }
}

async function handleQuickToggleStatus(item) {
  const nextStatus = STATUS_META[item.status]?.next || 'COMPLETED'
  try {
    await updateItem(item.id, { status: nextStatus })
    toast.success(`状态已切换为「${STATUS_META[nextStatus].label}」`)
    await loadItems()
  } catch (err) {
    toast.error(err.message || '状态更新失败')
  }
}

function askDelete(item) {
  deletingItem.value = item
}

async function confirmDelete() {
  if (!deletingItem.value) return
  deletingLoading.value = true
  try {
    await deleteItem(deletingItem.value.id)
    toast.success('已删除')
    deletingItem.value = null
    if (items.value.length === 1 && filters.page > 1) {
      filters.page -= 1
    }
    await loadItems()
  } catch (err) {
    toast.error(err.message || '删除失败')
  } finally {
    deletingLoading.value = false
  }
}

function handleLogout() {
  logout()
  toast.info('已退出登录')
  router.replace('/login')
}

onMounted(async () => {
  await Promise.all([loadUser(), loadItems()])
})
</script>

<template>
  <div class="dashboard">
    <!-- 顶部导航 -->
    <header class="navbar">
      <div class="nav-inner">
        <div class="nav-brand">
          <span class="brand-badge">TF</span>
          <span class="brand-title">TaskFlow 工作台</span>
        </div>

        <div class="nav-user">
          <div v-if="user" class="user-info">
            <span class="user-name">{{ user.name || user.email }}</span>
            <span class="user-role">{{ user.role || 'USER' }}</span>
          </div>
          <button type="button" class="btn btn-secondary btn-sm" @click="handleLogout">
            退出登录
          </button>
        </div>
      </div>
    </header>

    <main class="container">
      <!-- 调试提示条：后端某个接口未实现或报错时直观展示 -->
      <div v-if="apiError" class="error-banner">
        <div>
          <strong>接口调用失败：<code>{{ apiError.endpoint }}</code></strong>
          <p>{{ apiError.message }}（请检查你的 FastAPI 路由实现与 API_SPEC.md 是否一致）</p>
        </div>
        <button type="button" class="btn btn-secondary btn-sm" @click="loadItems">重试</button>
      </div>

      <!-- 顶部统计栏 -->
      <section class="stats-grid">
        <div class="stat-card">
          <span class="stat-label">项目总数</span>
          <strong class="stat-value">{{ stats.total }}</strong>
        </div>
        <div class="stat-card">
          <span class="stat-label">待处理 (PENDING)</span>
          <strong class="stat-value muted">{{ stats.pending }}</strong>
        </div>
        <div class="stat-card">
          <span class="stat-label">进行中 (IN_PROGRESS)</span>
          <strong class="stat-value warning">{{ stats.in_progress }}</strong>
        </div>
        <div class="stat-card">
          <span class="stat-label">已完成 (COMPLETED)</span>
          <strong class="stat-value success">{{ stats.completed }}</strong>
        </div>
      </section>

      <!-- 操作栏 -->
      <section class="toolbar">
        <div class="toolbar-left">
          <select v-model="filters.status" class="select filter-select" @change="handleFilterChange">
            <option value="">全部状态</option>
            <option value="PENDING">待处理 (PENDING)</option>
            <option value="IN_PROGRESS">进行中 (IN_PROGRESS)</option>
            <option value="COMPLETED">已完成 (COMPLETED)</option>
          </select>

          <form class="search-box" @submit.prevent="handleFilterChange">
            <input
              v-model="filters.search"
              type="text"
              class="input"
              placeholder="按标题或描述模糊搜索..."
            />
            <button type="submit" class="btn btn-secondary">搜索</button>
          </form>

          <button
            v-if="filters.status || filters.search"
            type="button"
            class="btn btn-ghost btn-sm"
            @click="handleResetFilters"
          >
            重置筛选
          </button>
        </div>

        <button type="button" class="btn btn-primary" @click="openCreateModal">
          + 新建项目
        </button>
      </section>

      <!-- 数据列表 -->
      <section class="table-card">
        <div v-if="loadingList" class="state-box">正在加载数据...</div>

        <div v-else-if="items.length === 0" class="state-box">
          <p class="empty-title">暂无数据</p>
          <p class="empty-desc">点击右上角「新建项目」创建第一条记录，或检查筛选条件。</p>
        </div>

        <div v-else class="table-wrap">
          <table class="data-table">
            <thead>
              <tr>
                <th>标题与描述</th>
                <th style="width: 110px">优先级</th>
                <th style="width: 120px">状态</th>
                <th style="width: 140px">更新时间</th>
                <th style="width: 220px; text-align: right">操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in items" :key="item.id">
                <td>
                  <div class="item-title" :class="{ completed: item.status === 'COMPLETED' }">
                    {{ item.title }}
                  </div>
                  <div v-if="item.description" class="item-desc">{{ item.description }}</div>
                </td>
                <td>
                  <span
                    class="badge"
                    :class="PRIORITY_META[item.priority]?.badgeClass || 'badge-p1'"
                  >
                    {{ PRIORITY_META[item.priority]?.label || `优先级 ${item.priority}` }}
                  </span>
                </td>
                <td>
                  <span
                    class="badge"
                    :class="STATUS_META[item.status]?.badgeClass || 'badge-pending'"
                  >
                    {{ STATUS_META[item.status]?.label || item.status }}
                  </span>
                </td>
                <td class="time-cell">{{ formatDate(item.updated_at || item.created_at) }}</td>
                <td class="actions-cell">
                  <button
                    type="button"
                    class="btn btn-ghost btn-sm"
                    @click="handleQuickToggleStatus(item)"
                  >
                    {{ STATUS_META[item.status]?.nextText || '切换状态' }}
                  </button>
                  <button
                    type="button"
                    class="btn btn-ghost btn-sm"
                    @click="openEditModal(item)"
                  >
                    编辑
                  </button>
                  <button
                    type="button"
                    class="btn btn-ghost btn-sm danger-text"
                    @click="askDelete(item)"
                  >
                    删除
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <!-- 分页栏 -->
        <div v-if="total > 0" class="pagination">
          <span class="page-info">共 {{ total }} 条 · 第 {{ filters.page }} / {{ totalPages }} 页</span>
          <div class="page-btns">
            <button
              type="button"
              class="btn btn-secondary btn-sm"
              :disabled="filters.page <= 1 || loadingList"
              @click="goToPage(filters.page - 1)"
            >
              上一页
            </button>
            <button
              type="button"
              class="btn btn-secondary btn-sm"
              :disabled="filters.page >= totalPages || loadingList"
              @click="goToPage(filters.page + 1)"
            >
              下一页
            </button>
          </div>
        </div>
      </section>
    </main>

    <!-- 新建 / 编辑弹窗 -->
    <ItemModal
      :open="modalOpen"
      :item="editingItem"
      :submitting="savingItem"
      @close="modalOpen = false"
      @submit="handleSaveItem"
    />

    <!-- 删除二次确认弹窗 -->
    <ConfirmDialog
      :open="Boolean(deletingItem)"
      title="确认删除"
      :message="`确定要删除「${deletingItem?.title || ''}」吗？此操作不可撤销。`"
      confirm-text="确认删除"
      :loading="deletingLoading"
      @cancel="deletingItem = null"
      @confirm="confirmDelete"
    />
  </div>
</template>

<style scoped>
.dashboard {
  min-height: 100vh;
}

.navbar {
  background: var(--surface);
  border-bottom: 1px solid var(--border);
  position: sticky;
  top: 0;
  z-index: 100;
}

.nav-inner {
  max-width: 1080px;
  margin: 0 auto;
  padding: 14px 20px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.nav-brand {
  display: flex;
  align-items: center;
  gap: 10px;
}

.brand-badge {
  width: 32px;
  height: 32px;
  border-radius: 8px;
  background: var(--primary);
  color: #fff;
  font-weight: 700;
  font-size: 13px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.brand-title {
  font-weight: 600;
  font-size: 16px;
}

.nav-user {
  display: flex;
  align-items: center;
  gap: 14px;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
}

.user-name {
  font-weight: 500;
}

.user-role {
  font-size: 11px;
  padding: 2px 7px;
  border-radius: 999px;
  background: var(--primary-soft);
  color: var(--primary);
  font-weight: 600;
}

.container {
  max-width: 1080px;
  margin: 0 auto;
  padding: 24px 20px 48px;
}

.error-banner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 14px 18px;
  margin-bottom: 20px;
  border-radius: var(--radius);
  background: var(--danger-soft);
  border: 1px solid #fecaca;
  color: #991b1b;
}

.error-banner p {
  margin: 4px 0 0;
  font-size: 13px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 14px;
  margin-bottom: 22px;
}

@media (max-width: 768px) {
  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

.stat-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 18px 20px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.stat-label {
  font-size: 13px;
  color: var(--text-muted);
}

.stat-value {
  font-size: 28px;
  line-height: 1.1;
}

.stat-value.muted {
  color: var(--text-secondary);
}

.stat-value.warning {
  color: var(--warning);
}

.stat-value.success {
  color: var(--success);
}

.toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
  margin-bottom: 16px;
}

.toolbar-left {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.filter-select {
  width: 180px;
}

.search-box {
  display: flex;
  gap: 8px;
}

.search-box .input {
  width: 240px;
}

.table-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  overflow: hidden;
}

.table-wrap {
  overflow-x: auto;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
}

.data-table th,
.data-table td {
  padding: 14px 16px;
  text-align: left;
  border-bottom: 1px solid var(--border);
  vertical-align: middle;
}

.data-table th {
  font-size: 12px;
  font-weight: 600;
  color: var(--text-muted);
  background: var(--surface-muted);
  text-transform: uppercase;
  letter-spacing: 0.3px;
}

.data-table tbody tr:last-child td {
  border-bottom: none;
}

.item-title {
  font-weight: 500;
  color: var(--text);
}

.item-title.completed {
  text-decoration: line-through;
  color: var(--text-muted);
}

.item-desc {
  margin-top: 4px;
  font-size: 13px;
  color: var(--text-muted);
}

.time-cell {
  font-size: 13px;
  color: var(--text-muted);
  white-space: nowrap;
}

.actions-cell {
  text-align: right;
  white-space: nowrap;
}

.danger-text {
  color: var(--danger);
}

.danger-text:hover {
  background: var(--danger-soft);
  color: var(--danger);
}

.state-box {
  padding: 56px 20px;
  text-align: center;
  color: var(--text-muted);
}

.empty-title {
  margin: 0 0 6px;
  font-size: 16px;
  font-weight: 600;
  color: var(--text-secondary);
}

.empty-desc {
  margin: 0;
  font-size: 13px;
}

.pagination {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 16px;
  border-top: 1px solid var(--border);
  background: var(--surface-muted);
}

.page-info {
  font-size: 13px;
  color: var(--text-muted);
}

.page-btns {
  display: flex;
  gap: 8px;
}
</style>
