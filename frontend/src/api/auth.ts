import { http } from './http'
import type { LoginResponse, RegisterPayload, User } from '@/types'

export const authApi = {
  async login(payload: { username: string; password: string }) {
    return (await http.post<LoginResponse>('/login', payload)).data
  },
  async register(payload: RegisterPayload) {
    return (await http.post<User>('/register', payload)).data
  },
  async me() {
    return (await http.get<User>('/me')).data
  },
}
