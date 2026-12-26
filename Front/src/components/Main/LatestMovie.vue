<template>
  <section v-if="recentMovies.length" class="recent">
    <header class="recent-header">
      <h2>최근 개봉작</h2>
      <RouterLink :to="{ name: 'movie' }">전체 보기 ›</RouterLink>
    </header>

    <div class="recent-grid">
      <RouterLink
        v-for="movie in recentMovies"
        :key="movie.id"
        class="recent-card"
        :to="{ name: 'moviedetail', params: { movieId: movie.id } }"
      >
        <div class="recent-poster">
          <img
            v-if="movie.poster"
            :src="'https://image.tmdb.org/t/p/w185/' + movie.poster"
            alt=""
            loading="lazy"
          >
        </div>

        <div class="recent-copy">
          <h3>{{ movie.title }}</h3>
          <p v-if="movie.released_date" class="date">{{ movie.released_date }} 개봉</p>
          <p class="overview">{{ movie.overview?.trim() || '아직 이 영화의 한국어 이야기가 도착하지 않았어요.' }}</p>
        </div>
      </RouterLink>
    </div>
  </section>
</template>

<script setup>
import { computed } from 'vue';

const props = defineProps({
  sortedMovies: { type: Array, required: true },
});

const recentMovies = computed(() => props.sortedMovies.slice(5, 9));
</script>

<style scoped>
.recent {
  padding: clamp(16px, 3vw, 26px);
  border-radius: 18px;
  background: #161923;
  color: #f5f5f7;
}

.recent-header {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 16px;
}

h2 {
  margin: 0;
  font-size: clamp(1.25rem, 2.5vw, 1.6rem);
  font-weight: 750;
}

.recent-header a {
  color: #d0d4e1;
  font-size: .875rem;
  text-decoration: none;
}

.recent-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}

.recent-card {
  display: grid;
  grid-template-columns: 70px minmax(0, 1fr);
  align-items: center;
  gap: 14px;
  padding: 10px;
  border: 1px solid #2b303e;
  border-radius: 12px;
  background: #202430;
  color: inherit;
  text-decoration: none;
}

.recent-card:hover {
  background: #292e3b;
}

.recent-poster {
  overflow: hidden;
  aspect-ratio: 2 / 3;
  border-radius: 7px;
  background: #292e3b;
}

.recent-poster img {
  display: block;
  width: 100%;
  height: 100%;
  object-fit: cover;
}

h3 {
  margin: 0 0 5px;
  font-size: 1rem;
  font-weight: 700;
}

.date {
  margin: 0 0 6px;
  color: #aab0bf;
  font-size: .8rem;
}

.overview {
  overflow: hidden;
  margin: 0;
  color: #d6d9e2;
  font-size: .85rem;
  text-overflow: ellipsis;
  white-space: nowrap;
}

@media (max-width: 767px) {
  .recent-grid {
    grid-template-columns: 1fr;
  }
}
</style>