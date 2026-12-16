<script setup>
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { benefits, learningSteps, previewTasks, questions, skills } from '../../../entities/learning/model/demo-data.js'
import { api, clearAccessToken, getAccessToken } from '../../../shared/api.js'
import BrandLogo from '../../../shared/ui/BrandLogo.vue'

const emit = defineEmits(['navigate'])
const activeQuestion = ref(0)
const menuOpen = ref(false)
const isAuthenticated = ref(Boolean(getAccessToken()))
const currentUser = ref(null)
const nextLesson = ref(null)
const nextCourse = ref(null)
const nextLessonTaskCount = ref(0)
const nextLessonMessage = ref('')
const sessionLoading = ref(false)
const userMenuOpen = ref(false)
const displayName = computed(() => currentUser.value?.name || 'Профиль')
const tasks = previewTasks
const steps = learningSteps
const nextStepLabel = computed(() => nextLesson.value ? 'Открыть урок' : 'Мой кабинет')

function onDocumentClick(event) {
  if (!event.target.closest?.('.user-menu')) userMenuOpen.value = false
}

onMounted(() => {
  loadLandingSession()
  document.addEventListener('click', onDocumentClick)
})
onUnmounted(() => document.removeEventListener('click', onDocumentClick))

async function loadLandingSession() {
  if (!isAuthenticated.value) return
  sessionLoading.value = true
  const [profileResult, catalogResult, enrolledResult, lessonsResult, progressResult] = await Promise.allSettled([
    api.profile(), api.courses(), api.myCourses(), api.lessons(), api.lessonProgress(),
  ])
  if (profileResult.status === 'fulfilled') currentUser.value = profileResult.value
  const catalog = catalogResult.status === 'fulfilled' ? catalogResult.value.filter((course) => course.is_published) : []
  const enrolled = enrolledResult.status === 'fulfilled' ? enrolledResult.value : []
  const lessons = lessonsResult.status === 'fulfilled' ? lessonsResult.value : []
  const progress = progressResult.status === 'fulfilled' ? progressResult.value : []

  if (!getAccessToken()) {
    isAuthenticated.value = false
    currentUser.value = null
    sessionLoading.value = false
    return
  }

  const inProgressLessonIds = new Set(progress.filter((item) => item.status === 'in_progress').map((item) => item.lesson_id))
  const inProgressLesson = lessons.find((lesson) => inProgressLessonIds.has(lesson.id))
  nextCourse.value = enrolled.find((course) => course.id === inProgressLesson?.course_id)
    || enrolled[0]
    || catalog[0]
    || null
  if (nextCourse.value) {
    const courseLessons = lessons
      .filter((lesson) => lesson.course_id === nextCourse.value.id)
      .sort((a, b) => a.position - b.position)
    nextLesson.value = courseLessons.find((lesson) => progress.find((item) => item.lesson_id === lesson.id)?.status === 'in_progress')
      || courseLessons.find((lesson) => progress.find((item) => item.lesson_id === lesson.id)?.status !== 'completed')
      || null
    if (!courseLessons.length) nextLessonMessage.value = 'В этом курсе пока нет уроков.'
    else if (!nextLesson.value) nextLessonMessage.value = 'Вы завершили все уроки курса.'
    if (nextLesson.value) {
      try {
        nextLessonTaskCount.value = (await api.lessonTasks(nextLesson.value.id)).length
      } catch {
        nextLessonTaskCount.value = 0
      }
    }
  }
  sessionLoading.value = false
}

function requestAuth(intent) {
  if (isAuthenticated.value) openNextStep()
  else emit('navigate', intent === 'signup' ? 'register' : 'login')
}

function openNextStep() {
  emit('navigate', nextLesson.value ? `/lessons/${nextLesson.value.id}` : 'today')
}

function openCabinet() {
  userMenuOpen.value = false
  emit('navigate', 'today')
}

