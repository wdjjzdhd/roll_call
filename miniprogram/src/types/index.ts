export type UserRole = 'student' | 'teacher'
export type CheckinType = 'dorm' | 'class' | 'internship'
export type ReviewStatus = 'pending' | 'approved' | 'rejected'

export interface User { id: number; username: string; real_name: string; role: UserRole; class_name: string; is_active: boolean }
export interface CheckinTask { id: number; teacher_id: number; class_name: string; checkin_type: CheckinType; title: string; description: string; start_at: string; end_at: string; is_required: boolean; is_closed: boolean; created_at: string }
export interface StudentTask extends CheckinTask { my_checkin: { id: number; status: ReviewStatus } | null }
export interface Checkin { id: number; task_id: number; task_title: string; user_id: number; checkin_type: CheckinType; content: string; status: ReviewStatus; created_at: string; review_comment?: string }
export interface TeacherCheckin extends Checkin { username: string; real_name: string; class_name: string }
export interface HistoryResponse { total: number; page: number; page_size: number; items: Checkin[] }
export interface TeacherResponse { stats: { total_students: number; checked_in: number; rate: string }; total: number; page: number; page_size: number; items: TeacherCheckin[] }
export interface LoginResponse { access_token: string; user: User }

export const CHECKIN_META: Record<CheckinType, { label: string; icon: string }> = {
  dorm: { label: '查寝', icon: '舍' }, class: { label: '上课', icon: '课' }, internship: { label: '实习', icon: '践' },
}
export const STATUS_META: Record<ReviewStatus, string> = { pending: '待审核', approved: '已通过', rejected: '已拒绝' }
