/**
 * The plans line for a feature. Plans are only shown when the owner has confirmed them;
 * a feature with none sends the visitor to the official page instead (spec
 * publish-drafts-without-plans).
 */
import { radar as radarContent } from '@/content/radar'
import { safeHref } from '@/lib/safeHref'
import { formatFullDate } from './logic'

export type FeaturePlansProps = {
  /** Plan names already resolved by the caller, who holds the catalogue. */
  planNames: string[]
  verifiedOn: string
  officialUrl: string
}

export function FeaturePlans({ planNames, verifiedOn, officialUrl }: FeaturePlansProps) {
  if (planNames.length > 0) {
    return (
      <>
        Plans: {planNames.join(', ')} as of {formatFullDate(verifiedOn)}.
      </>
    )
  }
  const href = safeHref(officialUrl)
  return href ? (
    <a href={href}>{radarContent.card.checkPlans}</a>
  ) : (
    <>{radarContent.card.checkPlans}</>
  )
}

