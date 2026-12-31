<template>
  <div class="home-background">
    <main class="container movie-home">
      <div v-if="featuredError" class="taste-panel" role="alert">
        <p>최신 개봉작을 불러오지 못했어요.</p>
        <button type="button" class="btn btn-outline-light" @click="loadFeatured">다시 시도</button>
      </div>
      <section v-if="featuredMovie" class="premiere">
        <header class="spread-title">
          <h2>최신 개봉작</h2>
          <div v-if="featuredMovies.length > 1" class="steps">
            <button aria-label="이전 영화" @click="moveFeatured(-1)">←</button>
            <span aria-live="polite">{{ String(featuredIndex+1).padStart(2,'0') }} / {{ String(featuredMovies.length).padStart(2,'0') }}</span>
            <button aria-label="다음 영화" @click="moveFeatured(1)">→</button>
          </div>
        </header>
        <div class="feature-art">
          <RouterLink :to="{name:'moviedetail',params:{movieId:featuredMovie.id}}">
            <img v-if="featuredMovie.poster" :src="'https://image.tmdb.org/t/p/w500/' + featuredMovie.poster" :alt="featuredMovie.title">
            <div v-else class="missing">포스터 없음</div>
            <div class="caption"><strong>{{ featuredMovie.title }}</strong><span>상세보기 ↗</span></div>
          </RouterLink>
          <BookmarkButton :key="featuredMovie.id" :movie="featuredMovie" />
        </div>
      </section>

      <section id="recommendations" class="taste-section" aria-label="내 취향 추천">
        <RecommendMovie
          v-if="store.isLogin && remainingRatings === 0 && recommendationMovies.length"
          :recommendation-movies="recommendationMovies"
        />

        <div v-else class="taste-panel">
          <h2>내 취향 추천</h2><RouterLink :to="{name:'guide'}" class="guide-link">어떻게 골랐나요? ↗</RouterLink>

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
.movie-home { display:grid; grid-template-columns:26% minmax(0,1fr); gap:1.4vw; padding-block:36px 48px; }
.premiere { padding-right:1.4vw; border-right:1px solid var(--line); }
.feature-art { position:relative; }
.feature-art a { color:inherit; text-decoration:none }
.feature-art img,.missing { width:100%; aspect-ratio: 2/3.55; object-fit:cover; background:var(--surface); }
.caption,.steps { display:flex; align-items:center; justify-content:space-between; gap:6px }
.caption { margin-top:14px; overflow-wrap:anywhere; font-size:1.15rem }
.caption span,.steps { white-space:nowrap; font-size:.88rem; color:var(--muted) }
.steps button { background:none; border:0; color:inherit; padding:5px; font-size:1.1rem }
.taste-section { grid-column:-2/-1 }
@media(max-width:991px) {
 .movie-home { grid-template-columns:minmax(0,1fr); gap:24px }
 .premiere { border:0; border-bottom:1px solid var(--line); padding:0 0 24px }
 .feature-art { max-width:260px; margin:auto }
 .feature-art img { aspect-ratio:2/3 }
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

.guide-link {
  display: inline-flex;
  gap: 10px;
  align-items: center;
  color: inherit;
  font-weight: 700;
  text-decoration: none;
  margin-block: 20px;
}
.guide-link:hover { text-decoration: underline; text-underline-offset: 5px; }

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

</style>
