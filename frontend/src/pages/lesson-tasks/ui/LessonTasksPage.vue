<script setup>
import { onMounted, reactive, ref, watch } from 'vue'
import BrandLogo from '../../../shared/ui/BrandLogo.vue'
import { api, getAccessToken } from '../../../shared/api.js'

const props = defineProps({ lessonId: { type: String, required: true } })
const emit = defineEmits(['navigate'])
const lesson = ref(null)
const tasks = ref([])
const attemptsByTask = ref({})
const lessonProgress = ref(null)
const isEnrolled = ref(false)
const answers = reactive({})
const busyTasks = reactive({})
const notices = reactive({})
const loading = ref(true)
const error = ref('')

onMounted(loadTasks)
watch(() => props.lessonId, loadTasks)

async function loadTasks() {
  if (!getAccessToken()) {
    emit('navigate', 'login')
    return
  }
  loading.value = true
  error.value = ''
  try {
    const [lessonResult, taskResult, progressResult, enrolledResult] = await Promise.all([
      api.lesson(props.lessonId),
      api.lessonTasks(props.lessonId),
      api.lessonProgressById(props.lessonId),
      api.myCourses(),
    ])
    lesson.value = lessonResult
    tasks.value = taskResult.sort((a, b) => a.position - b.position)
    lessonProgress.value = progressResult
    isEnrolled.value = enrolledResult.some((course) => course.id === lesson.value.course_id)
    const attemptEntries = await Promise.allSettled(tasks.value.map(async (task) => [task.id, await api.taskAttempts(task.id)]))
    attemptsByTask.value = Object.fromEntries(attemptEntries
      .filter((entry) => entry.status === 'fulfilled')
      .map((entry) => entry.value))
    if (attemptEntries.some((entry) => entry.status === 'rejected')) error.value = 'Не удалось загрузить часть ваших ответов.'
  } catch (loadError) {
    error.value = loadError.message
  } finally {
    loading.value = false
  }
}

function answerOptions(task) {
  return Array.isArray(task.content?.options) ? task.content.options : []
}

function optionValue(option) {
  if (option && typeof option === 'object') return option.value ?? option.id ?? option.text ?? JSON.stringify(option)
  return option
}

function optionLabel(option) {
  if (option && typeof option === 'object') return option.label ?? option.text ?? option.value ?? option.id ?? ''
  return option
}

function answerKey(task) {
  return task.content?.answer_key || task.content?.answerKey || 'answer'
}

function latestAttempt(taskId) {
  return [...(attemptsByTask.value[taskId] || [])].sort((a, b) => new Date(b.created_at) - new Date(a.created_at))[0] || null
}

function taskTypeLabel(type) {
  return ({ translation: 'Перевод', multiple_choice: 'Выбор ответа', listening: 'Аудирование', fill_gap: 'Заполнить пропуск' })[type] || type
}

async function submitAnswer(task) {
  const answer = answers[task.id]
  if (answer === undefined || answer === null || String(answer).trim() === '') {
    notices[task.id] = 'Введите или выберите ответ.'
    return
  }
  busyTasks[task.id] = true
  notices[task.id] = ''
  try {
    const attempt = await api.submitTask(task.id, { [answerKey(task)]: answer })
    attemptsByTask.value = {
      ...attemptsByTask.value,
      [task.id]: [attempt, ...(attemptsByTask.value[task.id] || [])],
    }
    notices[task.id] = attempt.is_correct ? 'Верно! Ответ сохранён.' : 'Ответ пока неверный. Попробуйте ещё раз.'
    lessonProgress.value = await api.lessonProgressById(props.lessonId)
  } catch (submitError) {
    notices[task.id] = submitError.message
  } finally {
    busyTasks[task.id] = false
  }
}

function navigateTo(page) { emit('navigate', page) }
function navigateToLesson() { navigateTo(`/lessons/${props.lessonId}`) }
</script>

<template>
  <main class="learning-page-shell">
    <header class="learning-page-header">
      <BrandLogo href="/" navigate-to="landing" label="Ясно — на главную" @navigate="navigateTo" />
      <button class="text-button" type="button" @click="navigateTo('today')">Мой кабинет</button>
    </header>

    <div v-if="loading" class="learning-page-state">Загружаем задания…</div>
    <template v-else-if="lesson">
      <a class="learning-back-link" :href="`/lessons/${lesson.id}`" @click.prevent="navigateToLesson">← К уроку</a>
      <section class="learning-page-card tasks-page-card">
        <div class="lesson-heading"><img src="/figma/list-checks.svg" alt="" /><span>УРОК {{ lesson.position }} · {{ lessonProgress?.status === 'completed' ? 'ЗАВЕРШЁН' : lessonProgress?.status === 'in_progress' ? 'В ПРОЦЕССЕ' : 'НЕ НАЧАТ' }}</span></div>
        <h1>{{ lesson.title }}</h1>
        <p class="learning-page-description">{{ lesson.description }}</p>
        <p v-if="error" class="dashboard-state error" role="status">{{ error }}</p>
        <p v-if="!isEnrolled" class="dashboard-state">Сначала добавьте курс на странице урока, чтобы открыть задания.</p>
        <p v-if="!tasks.length" class="dashboard-state">В этом уроке пока нет заданий.</p>

        <div v-if="isEnrolled" class="real-task-list">
          <article v-for="(task, index) in tasks" :key="task.id" class="real-task">
            <div class="real-task-heading">
              <span class="eyebrow-pill">Задание {{ index + 1 }} · {{ taskTypeLabel(task.type) }}</span>
              <span v-if="(attemptsByTask[task.id] || []).some((attempt) => attempt.is_correct)" class="task-result correct">Выполнено</span>
            </div>
            <h2>{{ task.question }}</h2>
            <p v-if="task.content?.instructions || task.content?.text || task.content?.prompt" class="real-task-prompt">
              {{ task.content.instructions || task.content.text || task.content.prompt }}
            </p>
            <audio v-if="task.type === 'listening' && (task.content?.audio_url || task.content?.audioUrl)" controls :src="task.content.audio_url || task.content.audioUrl"></audio>

            <form class="real-task-form" @submit.prevent="submitAnswer(task)">
              <fieldset v-if="answerOptions(task).length" class="task-options">
                <legend>Выберите ответ</legend>
                <label v-for="(option, optionIndex) in answerOptions(task)" :key="`${task.id}-${optionIndex}`">
                  <input v-model="answers[task.id]" type="radio" :name="`task-${task.id}`" :value="optionValue(option)" />
                  <span>{{ optionLabel(option) }}</span>
                </label>
              </fieldset>
              <input v-else v-model.trim="answers[task.id]" class="task-answer-input" type="text" autocomplete="off" placeholder="Ваш ответ" />
              <button class="word-action" type="submit" :disabled="busyTasks[task.id] || (attemptsByTask[task.id] || []).some((attempt) => attempt.is_correct)">
                {{ busyTasks[task.id] ? 'Проверяем…' : 'Проверить ответ' }}
              </button>
              <small v-if="notices[task.id]" class="task-result" :class="{ correct: latestAttempt(task.id)?.is_correct }" role="status">{{ notices[task.id] }}</small>
            </form>
          </article>
        </div>
      </section>
    </template>
    <p v-else class="learning-page-state error" role="status">{{ error || 'Урок не найден.' }}</p>
  </main>
</template>
