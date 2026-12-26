<template>
  <div class="home-background">
    <main class="container movie-home">
      <div v-if="featuredError" class="taste-panel" role="alert">
        <p>최신 개봉작을 불러오지 못했어요.</p>
        <button type="button" class="btn btn-outline-light" @click="loadFeatured">다시 시도</button>
      </div>
      <h2 v-if="featuredMovie" class="featured-section-title">최신 개봉작</h2>
      <section v-if="featuredMovie" class="featured" aria-label="최신작 소개">
        <div class="featured-copy">
          <h1>{{ featuredMovie.title }}</h1>
          <p v-if="featuredMovie.released_date" class="featured-date">{{ featuredMovie.released_date.replaceAll('-', '.') }} 개봉</p>
          <p class="featured-overview">
            {{ featuredMovie.overview?.trim() || '아직 이 영화의 한국어 이야기가 도착하지 않았어요.' }}
          </p>

          <div class="d-flex flex-wrap gap-2">
            <RouterLink
              class="btn btn-light"
              :to="{ name: 'moviedetail', params: { movieId: featuredMovie.id } }"
            >
              상세 보기
            </RouterLink>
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

        <div v-if="featuredMovie.poster" class="feature-art">
          <img
            class="featured-poster"
            :src="'https://image.tmdb.org/t/p/w500/' + featuredMovie.poster"
            :alt="featuredMovie.title + ' 포스터'"
          >
          <BookmarkButton :key="featuredMovie.id" :movie="featuredMovie" />
        </div>
      </section>

      <section id="recommendations" class="taste-section" aria-label="내 취향 추천">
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

          <template v-else-if="remainingRatings > 0 && !store.recommendationError">
            <p role="status">
              영화 <strong>{{ remainingRatings }}편</strong>을 더 평가하면 추천을 받을 수 있어요.
            </p>
            <RouterLink class="btn btn-light" :to="{ name: 'movie' }">
              영화 평가하기
            </RouterLink>
          </template>

          <template v-else-if="store.recommendationError || cardError">
            <p role="alert">추천 영화를 불러오지 못했어요.</p>
            <button type="button" class="btn btn-outline-light" @click="retryRecommendation">
              다시 시도
            </button>
          </template>
          <p v-else-if="store.recommendationsIds?.length === 0">지금 추천할 수 있는 영화가 없어요.</p>
          <p v-else role="status">취향에 맞는 영화를 찾는 중이에요.</p>
        </div>
      </section>
      <details class="model-guide">
      <summary>이 영화들은 어떻게 골랐나요?</summary>

      <ol class="model-steps" role="list">
        <li>
          <h3>영화에 평가 남기기</h3>
          <p>마음에 든 영화에는 좋아요, 취향에 맞지 않은 영화에는 싫어요를 눌러주세요.</p>
        </li>
        <li>
          <h3>내 취향과 닮은 패턴 찾기</h3>
          <p>
            LDA 모형은 여러 사람이 어떤 영화들을 함께 좋아했는지 미리 학습해요.
            내가 좋아요를 누른 영화들을 보고, 그중 어떤 패턴이 나와 가까운지 살펴봐요.
          </p>
        </li>
        <li>
          <h3>내가 좋아할 만한 영화 보여주기</h3>
          <p>
            알아낸 취향을 바탕으로 영화마다 얼마나 좋아할 만한지 점수를 매겨요.
            이미 평가한 영화는 빼고, 점수가 높은 순서대로 최대 10편을 보여줘요.
          </p>
        </li>
      </ol>

        <p class="model-timing">
          <span>10편 평가 → <strong>첫 추천</strong></span>
          <span>마지막 추천 이후 10편 더 평가 → <strong>추천 갱신</strong></span>
        </p>
      </details>
    </main>

    <footer class="site-footer">
      <div class="container footer-inner">
        <RouterLink class="footer-brand" :to="{ name: 'home' }">
          Triple H
        </RouterLink>
        <a
          class="footer-github"
          href="https://github.com/HyunbeenLim/Movie"
          target="_blank"
          rel="noopener noreferrer"
          aria-label="GitHub에서 Triple H 소스 코드 보기 (새 탭)"
        >
          <i class="fa-brands fa-github" aria-hidden="true"></i>
          GitHub
        </a>
      </div>
    </footer>
  </div>
</template>

<script setup>
import BookmarkButton from '@/components/Main/BookmarkButton.vue';
import axios from 'axios';
import { computed, onMounted, ref, watch } from 'vue';
import RecommendMovie from '@/components/Main/RecommendMovie.vue';
import { useMovieStore } from '@/stores/counter';

const store = useMovieStore();

const featuredMovies = ref([]);
const featuredError = ref(false);

async function loadFeatured() {
  featuredError.value = false;
  try {
    const { data } = await axios.get(`${store.API_URL}movies/`, { params: { latest: 1 } });
    featuredMovies.value = data;
  } catch {
    featuredError.value = true;
  }
}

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

const recommendationMovies = ref([]);
const cardError = ref(false);
const cardRetry = ref(0);

