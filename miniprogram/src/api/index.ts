import { request } from './request'
import type { CheckinTask, CheckinType, HistoryResponse, LoginResponse, ReviewStatus, StudentTask, TeacherResponse, User, UserRole } from '@/types'

export const api = {
  login: (data: { username: string; password: string }) => request<LoginResponse>({ url: '/login', method: 'POST', data }),
  register: (data: { username: string; password: string; confirm_password: string; real_name: string; role: UserRole; class_name: string }) => request<User>({ url: '/register', method: 'POST', data }),
  me: () => request<User>({ url: '/me' }),
  tasks: () => request<StudentTask[]>({ url: '/tasks' }),
  task: (id: number) => request<StudentTask>({ url: `/tasks/${id}` }),
  history: (page = 1) => request<HistoryResponse>({ url: `/checkins?page=${page}&page_size=20` }),
  createCheckin: (data: { task_id: number; content: string }) => request<{ id: number; message: string }>({ url: '/checkins', method: 'POST', data }),
  teacherTasks: () => request<CheckinTask[]>({ url: '/teacher/tasks' }),
  createTask: (data: { checkin_type: CheckinType; title: string; description: string; start_at: string; end_at: string; is_required: boolean }) => request<CheckinTask>({ url: '/teacher/tasks', method: 'POST', data }),
  teacherCheckins: (data: { task_id: number; status?: ReviewStatus | '' }) => request<TeacherResponse>({ url: `/teacher/checkins?${Object.entries(data).filter(([, value]) => value !== '').map(([key, value]) => `${key}=${encodeURIComponent(value)}`).join('&')}` }),
  review: (id: number, data: { action: 'approved' | 'rejected'; comment: string }) => request({ url: `/teacher/review/${id}`, method: 'POST', data }),
}
