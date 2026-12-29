<template>
  <section>
    <h2>{{ store.userNickname }} 님을 위한 영화 추천</h2>
    <p>평가한 영화를 바탕으로 골랐어요.</p>
    <MovieCards :movies="recommendationMovies" :reasons="store.recommendationReasons" />
  </section>
</template>

<script setup>
import MovieCards from './MovieCards.vue';
import { useMovieStore } from '@/stores/counter';
defineProps({ recommendationMovies: { type: Array, required: true } });
const store = useMovieStore();
</script>

<style scoped>
h2 { display: flex; align-items: center; gap: 16px; text-align: center; font-size: clamp(1.2rem, 3vw, 1.65rem); font-weight: 700; }
h2::before, h2::after { content: ''; flex: 1; height: 1px; background: #657087; }
p { color: #cbd4e4; }
:deep(.poster-grid) {
  max-width: 1000px;
  margin-inline: auto;
  gap: clamp(20px, 4vw, 32px) clamp(14px, 3vw, 28px);
}
</style>
