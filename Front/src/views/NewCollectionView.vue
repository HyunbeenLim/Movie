<template>
  <main class="social-page new-collection">
    <RouterLink :to="{ name:'profile', query:{ tab:'collections' } }">← 내 컬렉션</RouterLink>
    <h1>새 컬렉션 만들기</h1>
    <CollectionForm @saved="item => $router.replace({ name:'collection', params:{ id:item.id } })" />
  </main>
</template>

<script setup>
import CollectionForm from '@/components/Social/CollectionForm.vue'
</script>

<style scoped>
.new-collection { max-width:660px; }
.new-collection > a { color:var(--muted); text-decoration:none; }
.new-collection > a:hover { text-decoration:underline; }
.new-collection h1 { padding-bottom:20px; border-bottom:1px solid var(--line); }
.new-collection :deep(.collection-form) { gap:20px; margin-top:28px; }
.new-collection :deep(small) { color:var(--muted); }
</style>
