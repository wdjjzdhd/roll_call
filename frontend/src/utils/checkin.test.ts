import { describe, expect, it } from 'vitest'
import { isRuleOpen } from './checkin'
import type { CheckinRule } from '@/types'

const rule: CheckinRule = {
  checkin_type: 'dorm',
  enabled: true,
  start_time: '18:00',
  end_time: '23:00',
  updated_at: new Date().toISOString(),
}

describe('isRuleOpen', () => {
  it('accepts both edges of a configured window', () => {
    expect(isRuleOpen(rule, new Date('2026-06-23T10:00:00.000Z'))).toBe(true)
    expect(isRuleOpen(rule, new Date('2026-06-23T15:00:00.000Z'))).toBe(true)
  })

  it('rejects disabled rules', () => {
    expect(isRuleOpen({ ...rule, enabled: false }, new Date('2026-06-23T12:00:00.000Z'))).toBe(false)
  })
})
