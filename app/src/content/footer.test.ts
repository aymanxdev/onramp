import { afterEach, describe, expect, it, vi } from 'vitest'
import { reportWrongRouteHref, WRONG_ROUTE_ISSUE_URL } from './footer'

afterEach(() => vi.unstubAllGlobals())

describe('reportWrongRouteHref', () => {
  it('carries only the surface and use case ids', () => {
    expect(reportWrongRouteHref({ surface: 'cowork', usecase: 'tidy-inbox' })).toBe(`${WRONG_ROUTE_ISSUE_URL}&surface=cowork&usecase=tidy-inbox`)
  })

  it('never carries the page URL or typed text', () => {
    const typed = 'my secret plan for acme corp'
    vi.stubGlobal('location', { href: `https://onramp.example/route/${btoa(typed)}?q=${encodeURIComponent(typed)}`, origin: 'https://onramp.example' })
    for (const href of [reportWrongRouteHref(), reportWrongRouteHref({ surface: 'cowork', usecase: 'tidy-inbox' })]) {
      expect(href).not.toContain('secret')
      expect(href).not.toContain(encodeURIComponent(typed))
      expect(href).not.toContain('route=')
      expect(href).not.toContain('onramp.example')
    }
  })
})
