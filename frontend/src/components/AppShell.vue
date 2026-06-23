<template>
  <div class="app-shell">
    <aside class="sidebar" :class="{ open: drawerOpen }">
      <div class="brand-block">
        <div class="brand-seal">知</div>
        <div><strong>知行 · MindStep</strong><small>思政实践管理平台</small></div>
      </div>
      <nav class="side-nav">
        <RouterLink v-for="item in visibleMenus" :key="item.path" :to="item.path" @click="drawerOpen = false">
          <span class="nav-icon">{{ item.icon }}</span><span>{{ item.label }}</span>
        </RouterLink>
      </nav>
      <div class="sidebar-foot">知于心 · 践于行</div>
    </aside>
    <div v-if="drawerOpen" class="drawer-mask" @click="drawerOpen = false" />

    <main class="main-area">
      <header class="topbar">
        <button class="mobile-menu" aria-label="打开菜单" @click="drawerOpen = true">☰</button>
        <div><span class="eyebrow">MINDSTEP PLATFORM</span><h1>{{ route.meta.title }}</h1></div>
        <div class="user-actions">
          <div class="user-meta"><strong>{{ auth.user?.real_name }}</strong><span>{{ roleLabel }}</span></div>
          <el-dropdown trigger="click">
            <button class="avatar">{{ auth.user?.real_name?.slice(0, 1) }}</button>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item v-if="isMock" @click="resetDemo">重置演示数据</el-dropdown-item>
                <el-dropdown-item divided @click="logout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </header>
      <section class="page-content"><RouterView /></section>
    </main>
  </div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { useRoute, useRouter, RouterLink, RouterView } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useAuthStore } from '@/stores/auth'
import { ROLE_LABEL } from '@/utils/checkin'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()
const drawerOpen = ref(false)
const isMock = import.meta.env.DEV && import.meta.env.VITE_USE_MOCK === 'true'
const menus = [
  { path: '/dashboard', label: '数据总览', icon: '览' },
  { path: '/admins', label: '管理员管理', icon: '管', superOnly: true },
  { path: '/users', label: '用户管理', icon: '人' },
  { path: '/checkins', label: '打卡记录', icon: '卡' },
]
const visibleMenus = computed(() => menus.filter((item) => !item.superOnly || auth.user?.role === 'super_admin'))
const roleLabel = computed(() => auth.user ? ROLE_LABEL[auth.user.role] : '')

function logout() {
  auth.logout()
  void router.replace('/login')
}

async function resetDemo() {
  await ElMessageBox.confirm('将恢复全部演示账号和打卡数据，并退出当前登录。', '重置演示数据', { type: 'warning' })
  const { resetMockDatabase } = await import('@/mock')
  resetMockDatabase()
  ElMessage.success('演示数据已重置')
  window.location.hash = '#/login'
  window.location.reload()
}
</script>
