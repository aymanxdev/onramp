/**
 * The 7-day response cache keyed by a hash of the normalised input text (DEVELOPER_BRIEF
 * section 9 "Cache"). The value is a CachedRoute built by the caller: a verdict, a source and
 * at most a closed-vocabulary intake, never the visitor's text or the model's prompt. The raw
 * text is only folded into the key via sha256. The `v2` prefix retires entries written by
 * older code that did store the text; they expire by their own 7-day TTL.
 */
import type { Env } from './env'
import { sha256Hex } from './hash'

const CACHE_TTL_SECONDS = 60 * 60 * 24 * 7

export async function cacheKeyFor(normalisedText: string): Promise<string> {
  return `cache:v2:${await sha256Hex(normalisedText)}`
}

export async function getCached<T>(env: Env, key: string): Promise<T | null> {
  const raw = await env.ONRAMP_KV.get(key)
  if (!raw) return null
  try {
    return JSON.parse(raw) as T
  } catch {
    return null
  }
}

export async function setCached(env: Env, key: string, value: unknown): Promise<void> {
  await env.ONRAMP_KV.put(key, JSON.stringify(value), { expirationTtl: CACHE_TTL_SECONDS })
}
