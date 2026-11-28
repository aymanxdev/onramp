import { createFileRoute, useLocation } from '@tanstack/react-router'
import { IntakeScreen } from '@/features/intake/IntakeScreen'
import { Thinking } from '@/features/intake/Thinking'
import { shouldSubmit, startSearchSchema } from '@/features/intake/search'

export const Route = createFileRoute('/start')({
  validateSearch: startSearchSchema,
  component: StartRoute,
})

function StartRoute() {
  const search = Route.useSearch()
  const historyState = useLocation({ select: (location) => location.state })

  if (shouldSubmit(search, historyState)) {
    return <Thinking search={search} />
  }

  return <IntakeScreen search={search} />
}
