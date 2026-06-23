import { ref } from 'vue'
import { defineStore } from 'pinia'
import { api } from '@/api'
import { clearToken, hasToken, saveToken } from '@/api/request'
import type { User } from '@/types'

export const useAuthStore = defineStore('auth', () => {
  const user = ref<User | null>(null)
  async function login(username: string, password: string) { const result = await api.login({ username, password }); saveToken(result.access_token); user.value = result.user; return result.user }
  async function restore() { if (!hasToken()) return null; try { user.value = await api.me(); return user.value } catch { logout(); return null } }
  function logout() { clearToken(); user.value = null }
  return { user, login, restore, logout }
})
