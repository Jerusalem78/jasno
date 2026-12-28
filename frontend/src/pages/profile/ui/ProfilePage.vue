<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import DashboardNavigation from '../../../widgets/dashboard-navigation/ui/DashboardNavigation.vue'
import { api, clearAccessToken, getAccessToken } from '../../../shared/api.js'
import { requestDashboardSection } from '../../../shared/dashboard-section.js'

const emit = defineEmits(['navigate'])

const languageOptions = [
  { value: 'ru', label: 'Русский' },
  { value: 'en', label: 'English' },
]
const goalPresets = [5, 10, 15, 20, 30, 60]

const profile = ref(null)
const loading = ref(true)
const saving = ref(false)
const error = ref('')
const formError = ref('')
const notice = ref('')
const form = reactive({ name: '', native_language: 'ru', daily_goal_minutes: 15 })

const displayName = computed(() => profile.value?.name || 'Ученик')
const initial = computed(() => displayName.value.trim().charAt(0).toUpperCase() || 'Я')
const languageLabel = computed(() => languageOptions.find((option) => option.value === profile.value?.native_language)?.label || profile.value?.native_language || '—')
const emailVerified = computed(() => Boolean(profile.value?.email_verified_at))
const joinedAt = computed(() => formatDate(profile.value?.created_at))
const updatedAt = computed(() => formatDate(profile.value?.updated_at))
const dirty = computed(() => Boolean(profile.value) && (
  form.name.trim() !== profile.value.name
  || form.native_language !== (profile.value.native_language || 'ru')
  || Number(form.daily_goal_minutes) !== profile.value.daily_goal_minutes
))

onMounted(loadProfile)

function formatDate(value) {
  if (!value) return '—'
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return '—'
  return new Intl.DateTimeFormat('ru-RU', { day: 'numeric', month: 'long', year: 'numeric' }).format(date)
}

function applyProfile(data) {
  profile.value = data
  form.name = data.name || ''
  form.native_language = data.native_language || 'ru'
  form.daily_goal_minutes = data.daily_goal_minutes ?? 15
}

async function loadProfile() {
  if (!getAccessToken()) {
    navigateTo('login')
    return
  }
  loading.value = true
  error.value = ''
  try {
    applyProfile(await api.profile())
  } catch (requestError) {
    error.value = requestError.message
  } finally {
    loading.value = false
  }
}

async function save() {
  if (saving.value) return
  formError.value = ''
  notice.value = ''
  const name = form.name.trim()
  const goal = Number(form.daily_goal_minutes)
  if (!name) {
    formError.value = 'Имя не может быть пустым.'
    return
  }
  if (!Number.isFinite(goal) || goal < 1 || goal > 1440) {
    formError.value = 'Цель должна быть от 1 до 1440 минут в день.'
    return
  }

  saving.value = true
  try {
    applyProfile(await api.updateProfile({ name, native_language: form.native_language, daily_goal_minutes: goal }))
    notice.value = 'Изменения сохранены.'
  } catch (requestError) {
    formError.value = requestError.message
  } finally {
    saving.value = false
  }
}

function resetForm() {
  if (!profile.value) return
  applyProfile(profile.value)
  formError.value = ''
  notice.value = ''
}

async function signOut() {
  try { await api.logout() } catch { /* Выход работает и без доступного API. */ }
  clearAccessToken()
  navigateTo('landing')
}

function openDashboardSection(sectionId) {
  requestDashboardSection(sectionId)
  navigateTo('today')
}

function navigateTo(page) { emit('navigate', page) }
</script>

