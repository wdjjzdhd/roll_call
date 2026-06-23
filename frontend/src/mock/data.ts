import type { CheckinRule, CheckinType, ReviewStatus, User, UserRole } from '@/types'
import { chinaDate } from '@/utils/checkin'

export const MOCK_DB_KEY = 'mindstep_platform_mock_v1'

export interface MockUser extends User {
  password: string
}

export interface MockCheckin {
  id: number
  task_id: number
  task_title: string
  user_id: number
  checkin_type: CheckinType
  content: string
  status: ReviewStatus
  created_at: string
  reviewer_id?: number
  review_comment?: string
}

export interface MockDatabase {
  users: MockUser[]
  checkins: MockCheckin[]
  rules: CheckinRule[]
}

const nowIso = (daysAgo = 0, hour = 12) => {
  const value = new Date()
  value.setDate(value.getDate() - daysAgo)
  value.setHours(hour, 20, 0, 0)
  return value.toISOString()
}

function user(
  id: number,
  username: string,
  real_name: string,
  role: UserRole,
  class_name: string | null,
  is_active = true,
): MockUser {
  return { id, username, real_name, role, class_name, is_active, password: '123456', created_at: nowIso(30) }
}

export function seedDatabase(): MockDatabase {
  const users = [
    user(1, 'super_admin', '系统超级管理员', 'super_admin', null),
    user(2, 'admin', '平台管理员', 'admin', null),
    user(3, 'teacher_wang', '王老师', 'teacher', '计算机2201班'),
    user(4, 'teacher_li', '李老师', 'teacher', '软件工程2202班'),
    user(5, 'zhangsan', '张三', 'student', '计算机2201班'),
    user(6, 'lisi', '李四', 'student', '计算机2201班'),
    user(7, 'wangwu', '王五', 'student', '计算机2201班'),
    user(8, 'zhaoliu', '赵六', 'student', '软件工程2202班'),
    user(9, 'sunqi', '孙七', 'student', '软件工程2202班', false),
  ]

  const checkins: MockCheckin[] = [
    { id: 1, task_id: 1, task_title: '思政课堂学习心得', user_id: 5, checkin_type: 'class', content: '认真学习新时代青年责任与担当，结合专业思考实践方向。', status: 'approved', created_at: nowIso(0, 8), reviewer_id: 3, review_comment: '学习态度认真。' },
    { id: 2, task_id: 2, task_title: '今晚宿舍安全打卡', user_id: 6, checkin_type: 'dorm', content: '宿舍成员均已返回，今天共同学习了时事政策内容。', status: 'pending', created_at: nowIso(0, 20) },
    { id: 3, task_id: 3, task_title: '实习实践日报', user_id: 7, checkin_type: 'internship', content: '完成实习任务并学习了职业道德与团队协作要求。', status: 'rejected', created_at: nowIso(0, 17), reviewer_id: 3, review_comment: '请补充具体实践内容。' },
    { id: 4, task_id: 4, task_title: '中国式现代化课堂讨论', user_id: 8, checkin_type: 'class', content: '课堂围绕中国式现代化展开讨论，收获很多。', status: 'approved', created_at: nowIso(1, 8), reviewer_id: 4 },
    { id: 5, task_id: 5, task_title: '晚间宿舍打卡', user_id: 5, checkin_type: 'dorm', content: '晚间按时回到宿舍，完成今日学习复盘。', status: 'approved', created_at: nowIso(1, 20), reviewer_id: 3 },
    { id: 6, task_id: 6, task_title: '二十大报告专题学习', user_id: 6, checkin_type: 'class', content: '学习二十大报告有关教育科技人才的重要论述。', status: 'approved', created_at: nowIso(2, 8), reviewer_id: 3 },
    { id: 7, task_id: 7, task_title: '宿舍安全确认', user_id: 7, checkin_type: 'dorm', content: '按时完成查寝打卡，宿舍情况正常。', status: 'pending', created_at: nowIso(3, 21) },
    { id: 8, task_id: 8, task_title: '社区志愿服务日报', user_id: 8, checkin_type: 'internship', content: '参与社区志愿服务，理解基层治理中的青年力量。', status: 'approved', created_at: nowIso(4, 16), reviewer_id: 4 },
  ]

  const updated_at = new Date().toISOString()
  const rules: CheckinRule[] = [
    { checkin_type: 'dorm', enabled: true, start_time: '18:00', end_time: '23:00', updated_at },
    { checkin_type: 'class', enabled: true, start_time: '07:50', end_time: '08:00', updated_at },
    { checkin_type: 'internship', enabled: true, start_time: '08:00', end_time: '20:00', updated_at },
  ]
  return { users, checkins, rules }
}

export function loadDatabase(): MockDatabase {
  const raw = localStorage.getItem(MOCK_DB_KEY)
  if (raw) {
    try {
      return JSON.parse(raw) as MockDatabase
    } catch {
      localStorage.removeItem(MOCK_DB_KEY)
    }
  }
  const db = seedDatabase()
  saveDatabase(db)
  return db
}

export function saveDatabase(db: MockDatabase) {
  localStorage.setItem(MOCK_DB_KEY, JSON.stringify(db))
}

export function resetMockDatabase() {
  localStorage.setItem(MOCK_DB_KEY, JSON.stringify(seedDatabase()))
  localStorage.removeItem('mindstep_token')
}

export function isToday(value: string) {
  return chinaDate(new Date(value)) === chinaDate()
}
