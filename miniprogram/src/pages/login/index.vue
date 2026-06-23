<template>
  <view class="login-page">
    <view class="login-hero"><view class="hero-seal">知</view><text class="hero-name">知行 · MindStep</text><text class="hero-line">知于心 · 践于行</text></view>
    <view class="login-card">
      <text class="welcome">欢迎回来</text><text class="muted intro">学生打卡 · 教师审核</text>
      <view class="field"><text class="field-label">账号</text><input v-model="form.username" class="field-input" placeholder="请输入用户名" /></view>
      <view class="field"><text class="field-label">密码</text><input v-model="form.password" class="field-input" password placeholder="请输入密码" @confirm="submit()" /></view>
      <button class="primary-btn" :loading="loading" @tap="submit()">登录</button>
      <view v-if="isMock" class="demo"><text>演示账号</text><view @tap="fill('zhangsan')">学生：zhangsan / 123456</view><view @tap="fill('teacher_wang')">教师：teacher_wang / 123456</view></view>
      <view class="register-link" @tap="goRegister()">还没有账号？<text>立即注册</text></view>
    </view>
    <text class="platform-tip">管理员请使用 MindStep 平台端</text>
  </view>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { useAuthStore } from '@/stores/auth'
import { showError } from '@/utils'

const auth = useAuthStore(), loading = ref(false)
const isMock = import.meta.env.DEV && import.meta.env.VITE_USE_MOCK === 'true'
const form = reactive({ username: isMock ? 'zhangsan' : '', password: isMock ? '123456' : '' })
function home(role: 'student' | 'teacher') { return role === 'student' ? '/pages/student/index' : '/pages/teacher/index' }
function fill(username: string) { form.username = username; form.password = '123456' }
function goRegister() { uni.navigateTo({ url: '/pages/register/index' }) }
async function submit() { if (!form.username || !form.password) return uni.showToast({ title: '请输入账号和密码', icon: 'none' }); loading.value = true; try { const user = await auth.login(form.username, form.password); uni.reLaunch({ url: home(user.role) }) } catch (e) { showError(e, '登录失败') } finally { loading.value = false } }
onLoad(async () => { const user = await auth.restore(); if (user) uni.reLaunch({ url: home(user.role) }) })
</script>

<style scoped>
.login-page { min-height: 100vh; padding: 80rpx 38rpx 40rpx; background: linear-gradient(155deg, #80161c 0, #a4262d 36%, #f7f4ef 36.2%); }.login-hero { height: 330rpx; display: flex; flex-direction: column; align-items: center; color: white; }.hero-seal { display: grid; place-items: center; width: 100rpx; height: 100rpx; border: 2rpx solid rgba(255,255,255,.75); font-family: serif; font-size: 54rpx; font-weight: 700; transform: rotate(-3deg); }.hero-name { margin-top: 24rpx; font-family: serif; font-size: 40rpx; font-weight: 700; }.hero-line { margin-top: 12rpx; color: #e7c98f; font-size: 21rpx; letter-spacing: 8rpx; }.login-card { margin-top: -20rpx; padding: 42rpx 34rpx 34rpx; border-radius: 26rpx; background: #fffdf9; box-shadow: 0 22rpx 55rpx rgba(82, 33, 22, .14); }.welcome, .intro { display: block; }.welcome { font-family: serif; font-size: 40rpx; font-weight: 700; }.intro { margin: 10rpx 0 40rpx; }.demo { margin-top: 28rpx; padding: 20rpx; border: 1rpx dashed #d9c6b5; border-radius: 13rpx; color: #8d292d; background: #fcf7f0; font-size: 22rpx; line-height: 1.9; }.demo text { display: block; color: #897668; font-weight: 600; }.register-link { padding: 31rpx 0 4rpx; color: #8c827b; text-align: center; font-size: 24rpx; }.register-link text { color: #9f1d24; font-weight: 600; }.platform-tip { display: block; margin-top: 34rpx; color: #aaa09a; text-align: center; font-size: 21rpx; }
</style>
