<template>
  <div class="shelf">
    <RouterLink v-for="item in items" :key="item.id" class="shelf-row"
      :to="{ name:'collection', params:{id:item.id} }">
      <div>
        <strong>{{ item.title }}</strong>
        <small>{{ item.nickname }} 님 · {{ item.count }}편 · {{ item.public ? '공개' : '비공개' }}</small>
        <p v-if="item.description">{{ item.description }}</p>
      </div>
      <span aria-hidden="true">→</span>
    </RouterLink>
    <p v-if="!items.length">{{ empty }}</p>
  </div>
</template>
<script setup>
defineProps({ items: Array, empty: String });
</script>
<style scoped>
.shelf-row { display:flex; justify-content:space-between; align-items:center; padding:18px 0; gap:12px; border-bottom:1px solid var(--line); color:inherit; text-decoration:none; overflow-wrap:anywhere; }
.shelf-row:hover strong { text-decoration:underline; }
small { display:block; margin-top:6px; color:var(--muted); }
p { margin:12px 0 0; }
</style>
