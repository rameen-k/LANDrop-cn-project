<!--
WHAT THIS FILE DOES:
Provides the main layout shell, top navigation bar, and shared basic CSS for
every page in the application.

HOW IT WORKS:
Whenever the route changes, it calls GET /api/v1/auth/me so the frontend knows
the currently logged-in user's email and role (since JavaScript cannot read
the HttpOnly cookie directly). Clicking Logout calls POST /api/v1/auth/logout.
-->

<script setup>
import { ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'

const route = useRoute()
const router = useRouter()
const currentUser = ref(null)

async function loadCurrentUser() {
  const response = await fetch('/api/v1/auth/me', {
    credentials: 'include',
  })
  if (response.ok) {
    const result = await response.json()
    currentUser.value = result.data
  } else {
    currentUser.value = null
  }
}

async function handleLogout() {
  await fetch('/api/v1/auth/logout', {
    method: 'POST',
    credentials: 'include',
  })
  currentUser.value = null
  router.push('/login')
}

watch(() => route.path, loadCurrentUser, { immediate: true })
</script>

<template>
  <div class="container">
    <nav class="navbar">
      <strong>CN Lab App</strong>

      <div v-if="currentUser" class="nav-links">
        <span>{{ currentUser.email }} ({{ currentUser.role }})</span>
        <router-link to="/records">Records</router-link>
        <router-link to="/change-password">Change Password</router-link>
        <button type="button" @click="handleLogout">Logout</button>
      </div>

      <div v-else class="nav-links">
        <router-link to="/login">Login</router-link>
        <router-link to="/register">Register</router-link>
      </div>
    </nav>

    <main>
      <router-view :current-user="currentUser" />
    </main>
  </div>
</template>

<style>
body {
  font-family: Arial, sans-serif;
  background: #f5f6f8;
  margin: 0;
  padding: 20px;
}
.container {
  max-width: 760px;
  margin: 0 auto;
  background: #ffffff;
  padding: 20px;
  border: 1px solid #dcdcdc;
  border-radius: 6px;
}
.navbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-bottom: 14px;
  margin-bottom: 20px;
  border-bottom: 1px solid #e0e0e0;
}
.nav-links {
  display: flex;
  gap: 12px;
  align-items: center;
}
.form-group {
  margin-bottom: 12px;
}
label {
  display: block;
  margin-bottom: 4px;
  font-weight: bold;
}
input, select, textarea {
  width: 100%;
  padding: 8px;
  box-sizing: border-box;
  border: 1px solid #cccccc;
  border-radius: 4px;
}
button {
  padding: 8px 14px;
  cursor: pointer;
}
.error {
  color: #b00020;
  margin-bottom: 12px;
}
.success {
  color: #1b5e20;
  margin-bottom: 12px;
}
table {
  width: 100%;
  border-collapse: collapse;
  margin-top: 14px;
}
th, td {
  border: 1px solid #dcdcdc;
  padding: 8px;
  text-align: left;
}
</style>