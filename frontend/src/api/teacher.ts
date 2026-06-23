import { http } from './http'
import type { CheckinType, ReviewStatus, TeacherCheckinResponse } from '@/types'

export const teacherApi = {
  async list(params: {
    date: string
    checkin_type: CheckinType
    status?: ReviewStatus | ''
    page: number
    page_size: number
  }) {
    return (await http.get<TeacherCheckinResponse>('/teacher/checkins', { params })).data
  },
  async review(checkinId: number, payload: { action: Exclude<ReviewStatus, 'pending'>; comment: string }) {
    return (await http.post(`/teacher/review/${checkinId}`, payload)).data
  },
}
