<!--
WHAT THIS FILE DOES:
Displays the user registration page so new users can create an account.

HOW IT WORKS:
Collects email, password, and phone number, sends a POST request to
/api/v1/auth/register, and redirects to /login when registration succeeds.
-->

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const email = ref('')
const password = ref('')
const phone = ref('')
const errorMessage = ref('')

async function handleRegister() {
  errorMessage.value = ''

  const response = await fetch('/api/v1/auth/register', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    credentials: 'include',
    body: JSON.stringify({
      email: email.value,
      password: password.value,
      phone: phone.value,
    }),
  })

  const result = await response.json()
  if (!response.ok || !result.success) {
    errorMessage.value = result.error || 'Registration failed'
    return
  }

  router.push('/login')
}
</script>

<template>
  <div>
    <h2>Register</h2>
    <p v-if="errorMessage" class="error">{{ errorMessage }}</p>

    <form @submit.prevent="handleRegister">
      <div class="form-group">
        <label>Email</label>
        <input v-model="email" type="email" required />
      </div>

      <div class="form-group">
        <label>Password (min 6 characters)</label>
        <input v-model="password" type="password" minlength="6" required />
      </div>

      <div class="form-group">
        <label>Phone Number</label>
        <input v-model="phone" type="text" placeholder="0300-1234567" required />
      </div>

      <button type="submit">Create Account</button>
    </form>
  </div>
</template>