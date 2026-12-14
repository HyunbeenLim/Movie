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
      <div v-if="showRatings" class="rating-buttons">
        <button
          v-for="rating in ratings"
          :key="rating.value"
          type="button"
          :aria-label="movie.title + ' ' + rating.label"
          :aria-pressed="Boolean(movie[rating.field])"
          :disabled="pending[movie.id]"
          @click="rate(movie, rating.value)"
        >
          <svg viewBox="0 0 24 24" width="19" height="19" aria-hidden="true" :class="{ 'thumb-down': rating.value === 0 }">
            <path d="M7 10v10H3V10h4zm0 0 4-8c2 0 3 1 3 3l-1 4h5a2 2 0 0 1 2 2.4l-1.4 7a2 2 0 0 1-2 1.6H7" />
          </svg>
        </button>
      </div>
      <small v-if="errors[movie.id]" role="alert">평가를 저장하지 못했어요.</small>
    </article>
  </div>
</template>

<script setup>
import { reactive } from 'vue';
import { useMovieStore } from '@/stores/counter';

defineProps({
  movies: { type: Array, required: true },
  showRatings: { type: Boolean, default: true },
});
const emit = defineEmits(["rated"]);
const store = useMovieStore();
const pending = reactive({});
const errors = reactive({});
const ratings = [
  { value: 1, label: '좋아요', field: 'is_liked' },
  { value: 0, label: '싫어요', field: 'is_disliked' },
];

async function rate(movie, value) {
  if (pending[movie.id]) return;
  pending[movie.id] = true;
  errors[movie.id] = false;
  try {
    const result = await store.movieLike(movie.id, value);
    if (!result) {
      errors[movie.id] = store.isLogin;
      return;
    }
    movie.is_liked = result.isLike;
    movie.is_disliked = result.isDislike;
    emit("rated", movie);
  } finally {
    delete pending[movie.id];
  }
}
</script>

<style scoped>
.poster-grid { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 22px 16px; }
.movie-card { min-width: 0; }
.movie-link { display: block; color: inherit; text-decoration: none; }
.poster { position: relative; display: grid; place-items: center; aspect-ratio: 2 / 3; overflow: hidden; border-radius: 12px; background: #303a4b; color: #c1c9d7; }
.poster img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; background: #303a4b; }
.movie-link:hover img { opacity: .85; }
h3 { margin: 10px 0 2px; font-size: 1rem; line-height: 1.4; overflow-wrap: anywhere; }
small { color: #c1c9d7; }
.rating-buttons { display: flex; flex-wrap: wrap; gap: 4px; margin-top: 4px; }
.rating-buttons button { min-height: 40px; border: 0; padding: 3px 8px; border-radius: 6px; background: transparent; color: #d1d7e4; font-size: .8rem; }
.rating-buttons svg { fill: none; stroke: currentColor; stroke-width: 1.6; stroke-linejoin: round; }
.rating-buttons .thumb-down { transform: rotate(180deg); }
.rating-buttons button:hover { color: #fff; }
.rating-buttons button[aria-pressed="true"] { color: #fff; }
.rating-buttons button[aria-pressed="true"] svg { fill: currentColor; stroke: #fff; }
@media (max-width: 991px) { .poster-grid { grid-template-columns: repeat(3, minmax(0, 1fr)); } }
@media (max-width: 575px) { .poster-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
</style>
