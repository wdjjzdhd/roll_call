<template>
  <main class="auth-page">
    <section class="auth-story">
      <div class="story-pattern" />
      <div class="story-content">
        <span class="story-kicker">知于心 · 践于行</span>
        <h1>让每一次实践<br />都有迹可循</h1>
        <p>面向高校思政实践场景的一体化管理平台，聚合学生打卡、教师审核与数据洞察。</p>
        <div class="story-quote"><span>“</span>纸上得来终觉浅，绝知此事要躬行。</div>
      </div>
    </section>
    <section class="auth-panel">
      <div class="auth-card">
        <div class="mobile-brand"><span>知</span> 知行 · MindStep</div>
        <span class="eyebrow">ADMINISTRATIVE PLATFORM</span>
        <h2>欢迎回来</h2>
        <p class="muted">请使用管理员账号登录平台</p>
        <el-form ref="formRef" :model="form" :rules="rules" label-position="top" @submit.prevent="submit">
          <el-form-item label="账号" prop="username">
            <el-input v-model.trim="form.username" size="large" placeholder="请输入管理员账号" autocomplete="username" />
          </el-form-item>
          <el-form-item label="密码" prop="password">
            <el-input v-model="form.password" size="large" type="password" show-password placeholder="请输入密码" autocomplete="current-password" @keyup.enter="submit" />
          </el-form-item>
          <el-button class="primary-action" type="primary" size="large" :loading="loading" native-type="submit" @click="submit">登录管理平台</el-button>
        </el-form>
        <div v-if="isMock" class="demo-box">
          <strong>演示账号</strong>
          <button @click="fill('super_admin')">超级管理员 super_admin / 123456</button>
          <button @click="fill('admin')">普通管理员 admin / 123456</button>
        </div>
        <p class="auth-hint">学生与教师请前往微信小程序使用</p>
      </div>
    </section>
  </main>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import type { FormInstance, FormRules } from 'element-plus'
import { ElMessage } from 'element-plus'
import { useAuthStore } from '@/stores/auth'
import { errorMessage } from '@/utils/error'

const router = useRouter()
const route = useRoute()
const auth = useAuthStore()
const formRef = ref<FormInstance>()
const loading = ref(false)
const isMock = import.meta.env.DEV && import.meta.env.VITE_USE_MOCK === 'true'
const form = reactive({ username: isMock ? 'super_admin' : '', password: isMock ? '123456' : '' })
const rules: FormRules = {
  username: [{ required: true, message: '请输入账号', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
}

function fill(username: string) {
  form.username = username
  form.password = '123456'
}

async function submit() {
  if (!(await formRef.value?.validate().catch(() => false)) || loading.value) return
  loading.value = true
  try {
    await auth.login(form.username, form.password)
    ElMessage.success('登录成功')
    await router.replace(String(route.query.redirect || '/dashboard'))
  } catch (error) {
    ElMessage.error(errorMessage(error, '登录失败'))
  } finally {
    loading.value = false
  }
}
</script>
