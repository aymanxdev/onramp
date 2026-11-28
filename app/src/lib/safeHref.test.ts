import { describe, expect, it } from 'vitest'
import { safeHref } from './safeHref'

describe('safeHref', () => {
  it('passes an https URL through unchanged', () => {
    expect(safeHref('https://support.claude.com/en/articles/1')).toBe('https://support.claude.com/en/articles/1')
  })

  it.each(['javascript:alert(1)', 'JaVaScRiPt:alert(1)', 'data:text/html,<script>1</script>', 'http://claude.com', 'ftp://claude.com', '/relative', 'not a url', ''])(
    'gives no link for %s',
    (value) => {
      expect(safeHref(value)).toBeUndefined()
    },
  )

  it('gives no link for null or undefined', () => {
    expect(safeHref(null)).toBeUndefined()
    expect(safeHref(undefined)).toBeUndefined()
  })
})
