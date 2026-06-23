import type { Checkin, CheckinTask, CheckinType, ReviewStatus, StudentTask, TeacherCheckin, TeacherResponse, User, UserRole } from '@/types'

const DB_KEY = 'mindstep_mp_mock_v2'
const TOKEN_KEY = 'mindstep_mp_token'
interface MockUser extends User { password: string }
interface Db { users: MockUser[]; tasks: CheckinTask[]; checkins: Checkin[] }
const offset = (hours: number) => new Date(Date.now() + hours * 60 * 60 * 1000).toISOString()
const seed = (): Db => ({
  users: [
    { id: 1, username: 'teacher_wang', password: '123456', real_name: '王老师', role: 'teacher', class_name: '计算机2201班', is_active: true },
    { id: 2, username: 'zhangsan', password: '123456', real_name: '张三', role: 'student', class_name: '计算机2201班', is_active: true },
    { id: 3, username: 'lisi', password: '123456', real_name: '李四', role: 'student', class_name: '计算机2201班', is_active: true },
    { id: 4, username: 'wangwu', password: '123456', real_name: '王五', role: 'student', class_name: '计算机2201班', is_active: true },
  ],
  tasks: [
    { id: 1, teacher_id: 1, class_name: '计算机2201班', checkin_type: 'dorm', title: '今晚宿舍安全打卡', description: '确认已安全返回宿舍，并简要记录今日学习情况。', start_at: offset(-2), end_at: offset(8), is_required: true, is_closed: false, created_at: offset(-3) },
    { id: 2, teacher_id: 1, class_name: '计算机2201班', checkin_type: 'class', title: '思政课堂学习心得', description: '结合课堂内容，谈谈新时代青年的责任与担当。', start_at: offset(-4), end_at: offset(30), is_required: true, is_closed: false, created_at: offset(-5) },
    { id: 3, teacher_id: 1, class_name: '计算机2201班', checkin_type: 'internship', title: '社区实践日报', description: '记录社区志愿服务的工作内容与个人收获。', start_at: offset(24), end_at: offset(48), is_required: false, is_closed: false, created_at: offset(-1) },
  ],
  checkins: [
    { id: 1, task_id: 1, task_title: '今晚宿舍安全打卡', user_id: 3, checkin_type: 'dorm', content: '宿舍成员均已安全返回，并完成今日学习交流。', status: 'pending', created_at: offset(-1) },
    { id: 2, task_id: 2, task_title: '思政课堂学习心得', user_id: 2, checkin_type: 'class', content: '课堂学习新时代青年的使命担当，结合专业进行了思考。', status: 'approved', created_at: offset(-2), review_comment: '学习认真，继续保持。' },
    { id: 3, task_id: 1, task_title: '今晚宿舍安全打卡', user_id: 4, checkin_type: 'dorm', content: '已经返回宿舍，今天参与了校园志愿服务活动。', status: 'pending', created_at: offset(-1) },
  ],
})
function load(): Db { const value = uni.getStorageSync(DB_KEY); if (value) return typeof value === 'string' ? JSON.parse(value) : value; const db = seed(); save(db); return db }
function save(db: Db) { uni.setStorageSync(DB_KEY, db) }
function safe(user: MockUser): User { const { password: _password, ...result } = user; return result }
function current(db: Db) { const id = Number(String(uni.getStorageSync(TOKEN_KEY)).replace('mock-mp-', '')); return db.users.find((u) => u.id === id && u.is_active) }
function fail(detail: string): never { throw { detail } }

