<template>
  <view class="page register-page">
    <view class="register-head"><text class="back" @tap="back()">‹</text><view><text>创建账号</text><text>加入知行实践社区</text></view></view>
    <view class="card register-card">
      <view class="role-switch"><view :class="{ active: form.role === 'student' }" @tap="form.role = 'student'">我是学生</view><view :class="{ active: form.role === 'teacher' }" @tap="form.role = 'teacher'">我是教师</view></view>
      <view class="field"><text class="field-label">登录账号</text><input v-model="form.username" class="field-input" placeholder="请输入账号" /></view>
      <view class="field"><text class="field-label">真实姓名</text><input v-model="form.real_name" class="field-input" placeholder="请输入姓名" /></view>
      <view class="field"><text class="field-label">班级</text><input v-model="form.class_name" class="field-input" placeholder="如：计算机2201班" /></view>
      <view class="field"><text class="field-label">密码</text><input v-model="form.password" class="field-input" password placeholder="至少 6 位" /></view>
      <view class="field"><text class="field-label">确认密码</text><input v-model="form.confirm_password" class="field-input" password placeholder="再次输入密码" /></view>
      <button class="primary-btn" :loading="loading" @tap="submit()">注册</button>
    </view>
  </view>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { api } from '@/api'
import { showError } from '@/utils'
import type { UserRole } from '@/types'
const loading = ref(false)
const form = reactive({ username: '', real_name: '', class_name: '', password: '', confirm_password: '', role: 'student' as UserRole })
function back() { uni.navigateBack() }
async function submit() { if (!form.username || !form.real_name || !form.class_name || form.password.length < 6 || form.password !== form.confirm_password) return uni.showToast({ title: '请完整填写并检查密码', icon: 'none' }); loading.value = true; try { await api.register(form); uni.showToast({ title: '注册成功' }); setTimeout(() => uni.navigateBack(), 700) } catch (e) { showError(e) } finally { loading.value = false } }
</script>

<style scoped>
.register-page { background: linear-gradient(#921d24 0 300rpx, #f7f4ef 300rpx); }.register-head { height: 220rpx; display: flex; align-items: center; color: white; }.register-head .back { width: 70rpx; font-size: 60rpx; font-weight: 200; }.register-head view text { display: block; }.register-head view text:first-child { font-family: serif; font-size: 42rpx; font-weight: 700; }.register-head view text:last-child { margin-top: 10rpx; color: rgba(255,255,255,.62); font-size: 23rpx; }.register-card { margin-top: -10rpx; }.role-switch { display: grid; grid-template-columns: 1fr 1fr; gap: 8rpx; margin-bottom: 35rpx; padding: 8rpx; border-radius: 14rpx; background: #f0ebe5; }.role-switch view { padding: 18rpx; border-radius: 10rpx; color: #897f78; text-align: center; font-size: 25rpx; }.role-switch .active { color: #951c23; background: white; box-shadow: 0 5rpx 16rpx rgba(70,40,25,.08); font-weight: 600; }
</style>
