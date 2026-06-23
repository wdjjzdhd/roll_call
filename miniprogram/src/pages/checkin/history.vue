<template>
  <view class="page history-page">
    <view class="filter-tabs"><view :class="{ active: filter === '' }" @tap="filter = ''">全部</view><view v-for="(meta,key) in CHECKIN_META" :key="key" :class="{ active: filter === key }" @tap="filter = key as CheckinType">{{ meta.label }}</view></view>
    <view class="history-list">
      <view v-for="item in filtered" :key="item.id" class="card history-item">
        <view class="history-head"><view class="type-title"><text>{{ CHECKIN_META[item.checkin_type].icon }}</text><text>{{ item.task_title }}</text></view><text class="tag" :class="item.status">{{ STATUS_META[item.status] }}</text></view>
        <text class="history-content">{{ item.content }}</text>
        <view v-if="item.review_comment" class="review-comment"><text>教师评语</text><text>{{ item.review_comment }}</text></view>
        <text class="history-time">{{ formatDate(item.created_at) }}</text>
      </view>
      <view v-if="!filtered.length" class="empty">暂无相关打卡记录</view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { api } from '@/api'
import type { Checkin, CheckinType } from '@/types'
import { CHECKIN_META, STATUS_META } from '@/types'
import { formatDate, showError } from '@/utils'
const items = ref<Checkin[]>([]), filter = ref<CheckinType | ''>('')
const filtered = computed(() => filter.value ? items.value.filter((item) => item.checkin_type === filter.value) : items.value)
onShow(async () => { try { items.value = (await api.history()).items } catch (e) { showError(e) } })
</script>

<style scoped>
.history-page { padding-top: 24rpx; }.filter-tabs { position: sticky; z-index: 3; top: 0; display: grid; grid-template-columns: repeat(4, 1fr); gap: 5rpx; margin-bottom: 25rpx; padding: 7rpx; border-radius: 15rpx; background: #ebe5de; }.filter-tabs view { padding: 17rpx 5rpx; border-radius: 11rpx; color: #847b75; text-align: center; font-size: 23rpx; }.filter-tabs .active { color: #961e25; background: white; box-shadow: 0 4rpx 13rpx rgba(73,42,27,.08); font-weight: 600; }.history-list { display: grid; gap: 20rpx; }.history-item { padding: 26rpx; }.history-head, .type-title { display: flex; align-items: center; }.history-head { justify-content: space-between; }.type-title { gap: 13rpx; font-size: 27rpx; font-weight: 600; }.type-title text:first-child { display: grid; place-items: center; width: 49rpx; height: 49rpx; border-radius: 12rpx; color: #922027; background: #f7e7e4; font-family: serif; }.history-content { display: block; margin-top: 21rpx; color: #554d48; font-size: 25rpx; line-height: 1.75; }.history-time { display: block; margin-top: 18rpx; color: #aaa19a; font-size: 20rpx; }.review-comment { margin-top: 20rpx; padding: 17rpx; border-left: 5rpx solid #b58a45; background: #fcf6ea; }.review-comment text { display: block; }.review-comment text:first-child { color: #906321; font-size: 20rpx; font-weight: 600; }.review-comment text:last-child { margin-top: 6rpx; color: #796b58; font-size: 22rpx; }
</style>
