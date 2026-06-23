import { mockRequest } from '@/mock'

const TOKEN_KEY = 'mindstep_mp_token'
const useMock = import.meta.env.DEV && import.meta.env.VITE_USE_MOCK === 'true'

export async function request<T>(options: { url: string; method?: 'GET' | 'POST'; data?: unknown }): Promise<T> {
  if (useMock) return mockRequest<T>(options)
  const token = uni.getStorageSync(TOKEN_KEY)
  return new Promise((resolve, reject) => {
    uni.request({
      url: `${import.meta.env.VITE_API_BASE_URL || '/api'}${options.url}`,
      method: options.method || 'GET',
      data: options.data as object,
      header: token ? { Authorization: `Bearer ${token}` } : {},
      success(response) {
        if (response.statusCode >= 200 && response.statusCode < 300) resolve(response.data as T)
        else {
          if (response.statusCode === 401) uni.removeStorageSync(TOKEN_KEY)
          reject(response.data)
        }
      },
      fail: reject,
    })
  })
}

export function saveToken(token: string) { uni.setStorageSync(TOKEN_KEY, token) }
export function clearToken() { uni.removeStorageSync(TOKEN_KEY) }
export function hasToken() { return Boolean(uni.getStorageSync(TOKEN_KEY)) }
