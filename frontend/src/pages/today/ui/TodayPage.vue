<script setup>
import { computed, nextTick, onMounted, ref, watch } from 'vue'
import { useTodayProgress } from '../../../features/today-progress/model/useTodayProgress.js'
import { api, clearAccessToken, getAccessToken } from '../../../shared/api.js'
import { takeDashboardSection } from '../../../shared/dashboard-section.js'
import DashboardNavigation from '../../../widgets/dashboard-navigation/ui/DashboardNavigation.vue'

const emit = defineEmits(['navigate'])
const activeDashboardSection = ref('today')
const { words, wordsLoading, wordsError, showTranslation, dueWords, nextWord, learnedWords, markWordReviewed } = useTodayProgress()

const profile = ref(null)
const catalogCourses = ref([])
const myCourses = ref([])
const lessons = ref([])
const lessonProgress = ref([])
const selectedCourseId = ref(null)
const activeLesson = ref(null)
const courseTasks = ref([])
const attemptsByTask = ref({})
const dashboardLoading = ref(true)
const courseLoading = ref(false)
const enrollBusy = ref(false)
const dashboardError = ref('')
const courseError = ref('')
const lessonNotice = ref('')
const dashboardReady = ref(false)

const displayName = computed(() => profile.value?.name || 'Ученик')
const displayInitial = computed(() => displayName.value.trim().charAt(0).toUpperCase() || 'Я')
const publishedCourses = computed(() => catalogCourses.value.filter((course) => course.is_published))
const selectedCourse = computed(() => publishedCourses.value.find((course) => course.id === selectedCourseId.value) || null)
const isEnrolled = computed(() => myCourses.value.some((course) => course.id === selectedCourseId.value))
const courseLessons = computed(() => lessons.value
  .filter((lesson) => lesson.course_id === selectedCourseId.value)
  .sort((a, b) => a.position - b.position))
const activeLessonTasks = computed(() => courseTasks.value.filter((task) => task.lesson_id === activeLesson.value?.id))
const courseLessonProgress = computed(() => lessonProgress.value.filter((item) => courseLessons.value.some((lesson) => lesson.id === item.lesson_id)))
const completedLessons = computed(() => courseLessonProgress.value.filter((item) => item.status === 'completed').length)
const completedTasks = computed(() => courseTasks.value.filter((task) => (attemptsByTask.value[task.id] || []).some((attempt) => attempt.is_correct)).length)
const totalCorrectAnswers = computed(() => Object.values(attemptsByTask.value).flat().filter((attempt) => attempt.is_correct).length)
const totalAnswers = computed(() => Object.values(attemptsByTask.value).reduce((count, attempts) => count + attempts.length, 0))
const accuracy = computed(() => totalAnswers.value ? Math.round(totalCorrectAnswers.value / totalAnswers.value * 100) : null)
const lessonStatus = computed(() => courseLessonProgress.value.find((item) => item.lesson_id === activeLesson.value?.id)?.status || 'not_started')

onMounted(loadDashboard)

watch(selectedCourseId, async (courseId) => {
  if (dashboardReady.value && courseId) await loadCourseData()
})

