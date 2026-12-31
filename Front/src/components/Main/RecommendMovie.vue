<template>
  <section>
    <header class="spread-title"><h2>{{ store.userNickname }} 님을 위한 영화 추천</h2>
    <RouterLink class="guide-link" :to="{name:'guide'}">어떻게 골랐나요? ↗</RouterLink></header>
    <MovieCards :movies="recommendationMovies" />
  </section>
</template>

<script setup>
import MovieCards from './MovieCards.vue';
import { useMovieStore } from '@/stores/counter';
defineProps({ recommendationMovies: { type: Array, required: true } });
const store = useMovieStore();
</script>

