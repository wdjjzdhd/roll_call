<template>
  <view class="page profile-page">
    <view class="profile-card"><view class="large-avatar">{{ auth.user?.real_name?.slice(0,1) }}</view><text>{{ auth.user?.real_name }}</text><text>{{ auth.user?.role === 'teacher' ? '教师' : '学生' }} · {{ auth.user?.class_name }}</text></view>
    <view class="card info-list"><view><text>登录账号</text><text>{{ auth.user?.username }}</text></view><view><text>身份</text><text>{{ auth.user?.role === 'teacher' ? '教师' : '学生' }}</text></view><view><text>所属班级</text><text>{{ auth.user?.class_name }}</text></view></view>
    <button v-if="auth.user?.role === 'student'" class="ghost-btn" @tap="history()">查看全部打卡记录</button>
    <button class="logout-btn" @tap="logout()">退出登录</button>
    <text class="version">知行 · MindStep v0.1.0</text>
  </view>
</template>

<script setup lang="ts">
import { onShow } from '@dcloudio/uni-app'
import { useAuthStore } from '@/stores/auth'
const auth = useAuthStore()
function history() { uni.navigateTo({ url: '/pages/checkin/history' }) }
function logout() { uni.showModal({ title: '退出登录', content: '确定退出当前账号吗？', success: (res) => { if (res.confirm) { auth.logout(); uni.reLaunch({ url: '/pages/login/index' }) } } }) }
onShow(async () => { if (!auth.user && !(await auth.restore())) uni.reLaunch({ url: '/pages/login/index' }) })
</script>

<style scoped>
.profile-page { background: linear-gradient(#941e25 0 330rpx, #f7f4ef 330rpx); }.profile-card { height: 275rpx; display: flex; flex-direction: column; align-items: center; color: white; }.large-avatar { display: grid; place-items: center; width: 116rpx; height: 116rpx; margin-top: 15rpx; border: 6rpx solid rgba(255,255,255,.22); border-radius: 50%; color: #8f1d23; background: #f8e9d5; font-family: serif; font-size: 43rpx; font-weight: 700; }.profile-card > text:nth-child(2) { margin-top: 15rpx; font-size: 31rpx; font-weight: 600; }.profile-card > text:last-child { margin-top: 7rpx; color: rgba(255,255,255,.65); font-size: 21rpx; }.info-list { margin-bottom: 25rpx; padding-block: 5rpx; }.info-list view { display: flex; justify-content: space-between; padding: 26rpx 5rpx; border-bottom: 1rpx solid #eee6de; font-size: 24rpx; }.info-list view:last-child { border-bottom: 0; }.info-list text:first-child { color: #827872; }.info-list text:last-child { color: #403935; font-weight: 500; }.logout-btn { height: 78rpx; margin-top: 20rpx; border: 0; border-radius: 14rpx; color: #a0272c; background: #fbe8e7; font-size: 25rpx; }.version { display: block; margin-top: 55rpx; color: #aaa19a; text-align: center; font-size: 19rpx; }
</style>
