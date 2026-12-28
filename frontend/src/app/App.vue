<script setup>
import { computed, onMounted, onUnmounted, ref } from 'vue'
import AuthPage from '../pages/auth/ui/AuthPage.vue'
import LandingPage from '../pages/landing/ui/LandingPage.vue'
import LessonPage from '../pages/lesson/ui/LessonPage.vue'
import LessonTasksPage from '../pages/lesson-tasks/ui/LessonTasksPage.vue'
import TodayPage from '../pages/today/ui/TodayPage.vue'
import WordCatalogPage from '../pages/word-catalog/ui/WordCatalogPage.vue'
import MyWordsPage from '../pages/my-words/ui/MyWordsPage.vue'
import LessonsPage from '../pages/lessons/ui/LessonsPage.vue'
import ProfilePage from '../pages/profile/ui/ProfilePage.vue'

const currentPath = ref(window.location.pathname)
const currentRoute = computed(() => {
  const taskMatch = currentPath.value.match(/^\/lessons\/(\d+)\/tasks\/?$/)
  if (taskMatch) return { page: 'lesson-tasks', lessonId: taskMatch[1] }
  const lessonMatch = currentPath.value.match(/^\/lessons\/(\d+)\/?$/)
  if (lessonMatch) return { page: 'lesson', lessonId: lessonMatch[1] }
  if (currentPath.value === '/today') return { page: 'today' }
  if (currentPath.value === '/words') return { page: 'word-catalog' }
  if (currentPath.value === '/my-words') return { page: 'my-words' }
  if (currentPath.value === '/lessons' || currentPath.value === '/lessons/') return { page: 'lessons' }
  if (currentPath.value === '/profile') return { page: 'profile' }
  if (currentPath.value === '/login') return { page: 'login' }
  if (currentPath.value === '/register') return { page: 'register' }
  return { page: 'landing' }
})

function syncPath() {
  currentPath.value = window.location.pathname
}

function navigate(page) {
  const routes = { landing: '/', today: '/today', login: '/login', register: '/register' }
  const nextPath = typeof page === 'string' && page.startsWith('/') ? page : routes[page] || '/'
  window.history.pushState({}, '', nextPath)
  currentPath.value = nextPath
  window.scrollTo({ top: 0, behavior: 'smooth' })
}

onMounted(() => window.addEventListener('popstate', syncPath))
onUnmounted(() => window.removeEventListener('popstate', syncPath))
</script>

<template>
  <AuthPage v-if="currentRoute.page === 'login' || currentRoute.page === 'register'" :mode="currentRoute.page" @navigate="navigate" />
  <TodayPage v-else-if="currentRoute.page === 'today'" @navigate="navigate" />
  <WordCatalogPage v-else-if="currentRoute.page === 'word-catalog'" @navigate="navigate" />
  <MyWordsPage v-else-if="currentRoute.page === 'my-words'" @navigate="navigate" />
  <LessonsPage v-else-if="currentRoute.page === 'lessons'" @navigate="navigate" />
  <ProfilePage v-else-if="currentRoute.page === 'profile'" @navigate="navigate" />
  <LessonPage v-else-if="currentRoute.page === 'lesson'" :lesson-id="currentRoute.lessonId" @navigate="navigate" />
  <LessonTasksPage v-else-if="currentRoute.page === 'lesson-tasks'" :lesson-id="currentRoute.lessonId" @navigate="navigate" />
  <LandingPage v-else @navigate="navigate" />
</template>
