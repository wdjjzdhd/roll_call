import { http } from './http'
import type { CheckinHistoryResponse, CheckinRule, CheckinType } from '@/types'

export const checkinApi = {
  async list(params: { page: number; page_size: number }) {
    return (await http.get<CheckinHistoryResponse>('/checkins', { params })).data
  },
  async create(payload: { checkin_type: CheckinType; content: string }) {
    return (await http.post<{ message: string; id: number }>('/checkins', payload)).data
  },
  async rules() {
    return (await http.get<CheckinRule[]>('/checkin-rules')).data
  },
}
