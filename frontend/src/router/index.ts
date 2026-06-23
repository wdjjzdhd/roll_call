import { createRouter, createWebHashHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import type { PlatformRole } from '@/types'

const router = createRouter({
  history: createWebHashHistory(),
  routes: [
    { path: '/', redirect: '/dashboard' },
    { path: '/login', name: 'login', component: () => import('@/views/LoginView.vue'), meta: { public: true } },
    {
      path: '/',
      component: () => import('@/components/AppShell.vue'),
      meta: { roles: ['admin', 'super_admin'] satisfies PlatformRole[] },
      children: [
        { path: 'dashboard', name: 'dashboard', component: () => import('@/views/DashboardView.vue'), meta: { title: '数据总览' } },
        { path: 'admins', name: 'admins', component: () => import('@/views/AdministratorsView.vue'), meta: { title: '管理员管理', roles: ['super_admin'] satisfies PlatformRole[] } },
        { path: 'users', name: 'users', component: () => import('@/views/UsersView.vue'), meta: { title: '用户管理' } },
        { path: 'checkins', name: 'checkins', component: () => import('@/views/CheckinsView.vue'), meta: { title: '打卡记录' } },
      ],
    },
    { path: '/:pathMatch(.*)*', component: () => import('@/views/NotFoundView.vue') },
  ],
})

router.beforeEach(async (to) => {
  const auth = useAuthStore()
  await auth.bootstrap()
  if (to.meta.public) return auth.isAuthenticated ? '/dashboard' : true
  if (!auth.isAuthenticated || !auth.user) return { path: '/login', query: { redirect: to.fullPath } }
  const roles = to.matched.flatMap((record) => (record.meta.roles as PlatformRole[] | undefined) || [])
  if (roles.length && !roles.includes(auth.user.role as PlatformRole)) return '/dashboard'
  return true
})

router.afterEach((to) => {
  document.title = `${String(to.meta.title || '管理平台')} · 知行 MindStep`
})

export default router
