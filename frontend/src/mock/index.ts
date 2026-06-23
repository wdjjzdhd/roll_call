import AxiosMockAdapter from 'axios-mock-adapter'
import { http } from '@/api/http'
import type { CheckinType, UserRole } from '@/types'
import { chinaDate } from '@/utils/checkin'
import { isToday, loadDatabase, saveDatabase } from './data'

const okUser = (user: ReturnType<typeof loadDatabase>['users'][number]) => {
  const { password: _password, ...safe } = user
  return safe
}

const body = <T>(value: unknown) => JSON.parse(String(value || '{}')) as T

function authUser(config: { headers?: unknown }) {
  const headers = config.headers as Record<string, string> | undefined
  const token = headers?.Authorization?.replace('Bearer ', '') || headers?.authorization?.replace('Bearer ', '')
  const id = Number(token?.replace('mock-token-', ''))
  return loadDatabase().users.find((item) => item.id === id && item.is_active)
}

function forbidden(): [number, { detail: string }] {
  return [403, { detail: '没有权限执行此操作' }]
}

function nextId(items: Array<{ id: number }>) {
  return Math.max(0, ...items.map((item) => item.id)) + 1
}

export function installMock() {
  const mock = new AxiosMockAdapter(http, { delayResponse: 260 })

  mock.onPost('/login').reply((config) => {
    const payload = body<{ username: string; password: string }>(config.data)
    const user = loadDatabase().users.find((item) => item.username === payload.username)
    if (!user || user.password !== payload.password) return [401, { detail: '用户名或密码错误' }]
    if (!user.is_active) return [403, { detail: '账号已停用，请联系超级管理员' }]
    if (!['admin', 'super_admin'].includes(user.role)) return [403, { detail: '学生和教师请使用微信小程序登录' }]
    return [200, { access_token: `mock-token-${user.id}`, token_type: 'bearer', expires_in: 7200, user: okUser(user) }]
  })

  mock.onGet('/me').reply((config) => {
    const user = authUser(config)
    return user ? [200, okUser(user)] : [401, { detail: '登录已过期' }]
  })

  mock.onGet('/admin/dashboard').reply((config) => {
    const user = authUser(config)
    if (!user || !['admin', 'super_admin'].includes(user.role)) return forbidden()
    const db = loadDatabase()
    const activeStudents = db.users.filter((item) => item.role === 'student' && item.is_active).length
    const today = db.checkins.filter((item) => isToday(item.created_at))
    const recent_days = Array.from({ length: 7 }, (_, index) => {
      const date = new Date()
      date.setDate(date.getDate() - (6 - index))
      const key = chinaDate(date)
      return { date: key.slice(5), count: db.checkins.filter((item) => chinaDate(new Date(item.created_at)) === key).length }
    })
    return [200, {
      active_students: activeStudents,
      active_teachers: db.users.filter((item) => item.role === 'teacher' && item.is_active).length,
      today_checkins: today.length,
      pending_reviews: db.checkins.filter((item) => item.status === 'pending').length,
      today_rate: activeStudents ? `${Math.round((new Set(today.map((item) => item.user_id)).size / activeStudents) * 100)}%` : '0%',
      recent_days,
    }]
  })

  mock.onGet('/admin/users').reply((config) => {
    const user = authUser(config)
    if (!user || !['admin', 'super_admin'].includes(user.role)) return forbidden()
    const { page = 1, page_size = 20, keyword = '', role = '', is_active = '' } = config.params || {}
    let items = loadDatabase().users.filter((item) => ['student', 'teacher'].includes(item.role))
    const word = String(keyword).trim().toLowerCase()
    if (word) items = items.filter((item) => `${item.username}${item.real_name}${item.class_name}`.toLowerCase().includes(word))
    if (role) items = items.filter((item) => item.role === role)
    if (is_active !== '') items = items.filter((item) => item.is_active === (is_active === true || is_active === 'true'))
    const start = (Number(page) - 1) * Number(page_size)
    return [200, { total: items.length, page: Number(page), page_size: Number(page_size), items: items.slice(start, start + Number(page_size)).map(okUser) }]
  })

  mock.onPost('/admin/users').reply((config) => {
    const current = authUser(config)
    if (!current || !['admin', 'super_admin'].includes(current.role)) return forbidden()
    const payload = body<{ username: string; password: string; real_name: string; role: UserRole; class_name: string }>(config.data)
    const db = loadDatabase()
    if (db.users.some((item) => item.username === payload.username)) return [409, { detail: '用户名已被注册' }]
    if (!['student', 'teacher'].includes(payload.role)) return [422, { detail: '只能创建学生或教师账号' }]
    const created = { id: nextId(db.users), ...payload, is_active: true, created_at: new Date().toISOString() }
    db.users.push(created)
    saveDatabase(db)
    return [201, okUser(created)]
  })

  mock.onPatch(/\/admin\/users\/\d+$/).reply((config) => {
    const current = authUser(config)
    if (!current || !['admin', 'super_admin'].includes(current.role)) return forbidden()
    const id = Number(config.url?.split('/').pop())
    const db = loadDatabase()
    const target = db.users.find((item) => item.id === id && ['student', 'teacher'].includes(item.role))
    if (!target) return [404, { detail: '用户不存在' }]
    const payload = body<{ real_name: string; role: UserRole; class_name: string }>(config.data)
    if (!['student', 'teacher'].includes(payload.role)) return [422, { detail: '角色无效' }]
    Object.assign(target, payload)
    saveDatabase(db)
    return [200, okUser(target)]
  })

  mock.onPost(/\/admin\/users\/\d+\/status$/).reply((config) => {
    const current = authUser(config)
    if (!current || !['admin', 'super_admin'].includes(current.role)) return forbidden()
    const id = Number(config.url?.split('/').at(-2))
    const db = loadDatabase()
    const target = db.users.find((item) => item.id === id && item.role !== 'super_admin')
    if (!target) return [404, { detail: '账号不存在或受保护' }]
    target.is_active = body<{ is_active: boolean }>(config.data).is_active
    saveDatabase(db)
    return [200, okUser(target)]
  })

  mock.onPost(/\/admin\/users\/\d+\/reset-password$/).reply((config) => {
    const current = authUser(config)
    if (!current || !['admin', 'super_admin'].includes(current.role)) return forbidden()
    const password = body<{ password: string }>(config.data).password
    if (!password || password.length < 6) return [422, { detail: '密码至少 6 位' }]
    const id = Number(config.url?.split('/').at(-2))
    const db = loadDatabase()
    const target = db.users.find((item) => item.id === id && item.role !== 'super_admin')
    if (!target) return [404, { detail: '账号不存在或受保护' }]
    target.password = password
    saveDatabase(db)
    return [200, { message: '密码已重置' }]
  })

  mock.onGet('/admin/admins').reply((config) => {
    const current = authUser(config)
    if (current?.role !== 'super_admin') return forbidden()
    const { page = 1, page_size = 20, keyword = '' } = config.params || {}
    const word = String(keyword).trim().toLowerCase()
    let items = loadDatabase().users.filter((item) => item.role === 'admin')
    if (word) items = items.filter((item) => `${item.username}${item.real_name}`.toLowerCase().includes(word))
    const start = (Number(page) - 1) * Number(page_size)
    return [200, { total: items.length, page: Number(page), page_size: Number(page_size), items: items.slice(start, start + Number(page_size)).map(okUser) }]
  })

  mock.onPost('/admin/admins').reply((config) => {
    const current = authUser(config)
    if (current?.role !== 'super_admin') return forbidden()
    const payload = body<{ username: string; password: string; real_name: string }>(config.data)
    const db = loadDatabase()
    if (db.users.some((item) => item.username === payload.username)) return [409, { detail: '用户名已存在' }]
    if (payload.password.length < 6) return [422, { detail: '密码至少 6 位' }]
    const created = { id: nextId(db.users), ...payload, role: 'admin' as const, class_name: null, is_active: true, created_at: new Date().toISOString() }
    db.users.push(created)
    saveDatabase(db)
    return [201, okUser(created)]
  })

  mock.onGet('/admin/checkins').reply((config) => {
    const current = authUser(config)
    if (!current || !['admin', 'super_admin'].includes(current.role)) return forbidden()
    const { page = 1, page_size = 20, keyword = '', class_name = '', date = '', checkin_type = '', status = '' } = config.params || {}
    const db = loadDatabase()
    const word = String(keyword).trim().toLowerCase()
    let items = db.checkins.map((checkin) => {
      const student = db.users.find((item) => item.id === checkin.user_id)!
      const reviewer = db.users.find((item) => item.id === checkin.reviewer_id)
      return { ...checkin, username: student.username, real_name: student.real_name, class_name: student.class_name || '', reviewer_name: reviewer?.real_name || null }
    })
    if (word) items = items.filter((item) => `${item.username}${item.real_name}${item.content}`.toLowerCase().includes(word))
    if (class_name) items = items.filter((item) => item.class_name.includes(String(class_name)))
    if (date) items = items.filter((item) => chinaDate(new Date(item.created_at)) === date)
    if (checkin_type) items = items.filter((item) => item.checkin_type === checkin_type)
    if (status) items = items.filter((item) => item.status === status)
    items.sort((a, b) => b.created_at.localeCompare(a.created_at))
    const start = (Number(page) - 1) * Number(page_size)
    return [200, { total: items.length, page: Number(page), page_size: Number(page_size), items: items.slice(start, start + Number(page_size)) }]
  })

  mock.onGet('/admin/checkin-rules').reply((config) => {
    const current = authUser(config)
    return current && ['admin', 'super_admin'].includes(current.role) ? [200, loadDatabase().rules] : forbidden()
  })

  mock.onPut(/\/admin\/checkin-rules\/(dorm|class|internship)$/).reply((config) => {
    const current = authUser(config)
    if (!current || !['admin', 'super_admin'].includes(current.role)) return forbidden()
    const type = config.url?.split('/').pop() as CheckinType
    const payload = body<{ enabled: boolean; start_time: string; end_time: string }>(config.data)
    if (payload.start_time >= payload.end_time) return [422, { detail: '结束时间必须晚于开始时间' }]
    const db = loadDatabase()
    const rule = db.rules.find((item) => item.checkin_type === type)!
    Object.assign(rule, payload, { updated_at: new Date().toISOString() })
    saveDatabase(db)
    return [200, rule]
  })

  mock.onAny().reply((config) => [404, { detail: `Mock 接口未实现：${config.method?.toUpperCase()} ${config.url}` }])
}

export { resetMockDatabase } from './data'
