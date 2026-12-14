<template>
  <div>
      <div class="rating-buttons">
        <button
          v-for="rating in ratings"
          :key="rating.value"
          type="button"
          :aria-label="movie.title + ' ' + rating.label"
          :aria-pressed="Boolean(movie[rating.field])"
          :disabled="pending"
          @click="rate(rating.value)"
        >
          <svg viewBox="0 0 24 24" width="19" height="19" aria-hidden="true" :class="{ 'thumb-down': rating.value === 0 }">
            <path d="M7 10v10H3V10h4zm0 0 4-8c2 0 3 1 3 3l-1 4h5a2 2 0 0 1 2 2.4l-1.4 7a2 2 0 0 1-2 1.6H7" />
          </svg>
        </button>
      </div>
      <small v-if="failed" role="alert">평가를 저장하지 못했어요.</small>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import { useMovieStore } from '@/stores/counter';

const props = defineProps({ movie: { type: Object, required: true } });
const emit = defineEmits(['rated']);
const store = useMovieStore();
const pending = ref(false);
const failed = ref(false);
const ratings = [
  { value: 1, label: '좋아요', field: 'is_liked' },
  { value: 0, label: '싫어요', field: 'is_disliked' },
];

async function rate(value) {
  if (pending.value) return;
  const movie = props.movie;
  pending.value = true;
  failed.value = false;
  try {
    const result = await store.movieLike(movie.id, value);
    if (!result) {
      failed.value = store.isLogin;
      return;
    }
    movie.is_liked = result.isLike;
    movie.is_disliked = result.isDislike;
    emit('rated', movie);
  } finally {
    pending.value = false;
  }
}
</script>

<style scoped>
.rating-buttons { display: flex; flex-wrap: wrap; gap: 4px; margin-top: 4px; }
.rating-buttons button { min-height: 40px; border: 0; padding: 3px 8px; border-radius: 6px; background: transparent; color: #d1d7e4; font-size: .8rem; }
.rating-buttons svg { fill: none; stroke: currentColor; stroke-width: 1.6; stroke-linejoin: round; }
.rating-buttons .thumb-down { transform: rotate(180deg); }
.rating-buttons button:hover { color: #fff; }
.rating-buttons button[aria-pressed="true"] { color: #fff; }
.rating-buttons button[aria-pressed="true"] svg { fill: currentColor; stroke: #fff; }
.rating-buttons button { min-width: 40px; }
small { color: #ffb9b9; }
</style>
