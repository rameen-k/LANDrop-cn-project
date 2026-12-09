/*
WHAT THIS FILE DOES:
Defines all URL routes for our frontend (/register, /login, /change-password,
and /records) and protects private pages from logged-out visitors.

HOW IT WORKS:
Before opening any page, router.beforeEach calls GET /api/v1/auth/me to check
whether the browser has a valid login cookie. If not logged in, it redirects
the user to /login.
*/

import { createRouter, createWebHistory } from 'vue-router'
import RegisterView from '../views/RegisterView.vue'
import LoginView from '../views/LoginView.vue'
import ChangePasswordView from '../views/ChangePasswordView.vue'
import RecordsView from '../views/RecordsView.vue'

const routes = [
  { path: '/', redirect: '/records' },
  { path: '/register', component: RegisterView },
  { path: '/login', component: LoginView },
  { path: '/change-password', component: ChangePasswordView, meta: { requiresAuth: true } },
  { path: '/records', component: RecordsView, meta: { requiresAuth: true } },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach(async (to) => {
  const response = await fetch('/api/v1/auth/me', {
    credentials: 'include',
  })
  const isLoggedIn = response.ok

  if (to.meta.requiresAuth && !isLoggedIn) {
    return '/login'
  }
  if ((to.path === '/login' || to.path === '/register') && isLoggedIn) {
    return '/records'
  }
  return true
})

export default router