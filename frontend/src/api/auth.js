/**
 * 认证模块接口封装 (/api/auth)
 * 对应 API_SPEC.md 第 3 节
 */

import { clearToken, request, setToken } from './client'

/**
 * 用户注册: POST /api/auth/register
 * @param {{ email: string, password: string, name?: string }} payload
 */
export async function register({ email, password, name }) {
  const data = await request('/api/auth/register', {
    method: 'POST',
    auth: false,
    body: {
      email: email.trim(),
      password,
      name: name?.trim() || null,
    },
  })
  const token = data?.token || data?.access_token
  if (token) setToken(token)
  return data
}

/**
 * 用户登录: POST /api/auth/login
 * @param {{ email: string, password: string }} payload
 */
export async function login({ email, password }) {
  const data = await request('/api/auth/login', {
    method: 'POST',
    auth: false,
    body: {
      email: email.trim(),
      password,
    },
  })
  const token = data?.token || data?.access_token
  if (token) setToken(token)
  return data
}

/**
 * 获取当前登录用户资料: GET /api/auth/me
 */
export async function fetchMe() {
  return request('/api/auth/me', { method: 'GET' })
}

export function logout() {
  clearToken()
}
