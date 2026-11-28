/**
 * Catalogue data is trusted but not blindly: every data-driven `href` and `window.open` goes
 * through this. It returns the URL only when it parses with the `https:` scheme, and
 * `undefined` otherwise (`javascript:`, `data:`, `http:`, relative or unparseable values),
 * so callers render plain text instead of a link.
 */
export function safeHref(url: string | null | undefined): string | undefined {
  if (!url) return undefined
  try {
    return new URL(url).protocol === 'https:' ? url : undefined
  } catch {
    return undefined
  }
}
