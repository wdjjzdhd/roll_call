import { beforeEach, describe, expect, it } from 'vitest'
import { http, TOKEN_KEY } from '@/api/http'
import { adminApi } from '@/api/admin'
import { installMock, resetMockDatabase } from '@/mock'

installMock()

describe('platform mock authorization flow', () => {
  beforeEach(() => resetMockDatabase())

  it('allows super admin to create a normal administrator', async () => {
    const login = await http.post('/login', { username: 'super_admin', password: '123456' })
    localStorage.setItem(TOKEN_KEY, login.data.access_token)
    const created = await adminApi.createAdmin({ username: 'admin_two', password: '123456', real_name: '第二管理员' })
    expect(created.role).toBe('admin')
    expect((await adminApi.admins({ page: 1, page_size: 20 })).total).toBe(2)
  })

  it('prevents normal admins from creating administrators', async () => {
    const login = await http.post('/login', { username: 'admin', password: '123456' })
    localStorage.setItem(TOKEN_KEY, login.data.access_token)
    await expect(adminApi.createAdmin({ username: 'blocked', password: '123456', real_name: '无权限' })).rejects.toMatchObject({ response: { status: 403 } })
  })

  it('returns dashboard and check-in data for platform users', async () => {
    const login = await http.post('/login', { username: 'admin', password: '123456' })
    localStorage.setItem(TOKEN_KEY, login.data.access_token)
    const dashboard = await adminApi.dashboard()
    const checkins = await adminApi.checkins({ page: 1, page_size: 20 })
    expect(dashboard.active_students).toBeGreaterThan(0)
    expect(checkins.total).toBeGreaterThan(0)
  })
})
