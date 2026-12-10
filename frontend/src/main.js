/*
WHAT THIS FILE DOES:
Starts the Vue 3 web application, attaches our page router, and renders the
root App.vue component inside index.html.
*/

import './theme.css';
import { createApp } from 'vue'
import App from './App.vue'
import router from './router'

import './theme.css';
const app = createApp(App)
app.use(router)
app.mount('#app')