<script setup>
import { onMounted, ref, watch } from 'vue'
import BrandLogo from '../../../shared/ui/BrandLogo.vue'
import { api, getAccessToken } from '../../../shared/api.js'

const props = defineProps({ lessonId: { type: String, required: true } })
const emit = defineEmits(['navigate'])
const lesson = ref(null)
const course = ref(null)
const tasks = ref([])
const lessonWords = ref([])
const progress = ref(null)
const isEnrolled = ref(false)
const loading = ref(true)
const busy = ref(false)
const error = ref('')
const wordError = ref('')

onMounted(loadLesson)
watch(() => props.lessonId, loadLesson)

async function loadLesson() {
  if (!getAccessToken()) {
    emit('navigate', 'login')
    return
  }
  loading.value = true
  error.value = ''
  try {
    lesson.value = await api.lesson(props.lessonId)
    const [courseResult, taskResult, progressResult, enrolledResult, lessonWordsResult] = await Promise.allSettled([
      api.course(lesson.value.course_id),
      api.lessonTasks(props.lessonId),
      api.lessonProgressById(props.lessonId),
      api.myCourses(),
      api.lessonWords(props.lessonId),
    ])
    if (courseResult.status === 'fulfilled') course.value = courseResult.value
    if (taskResult.status === 'fulfilled') tasks.value = taskResult.value.sort((a, b) => a.position - b.position)
    if (progressResult.status === 'fulfilled') progress.value = progressResult.value
    if (enrolledResult.status === 'fulfilled') isEnrolled.value = enrolledResult.value.some((item) => item.id === lesson.value.course_id)
    if (lessonWordsResult.status === 'fulfilled') lessonWords.value = lessonWordsResult.value
    else wordError.value = lessonWordsResult.reason.message
    if (taskResult.status === 'rejected') error.value = taskResult.reason.message
    if (progressResult.status === 'rejected') error.value ||= progressResult.reason.message
  } catch (loadError) {
    error.value = loadError.message
  } finally {
    loading.value = false
  }
}

async function openTasks() {
  busy.value = true
  error.value = ''
  try {
    if (!isEnrolled.value) {
      await api.enrollInCourse(lesson.value.course_id)
      isEnrolled.value = true
    }
    progress.value = await api.startLesson(props.lessonId)
    emit('navigate', `/lessons/${props.lessonId}/tasks`)
  } catch (startError) {
    error.value = startError.message
  } finally {
    busy.value = false
  }
}

function navigateTo(page) { emit('navigate', page) }
</script>

<template>
  <main class="learning-page-shell">
    <header class="learning-page-header">
      <BrandLogo href="/" navigate-to="landing" label="Ясно — на главную" @navigate="navigateTo" />
      <button class="text-button" type="button" @click="navigateTo('today')">Мой кабинет</button>
    </header>

    <div v-if="loading" class="learning-page-state">Загружаем урок…</div>
    <article v-else-if="lesson" class="learning-page-card">
      <a class="learning-back-link" href="/today" @click.prevent="navigateTo('today')">← К моему плану</a>
      <div class="lesson-heading"><img src="/figma/book-open.svg" alt="" /><span>{{ course?.title || 'УРОК' }} · {{ course?.level || '' }}</span></div>
      <span class="eyebrow-pill">Урок {{ lesson.position }}</span>
      <h1>{{ lesson.title }}</h1>
      <p class="learning-page-description">{{ lesson.description }}</p>
      <p v-if="!isEnrolled" class="dashboard-state">Добавьте курс в свой список, чтобы начать урок и сохранять результаты.</p>

      <div class="lesson-detail-stats">
        <div><strong>{{ tasks.length }}</strong><span>заданий</span></div>
        <div><strong>{{ progress?.status === 'completed' ? 'Готово' : progress?.status === 'in_progress' ? 'В процессе' : 'Не начат' }}</strong><span>статус урока</span></div>
      </div>

      <section class="lesson-vocabulary">
        <h2>Слова из урока</h2>
        <p v-if="wordError" class="dashboard-state error" role="status">{{ wordError }}</p>
        <p v-else-if="!lessonWords.length" class="dashboard-state">К этому уроку пока не привязаны слова.</p>
        <div v-else class="lesson-vocabulary-list">
          <div v-for="entry in lessonWords" :key="entry.word.id" class="lesson-vocabulary-row">
            <span><strong>{{ entry.word.word }}</strong><small>{{ entry.word.translation }}</small></span>
          </div>
        </div>
        <a class="word-catalog-page-link" href="/words" @click.prevent="navigateTo('/words')">Открыть каталог и добавить слова →</a>
      </section>

      <p v-if="error" class="dashboard-state error" role="status">{{ error }}</p>
      <a class="button button-primary lesson-tasks-link" :href="`/lessons/${lesson.id}/tasks`" @click.prevent="openTasks">
        {{ busy ? 'Открываем задания…' : isEnrolled ? 'Перейти к заданиям' : 'Добавить курс и начать урок' }} <img src="/figma/arrow-right.svg" alt="" />
      </a>
    </article>
    <p v-else class="learning-page-state error" role="status">{{ error || 'Урок не найден.' }}</p>
  </main>
</template>
