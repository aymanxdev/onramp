/**
 * Footer copy (design lines 270 to 274 and 1188 to 1195, DEVELOPER_BRIEF section 1 rule 7 and
 * section 14). `DISCLAIMER` is exported on its own so the brand-guard grep for
 * "not affiliated with, endorsed by, or sponsored by Anthropic" finds it under `app/src/content`.
 */
export const DISCLAIMER =
  'Onramp is an independent project. It is not affiliated with, endorsed by, or sponsored by Anthropic. Claude and Anthropic are trademarks of Anthropic, PBC.'

export const footer = {
  madeWith: 'Made with',
  forClaudeInLondon: 'for Claude in London.',
  disclaimer: DISCLAIMER,
} as const

export type FooterLink = { label: string; href: string; external?: boolean }

export const WRONG_ROUTE_ISSUE_URL = 'https://github.com/aymanxdev/onramp/issues/new?template=wrong-route.yml'

/**
 * The link row. "Report a wrong route" is a GitHub issue template; the Route
 * screen adds the surface and use case ids via `reportWrongRouteHref`; the Footer uses the bare template.
 */
export const footerLinks: readonly FooterLink[] = [
  { label: 'About', href: '/about' },
  { label: 'How routes are built', href: '/how-it-works' },
  { label: 'Report a wrong route', href: WRONG_ROUTE_ISSUE_URL, external: true },
  { label: 'Privacy', href: '/privacy' },
  { label: 'GitHub', href: 'https://github.com/aymanxdev/onramp', external: true },
] as const

/**
 * The "Report a wrong route" GitHub issue template. When the route's surface and use case
 * ids are known they are added as `surface` and `usecase`. Nothing else is ever added: not
 * the page URL, which for Type it can encode what the visitor typed.
 */
export function reportWrongRouteHref(ids?: { surface: string; usecase: string }): string {
  if (!ids) return WRONG_ROUTE_ISSUE_URL
  return `${WRONG_ROUTE_ISSUE_URL}&surface=${encodeURIComponent(ids.surface)}&usecase=${encodeURIComponent(ids.usecase)}`
}
