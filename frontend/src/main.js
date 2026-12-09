/*
WHAT THIS FILE DOES:
Starts the Vue 3 web application, attaches our page router, and renders the
root App.vue component inside index.html.
*/

import { createApp } from 'vue'
import App from './App.vue'
import router from './router'

const app = createApp(App)
app.use(router)
app.mount('#app')