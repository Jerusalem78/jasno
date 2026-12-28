export const REPETITION_CORRECT_ANSWERS = 6

export function repetitionsLeft(item) {
  if (!item) return 0
  if (item.status === 'learned') return 0
  if (item.status === 'unknown') return REPETITION_CORRECT_ANSWERS + 2
  if (item.status === 'learning') return REPETITION_CORRECT_ANSWERS + 1
  return Math.max(0, REPETITION_CORRECT_ANSWERS - (item.correct_streak || 0))
}

export function formatWordAddedDate(value) {
  if (!value) return ''
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return ''
  return date.toLocaleDateString('ru-RU', { day: 'numeric', month: 'long', year: 'numeric' })
}
