import { z } from 'zod'

/**
 * Shared search-param contract for `/start` (BUILD_CONTRACT 3.5). Guide-me
 * answers and the current step live in the URL so back and share both work.
 */
export const guideAnswersSchema = z.object({
  role: z.string().optional(),
  goal: z.string().optional(),
  input: z.string().optional(),
  output: z.string().optional(),
  comfort: z.string().optional(),
})

export const startSearchSchema = z.object({
  mode: z.enum(['type', 'guide']).optional(),
  step: z.coerce.number().int().min(0).max(4).optional(),
  q: z.string().max(2000).optional(),
  a: guideAnswersSchema.optional(),
  /** Set once Type it is submitted, or Guide me's last step is answered, to enter the Thinking state. */
  /** A hand-written `go=1` parses as the number 1, so both forms are accepted rather than showing an error. */
  go: z
    .union([z.literal('1'), z.literal(1)])
    .transform((): '1' => '1')
    .optional(),
})

export type StartSearch = z.infer<typeof startSearchSchema>

/**
 * Whether `/start` should enter the Thinking state. Guide me is deterministic, so its `go=1`
 * in the URL is enough. Type it sends text to the model, so it needs the in-app marker
 * (`state: { submit: true }`, router history state, never part of the URL): a cold link with
 * `go=1` only pre-fills the box, and the visitor has to press the submit button.
 */
export function shouldSubmit(search: StartSearch, historyState: unknown): boolean {
  if (search.go !== '1') return false
  if (search.mode === 'guide') return true
  return typeof historyState === 'object' && historyState !== null && (historyState as { submit?: unknown }).submit === true
}
