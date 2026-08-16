<script setup>
import MasteryHeatmap from './components/MasteryHeatmap.vue'
import ChatBox from './components/ChatBox.vue'
</script>

<template>
  <div class="app">
    <h1>🧑‍🎓 AI 学习伴侣 · 学情看板</h1>
    <div class="grid">
      <MasteryHeatmap />
      <ChatBox />
    </div>
  </div>
</template>

<style>
* { box-sizing: border-box; }
body { margin: 0; font-family: system-ui, "Microsoft YaHei", sans-serif; background: #f4f5f7; color: #1a1a1a; }
.app { max-width: 960px; margin: 0 auto; padding: 24px; }
h1 { font-size: 22px; }
.grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-top: 16px; }
.card { background: white; border-radius: 12px; padding: 20px; box-shadow: 0 1px 4px rgba(0,0,0,0.08); }
h2 { font-size: 16px; margin: 0 0 14px; }
@media (max-width: 720px) { .grid { grid-template-columns: 1fr; } }
</style>