function retryRecommendation() {
  cardRetry.value++;
  store.getRecommendations();
}

watch([() => store.recommendationsIds, () => store.Token, cardRetry], async ([ids, token], _, onCleanup) => {
  const controller = new AbortController();
  onCleanup(() => controller.abort());
  recommendationMovies.value = [];
  cardError.value = false;
  if (!token || !ids?.length) return;

  try {
    const { data } = await axios.get(`${store.API_URL}movies/`, {
      params: { ids: ids.join(',') },
      headers: { Authorization: `Token ${token}` },
      signal: controller.signal,
    });
    if (!controller.signal.aborted) {
      recommendationMovies.value = data;
      cardError.value = !data.length;
    }
  } catch {
    if (!controller.signal.aborted) cardError.value = true;
  }
}, { immediate: true });

onMounted(loadFeatured);
watch(() => store.Token, token => { if (token) store.getRecommendations(); }, { immediate: true });
</script>

<style scoped>
.home-background {
  min-height: 100vh;
  background: #2b3342;
  color: #f5f5f7;
}

.movie-home {
  padding-block: 20px 36px;
}

.featured-section-title {
  display: flex;
  align-items: center;
  gap: 18px;
  margin: 0 0 14px;
  color: #f3ecdf;
  font-size: 1.25rem;
  font-weight: 700;
}

.featured-section-title::before,
.featured-section-title::after {
  content: '';
  flex: 1;
  height: 1px;
  background: #657087;
}

.featured {
  display: grid;
  grid-template-columns: minmax(0, 1fr) clamp(140px, 15vw, 180px);
  align-items: center;
  gap: clamp(20px, 4vw, 56px);
  padding: clamp(20px, 3vw, 32px);
  border-radius: 16px;
  background: linear-gradient(115deg, #182030, #26344a);
  color: #fff;
}

.featured h1 {
  margin: 0 0 8px;
  font-size: clamp(2rem, 3.5vw, 3.25rem);
  font-weight: 700;
  letter-spacing: -0.02em;
}

.featured-date {
  color: #979da7;
}
.featured-overview,
.taste-hint {
  color: #d1d7e4;
}

.featured-date,
.featured-overview {
  margin-bottom: 12px;

}

.featured-overview {
  display: -webkit-box;
  overflow: hidden;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
  line-clamp: 2;
}

.feature-art { position:relative;
  grid-column: 2;
  grid-row: 1;
}
.featured-poster {
  width: 100%;
  aspect-ratio: 2 / 3;
  object-fit: cover;
  border-radius: 10px;
}

.featured-controls {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-top: 14px;
}

.taste-section {
  margin-block: 26px;
}

.taste-panel {
  padding: 24px;
  border-radius: 16px;
  background: #222c3d;
  color: #fff;
}

.taste-panel h2 {
  font-size: 1.4rem;
  font-weight: 700;
}

.taste-hint {
  font-size: 0.875rem;
}

.model-guide {
  border-top: 1px solid #556075;
}

.model-guide summary {
  padding: 16px 0;
  color: #f3ecdf;
  font-size: 1.15rem;
  font-weight: 700;
  cursor: pointer;
}

.model-steps {
  --step-gap: 34px;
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
  border-radius: 12px;
  background: #394455;
}

.model-steps li + li::before {
  content: '';
  position: absolute;
  top: 50%;
  left: calc(var(--step-gap) / -2);
  width: 8px;
  height: 8px;
  border-top: 2px solid #c4cede;
  border-right: 2px solid #c4cede;
  transform: translate(-50%, -50%) rotate(45deg);
}

.model-steps h3 {
  margin: 0 0 8px;
  color: #f3ecdf;
  font-size: 1rem;
  line-height: 1.45;
}

.model-steps p,
.model-note {
  margin: 0;
  color: #d1d7e4;
  font-size: 0.9rem;
  line-height: 1.65;
  word-break: keep-all;
}

.model-timing {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 6px 24px;
  margin: 16px 0 6px;
  font-size: 0.9rem;
}

.model-note {
  text-align: center;
}

.site-footer {
  border-top: 1px solid #414b62;
  background: #1e2535;
  color: #f3ecdf;
}

.footer-inner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding-block: 16px;
}

.footer-brand,
.footer-github {
  color: inherit;
  text-decoration: none;
}

.footer-brand {
  font-size: 1.15rem;
  font-weight: 700;
}

.footer-github {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 0.9rem;
}

.footer-github:hover {
  text-decoration: underline;
  text-underline-offset: 4px;
}

@media (max-width: 767px) {
  .model-steps {
    grid-template-columns: 1fr;
  }

  .model-steps li + li::before {
    top: calc(var(--step-gap) / -2);
    left: 50%;
    transform: translate(-50%, -50%) rotate(135deg);
  }
}

@media (max-width: 575px) {
  .featured {
    grid-template-columns: minmax(0, 1fr) 86px;
    align-items: start;
    gap: 12px;
    padding: 16px;
  }

  .featured h1 {
    font-size: 1.55rem;
  }
}
</style>