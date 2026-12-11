<template>
  <section class="recommendations">
    <h2>{{ store.userNickname }} 님을 위한 영화 추천</h2>
    <p class="recommendation-intro">평가한 영화를 바탕으로 골랐어요</p>

    <div class="poster-grid">
      <article v-for="movie in recommendationMovies" :key="movie.id">
        <RouterLink
          class="movie-link"
          :to="{ name: 'moviedetail', params: { movieId: movie.id } }"
        >
          <div class="poster">
            <img
              v-if="movie.poster"
              :src="'https://image.tmdb.org/t/p/w342/' + movie.poster"
              alt=""
              loading="lazy"
            >
          </div>

          <h3>{{ movie.title }}</h3>
          <span v-if="movie.released_date" class="year">
            {{ movie.released_date.slice(0, 4) }}
          </span>
        </RouterLink>

        <div class="rating-buttons">
          <button
            type="button"
            :aria-label="`${movie.title} 좋아요`"
            :aria-pressed="Boolean(movie.is_liked)"
            @click="store.movieLike(movie.id, 1)"
          >
            <i
              class="fa-thumbs-up"
              :class="movie.is_liked ? 'fa-solid' : 'fa-regular'"
              aria-hidden="true"
            ></i>
          </button>

          <button
            type="button"
            :aria-label="`${movie.title} 싫어요`"
            :aria-pressed="Boolean(movie.is_disliked)"
            @click="store.movieLike(movie.id, 0)"
          >
            <i
              class="fa-thumbs-down"
              :class="movie.is_disliked ? 'fa-solid' : 'fa-regular'"
              aria-hidden="true"
            ></i>
          </button>
        </div>
      </article>
    </div>
  </section>
</template>

<script setup>
import { useMovieStore } from '@/stores/counter';

defineProps({
  recommendationMovies: { type: Array, required: true },
});

const store = useMovieStore();
</script>

<style scoped>
.recommendations {
  color: #f5f5f7;
}

.recommendations > h2 {
  display: flex;
  align-items: center;
  gap: clamp(8px, 2vw, 18px);
  margin: 0 0 8px;
  color: #f3ecdf;
  font-size: clamp(1.25rem, 2.5vw, 1.6rem);
  font-weight: 700;
  text-align: center;
}

.recommendations > h2::before,
.recommendations > h2::after {
  content: '';
  flex: 1;
  min-width: 12px;
  height: 1px;
  background: #657087;
}

.recommendation-intro {
  margin: 0;
  color: #d1d7e4;
}

.poster-grid {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 24px 16px;
  margin-top: 18px;
}

.movie-link {
  display: block;
  color: inherit;
  text-decoration: none;
}

.poster {
  overflow: hidden;
  aspect-ratio: 2 / 3;
  border-radius: 10px;
  background: #222531;
}

.poster img {
  display: block;
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: opacity .2s;
}

.movie-link:hover img {
  opacity: .85;
}

.movie-link h3 {
  margin: 9px 0 2px;
  font-size: .95rem;
  font-weight: 700;
}

.year {
  color: #b0b7c7;
  font-size: .8rem;
}

.rating-buttons {
  display: flex;
  gap: 6px;
  margin-top: 6px;
}

.rating-buttons button {
  display: grid;
  place-items: center;
  width: 44px;
  height: 44px;
  border: 0;
  border-radius: 8px;
  background: transparent;
  color: #c7cad4;
}

.rating-buttons button:hover,
.rating-buttons button[aria-pressed="true"] {
  background: #303a50;
  color: #fff;
}

.model-guide {
  margin-top: 24px;
  border-top: 1px solid #414b62;
}

.model-guide summary {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 15px 4px;
  color: #d8dce8;
  font-size: .95rem;
  font-weight: 700;
  list-style: none;
  cursor: pointer;
}

.model-guide summary::-webkit-details-marker {
  display: none;
}

.model-guide summary:hover,
.model-guide summary:focus-visible {
  color: #fff;
}

.summary-chevron {
  flex-shrink: 0;
  width: 9px;
  height: 9px;
  margin-right: 4px;
  border-right: 2px solid currentColor;
  border-bottom: 2px solid currentColor;
  transform: rotate(45deg);
}

.model-guide[open] .summary-chevron {
  transform: rotate(225deg);
}

.model-steps {
  --step-gap: 36px;

  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: var(--step-gap);
  margin: 0;
  padding: 0;
  list-style: none;
}

.model-steps li {
  position: relative;
  padding: 18px;
  border: 1px solid #414b62;
  border-radius: 12px;
  background: #2c3549;
}

.model-steps h3 {
  margin: 0 0 9px;
  color: #f5f5f7;
  font-size: 1rem;
  line-height: 1.4;
}

.model-steps p {
  margin: 0;
  color: #d1d7e4;
  font-size: .9rem;
  line-height: 1.7;
  word-break: keep-all;
}

.step-arrow {
  position: absolute;
  top: 50%;
  left: calc(100% + 1px);
  width: var(--step-gap);
  color: #bac4d9;
  font-family: system-ui, sans-serif;
  font-size: 1.25rem;
  line-height: var(--step-gap);
  text-align: center;
  transform: translateY(-50%);
}

@media (max-width: 991px) {
  .poster-grid {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
}

@media (max-width: 767px) {
  .model-steps {
    grid-template-columns: 1fr;
  }

  .step-arrow {
    top: calc(100% + 1px);
    left: 50%;
    transform: translateX(-50%) rotate(90deg);
  }
}

@media (max-width: 575px) {
  .poster-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}
.model-update-note {
  margin: 14px 0 0;
  padding: 12px 0;
  color: #c7cfdf;
  font-size: .875rem;
  line-height: 1.8;
}

.model-update-note strong {
  color: #f5f5f7;
}
</style>