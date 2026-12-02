/**
 * 核心业务模块接口封装 (/api/items)
 * 对应 API_SPEC.md 第 4 节
 */

import { request } from './client'

/**
 * 分页查询当前用户的业务列表: GET /api/items
 * @param {{ status?: string, search?: string, page?: number, limit?: number }} params
 */
export async function listItems(params = {}) {
  return request('/api/items', {
    method: 'GET',
    params,
  })
}

/**
 * 创建新记录: POST /api/items
 * @param {{ title: string, description?: string | null, priority?: number, status?: string }} payload
 */
export async function createItem(payload) {
  return request('/api/items', {
    method: 'POST',
    body: {
      title: payload.title.trim(),
      description: payload.description?.trim() || null,
      priority: Number(payload.priority || 1),
      ...(payload.status ? { status: payload.status } : {}),
    },
  })
}

/**
 * 局部更新记录: PATCH /api/items/:id
 * @param {string} id
 * @param {{ title?: string, description?: string | null, status?: string, priority?: number }} payload
 */
export async function updateItem(id, payload) {
  return request(`/api/items/${encodeURIComponent(id)}`, {
    method: 'PATCH',
    body: payload,
  })
}

/**
 * 删除记录: DELETE /api/items/:id
 * @param {string} id
 */
export async function deleteItem(id) {
  return request(`/api/items/${encodeURIComponent(id)}`, {
    method: 'DELETE',
  })
}
