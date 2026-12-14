<template>
  <h1 class="profile-title">{{ store.userNickname }}</h1>
</template>

<script setup>
import { useMovieStore } from '@/stores/counter';
const store = useMovieStore();
</script>

<style scoped>
.profile-title { font-size: 2rem; margin-bottom: 24px; }
</style>