async function signOut() {
  userMenuOpen.value = false
  try { await api.logout() } catch { /* Local sign-out still works if the API is unavailable. */ }
  clearAccessToken()
  isAuthenticated.value = false
  currentUser.value = null
  nextLesson.value = null
  nextCourse.value = null
}
</script>
<template>
<main>
    <section id="top" class="hero-shell">
      <header class="site-header page-width">
        <BrandLogo href="#top" label="Ясно — английский, на главную" />
        <nav class="main-nav" :class="{ 'nav-open': menuOpen }" aria-label="Главное меню">
          <a href="#features">Возможности</a>
          <a href="#how-it-works">Как это работает</a>
          <a href="#questions">Вопросы</a>
        </nav>
        <button v-if="!isAuthenticated" class="text-button login-button" type="button" @click="requestAuth('login')">Войти</button>
        <div v-else class="user-menu" :class="{ 'menu-open': userMenuOpen }" @mouseleave="userMenuOpen = false">
          <button
            class="text-button login-button user-menu-trigger"
            type="button"
            aria-haspopup="true"
            :aria-expanded="userMenuOpen"
            @click="userMenuOpen = !userMenuOpen"
          >{{ displayName }}</button>
          <div class="user-menu-dropdown" role="menu">
            <a href="/today" role="menuitem" @click.prevent="openCabinet">Мой кабинет</a>
            <button type="button" role="menuitem" @click="signOut">Выйти</button>
          </div>
        </div>
        <button class="menu-button" type="button" aria-label="Открыть меню" :aria-expanded="menuOpen" @click="menuOpen = !menuOpen">
          <span></span><span></span><span></span>
        </button>
      </header>

      <div class="hero-content page-width">
        <div class="hero-copy">
          <span class="eyebrow-pill">Персональный маршрут к английскому</span>
          <h1>Не просто учите.<br />Понимайте,<br />что учить дальше.</h1>
          <p class="hero-description">Узнайте свои сильные стороны, не забывайте слова и двигайтесь вперёд между занятиями с преподавателем.</p>
          <div class="hero-action">
            <button class="button button-primary" type="button" @click="requestAuth('signup')">
              {{ isAuthenticated ? nextStepLabel : 'Начать бесплатно' }} <img src="/figma/arrow-right.svg" alt="" />
            </button>
            <span v-if="!isAuthenticated">Тест за 3 минуты · Без банковской карты</span>
            <span v-else-if="sessionLoading">Загружаем ваш план…</span>
          </div>
          <p class="hero-trust"><img src="/figma/circle-check.svg" alt="" /> Ваш уровень. Ваш темп. Понятный план.</p>
        </div>

        <div v-if="isAuthenticated" class="hero-preview">
          <div class="preview-kicker">ВАШ СЛЕДУЮЩИЙ ШАГ</div>
          <article class="plan-card next-lesson-preview">
            <div class="plan-topline"><span>{{ nextCourse?.title || 'ВАШ КУРС' }}</span><span class="streak-pill">{{ nextCourse?.level || 'Уровень не задан' }}</span></div>
            <div class="plan-greeting">
              <h2 v-if="nextLesson"><a class="next-lesson-title" :href="`/lessons/${nextLesson.id}`" @click.prevent="openNextStep">{{ nextLesson.title }}</a></h2>
              <h2 v-else>{{ sessionLoading ? 'Загружаем урок…' : nextLessonMessage || 'Выберите курс для обучения' }}</h2>
              <p>{{ nextLesson?.description || (nextLessonMessage ? 'Откройте кабинет, чтобы посмотреть другие курсы и прогресс.' : 'Перейдите в кабинет, чтобы добавить курс в свой план.') }}</p>
            </div>
            <div class="next-lesson-meta">
              <span>{{ nextLesson ? `Урок ${nextLesson.position}` : 'Личный план' }}</span>
              <span>{{ nextLesson ? `${nextLessonTaskCount} заданий` : 'Курсы и прогресс' }}</span>
            </div>
            <button class="button button-primary" type="button" @click="openNextStep">{{ nextLesson ? 'Перейти к уроку' : 'Открыть кабинет' }} <img src="/figma/arrow-right.svg" alt="" /></button>
          </article>
          <div class="preview-stats">
            <div><strong>{{ currentUser?.name || 'Ваш план' }}</strong><span>Персональное обучение</span></div>
            <div><strong>{{ currentUser?.daily_goal_minutes || 15 }} минут</strong><span>Ваша цель на день</span></div>
          </div>
        </div>

        <div v-else class="hero-preview">
          <div class="preview-kicker">МЕНЬШЕ ХАОСА — БОЛЬШЕ ЯСНОСТИ</div>
          <div class="plan-card">
            <div class="plan-topline"><span>ЯСНО / СЕГОДНЯ</span><span class="streak-pill">7 дней подряд</span></div>
            <div class="plan-greeting"><h2>Анна, всё по плану</h2><p>20 минут для вашего английского</p></div>
            <div class="task-list">
              <div v-for="task in tasks" :key="task.title" class="task-row">
                <span class="skill-icon"><img :src="task.icon" alt="" /></span>
                <span class="task-copy"><strong>{{ task.title }}</strong><small>{{ task.note }}</small></span>
                <span class="task-time">{{ task.time }}</span>
              </div>
            </div>
            <div class="focus-callout">
              <img src="/figma/headphones-focus.svg" alt="" />
              <span><strong>Точка роста — аудирование</strong><small>Учимся понимать живую речь</small></span>
            </div>
          </div>
          <div class="preview-stats">
            <div><strong>B1</strong><span>Примерная оценка</span></div>
            <div><strong>20 минут</strong><span>План на каждый день</span></div>
          </div>
        </div>
      </div>

      <div class="principles page-width">
        <span><img src="/figma/sparkles.svg" alt="" /> Все 5 навыков в фокусе</span>
        <span><img src="/figma/sparkles.svg" alt="" /> Слова остаются с вами</span>
        <span><img src="/figma/sparkles.svg" alt="" /> Между уроками есть план</span>
      </div>
    </section>

    <section id="features" class="section page-width features-section">
      <div class="section-heading">
        <span class="eyebrow">УЧИТЬСЯ СТАНОВИТСЯ ПРОЩЕ</span>
        <h2>Меньше «а что дальше?».<br />Больше движения вперёд.</h2>
        <p>Три знакомые трудности. Один понятный маршрут.</p>
      </div>
      <div class="benefit-grid">
        <article v-for="benefit in benefits" :key="benefit.title" class="benefit-card">
          <span class="benefit-icon"><img :src="benefit.icon" alt="" /></span>
          <p class="benefit-quote">{{ benefit.quote }}</p>
          <h3>{{ benefit.title }}</h3>
          <p class="benefit-body">{{ benefit.body }}</p>
          <div class="benefit-result"><span class="eyebrow-pill">{{ benefit.tag }}</span><small>{{ benefit.result }}</small></div>
        </article>
      </div>
    </section>

    <section id="how-it-works" class="product-section">
      <div class="page-width product-inner">
        <div class="how-block">
          <h2>Как это работает</h2>
          <div class="steps-grid">
            <article v-for="(step, index) in steps" :key="step.title" class="step-card">
              <span class="step-number">0{{ index + 1 }}</span>
              <h3>{{ step.title }}</h3>
              <p>{{ step.text }}</p>
            </article>
          </div>
        </div>

        <div v-if="!isAuthenticated" class="showcase-block">
          <div class="section-heading">
            <span class="eyebrow">НЕ НАДО ДЕРЖАТЬ ВСЁ В ГОЛОВЕ</span>
            <h2>Ваш следующий шаг<br />уже на экране.</h2>
            <p>План, навыки и повторение связаны друг с другом.</p>
          </div>
          <div class="showcase-grid">
            <div class="showcase-plan plan-card">
              <div class="plan-topline"><span>ЯСНО / СЕГОДНЯ</span><span class="streak-pill">7 дней подряд</span></div>
              <div class="plan-greeting"><h2>Анна, всё по плану</h2><p>20 минут для вашего английского</p></div>
              <div class="task-list">
                <div v-for="task in tasks" :key="`showcase-${task.title}`" class="task-row">
                  <span class="skill-icon"><img :src="task.icon" alt="" /></span>
                  <span class="task-copy"><strong>{{ task.title }}</strong><small>{{ task.note }}</small></span>
                  <span class="task-time">{{ task.time }}</span>
                </div>
              </div>
              <div class="focus-callout"><img src="/figma/headphones-focus.svg" alt="" /><span><strong>Точка роста — аудирование</strong><small>Учимся понимать живую речь</small></span></div>
            </div>
            <div class="skills-card">
              <div class="skills-heading"><h3>Баланс навыков</h3><span>B1</span></div>
              <p>Пример карты после нескольких занятий</p>
              <div v-for="skill in skills" :key="skill.name" class="skill-meter">
                <div><span>{{ skill.name }}</span><span>{{ skill.score }} / 100</span></div>
                <span class="meter-track"><span :style="{ width: `${skill.score}%` }"></span></span>
              </div>
              <p class="skills-note"><img src="/figma/headphones-focus.svg" alt="" /> Сегодня уделим больше внимания аудированию</p>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section id="questions" class="faq-section page-width">
      <div class="faq-inner">
        <div class="section-heading">
          <span class="eyebrow">ОСТАЛИСЬ ВОПРОСЫ?</span>
          <h2>Всё по полочкам</h2>
        </div>
        <div class="faq-list">
          <article v-for="(item, index) in questions" :key="item.question" class="faq-item">
            <button class="faq-question" type="button" :aria-expanded="activeQuestion === index" @click="activeQuestion = activeQuestion === index ? -1 : index">
              <span>{{ item.question }}</span>
              <img :src="activeQuestion === index ? '/figma/minus.svg' : '/figma/plus.svg'" alt="" />
            </button>
            <p v-if="activeQuestion === index" class="faq-answer">{{ item.answer }}</p>
          </article>
        </div>
      </div>
    </section>

    <section class="cta-section page-width">
      <div class="cta-card">
        <span class="eyebrow">ПЕРВЫЙ ШАГ — САМЫЙ ВАЖНЫЙ</span>
        <h2>Пусть в английском<br />станет ясно.</h2>
        <p>Узнайте свой уровень и получите план на сегодня.</p>
        <button class="button button-primary" type="button" @click="requestAuth('signup')">{{ isAuthenticated ? nextStepLabel : 'Начать бесплатно' }} <img src="/figma/arrow-right.svg" alt="" /></button>
        <small>3 минуты на тест. И вы уже в пути.</small>
      </div>
    </section>

    <footer class="site-footer">
      <div class="page-width footer-main">
        <BrandLogo href="#top" label="Ясно — на главную" />
        <nav class="footer-nav" aria-label="Ссылки в подвале"><a href="#features">О платформе</a><a href="#questions">Поддержка</a><a href="#questions">Вопросы</a></nav>
      </div>
      <div class="page-width footer-legal"><span>© 2026 Ясно. Учитесь в своём темпе.</span><span>Конфиденциальность · Условия использования</span></div>
    </footer>
  </main>

</template>
