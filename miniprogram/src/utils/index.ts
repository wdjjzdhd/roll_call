export function chinaDate(date = new Date()) {
  const value = new Date(date.getTime() + 8 * 60 * 60 * 1000)
  return `${value.getUTCFullYear()}-${String(value.getUTCMonth() + 1).padStart(2, '0')}-${String(value.getUTCDate()).padStart(2, '0')}`
}
export function formatDate(value: string) { const date = new Date(new Date(value).getTime() + 8 * 60 * 60 * 1000); return `${String(date.getUTCMonth() + 1).padStart(2, '0')}-${String(date.getUTCDate()).padStart(2, '0')} ${String(date.getUTCHours()).padStart(2, '0')}:${String(date.getUTCMinutes()).padStart(2, '0')}` }
export function showError(error: unknown, fallback = '操作失败') { const detail = (error as { detail?: string; errMsg?: string })?.detail || (error as { errMsg?: string })?.errMsg || fallback; uni.showToast({ title: detail, icon: 'none' }) }