<template>
  <main class="dashboard-shell">
    <DashboardNavigation active-section="profile" :user-name="displayName" @navigate="navigateTo" @select="openDashboardSection" />

    <div class="dashboard-content">
      <section class="dashboard-welcome">
        <span class="eyebrow">ПРОФИЛЬ</span>
        <h1>Ваш профиль</h1>
        <p>Данные аккаунта и настройки обучения. Изменения сразу сохраняются в профиле «Ясно».</p>
      </section>

      <p v-if="loading" class="dashboard-state">Загружаем профиль…</p>
      <p v-else-if="error" class="dashboard-state error" role="status">{{ error }}</p>

      <div v-else-if="profile" class="profile-layout">
        <section class="dashboard-card">
          <div class="profile-card-head">
            <span class="profile-avatar">{{ initial }}</span>
            <span class="profile-identity">
              <strong>{{ displayName }}</strong>
              <small>{{ profile.email }}</small>
            </span>
          </div>

          <div class="profile-meta">
            <span class="profile-badge">{{ languageLabel }}</span>
            <span class="profile-badge muted">Цель: {{ profile.daily_goal_minutes }} мин/день</span>
            <span class="profile-badge muted">{{ emailVerified ? 'Почта подтверждена' : 'Почта не подтверждена' }}</span>
          </div>

          <div class="profile-facts">
            <div class="profile-fact"><span>Имя</span><span>{{ displayName }}</span></div>
            <div class="profile-fact"><span>Электронная почта</span><span>{{ profile.email }}</span></div>
            <div class="profile-fact"><span>Родной язык</span><span>{{ languageLabel }}</span></div>
            <div class="profile-fact"><span>Ежедневная цель</span><span>{{ profile.daily_goal_minutes }} мин</span></div>
            <div class="profile-fact"><span>Дата регистрации</span><span>{{ joinedAt }}</span></div>
            <div class="profile-fact"><span>Последнее обновление</span><span>{{ updatedAt }}</span></div>
          </div>

          <div class="profile-actions">
            <a class="button button-primary" href="/today" @click.prevent="navigateTo('today')">К занятиям <img src="/figma/arrow-right.svg" alt="" /></a>
            <button class="profile-secondary-button" type="button" @click="signOut">Выйти из аккаунта</button>
          </div>
        </section>

        <section class="dashboard-card">
          <div class="dashboard-card-heading">
            <div>
              <h2>Редактировать профиль</h2>
              <p>Почта привязана к аккаунту Google и здесь не меняется.</p>
            </div>
            <img class="heading-icon" src="/figma/user-round.svg" alt="" />
          </div>

          <form class="profile-form" @submit.prevent="save">
            <label class="profile-field">
              <span>Как вас зовут</span>
              <input v-model.trim="form.name" name="name" type="text" maxlength="100" required placeholder="Анна" />
              <small>От 1 до 100 символов. Имя показывается в кабинете.</small>
            </label>

            <label class="profile-field">
              <span>Родной язык</span>
              <select v-model="form.native_language" name="native_language">
                <option v-for="option in languageOptions" :key="option.value" :value="option.value">{{ option.label }}</option>
              </select>
              <small>Язык, с которого вы переводите слова.</small>
            </label>

            <label class="profile-field">
              <span>Ежедневная цель, минут</span>
              <input v-model.number="form.daily_goal_minutes" name="daily_goal_minutes" type="number" min="1" max="1440" required />
              <span class="profile-goal-presets">
                <button
                  v-for="minutes in goalPresets"
                  :key="minutes"
                  type="button"
                  :class="{ selected: Number(form.daily_goal_minutes) === minutes }"
                  @click="form.daily_goal_minutes = minutes"
                >{{ minutes }}</button>
              </span>
              <small>Сколько минут в день вы готовы уделять английскому.</small>
            </label>

            <p v-if="notice" class="profile-notice" role="status">{{ notice }}</p>
            <p v-if="formError" class="profile-notice error" role="status">{{ formError }}</p>

            <div class="profile-actions">
              <button class="button button-primary" type="submit" :disabled="saving || !dirty">{{ saving ? 'Сохраняем…' : 'Сохранить изменения' }}</button>
              <button class="profile-secondary-button" type="button" :disabled="saving || !dirty" @click="resetForm">Отменить</button>
            </div>
          </form>
        </section>
      </div>
    </div>
  </main>
</template>
