<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import DashboardNavigation from '../../../widgets/dashboard-navigation/ui/DashboardNavigation.vue'
import { api, clearAccessToken, getAccessToken } from '../../../shared/api.js'
import { requestDashboardSection } from '../../../shared/dashboard-section.js'

const emit = defineEmits(['navigate'])

const profile = ref(null)
const catalogCourses = ref([])
const myCourses = ref([])
const lessons = ref([])
const lessonProgress = ref([])
const selectedCourseId = ref(null)
const taskCounts = ref({})
const loading = ref(true)
const courseLoading = ref(false)
const enrollBusy = ref(false)
const error = ref('')
const notice = ref('')
let ready = false

const displayName = computed(() => profile.value?.name || 'Ученик')
const publishedCourses = computed(() => catalogCourses.value.filter((course) => course.is_published))
const selectableCourses = computed(() => {
  const publishedIds = new Set(publishedCourses.value.map((course) => course.id))
  return [...myCourses.value.filter((course) => !publishedIds.has(course.id)), ...publishedCourses.value]
})
const selectedCourse = computed(() => selectableCourses.value.find((course) => course.id === selectedCourseId.value) || null)
const isEnrolled = computed(() => myCourses.value.some((course) => course.id === selectedCourseId.value))
const courseLessons = computed(() => lessons.value
  .filter((lesson) => lesson.course_id === selectedCourseId.value)
  .sort((a, b) => a.position - b.position))
const progressById = computed(() => new Map(lessonProgress.value.map((item) => [item.lesson_id, item])))
const completedCount = computed(() => courseLessons.value.filter((lesson) => progressById.value.get(lesson.id)?.status === 'completed').length)
const inProgressCount = computed(() => courseLessons.value.filter((lesson) => progressById.value.get(lesson.id)?.status === 'in_progress').length)
const progressPercent = computed(() => courseLessons.value.length
  ? Math.round(completedCount.value / courseLessons.value.length * 100)
  : 0)

onMounted(loadLessons)

watch(selectedCourseId, async (courseId) => {
  if (ready && courseId) await loadTaskCounts()
})

function lessonStatus(lessonId) {
  return progressById.value.get(lessonId)?.status || 'not_started'
}

function statusLabel(lessonId) {
  const status = lessonStatus(lessonId)
  if (status === 'completed') return 'Завершён'
  if (status === 'in_progress') return 'В процессе'
  return 'Не начат'
}

function statusClass(lessonId) {
  const status = lessonStatus(lessonId)
  if (status === 'completed') return 'done'
  if (status === 'in_progress') return 'active'
  return 'idle'
}

function tasksLabel(lessonId) {
  const count = taskCounts.value[lessonId]
  if (count === undefined) return 'Загружаем задания…'
  const mod10 = count % 10
  const mod100 = count % 100
  let word = 'заданий'
  if (mod10 === 1 && mod100 !== 11) word = 'задание'
  else if (mod10 >= 2 && mod10 <= 4 && (mod100 < 12 || mod100 > 14)) word = 'задания'
  return `${count} ${word}`
}

async function loadLessons() {
  if (!getAccessToken()) {
    emit('navigate', 'login')
    return
  }
  loading.value = true
  error.value = ''
  const results = await Promise.allSettled([
    api.profile(), api.courses(), api.myCourses(), api.lessons(), api.lessonProgress(),
  ])
  const [profileResult, catalogResult, myCoursesResult, lessonsResult, progressResult] = results

  if (profileResult.status === 'fulfilled') profile.value = profileResult.value
  else error.value = profileResult.reason.message
  if (catalogResult.status === 'fulfilled') catalogCourses.value = catalogResult.value
  else error.value ||= catalogResult.reason.message
  if (myCoursesResult.status === 'fulfilled') myCourses.value = myCoursesResult.value
  else error.value ||= myCoursesResult.reason.message
  if (lessonsResult.status === 'fulfilled') lessons.value = lessonsResult.value
  else error.value ||= lessonsResult.reason.message
  if (progressResult.status === 'fulfilled') lessonProgress.value = progressResult.value
  else error.value ||= progressResult.reason.message

  if (!getAccessToken()) {
    clearAccessToken()
    emit('navigate', 'login')
    return
  }

  const progressMap = new Map(lessonProgress.value.map((item) => [item.lesson_id, item]))
  const inProgressLesson = lessons.value.find((lesson) => progressMap.get(lesson.id)?.status === 'in_progress')
  const inProgressCourse = myCourses.value.find((course) => course.id === inProgressLesson?.course_id)
  selectedCourseId.value = inProgressCourse?.id
    || myCourses.value.find((course) => publishedCourses.value.some((item) => item.id === course.id))?.id
    || publishedCourses.value[0]?.id
    || myCourses.value[0]?.id
    || null

  ready = true
  loading.value = false
}

