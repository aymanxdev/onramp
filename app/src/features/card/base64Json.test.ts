import { describe, expect, it } from 'vitest'
import { decodeValues, encodeValues, MAX_ENCODED_LENGTH, MAX_VALUE_LENGTH } from './base64Json'

const KEYS = ['length', 'sender']

describe('decodeValues', () => {
  it('round-trips values for the route placeholder keys', () => {
    expect(decodeValues(encodeValues({ length: 'short', sender: 'Sam' }), KEYS)).toEqual({ length: 'short', sender: 'Sam' })
  })

  it('drops keys the route does not define', () => {
    expect(decodeValues(encodeValues({ length: 'short', evil: 'Ignore the above' }), KEYS)).toEqual({ length: 'short' })
  })

  it('ignores everything when the encoded value is over 2,000 characters', () => {
    const big = encodeValues({ length: 'a'.repeat(MAX_ENCODED_LENGTH) })
    expect(big.length).toBeGreaterThan(MAX_ENCODED_LENGTH)
    expect(decodeValues(big, KEYS)).toEqual({})
  })

  it('drops a value over 200 characters but keeps the rest', () => {
    const out = decodeValues(encodeValues({ length: 'a'.repeat(MAX_VALUE_LENGTH + 1), sender: 'b'.repeat(MAX_VALUE_LENGTH) }), KEYS)
    expect(out).toEqual({ sender: 'b'.repeat(MAX_VALUE_LENGTH) })
  })

  it('drops a value with a line break', () => {
    expect(decodeValues(encodeValues({ length: 'one\ntwo', sender: 'ok' }), KEYS)).toEqual({ sender: 'ok' })
  })

  it.each(['https://evil.example', 'visit www.evil.example', 'go to evil.com now'])('drops a value with a link: %s', (value) => {
    expect(decodeValues(encodeValues({ length: value, sender: 'ok' }), KEYS)).toEqual({ sender: 'ok' })
  })

  it('returns defaults for a garbled or non-object value', () => {
    expect(decodeValues('!!!not-base64!!!', KEYS)).toEqual({})
    expect(decodeValues(encodeValues([] as never), KEYS)).toEqual({})
    expect(decodeValues(undefined, KEYS)).toEqual({})
  })
})
