<script setup>
import { ref } from 'vue'

const question = ref('什么是力的分解？为什么要正交分解？')
const answer = ref('')
const loading = ref(false)

async function ask() {
  loading.value = true
  answer.value = ''
  try {
    const r = await fetch('/api/answer', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ student_id: 1, question: question.value, kp_names: ['力的分解'] })
    })
    const data = await r.json()
    answer.value = data.answer
  } catch (e) {
    answer.value = '请求失败：' + e.message + '（确认 Java:8080 和 Python:8000 在跑）'
  } finally { loading.value = false }
}
</script>

<template>
  <div class="card">
    <h2>向学习伴侣提问（RAG 条件化回答）</h2>
    <textarea v-model="question" rows="3" style="width:100%; padding:10px; border-radius:8px; border:1px solid #ddd; font-size:14px;"></textarea>
    <button @click="ask" :disabled="loading" style="margin-top:10px; padding:8px 20px; border:none; border-radius:8px; background:#2563eb; color:white; font-size:14px; cursor:pointer;">
      {{ loading ? '思考中…' : '提问' }}
    </button>
    <pre v-if="answer" class="answer">{{ answer }}</pre>
  </div>
</template>

<style scoped>
.answer { white-space: pre-wrap; background: #f8f9fa; border-radius: 8px; padding: 12px; font-size: 14px; line-height: 1.7; margin-top: 12px; }
</style>
