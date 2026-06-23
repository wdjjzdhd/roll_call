<template>
  <view class="page task-page">
    <view class="intro"><text>发布班级打卡</text><text>任务将推送给 {{ auth.user?.class_name }} 全体学生</text></view>
    <view class="card task-form">
      <text class="section-title">任务类型</text>
      <view class="type-tabs"><view v-for="(meta,key) in CHECKIN_META" :key="key" :class="{ active: form.checkin_type === key }" @tap="form.checkin_type = key as CheckinType"><text>{{ meta.icon }}</text><text>{{ meta.label }}</text></view></view>
      <view class="field"><text class="field-label">任务标题</text><input v-model="form.title" class="field-input" maxlength="30" placeholder="如：今晚宿舍安全打卡" /></view>
      <view class="field"><text class="field-label">任务说明</text><textarea v-model="form.description" class="field-textarea description" maxlength="200" placeholder="告诉学生需要完成什么、记录什么" /></view>
      <text class="section-title time-title">开放时间</text>
      <view class="date-row"><text>开始</text><picker mode="date" :value="form.start_date" @change="setValue('start_date', $event)"><view>{{ form.start_date }} ›</view></picker><picker mode="time" :value="form.start_time" @change="setValue('start_time', $event)"><view>{{ form.start_time }} ›</view></picker></view>
      <view class="date-row"><text>截止</text><picker mode="date" :value="form.end_date" @change="setValue('end_date', $event)"><view>{{ form.end_date }} ›</view></picker><picker mode="time" :value="form.end_time" @change="setValue('end_time', $event)"><view>{{ form.end_time }} ›</view></picker></view>
      <view class="required-row"><view><text>设为必做任务</text><text>用于班级完成率统计</text></view><switch :checked="form.is_required" color="#9f1d24" @change="setRequired($event)" /></view>
      <button class="primary-btn" :loading="loading" @tap="publish()">发布任务</button>
    </view>
  </view>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { api } from '@/api'
import { useAuthStore } from '@/stores/auth'
import type { CheckinType } from '@/types'
import { CHECKIN_META } from '@/types'
import { chinaDate, showError } from '@/utils'

const auth = useAuthStore(), loading = ref(false)
const now = new Date()
const later = new Date(now.getTime() + 2 * 60 * 60 * 1000)
const timeOf = (date: Date) => { const value = new Date(date.getTime() + 8 * 60 * 60 * 1000); return `${String(value.getUTCHours()).padStart(2, '0')}:${String(value.getUTCMinutes()).padStart(2, '0')}` }
const form = reactive({ checkin_type: 'dorm' as CheckinType, title: '', description: '', start_date: chinaDate(), start_time: timeOf(now), end_date: chinaDate(later), end_time: timeOf(later), is_required: true })
function setValue(key: 'start_date' | 'start_time' | 'end_date' | 'end_time', event: { detail: { value: string } }) { form[key] = event.detail.value }
function setRequired(event: Event) { form.is_required = (event as unknown as { detail: { value: boolean } }).detail.value }
async function publish() {
  if (!form.title.trim()) return uni.showToast({ title: '请输入任务标题', icon: 'none' })
  const start_at = new Date(`${form.start_date}T${form.start_time}:00+08:00`).toISOString()
  const end_at = new Date(`${form.end_date}T${form.end_time}:00+08:00`).toISOString()
  if (new Date(end_at) <= new Date(start_at)) return uni.showToast({ title: '截止时间必须晚于开始时间', icon: 'none' })
  loading.value = true
  try { await api.createTask({ checkin_type: form.checkin_type, title: form.title, description: form.description, start_at, end_at, is_required: form.is_required }); uni.showToast({ title: '发布成功' }); setTimeout(() => uni.navigateBack(), 700) }
  catch (error) { showError(error) }
  finally { loading.value = false }
}
</script>

<style scoped>
.task-page { background: linear-gradient(#941e25 0 245rpx, #f7f4ef 245rpx); }.intro { height: 170rpx; padding: 24rpx 10rpx; color: white; }.intro text { display: block; }.intro text:first-child { font-family: serif; font-size: 40rpx; font-weight: 700; }.intro text:last-child { margin-top: 10rpx; color: rgba(255,255,255,.65); font-size: 22rpx; }.task-form { margin-top: -10rpx; }.type-tabs { display: grid; grid-template-columns: repeat(3,1fr); gap: 13rpx; margin-bottom: 35rpx; }.type-tabs view { display: flex; align-items: center; justify-content: center; gap: 10rpx; padding: 19rpx 8rpx; border: 2rpx solid #e6ded5; border-radius: 13rpx; color: #7e756f; font-size: 23rpx; }.type-tabs view.active { border-color: #9d2329; color: #981f26; background: #fbefec; font-weight: 600; }.type-tabs view text:first-child { font-family: serif; }.description { min-height: 180rpx; }.time-title { margin-top: 35rpx; }.date-row { display: grid; grid-template-columns: 70rpx 1fr 150rpx; align-items: center; gap: 10rpx; padding: 22rpx 0; border-bottom: 1rpx solid #eee6de; font-size: 23rpx; }.date-row > text { color: #766d67; }.date-row picker view { padding: 14rpx; border-radius: 9rpx; background: #f7f3ee; text-align: center; }.required-row { display: flex; align-items: center; justify-content: space-between; margin: 28rpx 0 35rpx; }.required-row view text { display: block; }.required-row view text:first-child { font-size: 25rpx; font-weight: 600; }.required-row view text:last-child { margin-top: 5rpx; color: #948a83; font-size: 20rpx; }
</style>
