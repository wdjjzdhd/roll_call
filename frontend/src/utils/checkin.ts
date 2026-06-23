import type { CheckinRule, CheckinType, ReviewStatus, UserRole } from '@/types'

export const CHECKIN_META: Record<CheckinType, { label: string; short: string; icon: string }> = {
  dorm: { label: '查寝打卡', short: '查寝', icon: '舍' },
  class: { label: '上课打卡', short: '上课', icon: '课' },
  internship: { label: '实习打卡', short: '实习', icon: '践' },
}

export const STATUS_META: Record<ReviewStatus, { label: string; type: 'warning' | 'success' | 'danger' }> = {
  pending: { label: '待审核', type: 'warning' },
  approved: { label: '已通过', type: 'success' },
  rejected: { label: '已拒绝', type: 'danger' },
}

export const ROLE_LABEL: Record<UserRole, string> = {
  student: '学生',
  teacher: '教师',
  admin: '管理员',
  super_admin: '超级管理员',
}

function chinaParts(date = new Date()) {
  const parts = new Intl.DateTimeFormat('zh-CN', {
    timeZone: 'Asia/Shanghai',
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    hourCycle: 'h23',
  }).formatToParts(date)
  return Object.fromEntries(parts.map((part) => [part.type, part.value]))
}

export function chinaDate(date = new Date()) {
  const p = chinaParts(date)
  return `${p.year}-${p.month}-${p.day}`
}

export function chinaTime(date = new Date()) {
  const p = chinaParts(date)
  return `${p.hour}:${p.minute}`
}

export function isRuleOpen(rule: CheckinRule, now = new Date()) {
  if (!rule.enabled) return false
  const current = chinaTime(now)
  return current >= rule.start_time && current <= rule.end_time
}

export function formatDateTime(value: string) {
  return new Intl.DateTimeFormat('zh-CN', {
    timeZone: 'Asia/Shanghai',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
  }).format(new Date(value))
}

export function roleHome(role: UserRole) {
  return role === 'student' ? '/student' : role === 'teacher' ? '/teacher' : '/dashboard'
}
