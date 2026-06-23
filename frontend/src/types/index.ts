export type UserRole = 'student' | 'teacher' | 'admin' | 'super_admin'
export type MiniProgramRole = 'student' | 'teacher'
export type PlatformRole = 'admin' | 'super_admin'
export type CheckinType = 'dorm' | 'class' | 'internship'
export type ReviewStatus = 'pending' | 'approved' | 'rejected'

export interface User {
  id: number
  username: string
  real_name: string
  role: UserRole
  class_name: string | null
  is_active: boolean
  created_at: string
}

export interface LoginResponse {
  access_token: string
  token_type: 'bearer'
  expires_in: number
  user: User
}

export interface RegisterPayload {
  username: string
  password: string
  confirm_password: string
  real_name: string
  role: MiniProgramRole
  class_name: string
}

export interface Checkin {
  id: number
  task_id: number
  task_title: string
  user_id: number
  checkin_type: CheckinType
  content: string
  status: ReviewStatus
  created_at: string
  review_comment?: string | null
}

export interface TeacherCheckin extends Checkin {
  real_name: string
  username: string
  class_name: string
}

export interface AdminCheckin extends TeacherCheckin {
  reviewer_name?: string | null
}

export interface TodayStatus {
  status: ReviewStatus
  checked_at: string
}

export type TodayStatusMap = Record<CheckinType, TodayStatus | null>

export interface Paginated<T> {
  total: number
  page: number
  page_size: number
  items: T[]
}

export interface CheckinHistoryResponse extends Paginated<Checkin> {
  today_status: TodayStatusMap
}

export interface CheckinRule {
  checkin_type: CheckinType
  enabled: boolean
  start_time: string
  end_time: string
  updated_at: string
}

export interface TeacherStats {
  total_students: number
  checked_in: number
  rate: string
}

export interface TeacherCheckinResponse extends Paginated<TeacherCheckin> {
  stats: TeacherStats
}

export interface DashboardStats {
  active_students: number
  active_teachers: number
  today_checkins: number
  pending_reviews: number
  today_rate: string
  recent_days: Array<{ date: string; count: number }>
}

export interface UserQuery {
  page: number
  page_size: number
  keyword?: string
  role?: UserRole | ''
  is_active?: boolean | ''
}

export interface UserPayload {
  username?: string
  password?: string
  real_name: string
  role: MiniProgramRole
  class_name: string
}

export interface AdminPayload {
  username: string
  password?: string
  real_name: string
}

export interface AdminCheckinQuery {
  page: number
  page_size: number
  keyword?: string
  class_name?: string
  date?: string
  checkin_type?: CheckinType | ''
  status?: ReviewStatus | ''
}
