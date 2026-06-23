import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import { authApi } from '@/api/auth'
import { TOKEN_KEY } from '@/api/http'
import type { User } from '@/types'

export const useAuthStore = defineStore('auth', () => {
  const user = ref<User | null>(null)
  const initialized = ref(false)
  const token = ref(localStorage.getItem(TOKEN_KEY))
  const isAuthenticated = computed(() => Boolean(token.value && user.value))

  async function login(username: string, password: string) {
    const result = await authApi.login({ username, password })
    if (!['admin', 'super_admin'].includes(result.user.role)) {
      throw new Error('学生和教师请使用微信小程序登录')
    }
    localStorage.setItem(TOKEN_KEY, result.access_token)
    token.value = result.access_token
    user.value = result.user
    return result.user
  }

  async function bootstrap() {
    if (initialized.value) return
    if (token.value) {
      try {
        user.value = await authApi.me()
      } catch {
        logout()
      }
    }
    initialized.value = true
  }

  function logout() {
    localStorage.removeItem(TOKEN_KEY)
    token.value = null
    user.value = null
  }

  return { user, initialized, isAuthenticated, login, bootstrap, logout }
})
