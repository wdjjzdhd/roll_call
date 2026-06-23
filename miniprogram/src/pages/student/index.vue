<template>
  <view class="page">
    <MiniHeader title="同学，你好" :subtitle="`${auth.user?.real_name || ''} · ${auth.user?.class_name || ''}`" :initial="auth.user?.real_name?.slice(0,1)" />
    <view class="motto"><text>今日事 · 今日毕</text><text>每一次坚持，都算数</text></view>
    <view class="section-row"><text class="section-title">班级任务</text><text>{{ pendingCount }} 项待完成</text></view>
    <view class="task-list">
      <view v-for="task in tasks" :key="task.id" class="card task-card" @tap="openTask(task)">
        <view class="task-icon">{{ CHECKIN_META[task.checkin_type].icon }}</view>
        <view class="task-main"><view><text>{{ task.title }}</text><text v-if="task.is_required" class="required">必做</text></view><text>{{ CHECKIN_META[task.checkin_type].label }} · 截止 {{ formatDate(task.end_at) }}</text><text>{{ task.description }}</text></view>
        <text v-if="task.my_checkin" class="tag" :class="task.my_checkin.status">{{ STATUS_META[task.my_checkin.status] }}</text>
        <text v-else class="task-state" :class="taskState(task).className">{{ taskState(task).label }} ›</text>
      </view>
      <view v-if="!tasks.length" class="card empty">老师还没有发布打卡任务</view>
    </view>
    <view class="section-row"><text class="section-title">最近记录</text><text @tap="goHistory()">查看全部 ›</text></view>
    <view class="card records">
      <view v-for="item in recent" :key="item.id" class="record"><view class="record-mark">{{ CHECKIN_META[item.checkin_type].icon }}</view><view class="record-main"><view><text>{{ item.task_title }}</text><text class="tag" :class="item.status">{{ STATUS_META[item.status] }}</text></view><text>{{ item.content }}</text><text>{{ formatDate(item.created_at) }}</text></view></view>
      <view v-if="!recent.length" class="empty">还没有打卡记录，迈出第一步吧</view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import MiniHeader from '@/components/MiniHeader.vue'
import { api } from '@/api'
import { useAuthStore } from '@/stores/auth'
import type { Checkin, StudentTask } from '@/types'
import { CHECKIN_META, STATUS_META } from '@/types'
import { formatDate, showError } from '@/utils'

const auth = useAuthStore(), tasks = ref<StudentTask[]>([]), records = ref<Checkin[]>([])
const recent = computed(() => records.value.slice(0, 4))
const pendingCount = computed(() => tasks.value.filter((task) => !task.my_checkin && new Date(task.start_at) <= new Date() && new Date(task.end_at) >= new Date()).length)
function taskState(task: StudentTask) { const now = new Date(); if (now < new Date(task.start_at)) return { label: '未开始', className: 'upcoming' }; if (now > new Date(task.end_at)) return { label: '已截止', className: 'expired' }; return { label: '去完成', className: 'active' } }
function openTask(task: StudentTask) { if (task.my_checkin) return goHistory(); const state = taskState(task); if (state.className !== 'active') return uni.showToast({ title: state.label, icon: 'none' }); uni.navigateTo({ url: `/pages/checkin/create?task_id=${task.id}` }) }
function goHistory() { uni.navigateTo({ url: '/pages/checkin/history' }) }
async function load() { try { if (!auth.user) await auth.restore(); const [taskData, history] = await Promise.all([api.tasks(), api.history()]); tasks.value = taskData; records.value = history.items } catch (e) { showError(e); uni.reLaunch({ url: '/pages/login/index' }) } }
onShow(load)
</script>

<style scoped>
.motto { position: relative; overflow: hidden; margin-bottom: 34rpx; padding: 28rpx 30rpx; border-radius: 20rpx; color: white; background: linear-gradient(120deg, #b78437, #8f5e1e); }.motto::after { content: "行"; position: absolute; right: 20rpx; top: -32rpx; color: rgba(255,255,255,.1); font-family: serif; font-size: 150rpx; font-weight: 800; }.motto text { display: block; }.motto text:first-child { font-family: serif; font-size: 30rpx; font-weight: 700; }.motto text:last-child { margin-top: 8rpx; color: rgba(255,255,255,.7); font-size: 21rpx; }.section-row { display: flex; justify-content: space-between; align-items: center; }.section-row > text:last-child { margin-bottom: 22rpx; color: #9b2026; font-size: 23rpx; }.task-list { display: grid; gap: 15rpx; margin-bottom: 40rpx; }.task-card { display: flex; align-items: center; gap: 17rpx; padding: 24rpx; }.task-icon { display: grid; place-items: center; width: 63rpx; height: 63rpx; flex: none; border-radius: 15rpx; color: #941d23; background: #f8e8e5; font-family: serif; font-weight: 700; }.task-main { flex: 1; min-width: 0; }.task-main view { display: flex; align-items: center; gap: 9rpx; }.task-main view > text:first-child { overflow: hidden; font-size: 26rpx; font-weight: 600; text-overflow: ellipsis; white-space: nowrap; }.required { padding: 3rpx 7rpx; border-radius: 5rpx; color: #a3242a; background: #f8e5e4; font-size: 17rpx; }.task-main > text { display: block; overflow: hidden; margin-top: 7rpx; color: #948a83; font-size: 19rpx; text-overflow: ellipsis; white-space: nowrap; }.task-state { flex: none; font-size: 21rpx; }.task-state.active { color: #9c2026; }.task-state.upcoming, .task-state.expired { color: #9f9690; }.records { padding-block: 5rpx; }.record { display: flex; gap: 20rpx; padding: 26rpx 0; border-bottom: 1rpx solid #eee7df; }.record:last-child { border-bottom: 0; }.record-mark { display: grid; place-items: center; width: 58rpx; height: 58rpx; flex: none; border-radius: 13rpx; color: #8f6019; background: #fff1d8; font-family: serif; font-weight: 700; }.record-main { flex: 1; min-width: 0; }.record-main view { display: flex; justify-content: space-between; }.record-main view > text:first-child { font-size: 26rpx; font-weight: 600; }.record-main > text { display: block; overflow: hidden; margin-top: 8rpx; color: #7f7670; font-size: 22rpx; text-overflow: ellipsis; white-space: nowrap; }.record-main > text:last-child { color: #ada49e; font-size: 19rpx; }
</style>
