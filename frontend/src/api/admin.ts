import { http } from './http'
import type {
  AdminCheckin,
  AdminCheckinQuery,
  AdminPayload,
  CheckinRule,
  CheckinType,
  DashboardStats,
  Paginated,
  User,
  UserPayload,
  UserQuery,
} from '@/types'

export const adminApi = {
  async dashboard() {
    return (await http.get<DashboardStats>('/admin/dashboard')).data
  },
  async checkins(params: AdminCheckinQuery) {
    return (await http.get<Paginated<AdminCheckin>>('/admin/checkins', { params })).data
  },
  async admins(params: Pick<UserQuery, 'page' | 'page_size' | 'keyword'>) {
    return (await http.get<Paginated<User>>('/admin/admins', { params })).data
  },
  async createAdmin(payload: Required<AdminPayload>) {
    return (await http.post<User>('/admin/admins', payload)).data
  },
  async users(params: UserQuery) {
    return (await http.get<Paginated<User>>('/admin/users', { params })).data
  },
  async createUser(payload: UserPayload & { username: string; password: string }) {
    return (await http.post<User>('/admin/users', payload)).data
  },
  async updateUser(id: number, payload: UserPayload) {
    return (await http.patch<User>(`/admin/users/${id}`, payload)).data
  },
  async setUserStatus(id: number, is_active: boolean) {
    return (await http.post<User>(`/admin/users/${id}/status`, { is_active })).data
  },
  async resetPassword(id: number, password: string) {
    return (await http.post(`/admin/users/${id}/reset-password`, { password })).data
  },
  async rules() {
    return (await http.get<CheckinRule[]>('/admin/checkin-rules')).data
  },
  async updateRule(checkinType: CheckinType, payload: Pick<CheckinRule, 'enabled' | 'start_time' | 'end_time'>) {
    return (await http.put<CheckinRule>(`/admin/checkin-rules/${checkinType}`, payload)).data
  },
}
