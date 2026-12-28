let pendingSection = null

export function requestDashboardSection(sectionId) {
  pendingSection = sectionId
}

export function takeDashboardSection() {
  const section = pendingSection
  pendingSection = null
  return section
}
