<!--
WHAT THIS FILE DOES:
Displays the login form and authenticates the user against our FastAPI backend.

HOW IT WORKS:
Sends email and password to POST /api/v1/auth/login with credentials: "include".
When valid, the backend sets the HttpOnly JWT cookie and this page redirects
to /records.
-->

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const email = ref('')
const password = ref('')
const errorMessage = ref('')

async function handleLogin() {
  errorMessage.value = ''

  const response = await fetch('/api/v1/auth/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    credentials: 'include',
    body: JSON.stringify({
      email: email.value,
      password: password.value,
    }),
  })

  const result = await response.json()
  if (!response.ok || !result.success) {
    errorMessage.value = result.error || 'Login failed'
    return
  }

  router.push('/records')
}
</script>

<template>
  <div>
    <h2>Login</h2>
    <p v-if="errorMessage" class="error">{{ errorMessage }}</p>

    <form @submit.prevent="handleLogin">
      <div class="form-group">
        <label>Email</label>
        <input v-model="email" type="email" required />
      </div>

      <div class="form-group">
        <label>Password</label>
        <input v-model="password" type="password" required />
      </div>

      <button type="submit">Login</button>
    </form>
  </div>
</template>