async function loadTaskCounts() {
  courseLoading.value = true
  const ids = courseLessons.value.map((lesson) => lesson.id)
  const entries = await Promise.allSettled(courseLessons.value.map(async (lesson) => [lesson.id, (await api.lessonTasks(lesson.id)).length]))
  taskCounts.value = {
    ...taskCounts.value,
    ...Object.fromEntries(entries.filter((entry) => entry.status === 'fulfilled').map((entry) => entry.value)),
  }
  if (ids.some((id) => taskCounts.value[id] === undefined)) {
    ids.forEach((id) => { if (taskCounts.value[id] === undefined) taskCounts.value[id] = 0 })
  }
  courseLoading.value = false
}

async function enrollInSelectedCourse() {
  if (!selectedCourse.value) return
  enrollBusy.value = true
  error.value = ''
  notice.value = ''
  try {
    const enrolled = await api.enrollInCourse(selectedCourse.value.id)
    if (!myCourses.value.some((course) => course.id === enrolled.id)) myCourses.value = [...myCourses.value, enrolled]
    notice.value = `Курс «${enrolled.title}» добавлен в ваш план. Теперь можно проходить уроки.`
  } catch (requestError) {
    error.value = requestError.message
  } finally {
    enrollBusy.value = false
  }
}

function openLesson(lessonId) { emit('navigate', `/lessons/${lessonId}`) }

function openDashboardSection(sectionId) {
  requestDashboardSection(sectionId)
  emit('navigate', 'today')
}

function navigateTo(page) { emit('navigate', page) }
</script>

<template>
  <main class="dashboard-shell">
    <DashboardNavigation active-section="tasks" :user-name="displayName" @navigate="navigateTo" @select="openDashboardSection" />

    <div class="dashboard-content">
      <section class="dashboard-welcome">
        <span class="eyebrow">УРОКИ</span>
        <h1>Все уроки курса</h1>
        <p>Выберите курс и откройте любой урок — можно проходить по порядку или вернуться к уже начатому.</p>
      </section>

      <p v-if="loading" class="dashboard-state">Загружаем уроки…</p>
      <template v-else>
        <p v-if="error" class="dashboard-state error" role="status">{{ error }}</p>
        <p v-if="notice" class="profile-notice lessons-notice" role="status">{{ notice }}</p>

        <div v-if="selectableCourses.length" class="course-picker dashboard-card">
          <label for="lessons-course-select">Ваш курс</label>
          <select id="lessons-course-select" v-model.number="selectedCourseId">
            <option v-for="course in selectableCourses" :key="course.id" :value="course.id">{{ course.title }} · {{ course.level }}</option>
          </select>
          <button v-if="selectedCourse && !isEnrolled" class="word-action" type="button" :disabled="enrollBusy" @click="enrollInSelectedCourse">
            {{ enrollBusy ? 'Добавляем…' : 'Добавить курс в мой план' }}
          </button>
        </div>
        <p v-else class="dashboard-state">Пока нет доступных курсов. Когда курс появится в каталоге, здесь появится список его уроков.</p>

        <section v-if="selectedCourse" class="dashboard-card lessons-card">
          <div class="dashboard-card-heading">
            <div>
              <h2>{{ selectedCourse.title }}</h2>
              <p>{{ selectedCourse.description }}</p>
            </div>
            <span class="score-pill">{{ selectedCourse.level }}</span>
          </div>

          <div class="lessons-progress">
            <div class="lessons-progress-head">
              <span>Пройдено уроков</span>
              <strong>{{ completedCount }} из {{ courseLessons.length }}<template v-if="inProgressCount"> · {{ inProgressCount }} в процессе</template></strong>
            </div>
            <span class="meter-track"><span :style="{ width: `${progressPercent}%` }"></span></span>
          </div>

          <p v-if="!isEnrolled && courseLessons.length" class="dashboard-state">Курс ещё не добавлен в ваш план — уроки можно смотреть, но прогресс сохранится после добавления курса.</p>
          <p v-if="!courseLessons.length" class="dashboard-state">В этом курсе пока нет уроков.</p>

          <div v-else class="lessons-list">
            <a
              v-for="lesson in courseLessons"
              :key="lesson.id"
              class="lesson-row"
              :href="`/lessons/${lesson.id}`"
              @click.prevent="openLesson(lesson.id)"
            >
              <span class="lesson-number">{{ lesson.position }}</span>
              <span class="lesson-row-main">
                <strong>{{ lesson.title }}</strong>
                <small>{{ lesson.description }}</small>
              </span>
              <span class="lesson-row-meta">
                <span class="lesson-status" :class="statusClass(lesson.id)">{{ statusLabel(lesson.id) }}</span>
                <small :class="{ 'lessons-count-loading': courseLoading && taskCounts[lesson.id] === undefined }">{{ tasksLabel(lesson.id) }}</small>
              </span>
            </a>
          </div>
        </section>
      </template>
    </div>
  </main>
</template>
