import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import { FeaturePlans } from './FeaturePlans'

const URL_OK = 'https://support.claude.com/example'

describe('FeaturePlans', () => {
  it('lists plan names when there are some', () => {
    render(<p><FeaturePlans planNames={['Pro', 'Max']} verifiedOn="2026-09-04" officialUrl={URL_OK} /></p>)
    expect(screen.getByText(/Plans: Pro, Max as of/)).toBeTruthy()
    expect(screen.queryByText('Check plans on the official page')).toBeNull()
  })

  it('links to the official page when there are no plans', () => {
    render(<p><FeaturePlans planNames={[]} verifiedOn="2026-09-04" officialUrl={URL_OK} /></p>)
    expect(screen.getByRole('link', { name: 'Check plans on the official page' }).getAttribute('href')).toBe(URL_OK)
    expect(screen.queryByText(/Plans:/)).toBeNull()
  })

  it('shows plain text when the official url is not https', () => {
    render(<p><FeaturePlans planNames={[]} verifiedOn="2026-09-04" officialUrl="javascript:alert(1)" /></p>)
    expect(screen.getByText('Check plans on the official page')).toBeTruthy()
    expect(screen.queryByRole('link')).toBeNull()
  })
})
