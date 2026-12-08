<template>
  <div class="home-background">
    <main class="container movie-home">
      <section v-if="featuredMovie" class="featured" aria-label="최신작 소개">
        <div class="featured-copy">
          <p class="featured-label">최신 개봉작</p>
          <h1>{{ featuredMovie.title }}</h1>
          <p class="featured-date">{{ featuredMovie.released_date }} 개봉</p>
          <p v-if="featuredMovie.overview" class="featured-overview">
            {{ featuredMovie.overview }}
          </p>

          <div class="d-flex flex-wrap gap-2">
            <RouterLink
              class="btn btn-light"
              :to="{ name: 'moviedetail', params: { movieId: featuredMovie.id } }"
            >
              상세 보기
            </RouterLink>
            <a
              v-if="featuredMovie.youtube_key"
              class="btn btn-outline-light"
              :href="'https://www.youtube.com/watch?v=' + featuredMovie.youtube_key"
              target="_blank"
              rel="noopener noreferrer"
            >
              예고편 보기
            </a>
          </div>

          <div v-if="featuredMovies.length > 1" class="featured-controls">
            <button
              type="button"
              class="btn btn-outline-light"
              aria-label="이전 영화"
              @click="moveFeatured(-1)"
            >‹</button>
            <span aria-live="polite">
              {{ featuredIndex + 1 }} / {{ featuredMovies.length }}
            </span>
            <button
              type="button"
              class="btn btn-outline-light"
              aria-label="다음 영화"
              @click="moveFeatured(1)"
            >›</button>
          </div>
        </div>

        <img
          v-if="featuredMovie.poster"
          class="featured-poster"
          :src="'https://image.tmdb.org/t/p/w500/' + featuredMovie.poster"
          :alt="featuredMovie.title + ' 포스터'"
        >
      </section>

      <section class="taste-section" aria-label="내 취향 추천">
        <RecommendMovie
          v-if="store.isLogin && remainingRatings === 0 && recommendationMovies.length"
          :recommendation-movies="recommendationMovies"
        />

        <div v-else class="taste-panel">
          <h2>내 취향 추천</h2>

          <template v-if="!store.isLogin">
            <p>로그인하고 영화를 평가하면 취향에 맞는 영화를 추천해 드려요.</p>
            <RouterLink class="btn btn-light" :to="{ name: 'login' }">
              로그인
            </RouterLink>
          </template>

          <template v-else-if="remainingRatings > 0">
            <p role="status">
              영화 <strong>{{ remainingRatings }}편</strong>을 더 평가하면 추천을 받을 수 있어요.
            </p>
            <p class="taste-hint">좋아요와 싫어요 모두 평가에 포함돼요.</p>
            <RouterLink class="btn btn-light" :to="{ name: 'movie' }">
              영화 평가하기
            </RouterLink>
          </template>

          <p v-else role="status">취향에 맞는 영화를 찾는 중이에요.</p>
        </div>
      </section>

    </main>
  </div>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue';
import RecommendMovie from '@/components/Main/RecommendMovie.vue';
import { useMovieStore } from '@/stores/counter';

const store = useMovieStore();

const sortedMovies = computed(() =>
  [...store.movies].sort((a, b) =>
    (b.released_date || '').localeCompare(a.released_date || '')
  )
);

const featuredMovies = computed(() => sortedMovies.value.slice(0, 5));
const featuredIndex = ref(0);
const featuredMovie = computed(() => featuredMovies.value[featuredIndex.value]);

function moveFeatured(direction) {
  const count = featuredMovies.value.length;
  featuredIndex.value = (featuredIndex.value + direction + count) % count;
}

watch(() => featuredMovies.value.length, (count) => {
  if (featuredIndex.value >= count) featuredIndex.value = 0;
});

const remainingRatings = computed(() =>
  Math.max(0, 10 - store.like_unlike_total)
);

const recommendationMovies = computed(() => {
  const moviesById = new Map(store.movies.map(movie => [movie.id, movie]));
  return (store.recommendationsIds ?? []).map(id => moviesById.get(id)).filter(Boolean);
});

onMounted(() => {
  store.getMovies();
  store.getRecommendations();
});

watch(() => store.isLogin, (isLogin) => {
  store.getMovies();
  if (isLogin) store.getRecommendations();
});
</script>

<style scoped>
.movie-home {
  padding-block: 24px 48px;
}
.home-background {
  min-height: 100vh;
  background: #242B3D;
  color: #f5f5f7;
}

.featured-label {
  margin-bottom: 10px;
  color: #b8caff;
  font-size: 0.875rem;
  font-weight: 700;
}

.featured {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(160px, 270px);
  align-items: center;
  gap: clamp(24px, 5vw, 72px);
  min-height: 440px;
  padding: clamp(24px, 5vw, 64px);
  border-radius: 24px;
  background: linear-gradient(120deg, #14141e, #292842);
  color: #fff;
}

.featured h1 {
  margin-bottom: 16px;
  font-size: clamp(2rem, 5vw, 4rem);
  font-weight: 800;
  letter-spacing: -0.035em;
}

.featured-date,
.featured-overview,
.taste-hint {
  color: #d1cfdf;
}

.featured-overview {
  display: -webkit-box;
  overflow: hidden;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 3;
  line-clamp: 3;
}

.featured-poster {
  width: 100%;
  aspect-ratio: 2 / 3;
  object-fit: cover;
  border-radius: 14px;
  box-shadow: 0 12px 30px #0006;
}

.featured-controls {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-top: 24px;
}

.taste-section {
  margin-block: 28px;
}

.taste-panel {
  padding: 24px;
  border-radius: 16px;
  background: #1d1d2b;
  color: #fff;
}

.taste-panel h2 {
  font-size: 1.4rem;
  font-weight: 700;
}

.taste-hint {
  font-size: .875rem;
}

@media (max-width: 575px) {
  .featured {
    grid-template-columns: 1fr;
    min-height: auto;
  }

  .featured-poster {
    grid-row: 1;
    max-width: 160px;
    justify-self: center;
  }
}
</style>