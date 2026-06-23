import axios from 'axios'

export function errorMessage(error: unknown, fallback = '操作失败，请稍后重试') {
  if (axios.isAxiosError(error)) {
    return error.response?.data?.detail || error.message || fallback
  }
  return error instanceof Error ? error.message : fallback
}
