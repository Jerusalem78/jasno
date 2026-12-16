import { computed, onMounted, ref } from 'vue'
import { api } from '../../../shared/api.js'

export function useTodayProgress() {
  const words = ref([])
  const wordsLoading = ref(true)
  const wordsError = ref('')
  const showTranslation = ref(false)

  const dueWords = computed(() => words.value.filter((item) => item.status !== 'learned'))
  const nextWord = computed(() => dueWords.value[0]?.word || null)
  const learnedWords = computed(() => words.value.filter((item) => item.status === 'learned').length)

  onMounted(async () => {
    try {
      words.value = await api.words()
    } catch (error) {
      wordsError.value = error.message
    }
    wordsLoading.value = false
  })

  async function markWordReviewed(remembered) {
    const currentWord = dueWords.value[0]
    if (!currentWord) return
    try {
      const updated = await api.answerWord(currentWord.word.id, remembered)
      words.value = words.value.map((item) => item.word.id === updated.word.id ? updated : item)
      wordsError.value = ''
      showTranslation.value = false
    } catch (error) {
      wordsError.value = error.message
    }
  }

  return {
    words,
    wordsLoading,
    wordsError,
    showTranslation,
    dueWords,
    nextWord,
    learnedWords,
    markWordReviewed,
  }
}
