<template>
  <div v-loading="loading" class="page-stack">
    <div class="welcome-banner">
      <div><span>今日概览</span><h2>{{ greeting }}，{{ auth.user?.real_name }}</h2><p>每一份真实记录，都在见证知与行的相遇。</p></div>
      <div class="banner-date"><strong>{{ day }}</strong><span>{{ month }}月 · {{ weekday }}</span></div>
    </div>
    <div class="stat-grid">
      <article v-for="card in cards" :key="card.label" class="stat-card" :style="{ '--accent': card.color }">
        <span class="stat-icon">{{ card.icon }}</span><div><p>{{ card.label }}</p><strong>{{ card.value }}</strong><small>{{ card.note }}</small></div>
      </article>
    </div>
    <div class="dashboard-grid">
      <section class="content-card trend-card">
        <div class="section-head"><div><span class="eyebrow">RECENT ACTIVITY</span><h3>近七日打卡趋势</h3></div><RouterLink to="/checkins">查看全部 →</RouterLink></div>
        <div class="bar-chart">
          <div v-for="item in stats.recent_days" :key="item.date" class="bar-item">
            <span class="bar-value">{{ item.count }}</span><div class="bar-track"><i :style="{ height: `${barHeight(item.count)}%` }" /></div><small>{{ item.date }}</small>
          </div>
        </div>
      </section>
      <section class="content-card action-card">
        <div class="section-head"><div><span class="eyebrow">QUICK ACCESS</span><h3>快捷入口</h3></div></div>
        <RouterLink v-if="auth.user?.role === 'super_admin'" to="/admins"><b>＋</b><span><strong>创建管理员</strong><small>分配平台管理权限</small></span><i>›</i></RouterLink>
        <RouterLink to="/users"><b>人</b><span><strong>用户管理</strong><small>管理学生与教师账号</small></span><i>›</i></RouterLink>
        <RouterLink to="/checkins"><b>卡</b><span><strong>打卡记录</strong><small>查看全校任务提交情况</small></span><i>›</i></RouterLink>
      </section>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { RouterLink } from 'vue-router'
import { ElMessage } from 'element-plus'
import { adminApi } from '@/api/admin'
import { useAuthStore } from '@/stores/auth'
import { errorMessage } from '@/utils/error'
import type { DashboardStats } from '@/types'

const auth = useAuthStore()
const loading = ref(true)
const stats = reactive<DashboardStats>({ active_students: 0, active_teachers: 0, today_checkins: 0, pending_reviews: 0, today_rate: '0%', recent_days: [] })
const now = new Date()
const day = String(now.getDate()).padStart(2, '0')
const month = now.getMonth() + 1
const weekday = new Intl.DateTimeFormat('zh-CN', { weekday: 'long' }).format(now)
const greeting = computed(() => now.getHours() < 12 ? '上午好' : now.getHours() < 18 ? '下午好' : '晚上好')
const cards = computed(() => [
  { label: '活跃学生', value: stats.active_students, note: '当前启用账号', icon: '生', color: '#9f1d24' },
  { label: '活跃教师', value: stats.active_teachers, note: '参与审核教师', icon: '师', color: '#b7791f' },
  { label: '今日打卡', value: stats.today_checkins, note: `覆盖率 ${stats.today_rate}`, icon: '行', color: '#1f6f5c' },
  { label: '待审核', value: stats.pending_reviews, note: '等待教师处理', icon: '审', color: '#c05621' },
])
const maxCount = computed(() => Math.max(1, ...stats.recent_days.map((item) => item.count)))
const barHeight = (value: number) => Math.max(8, (value / maxCount.value) * 100)

onMounted(async () => {
  try { Object.assign(stats, await adminApi.dashboard()) }
  catch (error) { ElMessage.error(errorMessage(error)) }
  finally { loading.value = false }
})
</script>
