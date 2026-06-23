<template>
  <view class="mini-header">
    <view class="safe-top" />
    <view class="header-row">
      <view class="brand-seal">知</view>
      <view class="header-copy"><text class="header-title">{{ title }}</text><text class="header-sub">{{ subtitle }}</text></view>
      <view v-if="showProfile" class="profile-dot" @tap="goProfile()">{{ initial }}</view>
    </view>
  </view>
</template>

<script setup lang="ts">
withDefaults(defineProps<{ title: string; subtitle?: string; initial?: string; showProfile?: boolean }>(), { subtitle: '知行 · MindStep', initial: '我', showProfile: true })
function goProfile() { uni.navigateTo({ url: '/pages/profile/index' }) }
</script>

<style scoped>
.mini-header { margin: -32rpx -28rpx 30rpx; padding: 0 28rpx 28rpx; color: white; background: linear-gradient(135deg, #7d151b, #a9252c); border-radius: 0 0 32rpx 32rpx; box-shadow: 0 12rpx 28rpx rgba(126, 21, 27, .18); }
.header-row { display: flex; align-items: center; height: 94rpx; }.brand-seal { display: grid; place-items: center; width: 66rpx; height: 66rpx; border: 1rpx solid rgba(255,255,255,.65); font-family: serif; font-size: 35rpx; font-weight: 700; transform: rotate(-3deg); }.header-copy { flex: 1; margin-left: 20rpx; }.header-title, .header-sub { display: block; }.header-title { font-family: serif; font-size: 32rpx; font-weight: 700; }.header-sub { margin-top: 5rpx; color: rgba(255,255,255,.58); font-size: 19rpx; letter-spacing: 2rpx; }.profile-dot { display: grid; place-items: center; width: 62rpx; height: 62rpx; border: 4rpx solid rgba(255,255,255,.25); border-radius: 50%; background: #f8ead6; color: #8e1c22; font-size: 25rpx; font-weight: 700; }
</style>
