import { describe, expect, it } from 'vitest'
import { shouldSubmit } from './search'

describe('shouldSubmit', () => {
  it('does not submit Type it from a cold URL with go=1', () => {
    expect(shouldSubmit({ mode: 'type', q: 'hi', go: '1' }, {})).toBe(false)
    expect(shouldSubmit({ mode: 'type', q: 'hi', go: '1' }, undefined)).toBe(false)
    expect(shouldSubmit({ q: 'hi', go: '1' }, { submit: 'yes' })).toBe(false)
  })

  it('submits Type it when the in-app router state says so', () => {
    expect(shouldSubmit({ mode: 'type', q: 'hi', go: '1' }, { submit: true })).toBe(true)
  })

  it('never submits without go=1', () => {
    expect(shouldSubmit({ mode: 'type', q: 'hi' }, { submit: true })).toBe(false)
  })

  it('keeps the deterministic Guide me flow driven by the URL', () => {
    expect(shouldSubmit({ mode: 'guide', go: '1' }, {})).toBe(true)
  })
})