export async function mockRequest<T>({ url, method = 'GET', data }: { url: string; method?: string; data?: unknown }): Promise<T> {
  const db = load()
  const path = url.split('?')[0]
  const query = (url.split('?')[1] || '').split('&').filter(Boolean).reduce<Record<string, string>>((result, item) => { const [key, value = ''] = item.split('='); result[key] = decodeURIComponent(value); return result }, {})
  if (path === '/login' && method === 'POST') { const p = data as { username: string; password: string }; const user = db.users.find((u) => u.username === p.username && u.password === p.password); if (!user) fail('用户名或密码错误'); return { access_token: `mock-mp-${user.id}`, user: safe(user) } as T }
  if (path === '/register' && method === 'POST') { const p = data as { username: string; password: string; confirm_password: string; real_name: string; role: UserRole; class_name: string }; if (db.users.some((u) => u.username === p.username)) fail('用户名已被注册'); if (p.password.length < 6 || p.password !== p.confirm_password) fail('请检查密码'); const user: MockUser = { id: Math.max(...db.users.map((u) => u.id)) + 1, username: p.username, password: p.password, real_name: p.real_name, role: p.role, class_name: p.class_name, is_active: true }; db.users.push(user); save(db); return safe(user) as T }
  const user = current(db); if (!user) fail('登录已过期')
  if (path === '/me') return safe(user) as T
  if (path === '/tasks') { if (user.role !== 'student') fail('仅学生可查看班级任务'); const tasks: StudentTask[] = db.tasks.filter((task) => task.class_name === user.class_name && !task.is_closed).sort((a, b) => a.end_at.localeCompare(b.end_at)).map((task) => { const checkin = db.checkins.find((item) => item.task_id === task.id && item.user_id === user.id); return { ...task, my_checkin: checkin ? { id: checkin.id, status: checkin.status } : null } }); return tasks as T }
  if (/^\/tasks\/\d+$/.test(path)) { if (user.role !== 'student') fail('仅学生可查看任务'); const id = Number(path.split('/').pop()); const task = db.tasks.find((item) => item.id === id && item.class_name === user.class_name); if (!task) fail('任务不存在'); const checkin = db.checkins.find((item) => item.task_id === task.id && item.user_id === user.id); return { ...task, my_checkin: checkin ? { id: checkin.id, status: checkin.status } : null } as T }
  if (path === '/checkins' && method === 'POST') { if (user.role !== 'student') fail('仅学生可以打卡'); const p = data as { task_id: number; content: string }; const task = db.tasks.find((item) => item.id === p.task_id && item.class_name === user.class_name); if (!task || task.is_closed) fail('任务不存在或已关闭'); if (new Date() < new Date(task.start_at) || new Date() > new Date(task.end_at)) fail('当前不在任务开放时间'); if (p.content.trim().length < 10) fail('打卡内容至少 10 个字'); if (db.checkins.some((item) => item.user_id === user.id && item.task_id === task.id)) fail('该任务已经打卡'); const item: Checkin = { id: Math.max(...db.checkins.map((c) => c.id)) + 1, task_id: task.id, task_title: task.title, user_id: user.id, checkin_type: task.checkin_type, content: p.content.trim(), status: 'pending', created_at: new Date().toISOString() }; db.checkins.push(item); save(db); return { id: item.id, message: '打卡成功' } as T }
  if (path === '/checkins') { const items = db.checkins.filter((item) => item.user_id === user.id).sort((a,b) => b.created_at.localeCompare(a.created_at)); return { total: items.length, page: Number(query.page || 1), page_size: 20, items } as T }
  if (path === '/teacher/tasks' && method === 'GET') { if (user.role !== 'teacher') fail('仅教师可访问'); return db.tasks.filter((task) => task.teacher_id === user.id).sort((a, b) => b.created_at.localeCompare(a.created_at)) as T }
  if (path === '/teacher/tasks' && method === 'POST') { if (user.role !== 'teacher') fail('仅教师可发布任务'); const p = data as { checkin_type: CheckinType; title: string; description: string; start_at: string; end_at: string; is_required: boolean }; if (!p.title.trim() || new Date(p.end_at) <= new Date(p.start_at)) fail('请检查任务标题和开放时间'); const task: CheckinTask = { id: Math.max(...db.tasks.map((item) => item.id)) + 1, teacher_id: user.id, class_name: user.class_name, ...p, title: p.title.trim(), description: p.description.trim(), is_closed: false, created_at: new Date().toISOString() }; db.tasks.push(task); save(db); return task as T }
  if (path === '/teacher/checkins') { if (user.role !== 'teacher') fail('仅教师可访问'); const task = db.tasks.find((item) => item.id === Number(query.task_id) && item.teacher_id === user.id); if (!task) fail('任务不存在'); let records = db.checkins.filter((item) => item.task_id === task.id); if (query.status) records = records.filter((item) => item.status === query.status); const items: TeacherCheckin[] = records.map((item) => { const student = db.users.find((u) => u.id === item.user_id)!; return { ...item, username: student.username, real_name: student.real_name, class_name: student.class_name } }); const totalStudents = db.users.filter((u) => u.role === 'student' && u.class_name === user.class_name && u.is_active).length; const checked = new Set(db.checkins.filter((item) => item.task_id === task.id).map((item) => item.user_id)).size; return { stats: { total_students: totalStudents, checked_in: checked, rate: totalStudents ? `${Math.round(checked / totalStudents * 100)}%` : '0%' }, total: items.length, page: 1, page_size: 20, items } as TeacherResponse as T }
  if (/^\/teacher\/review\/\d+$/.test(path) && method === 'POST') { if (user.role !== 'teacher') fail('仅教师可审核'); const id = Number(path.split('/').pop()); const item = db.checkins.find((c) => c.id === id); const task = item && db.tasks.find((entry) => entry.id === item.task_id && entry.teacher_id === user.id); if (!item || !task || item.status !== 'pending') fail('记录不存在或已审核'); const p = data as { action: Exclude<ReviewStatus, 'pending'>; comment: string }; item.status = p.action; item.review_comment = p.comment; save(db); return { message: '审核完成' } as T }
  fail(`Mock 接口未实现：${method} ${path}`)
}
