<template>
  <div class="home-background">
    <main class="container movie-home">
      <h2 v-if="featuredMovie" class="featured-section-title">최신 개봉작</h2>
      <section v-if="featuredMovie" class="featured" aria-label="최신작 소개">
        <div class="featured-copy">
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
      <details ref="modelGuide" class="model-guide">
        <summary>
          <span>추천 모델 살펴보기</span>
          <span class="summary-chevron" aria-hidden="true"></span>
        </summary>

        <ol class="model-steps" role="list">
          <li>
            <h3>01. 영화 평가를 학습 데이터로</h3>
            <p>
              사이트에 평가가 쌓이기 전에도 추천할 수 있도록 영화 평점과 리뷰를
              수집했어요. 개별 평점은 긍정과 부정으로 나누고, 평점이 없는 리뷰는
              감성분석으로 분류해 학습에 사용했어요.
            </p>
            
          </li>

          <li>
            <h3>02. LDA로 취향의 패턴 찾기</h3>
            <p>
              LDA 기반 추천 모델을 Python으로 구현했어요.
              여러 사용자의 평가에서 함께 선호되는 영화의 패턴을
              찾아, 어떤 영화들이 비슷한 취향에 속하는지 학습해요.
            </p>
          
          </li>

          <li>
            <h3>03. 내 평가로 추천 목록 만들기</h3>
            <p>
              전체 평가로 학습한 토픽별 영화 분포를 미리 저장해요. 추천을
              요청하면 좋아요와 싫어요를 바탕으로 내 취향을 추정하고,
              아직 평가하지 않은 영화 중 내 취향에 맞는 10편을 골라요.
            </p>
          </li>
        </ol>
        <p class="model-update-note">
        <strong>첫 추천</strong> <span aria-hidden="true">→</span> 좋아요와 싫어요를 합쳐 영화 10편을 평가하면 받을 수 있어요.<br>
        <strong>추천 갱신</strong> <span aria-hidden="true">→</span> 마지막 추천 이후 영화 10편을 더 평가할 때마다, 지금까지의 평가를 바탕으로 다시 계산해요.
        </p>
      </details>
    </main>
    <footer class="site-footer">
      <div class="container footer-inner">
        <div>
          <RouterLink class="footer-brand" :to="{ name: 'home' }">
            필름 취향
          </RouterLink>
          <p>영화 평가를 바탕으로 취향에 맞는 작품을 추천합니다.</p>
        </div>

        <div class="footer-links">
          <a
            href="https://github.com/HyunbeenLim/Movie"
            target="_blank"
            rel="noopener noreferrer"
            aria-label="GitHub에서 필름 취향 소스 코드 보기 (새 탭)"
          >
            <i class="fa-brands fa-github" aria-hidden="true"></i>
            GitHub
          </a>
        </div>
      </div>
    </footer>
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
  background: #2b3342;
  color: #f5f5f7;
}

.featured-section-title {
  margin: 0 0 12px;
  color: #e1e5ef;
  font-size: 1.1rem;
  font-weight: 700;
}

.featured {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(160px, 270px);
  align-items: center;
  gap: clamp(24px, 5vw, 72px);
  min-height: 440px;
  padding: clamp(24px, 4vw, 48px);
  border-radius: 24px;
  background: linear-gradient(120deg, #14141e, #292842);
  color: #fff;
}

.featured h1 {
  margin-bottom: 16px;
  font-size: clamp(2rem, 3.5vw, 3.25rem);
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
.site-footer {
  border-top: 1px solid #414b62;
  background: #1e2535;
  color: #f3ecdf;
}

.footer-inner,
.footer-links {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 12px 24px;
}

.footer-inner {
  justify-content: space-between;
  padding-block: 22px;
}

.footer-brand {
  font-size: 1.25rem;
  font-weight: 700;
}

.footer-inner p {
  margin: 4px 0 0;
  color: #c2cada;
  font-size: .875rem;
}

.site-footer a,
.footer-links button {
  color: inherit;
  text-decoration: none;
}

.footer-links a,
.footer-links button {
  font-size: .9rem;
}

.model-steps {
  list-style: none;
}

.footer-links button {
  padding: 0;
  border: 0;
  background: transparent;
  font-family: inherit;
  cursor: pointer;
}

.footer-links a:hover,
.footer-links button:hover {
  text-decoration: underline;
  text-underline-offset: 4px;
}

</style>