async function loadDashboard() {
  if (!getAccessToken()) {
    navigateTo('login')
    return
  }

  const results = await Promise.allSettled([
    api.profile(), api.courses(), api.myCourses(), api.lessons(), api.lessonProgress(),
  ])
  const [profileResult, catalogResult, myCoursesResult, lessonsResult, progressResult] = results

  if (profileResult.status === 'fulfilled') profile.value = profileResult.value
  else dashboardError.value = profileResult.reason.message
  if (catalogResult.status === 'fulfilled') catalogCourses.value = catalogResult.value
  else dashboardError.value ||= catalogResult.reason.message
  if (myCoursesResult.status === 'fulfilled') myCourses.value = myCoursesResult.value
  else dashboardError.value ||= myCoursesResult.reason.message
  if (lessonsResult.status === 'fulfilled') lessons.value = lessonsResult.value
  else dashboardError.value ||= lessonsResult.reason.message
  if (progressResult.status === 'fulfilled') lessonProgress.value = progressResult.value
  else dashboardError.value ||= progressResult.reason.message

  if (!getAccessToken()) {
    clearAccessToken()
    navigateTo('login')
    return
  }

  const inProgressLessonIds = new Set(lessonProgress.value.filter((item) => item.status === 'in_progress').map((item) => item.lesson_id))
  const inProgressLesson = lessons.value.find((lesson) => inProgressLessonIds.has(lesson.id))
  const inProgressCourse = myCourses.value.find((course) => course.id === inProgressLesson?.course_id)
  selectedCourseId.value = inProgressCourse?.id || myCourses.value[0]?.id || publishedCourses.value[0]?.id || null
  dashboardReady.value = true
  dashboardLoading.value = false
  if (selectedCourseId.value) await loadCourseData()

  const pendingSection = takeDashboardSection()
  if (pendingSection) {
    activeDashboardSection.value = pendingSection
    await nextTick()
    document.getElementById(pendingSection)?.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }
}

async function loadCourseData() {
  courseLoading.value = true
  courseError.value = ''
  courseTasks.value = []
  attemptsByTask.value = {}
  activeLesson.value = null
  try {
    const selectedLessons = courseLessons.value
    const progressById = new Map(lessonProgress.value.map((item) => [item.lesson_id, item]))
    activeLesson.value = selectedLessons.find((lesson) => progressById.get(lesson.id)?.status === 'in_progress')
      || selectedLessons.find((lesson) => progressById.get(lesson.id)?.status !== 'completed')
      || null

    const taskLists = await Promise.all(selectedLessons.map((lesson) => api.lessonTasks(lesson.id)))
    courseTasks.value = taskLists.flat().sort((a, b) => a.position - b.position)
    const attemptEntries = await Promise.allSettled(courseTasks.value.map(async (task) => [task.id, await api.taskAttempts(task.id)]))
    attemptsByTask.value = Object.fromEntries(attemptEntries
      .filter((entry) => entry.status === 'fulfilled')
      .map((entry) => entry.value))
    if (attemptEntries.some((entry) => entry.status === 'rejected')) {
      courseError.value = 'Не удалось загрузить часть результатов заданий.'
    }
  } catch (error) {
    courseError.value = error.message
  } finally {
    courseLoading.value = false
  }
}

async function enrollInSelectedCourse() {
  if (!selectedCourse.value) return
  enrollBusy.value = true
  courseError.value = ''
  try {
    const enrolled = await api.enrollInCourse(selectedCourse.value.id)
    if (!myCourses.value.some((course) => course.id === enrolled.id)) myCourses.value = [...myCourses.value, enrolled]
    lessonNotice.value = `Курс «${enrolled.title}» добавлен в ваш список.`
  } catch (error) {
    courseError.value = error.message
  } finally {
    enrollBusy.value = false
  }
}

async function signOut() {
  try { await api.logout() } catch { /* Local sign-out still works if the API is unavailable. */ }
  clearAccessToken()
  navigateTo('landing')
}

function openDashboardSection(id) {
  activeDashboardSection.value = id
  document.getElementById(id)?.scrollIntoView({ behavior: 'smooth', block: 'start' })
}

function openLesson(lessonId) { navigateTo(`/lessons/${lessonId}`) }
function navigateTo(view) { emit('navigate', view) }
</script>

