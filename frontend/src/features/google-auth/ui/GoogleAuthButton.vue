<script setup>
import { onMounted, onUnmounted } from 'vue'

const emit = defineEmits(['credential', 'error'])
const clientId = import.meta.env.VITE_GOOGLE_CLIENT_ID
let script
let ready = false

function initialize() {
  if (!clientId) {
    emit('error', 'Не задан Google Client ID. Добавьте VITE_GOOGLE_CLIENT_ID в окружение frontend.')
    return
  }
  if (!window.google?.accounts?.id) return
  window.google.accounts.id.initialize({
    client_id: clientId,
    callback: ({ credential }) => credential && emit('credential', credential),
  })
  ready = true
}

function start() {
  if (!ready) {
    emit('error', 'Сервис Google пока недоступен. Попробуйте обновить страницу.')
    return
  }
  window.google.accounts.id.prompt((notification) => {
    if (notification.isNotDisplayed() || notification.isSkippedMoment()) {
      emit('error', 'Google не открыл окно входа. Разрешите всплывающие окна и попробуйте ещё раз.')
    }
  })
}

onMounted(() => {
  if (window.google?.accounts?.id) return initialize()
  script = document.createElement('script')
  script.src = 'https://accounts.google.com/gsi/client'
  script.async = true
  script.defer = true
  script.onload = initialize
  script.onerror = () => emit('error', 'Не удалось загрузить Google Sign-In.')
  document.head.appendChild(script)
})

onUnmounted(() => { script?.remove() })
</script>

<template>
  <button class="google-signin" type="button" @click="start">
    <img src="https://developers.google.com/static/identity/images/g-logo.png" alt="" />
    <span>Продолжить с Google</span>
  </button>
</template>
