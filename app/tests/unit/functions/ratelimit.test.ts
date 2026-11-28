// @vitest-environment node
import { describe, expect, it } from 'vitest'
import { dailyIpHash, getClientIp } from '../../../../functions/lib/ratelimit'

const req = (headers: Record<string, string>) => new Request('https://onramp.example/api/route', { headers })

describe('getClientIp', () => {
  it('uses an IPv4 address whole', () => {
    expect(getClientIp(req({ 'cf-connecting-ip': '203.0.113.9' }))).toBe('203.0.113.9')
  })

  it('shares one key across addresses in the same IPv6 /64', () => {
    const a = getClientIp(req({ 'cf-connecting-ip': '2001:db8:1:2:aaaa:bbbb:cccc:dddd' }))
    const b = getClientIp(req({ 'cf-connecting-ip': '2001:0db8:0001:0002::1' }))
    const c = getClientIp(req({ 'cf-connecting-ip': '2001:db8:1:2:ffff:ffff:ffff:ffff' }))
    expect(a).not.toBeNull()
    expect(a).toBe(b)
    expect(a).toBe(c)
  })

  it('separates different /64 networks', () => {
    const a = getClientIp(req({ 'cf-connecting-ip': '2001:db8:1:2::1' }))
    const b = getClientIp(req({ 'cf-connecting-ip': '2001:db8:1:3::1' }))
    expect(a).not.toBe(b)
  })

  it('handles compressed prefixes and IPv4-mapped addresses', () => {
    expect(getClientIp(req({ 'cf-connecting-ip': '::1' }))).toBe('0:0:0:0::/64')
    expect(getClientIp(req({ 'cf-connecting-ip': '::ffff:198.51.100.4' }))).toBe('198.51.100.4')
  })

  it('ignores x-forwarded-for entirely', () => {
    expect(getClientIp(req({ 'x-forwarded-for': '198.51.100.7' }))).toBeNull()
    expect(getClientIp(req({ 'cf-connecting-ip': '203.0.113.9', 'x-forwarded-for': '198.51.100.7' }))).toBe('203.0.113.9')
  })

  it('returns null for a missing, blank or malformed address', () => {
    expect(getClientIp(req({}))).toBeNull()
    expect(getClientIp(req({ 'cf-connecting-ip': '  ' }))).toBeNull()
    expect(getClientIp(req({ 'cf-connecting-ip': 'zz::gg' }))).toBeNull()
  })
})

describe('dailyIpHash', () => {
  it('is stable for the same key and day', async () => {
    const env = { IP_HASH_SALT_SEED: 'seed' } as never
    const day = new Date('2026-11-28T10:00:00Z')
    expect(await dailyIpHash(env, '203.0.113.9', day)).toBe(await dailyIpHash(env, '203.0.113.9', day))
  })
})
