<script setup>
import { computed, onMounted, ref } from 'vue'
import BrandLogo from '../../../shared/ui/BrandLogo.vue'
import { api, getAccessToken } from '../../../shared/api.js'
import { formatWordAddedDate, repetitionsLeft } from '../../../entities/learning/model/word-progress.js'

const emit = defineEmits(['navigate'])
const catalog = ref([])
const savedWords = ref({})
const search = ref('')
const loading = ref(true)
const error = ref('')
const adding = ref(new Set())
const resetting = ref(new Set())
const filteredWords = computed(() => {
  const query = search.value.trim().toLocaleLowerCase()
  if (!query) return catalog.value
  return catalog.value.filter((word) => `${word.word} ${word.translation}`.toLocaleLowerCase().includes(query))
})

onMounted(loadWords)

async function loadWords() {
  if (!getAccessToken()) {
    emit('navigate', 'login')
    return
  }
  loading.value = true
  error.value = ''
  const [catalogResult, savedResult] = await Promise.allSettled([api.wordCatalog(), api.words()])
  if (catalogResult.status === 'fulfilled') catalog.value = catalogResult.value
  else error.value = catalogResult.reason.message
  if (savedResult.status === 'fulfilled') {
    savedWords.value = Object.fromEntries(savedResult.value.map((item) => [item.word.id, item]))
  } else error.value ||= savedResult.reason.message
  loading.value = false
}

async function addWord(word) {
  adding.value = new Set([...adding.value, word.id])
  error.value = ''
  try {
    const saved = await api.saveWord(word.id)
    savedWords.value = { ...savedWords.value, [word.id]: saved }
  } catch (requestError) {
    error.value = requestError.message
  } finally {
    const next = new Set(adding.value)
    next.delete(word.id)
    adding.value = next
  }
}

async function resetProgress(word) {
  resetting.value = new Set([...resetting.value, word.id])
  error.value = ''
  try {
    await api.removeWord(word.id)
    const next = { ...savedWords.value }
    delete next[word.id]
    savedWords.value = next
  } catch (requestError) {
    error.value = requestError.message
  } finally {
    const next = new Set(resetting.value)
    next.delete(word.id)
    resetting.value = next
  }
}

function navigateTo(page) { emit('navigate', page) }
</script>

<template>
  <main class="learning-page-shell">
    <header class="learning-page-header">
      <BrandLogo href="/" navigate-to="landing" label="Ясно — на главную" @navigate="navigateTo" />
      <nav class="word-page-nav">
        <a href="/today" @click.prevent="navigateTo('today')">Повторение</a>
        <a href="/my-words" @click.prevent="navigateTo('/my-words')">Мои слова</a>
      </nav>
    </header>
    <article class="learning-page-card word-page-card">
      <a class="learning-back-link" href="/today" @click.prevent="navigateTo('today')">← К сегодняшнему повторению</a>
      <div class="lesson-heading"><img src="/figma/book-open.svg" alt="" /><span>ВАШ СЛОВАРНЫЙ ЗАПАС</span></div>
      <h1>Каталог слов</h1>
      <p class="learning-page-description">Выберите слова, которые хотите добавить в свой профиль. Они появятся в вашем списке для повторения.</p>
      <label class="word-search-label" for="word-search">Поиск по словам и переводу</label>
      <input id="word-search" v-model="search" class="word-search-input" type="search" placeholder="Например, hello или привет" />
      <p v-if="error" class="dashboard-state error" role="status">{{ error }}</p>
      <p v-if="loading" class="learning-page-state">Загружаем каталог…</p>
      <p v-else-if="!filteredWords.length" class="learning-page-state">{{ catalog.length ? 'По вашему запросу ничего не найдено.' : 'В каталоге пока нет слов.' }}</p>
      <div v-else class="word-page-list">
        <article v-for="word in filteredWords" :key="word.id" class="word-page-row">
          <div class="word-page-main">
            <strong>{{ word.word }}</strong>
            <span v-if="word.transcription" class="word-transcription">{{ word.transcription }}</span>
            <span>{{ word.translation }}</span>
            <small v-if="word.example">{{ word.example }}<template v-if="word.example_translation"> — {{ word.example_translation }}</template></small>
          </div>
          <div v-if="savedWords[word.id]" class="saved-word-progress">
            <small v-if="savedWords[word.id].status === 'learned'">Освоено · повторять больше не нужно</small>
            <small v-else>Осталось повторить: {{ repetitionsLeft(savedWords[word.id]) }} раз</small>
            <small v-if="formatWordAddedDate(savedWords[word.id].created_at)">Добавлено: {{ formatWordAddedDate(savedWords[word.id].created_at) }}</small>
            <button class="word-reset-button" type="button" :disabled="resetting.has(word.id)" @click="resetProgress(word)">{{ resetting.has(word.id) ? 'Сбрасываем…' : 'Сбросить прогресс' }}</button>
          </div>
          <button v-else class="word-catalog-add" type="button" :disabled="adding.has(word.id)" @click="addWord(word)">{{ adding.has(word.id) ? 'Добавляем…' : 'Добавить себе' }}</button>
        </article>
      </div>
    </article>
  </main>
</template>
