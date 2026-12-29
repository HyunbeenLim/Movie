<template>
  <div class="poster-grid">
    <article v-for="movie in movies" :key="movie.id" class="movie-card">
      <RouterLink class="movie-link" :to="{ name: 'moviedetail', params: { movieId: movie.id } }">
        <div class="poster">
          <span>포스터 없음</span>
          <img
            v-if="movie.poster"
            :src="'https://image.tmdb.org/t/p/w342/' + movie.poster"
            alt=""
            loading="lazy"
            @error="$event.target.hidden = true"
          >
        </div>
        <h3>{{ movie.title }}</h3>
        <small v-if="movie.released_date">{{ movie.released_date.slice(0, 4) }}</small>
      </RouterLink>
      <details v-if="reasons?.[movie.id]" class="reason">
        <summary>추천 이유</summary>
        <p>좋아요를 누른 〈{{ reasons[movie.id] }}〉과 같은 취향 묶음이 이 영화의 추천 점수에 가장 크게 기여했어요.</p>
      </details>
      <BookmarkButton :movie="movie" />
      <MovieRatingButtons
        v-if="showRatings"
        :movie="movie"
        @rated="emit('rated', $event)"
      />
    </article>
  </div>
</template>

<script setup>
import BookmarkButton from './BookmarkButton.vue';
import MovieRatingButtons from './MovieRatingButtons.vue';

defineProps({
  movies: { type: Array, required: true },
  reasons: Object,
  showRatings: { type: Boolean, default: true },
});
const emit = defineEmits(['rated']);
</script>

<style scoped>
.reason { font-size: .83rem; margin-top: 6px; line-height: 1.6; }
.reason summary { color: var(--accent, #ebc883); cursor: pointer; }
.reason p { margin: 6px 0; word-break: keep-all; }
.poster-grid { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 22px 16px; }
.movie-card { position:relative; min-width: 0; }
.movie-link { display: block; color: inherit; text-decoration: none; }
.poster { position: relative; display: grid; place-items: center; aspect-ratio: 2 / 3; overflow: hidden; border-radius: 12px; background: #303a4b; color: #c1c9d7; }
.poster img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; background: #303a4b; }
.movie-link:hover img { opacity: .85; }
h3 { margin: 10px 0 2px; font-size: 1rem; line-height: 1.4; overflow-wrap: anywhere; }
small { color: #c1c9d7; }
@media (max-width: 991px) { .poster-grid { grid-template-columns: repeat(3, minmax(0, 1fr)); } }
@media (max-width: 575px) { .poster-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
</style>
