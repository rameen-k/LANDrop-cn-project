<!--
WHAT THIS FILE DOES:
Displays the 3-field record submission form and the table of stored records
for the logged-in user (or all users if logged in as admin).

HOW IT WORKS:
1. On page load, fetchRecords() calls GET /api/v1/records (or /api/v1/admin/records
   when currentUser.role === 'admin') and displays each row in a table.
2. Submitting the form sends the 3 fields to POST /api/v1/records and refreshes
   the list.
-->

<script setup>
import { onMounted, ref } from 'vue'

const props = defineProps({
  currentUser: Object,
})

const title = ref('')
const category = ref('General')
const notes = ref('')
const records = ref([])
const errorMessage = ref('')

async function fetchRecords() {
  errorMessage.value = ''
  const url =
    props.currentUser && props.currentUser.role === 'admin'
      ? '/api/v1/admin/records'
      : '/api/v1/records'

  const response = await fetch(url, {
    credentials: 'include',
  })
  const result = await response.json()
  if (response.ok && result.success) {
    records.value = result.data
  }
}

async function handleCreate() {
  errorMessage.value = ''

  const response = await fetch('/api/v1/records', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    credentials: 'include',
    body: JSON.stringify({
      title: title.value,
      category: category.value,
      notes: notes.value,
    }),
  })

  const result = await response.json()
  if (!response.ok || !result.success) {
    errorMessage.value = result.error || 'Failed to save record'
    return
  }

  title.value = ''
  category.value = 'General'
  notes.value = ''
  await fetchRecords()
}

onMounted(fetchRecords)
</script>

<template>
  <div>
    <h2>Add New Record</h2>
    <p v-if="errorMessage" class="error">{{ errorMessage }}</p>

    <form @submit.prevent="handleCreate">
      <div class="form-group">
        <label>Title</label>
        <input v-model="title" type="text" required />
      </div>

      <div class="form-group">
        <label>Category</label>
        <select v-model="category">
          <option value="General">General</option>
          <option value="Lab">Lab</option>
          <option value="Personal">Personal</option>
        </select>
      </div>

      <div class="form-group">
        <label>Notes</label>
        <textarea v-model="notes" rows="3" required></textarea>
      </div>

      <button type="submit">Save Record</button>
    </form>

    <hr />

    <h2>Stored Records</h2>
    <p v-if="records.length === 0">No records saved yet.</p>

    <table v-else>
      <thead>
        <tr>
          <th>ID</th>
          <th>Title</th>
          <th>Category</th>
          <th>Notes</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="item in records" :key="item.id">
          <td>{{ item.id }}</td>
          <td>{{ item.title }}</td>
          <td>{{ item.category }}</td>
          <td>{{ item.notes }}</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>