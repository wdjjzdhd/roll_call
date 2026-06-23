<template>
  <view class="page create-page">
    <view class="practice-banner"><text>记录今日实践</text><text>所学 · 所思 · 所行</text></view>
    <view class="card form-card">
      <view v-if="task" class="task-summary">
        <view class="task-symbol">{{ CHECKIN_META[task.checkin_type].icon }}</view>
        <view><text>{{ task.title }}</text><text>{{ CHECKIN_META[task.checkin_type].label }} · {{ task.class_name }}</text></view>
      </view>
      <text v-if="task" class="task-description">{{ task.description }}</text>
      <view class="field content-field"><view class="label-row"><text class="field-label">实践心得</text><text :class="{ warn: content.length > 0 && content.length < 10 }">{{ content.length }}/500</text></view><textarea v-model="content" class="field-textarea" maxlength="500" placeholder="写下今天的学习内容、实践过程或心得体会（至少 10 个字）" /></view>
      <view v-if="task" class="time-tip"><text>时</text><view><text>任务开放时间</text><text>{{ formatDate(task.start_at) }} 至 {{ formatDate(task.end_at) }}</text></view></view>
      <button class="primary-btn" :disabled="!canSubmit" :loading="loading" @tap="submit()">提交打卡</button>
      <text class="submit-note">提交后将进入教师审核，请确保内容真实准确</text>
    </view>
  </view>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { api } from '@/api'
import type { StudentTask } from '@/types'
import { CHECKIN_META } from '@/types'
import { formatDate, showError } from '@/utils'

const task = ref<StudentTask | null>(null), content = ref(''), loading = ref(false)
const canSubmit = computed(() => Boolean(task.value && !task.value.my_checkin && content.value.trim().length >= 10))
async function submit() { if (!canSubmit.value || loading.value || !task.value) return; loading.value = true; try { await api.createCheckin({ task_id: task.value.id, content: content.value }); uni.showToast({ title: '打卡成功', icon: 'success' }); setTimeout(() => uni.navigateBack(), 800) } catch (e) { showError(e) } finally { loading.value = false } }
onLoad(async (options) => { const id = Number(options?.task_id); if (!id) return showError({ detail: '缺少任务编号' }); try { task.value = await api.task(id) } catch (e) { showError(e) } })
</script>

<style scoped>
.create-page { background: linear-gradient(#971f25 0 250rpx, #f7f4ef 250rpx); }.practice-banner { height: 175rpx; padding: 30rpx 15rpx; color: white; }.practice-banner text { display: block; }.practice-banner text:first-child { font-family: serif; font-size: 40rpx; font-weight: 700; }.practice-banner text:last-child { margin-top: 10rpx; color: #e8c88c; font-size: 22rpx; letter-spacing: 5rpx; }.form-card { margin-top: -15rpx; }.task-summary { display: flex; align-items: center; gap: 17rpx; padding-bottom: 22rpx; border-bottom: 1rpx solid #eee5dd; }.task-symbol { display: grid; place-items: center; width: 62rpx; height: 62rpx; border-radius: 14rpx; color: #962129; background: #f5e5df; font-family: serif; font-weight: 700; }.task-summary view:last-child text { display: block; }.task-summary view:last-child text:first-child { font-size: 28rpx; font-weight: 600; }.task-summary view:last-child text:last-child { margin-top: 6rpx; color: #948a83; font-size: 20rpx; }.task-description { display: block; margin-top: 20rpx; color: #6f6660; font-size: 23rpx; line-height: 1.7; }.content-field { margin-top: 32rpx; }.label-row { display: flex; justify-content: space-between; }.label-row > text:last-child { color: #a79c95; font-size: 21rpx; }.label-row .warn { color: #b5242b; }.time-tip { display: flex; gap: 17rpx; margin: 25rpx 0 30rpx; padding: 19rpx; border-radius: 13rpx; background: #fff7e9; }.time-tip > text { display: grid; place-items: center; width: 43rpx; height: 43rpx; border-radius: 50%; color: #936218; background: #f1dfbd; font-family: serif; font-weight: 700; }.time-tip view text { display: block; }.time-tip view text:first-child { color: #80591f; font-size: 22rpx; font-weight: 600; }.time-tip view text:last-child { margin-top: 5rpx; color: #9a805b; font-size: 19rpx; }.submit-note { display: block; margin-top: 18rpx; color: #aaa09a; text-align: center; font-size: 19rpx; }
</style>
