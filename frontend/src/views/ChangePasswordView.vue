<!--
WHAT THIS FILE DOES:
Allows a logged-in user to update their account password.

HOW IT WORKS:
Sends old_password and new_password to POST /api/v1/auth/change-password
using the active HttpOnly login cookie.
-->

<script setup>
import { ref } from 'vue'

const oldPassword = ref('')
const newPassword = ref('')
const errorMessage = ref('')
const successMessage = ref('')

async function handleChangePassword() {
  errorMessage.value = ''
  successMessage.value = ''

  const response = await fetch('/api/v1/auth/change-password', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    credentials: 'include',
    body: JSON.stringify({
      old_password: oldPassword.value,
      new_password: newPassword.value,
    }),
  })

  const result = await response.json()
  if (!response.ok || !result.success) {
    errorMessage.value = result.error || 'Could not change password'
    return
  }

  oldPassword.value = ''
  newPassword.value = ''
  successMessage.value = 'Password updated successfully.'
}
</script>

<template>
  <div>
    <h2>Change Password</h2>
    <p v-if="errorMessage" class="error">{{ errorMessage }}</p>
    <p v-if="successMessage" class="success">{{ successMessage }}</p>

    <form @submit.prevent="handleChangePassword">
      <div class="form-group">
        <label>Current Password</label>
        <input v-model="oldPassword" type="password" required />
      </div>

      <div class="form-group">
        <label>New Password (min 6 characters)</label>
        <input v-model="newPassword" type="password" minlength="6" required />
      </div>

      <button type="submit">Update Password</button>
    </form>
  </div>
</template>