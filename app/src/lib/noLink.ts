/**
 * The pattern for "this text contains no link": no scheme, no `www.`, and no bare domain on
 * a common top-level domain. Shared by the edge functions (catalogue drafts must not carry
 * links) and the app (prompt card values must not carry links), so the two never drift.
 */
export const NO_LINK = /^(?!.*(https?:\/\/|www\.|\b[a-z0-9-]+\.(?:com|org|net|io|dev|ai|co|app)\b)).*$/is
