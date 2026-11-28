import { describe, expect, it } from 'vitest'
import { render, screen } from '@testing-library/react'
import { PlanNote } from './PlanNote'

describe('PlanNote link', () => {
  it('links an https official URL', () => {
    render(<PlanNote note="Limits change as of 7 September" officialUrl="https://claude.com/pricing" />)
    expect(screen.getByRole('link').getAttribute('href')).toBe('https://claude.com/pricing')
  })

  it.each(['javascript:alert(1)', 'data:text/html,x', 'http://claude.com'])('renders no link for %s', (url) => {
    render(<PlanNote note="Limits change as of 7 September" officialUrl={url} />)
    expect(screen.queryByRole('link')).toBeNull()
  })
})
