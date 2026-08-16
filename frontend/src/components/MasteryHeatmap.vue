<script setup>
import { ref, onMounted } from 'vue'

const student = ref(null)
const mastery = ref([])

onMounted(async () => {
  const students = await (await fetch('/api/students')).json()
  if (students.length) {
    student.value = students[0]
    const data = await (await fetch(`/api/students/${students[0].id}/mastery`)).json()
    mastery.value = data.mastery
  }
})

function color(m) { return `hsl(${Math.round(m * 120)}, 70%, 45%)` }
</script>

<template>
  <div class="card">
    <h2>掌握度热力图 — {{ student?.name || '加载中…' }}</h2>
    <div class="heatmap">
      <div v-for="k in mastery" :key="k.kp_id" class="cell" :style="{ background: color(k.mastery) }">
        <span class="name">{{ k.name }}</span>
        <span class="val">{{ (k.mastery * 100).toFixed(0) }}%</span>
      </div>
    </div>
    <p class="hint">红=未掌握 · 黄=中等 · 绿=掌握（遗忘曲线实时计算）</p>
  </div>
</template>

<style scoped>
.heatmap { display: grid; gap: 8px; }
.cell { display: flex; justify-content: space-between; align-items: center; padding: 12px 14px; border-radius: 8px; color: white; font-weight: 600; }
.val { background: rgba(255,255,255,0.25); padding: 2px 8px; border-radius: 999px; font-size: 13px; }
.hint { color: #888; font-size: 12px; margin: 12px 0 0; }
</style>
