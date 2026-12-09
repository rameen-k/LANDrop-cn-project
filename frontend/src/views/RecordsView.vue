cat << 'EOF' > ~/LANDrop-cn-project/frontend/src/views/RecordsView.vue
<!--
WHAT THIS FILE DOES:
Displays the 3-field record submission form, the table of stored records
(decrypted by the backend), and the admin user list when logged in as admin.

HOW IT WORKS:
1. Calls GET /api/v1/records on load to fetch the current user's records
   (or all records if role === "admin").
2. Submits the 3 form fields to POST /api/v1/records using { name, phone }.
3. Allows deleting a record via DELETE /api/v1/records/{id}.
-->

<script setup>
import { onMounted, ref } from 'vue'

const props = defineProps({
  currentUser: Object,
})

const fullName = ref('')
const label = ref('Personal')
const phone = ref('')
const records = ref([])
const users = ref([])
const errorMessage = ref('')

async function fetchRecords() {
  errorMessage.value = ''
  const response = await fetch('/api/v1/records', {
    credentials: 'include',
  })
  const result = await response.json()
  if (response.ok && result.success) {
    records.value = result.data
  } else {
    errorMessage.value = result.error || 'Could not load records'
  }
}

async function fetchAllUsers() {
  if (!props.currentUser || props.currentUser.role !== 'admin') return
  const response = await fetch('/api/v1/admin/users', {
    credentials: 'include',
  })
  const result = await response.json()
  if (response.ok && result.success) {
    users.value = result.data
  }
}

async function handleCreate() {
  errorMessage.value = ''

  const response = await fetch('/api/v1/records', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    credentials: 'include',
    body: JSON.stringify({
      name: `${fullName.value.trim()} (${label.value})`,
      phone: phone.value.trim(),
    }),
  })

  const result = await response.json()
  if (!response.ok || !result.success) {
    errorMessage.value = result.error || 'Failed to save record'
    return
  }

  fullName.value = ''
  label.value = 'Personal'
  phone.value = ''
  await fetchRecords()
}

async function handleDelete(recordId) {
  errorMessage.value = ''
  const response = await fetch(`/api/v1/records/${recordId}`, {
    method: 'DELETE',
    credentials: 'include',
  })
  const result = await response.json()
  if (!response.ok || !result.success) {
    errorMessage.value = result.error || 'Failed to delete record'
    return
  }
  await fetchRecords()
}

onMounted(async () => {
  await fetchRecords()
  await fetchAllUsers()
})
</script>

<template>
  <div>
    <h2>Add New Record</h2>
    <p v-if="errorMessage" class="error">{{ errorMessage }}</p>

    <form @submit.prevent="handleCreate">
      <div class="form-group">
        <label>Contact Name</label>
        <input v-model="fullName" type="text" placeholder="Ali Khan" required />
      </div>

      <div class="form-group">
        <label>Category</label>
        <select v-model="label">
          <option value="Personal">Personal</option>
          <option value="Lab">Lab</option>
          <option value="Work">Work</option>
        </select>
      </div>

      <div class="form-group">
        <label>Phone Number (Encrypted in DB)</label>
        <input v-model="phone" type="text" placeholder="0300-1234567" required />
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
          <th>Name</th>
          <th>Phone</th>
          <th>User ID</th>
          <th>Action</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="item in records" :key="item.id">
          <td>{{ item.id }}</td>
          <td>{{ item.name }}</td>
          <td>{{ item.phone }}</td>
          <td>{{ item.user_id }}</td>
          <td>
            <button type="button" @click="handleDelete(item.id)">Delete</button>
          </td>
        </tr>
      </tbody>
    </table>

    <div v-if="currentUser && currentUser.role === 'admin' && users.length > 0">
      <hr />
      <h2>All Registered Users (Admin View)</h2>
      <table>
        <thead>
          <tr>
            <th>ID</th>
            <th>Email</th>
            <th>Role</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="u in users" :key="u.id">
            <td>{{ u.id }}</td>
            <td>{{ u.email }}</td>
            <td>{{ u.role }}</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>
EOF