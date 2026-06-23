<template>
  <view class="page">
    <MiniHeader title="教师工作台" :subtitle="`${auth.user?.real_name || ''} · ${auth.user?.class_name || ''}`" :initial="auth.user?.real_name?.slice(0,1)" />
    <view class="teacher-actions"><view><text>打卡任务</text><text>由你为 {{ auth.user?.class_name }} 发布</text></view><button @tap="createTask()">＋ 发布任务</button></view>
    <view v-if="tasks.length" class="teacher-filter card">
      <picker :range="taskTitles" :value="selectedIndex" @change="changeTask($event)"><view class="task-picker"><view><text>{{ selectedTask?.title }}</text><text>{{ selectedTask ? CHECKIN_META[selectedTask.checkin_type].label : '' }} · 截止 {{ selectedTask ? formatDate(selectedTask.end_at) : '' }}</text></view><text>切换任务 ›</text></view></picker>
    </view>
    <view v-if="tasks.length" class="stats-row"><view><text>{{ stats.checked_in }}/{{ stats.total_students }}</text><text>已打卡人数</text></view><view><text>{{ stats.rate }}</text><text>任务完成率</text></view><view><text>{{ pendingCount }}</text><text>待审核</text></view></view>
    <view v-if="tasks.length" class="section-row"><text class="section-title">任务提交记录</text><view class="status-filter" @tap="nextStatus()">{{ statusLabel }}⌄</view></view>
    <view class="review-list">
      <view v-for="item in items" :key="item.id" class="card review-card">
        <view class="student-line"><view class="student-avatar">{{ item.real_name.slice(0,1) }}</view><view><text>{{ item.real_name }}</text><text>@{{ item.username }}</text></view><text class="tag" :class="item.status">{{ STATUS_META[item.status] }}</text></view>
        <text class="review-content">{{ item.content }}</text><text class="review-time">{{ formatDate(item.created_at) }}</text>
        <view v-if="item.status === 'pending'" class="review-actions"><button class="reject" @tap="review(item, 'rejected')">拒绝</button><button class="approve" @tap="review(item, 'approved')">通过</button></view>
        <view v-else-if="item.review_comment" class="comment">评语：{{ item.review_comment }}</view>
      </view>
      <view v-if="tasks.length && !items.length" class="empty">当前任务还没有学生提交</view>
      <view v-if="!tasks.length" class="card empty no-task">还没有发布任务，点击上方按钮发布第一个打卡任务</view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { computed, reactive, ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import MiniHeader from '@/components/MiniHeader.vue'
import { api } from '@/api'
import { useAuthStore } from '@/stores/auth'
import type { CheckinTask, ReviewStatus, TeacherCheckin } from '@/types'
import { CHECKIN_META, STATUS_META } from '@/types'
import { formatDate, showError } from '@/utils'

const auth = useAuthStore(), tasks = ref<CheckinTask[]>([]), selectedIndex = ref(0), status = ref<ReviewStatus | ''>(''), items = ref<TeacherCheckin[]>([])
const stats = reactive({ total_students: 0, checked_in: 0, rate: '0%' })
const selectedTask = computed(() => tasks.value[selectedIndex.value])
const taskTitles = computed(() => tasks.value.map((task) => task.title))
const pendingCount = computed(() => items.value.filter((item) => item.status === 'pending').length)
const statusLabel = computed(() => status.value ? STATUS_META[status.value] : '全部状态')
function createTask() { uni.navigateTo({ url: '/pages/teacher/task-create' }) }
function changeTask(event: { detail: { value: string } }) { selectedIndex.value = Number(event.detail.value); void load() }
function nextStatus() { const values: Array<ReviewStatus | ''> = ['', 'pending', 'approved', 'rejected']; status.value = values[(values.indexOf(status.value) + 1) % values.length]; void load() }
async function load() { if (!selectedTask.value) return; try { const data = await api.teacherCheckins({ task_id: selectedTask.value.id, status: status.value }); items.value = data.items; Object.assign(stats, data.stats) } catch (e) { showError(e) } }
async function loadTasks() { try { const currentId = selectedTask.value?.id; tasks.value = await api.teacherTasks(); selectedIndex.value = Math.max(0, tasks.value.findIndex((task) => task.id === currentId)); await load() } catch (e) { showError(e) } }
async function review(item: TeacherCheckin, action: 'approved' | 'rejected') {
  let comment = ''
  if (action === 'rejected') {
    const result = await new Promise<UniApp.ShowModalRes>((resolve) => uni.showModal({ title: '拒绝打卡', content: '请填写修改建议', editable: true, placeholderText: '评语（可选）', success: resolve }))
    if (!result.confirm) return
    comment = result.content || ''
  } else {
    const result = await new Promise<UniApp.ShowModalRes>((resolve) => uni.showModal({ title: '确认通过', content: `确定通过 ${item.real_name} 的打卡吗？`, success: resolve }))
    if (!result.confirm) return
  }
  try { await api.review(item.id, { action, comment }); uni.showToast({ title: '审核完成' }); await load() } catch (e) { showError(e) }
}
onShow(async () => { const user = auth.user || await auth.restore(); if (!user) return uni.reLaunch({ url: '/pages/login/index' }); await loadTasks() })
</script>

<style scoped>
.teacher-actions { display: flex; align-items: center; justify-content: space-between; margin-bottom: 20rpx; }.teacher-actions text { display: block; }.teacher-actions text:first-child { font-family: serif; font-size: 32rpx; font-weight: 700; }.teacher-actions text:last-child { margin-top: 6rpx; color: #8c827b; font-size: 20rpx; }.teacher-actions button { height: 68rpx; display: flex; align-items: center; margin: 0; padding: 0 22rpx; border-radius: 13rpx; color: white; background: #972027; font-size: 23rpx; }.teacher-filter { padding: 24rpx; }.task-picker { display: flex; align-items: center; justify-content: space-between; }.task-picker view text { display: block; }.task-picker view text:first-child { font-size: 27rpx; font-weight: 600; }.task-picker view text:last-child { margin-top: 7rpx; color: #8d837c; font-size: 20rpx; }.task-picker > text { color: #992128; font-size: 21rpx; }.stats-row { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14rpx; margin: 25rpx 0 38rpx; }.stats-row view { padding: 23rpx 10rpx; border: 1rpx solid #e8dfd5; border-radius: 17rpx; background: #fffdf9; text-align: center; }.stats-row text { display: block; }.stats-row text:first-child { color: #902027; font-family: serif; font-size: 36rpx; font-weight: 700; }.stats-row text:last-child { margin-top: 7rpx; color: #8d837c; font-size: 20rpx; }.section-row { display: flex; align-items: center; justify-content: space-between; }.status-filter { margin-bottom: 22rpx; color: #982027; font-size: 23rpx; }.review-list { display: grid; gap: 19rpx; }.review-card { padding: 25rpx; }.student-line { display: flex; align-items: center; }.student-avatar { display: grid; place-items: center; width: 61rpx; height: 61rpx; margin-right: 16rpx; border-radius: 50%; color: #972027; background: #f6e5e2; font-family: serif; font-weight: 700; }.student-line > view:nth-child(2) { flex: 1; }.student-line > view text { display: block; }.student-line > view text:first-child { font-size: 26rpx; font-weight: 600; }.student-line > view text:last-child { margin-top: 4rpx; color: #a29992; font-size: 19rpx; }.review-content { display: block; margin-top: 22rpx; color: #554d48; font-size: 25rpx; line-height: 1.7; }.review-time { display: block; margin-top: 12rpx; color: #aba19b; font-size: 19rpx; }.review-actions { display: grid; grid-template-columns: 1fr 1fr; gap: 14rpx; margin-top: 23rpx; padding-top: 20rpx; border-top: 1rpx solid #eee6df; }.review-actions button { height: 67rpx; display: flex; align-items: center; justify-content: center; border-radius: 12rpx; font-size: 24rpx; }.reject { color: #9c292e; background: #fff1f0; }.approve { color: white; background: #267359; }.comment { margin-top: 17rpx; padding: 15rpx; border-radius: 10rpx; color: #766653; background: #fbf4e8; font-size: 21rpx; }.no-task { margin-top: 20rpx; line-height: 1.7; }
</style>