<template>
  <main class="dashboard-shell">
    <DashboardNavigation :active-section="activeDashboardSection" :user-name="displayName" @select="openDashboardSection" @navigate="navigateTo" />

    <div class="dashboard-content">
      <p v-if="dashboardLoading" class="dashboard-state">Загружаем ваш план и прогресс…</p>
      <template v-else>
        <section id="today" class="dashboard-welcome">
          <div class="welcome-level">
            <span class="eyebrow-pill">{{ selectedCourse?.level || 'Уровень не задан' }}</span>
            <span>{{ selectedCourse?.title || 'Выберите курс для занятий' }}</span>
          </div>
          <h1>{{ displayName }}, продолжим обучение</h1>
          <p>Ваш план и результаты загружаются из выбранного курса.</p>
        </section>

        <div v-if="publishedCourses.length" class="course-picker dashboard-card">
          <label for="course-select">Ваш курс</label>
          <select id="course-select" v-model.number="selectedCourseId">
            <option v-for="course in publishedCourses" :key="course.id" :value="course.id">{{ course.title }} · {{ course.level }}</option>
          </select>
          <button v-if="selectedCourse && !isEnrolled" class="word-action" type="button" :disabled="enrollBusy" @click="enrollInSelectedCourse">
            {{ enrollBusy ? 'Добавляем…' : 'Добавить курс в мой план' }}
          </button>
        </div>

        <p v-if="dashboardError" class="dashboard-state error" role="status">{{ dashboardError }}</p>
        <p v-if="courseError" class="dashboard-state error" role="status">{{ courseError }}</p>
        <p v-if="lessonNotice" class="dashboard-state" role="status">{{ lessonNotice }}</p>
        <p v-if="!publishedCourses.length && !dashboardError" class="dashboard-state">Пока нет опубликованных курсов. Когда курс появится в каталоге, его можно будет добавить в свой план.</p>

        <div class="dashboard-columns">
          <div class="dashboard-primary-column">
            <section id="tasks" class="dashboard-card today-plan">
              <div class="dashboard-card-heading">
                <div>
                  <h2 v-if="activeLesson"><a class="next-lesson-title" :href="`/lessons/${activeLesson.id}`" @click.prevent="openLesson(activeLesson.id)">{{ activeLesson.title }}</a></h2>
                  <h2 v-else>Следующий урок</h2>
                  <p v-if="activeLesson">Урок {{ activeLesson.position }} · {{ activeLessonTasks.length }} заданий · {{ lessonStatus === 'in_progress' ? 'уже начат' : lessonStatus === 'completed' ? 'завершён' : 'готов к началу' }}</p>
                  <p v-else>В выбранном курсе пока нет уроков.</p>
                </div>
                <img class="heading-icon" src="/figma/list-checks-card.svg" alt="" />
              </div>

              <p v-if="!isEnrolled && selectedCourse" class="dashboard-state">Добавьте курс в свой план, чтобы открыть уроки и сохранять прогресс.</p>
              <p v-else-if="courseLoading" class="dashboard-state">Загружаем задания и ваши ответы…</p>
              <p v-else-if="!courseLessons.length" class="dashboard-state">В этом курсе пока нет уроков.</p>
              <p v-else-if="!activeLesson && completedLessons === courseLessons.length" class="dashboard-state">Вы завершили все уроки этого курса.</p>
              <p v-else-if="!activeLesson" class="dashboard-state">Следующий урок пока недоступен.</p>
              <template v-else>
                <p class="lesson-card-description">{{ activeLesson.description }}</p>
                <p class="dashboard-state">Выполнено заданий курса: {{ completedTasks }} из {{ courseTasks.length }}.</p>
                <a class="button button-primary dashboard-wide-button" :href="`/lessons/${activeLesson.id}`" @click.prevent="openLesson(activeLesson.id)">
                  Открыть урок <img src="/figma/arrow-right.svg" alt="" />
                </a>
                <a class="word-catalog-page-link" href="/lessons" @click.prevent="navigateTo('/lessons')">Все уроки курса →</a>
              </template>
            </section>

            <section class="dashboard-card course-progress-card">
              <div class="dashboard-card-heading"><div><h2>Прогресс курса</h2><p>{{ selectedCourse?.title || 'Курс не выбран' }}</p></div><span class="score-pill">{{ selectedCourse?.level || '—' }}</span></div>
              <div class="progress-metrics">
                <div><strong>{{ completedLessons }}</strong><span>уроков из {{ courseLessons.length }}</span></div>
                <div><strong>{{ completedTasks }}</strong><span>заданий из {{ courseTasks.length }}</span></div>
                <div><strong>{{ accuracy === null ? '—' : `${accuracy}%` }}</strong><span>верных ответов</span></div>
              </div>
              <div v-if="courseLessons.length" class="course-lesson-list">
                <div v-for="lesson in courseLessons" :key="lesson.id" class="course-lesson-row">
                  <span>{{ lesson.title }}</span>
                  <small>{{ lessonProgress.find((item) => item.lesson_id === lesson.id)?.status === 'completed' ? 'Завершён' : lessonProgress.find((item) => item.lesson_id === lesson.id)?.status === 'in_progress' ? 'В процессе' : 'Не начат' }}</small>
                </div>
              </div>
            </section>
          </div>

          <div class="dashboard-secondary-column">
            <section id="review" class="dashboard-card vocabulary-card">
              <div class="dashboard-card-heading"><h2>Ваш словарь</h2><img class="heading-icon" src="/figma/repeat-vocab.svg" alt="" /></div>
              <div class="vocabulary-progress"><strong>{{ dueWords.length }}</strong><span>слов ещё не освоено</span></div>
              <p class="vocabulary-hint">Освоено: {{ learnedWords }} из {{ words.length }} слов</p>
              <p v-if="wordsLoading" class="vocabulary-hint">Загружаем ваш словарь…</p>
              <p v-else-if="wordsError" class="vocabulary-hint" role="status">{{ wordsError }}</p>
              <p v-else-if="!nextWord" class="vocabulary-hint">Слова на сегодня закончились. Новые слова можно добавить в каталоге.</p>
              <template v-else>
                <button class="word-card" type="button" :aria-label="showTranslation ? 'Скрыть перевод' : 'Показать перевод'" @click="showTranslation = !showTranslation">
                  <span>{{ nextWord.word }}</span><small>{{ showTranslation ? nextWord.translation : 'Нажмите, чтобы увидеть перевод' }}</small>
                </button>
                <div class="word-actions"><button type="button" class="word-action secondary" @click="markWordReviewed(false)">Нужно повторить</button><button type="button" class="word-action" @click="markWordReviewed(true)">Помню</button></div>
              </template>
              <nav class="vocabulary-links" aria-label="Разделы словаря">
                <a href="/words" @click.prevent="navigateTo('/words')">Каталог слов</a>
                <a href="/my-words" @click.prevent="navigateTo('/my-words')">Мои слова ({{ words.length }})</a>
              </nav>
            </section>

            <section id="progress" class="dashboard-card lesson-card">
              <div class="lesson-heading"><img src="/figma/chart-line.svg" alt="" /><span>ВАША ЦЕЛЬ</span></div>
              <h2>{{ profile?.daily_goal_minutes || 15 }} минут в день</h2>
              <p>Это ваша ежедневная цель из профиля. Ответы на задания и завершение уроков сохраняются в аккаунте.</p>
              <p v-if="activeLesson">Текущий урок: {{ activeLesson.title }} · {{ lessonStatus === 'in_progress' ? 'в процессе' : lessonStatus === 'completed' ? 'завершён' : 'ещё не начат' }}</p>
            </section>
          </div>
        </div>

        <section id="skills" class="dashboard-card dashboard-skills">
          <div class="dashboard-card-heading"><h2>Результаты обучения</h2><span class="score-pill">{{ selectedCourse?.level || '—' }}</span></div>
          <p>Показатели рассчитаны по вашим сохранённым ответам и прогрессу уроков.</p>
          <div class="progress-metrics">
            <div><strong>{{ totalAnswers }}</strong><span>ответов отправлено</span></div>
            <div><strong>{{ totalCorrectAnswers }}</strong><span>верных ответов</span></div>
            <div><strong>{{ courseLessonProgress.length }}</strong><span>уроков с прогрессом</span></div>
          </div>
        </section>

        <section id="profile-card" class="profile-summary"><span class="avatar-button">{{ displayInitial }}</span><span><strong>{{ displayName }}</strong><small>{{ profile?.email }} · цель {{ profile?.daily_goal_minutes || 15 }} мин/день · {{ profile?.native_language || 'ru' }}</small></span><button type="button" @click="navigateTo('/profile')">Редактировать</button><button type="button" @click="signOut">Выйти</button></section>
      </template>
    </div>
  </main>
</template>
