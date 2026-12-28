<script setup>
import { computed, onMounted, ref } from 'vue'
import BrandLogo from '../../../shared/ui/BrandLogo.vue'
import { api, getAccessToken } from '../../../shared/api.js'
import { formatWordAddedDate, repetitionsLeft } from '../../../entities/learning/model/word-progress.js'

const emit = defineEmits(['navigate'])
const words = ref([])
const loading = ref(true)
const error = ref('')
const removing = ref(new Set())
const learnedCount = computed(() => words.value.filter((item) => item.status === 'learned').length)
const pendingCount = computed(() => words.value.filter((item) => item.status !== 'learned').length)
const totalReviews = computed(() => words.value.reduce((sum, item) => sum + (item.review_count || 0), 0))

onMounted(loadWords)

async function loadWords() {
  if (!getAccessToken()) {
    emit('navigate', 'login')
    return
  }
  loading.value = true
  try {
    words.value = await api.words()
  } catch (requestError) {
    error.value = requestError.message
  } finally {
    loading.value = false
  }
}

async function removeWord(wordId) {
  removing.value = new Set([...removing.value, wordId])
  error.value = ''
  try {
    await api.removeWord(wordId)
    words.value = words.value.filter((item) => item.word.id !== wordId)
  } catch (requestError) {
    error.value = requestError.message
  } finally {
    const next = new Set(removing.value)
    next.delete(wordId)
    removing.value = next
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
        <a href="/words" @click.prevent="navigateTo('/words')">Каталог слов</a>
      </nav>
    </header>
    <article class="learning-page-card word-page-card">
      <a class="learning-back-link" href="/today" @click.prevent="navigateTo('today')">← К сегодняшнему повторению</a>
      <div class="lesson-heading"><img src="/figma/repeat-vocab.svg" alt="" /><span>ЛИЧНЫЙ СЛОВАРЬ</span></div>
      <h1>Мои слова</h1>
      <div class="my-words-summary">
        <div><strong>{{ totalReviews }}</strong><span>повторов всего</span></div>
        <div><strong>{{ pendingCount }}</strong><span>слов нужно повторить</span></div>
        <div><strong>{{ learnedCount }}</strong><span>слов освоено</span></div>
      </div>
      <p class="learning-page-description">Повторяйте слова на странице «Сегодня». Здесь можно отслеживать прогресс и удалять слова из списка.</p>
      <p v-if="error" class="dashboard-state error" role="status">{{ error }}</p>
      <p v-if="loading" class="learning-page-state">Загружаем ваши слова…</p>
      <div v-else-if="words.length" class="word-page-list">
        <article v-for="item in words" :key="item.word.id" class="word-page-row">
          <div class="word-page-main">
            <strong>{{ item.word.word }}</strong>
            <span v-if="item.word.transcription" class="word-transcription">{{ item.word.transcription }}</span>
            <span>{{ item.word.translation }}</span>
            <small>Повторено: {{ item.review_count || 0 }} раз</small>
            <small>{{ item.status === 'learned' ? 'Освоено · повторять больше не нужно' : `Осталось повторить: ${repetitionsLeft(item)} раз` }}</small>
            <small v-if="formatWordAddedDate(item.created_at)">Добавлено: {{ formatWordAddedDate(item.created_at) }}</small>
          </div>
          <button class="word-remove-button" type="button" :disabled="removing.has(item.word.id)" @click="removeWord(item.word.id)">{{ removing.has(item.word.id) ? 'Удаляем…' : 'Сбросить прогресс' }}</button>
        </article>
      </div>
      <div v-else-if="!loading" class="word-empty-state">
        <p>Пока нет сохранённых слов.</p>
        <a class="button button-primary" href="/words" @click.prevent="navigateTo('/words')">Открыть каталог</a>
      </div>
    </article>
  </main>
</template>
