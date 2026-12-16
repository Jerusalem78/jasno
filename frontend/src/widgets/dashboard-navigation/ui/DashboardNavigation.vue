<script setup>
import { computed } from 'vue'
import BrandLogo from '../../../shared/ui/BrandLogo.vue'

const props = defineProps({ activeSection: { type: String, default: 'today' }, userName: { type: String, default: 'Ясно' } })
const emit = defineEmits(['navigate', 'select'])
const userInitial = computed(() => props.userName.trim().charAt(0).toUpperCase() || 'Я')

const sections = [
  { id: 'today', label: 'Сегодня', icon: '/figma/house.svg' },
  { id: 'skills', label: 'Навыки', icon: '/figma/chart-combined.svg' },
  { id: 'review', label: 'Повторение', icon: '/figma/repeat-dashboard.svg' },
  { id: 'tasks', label: 'Уроки', icon: '/figma/book-open.svg', route: '/lessons' },
  { id: 'progress', label: 'Прогресс', icon: '/figma/chart-line.svg' },
  { id: 'profile', label: 'Профиль', icon: '/figma/user-round.svg', route: '/profile' },
]

function openSection(section) {
  if (section.route) emit('navigate', section.route)
  else emit('select', section.id)
}
</script>

<template>
  <header class="dashboard-header">
    <BrandLogo href="/" navigate-to="landing" label="Вернуться на главную" @navigate="emit('navigate', $event)" />
    <div class="dashboard-user">
      <button class="notification-button" type="button" aria-label="Уведомления"><img src="/figma/bell.svg" alt="" /></button>
      <button class="avatar-button" type="button" @click="emit('navigate', '/profile')" aria-label="Открыть профиль">{{ userInitial }}</button>
    </div>
  </header>

  <nav class="dashboard-nav" aria-label="Разделы кабинета">
    <button v-for="section in sections" :key="section.id" type="button" :class="{ selected: activeSection === section.id }" @click="openSection(section)">
      <img :src="section.icon" alt="" /><span>{{ section.label }}</span>
    </button>
  </nav>
</template>
