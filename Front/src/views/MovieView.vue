<template>
  <main class="catalog" :aria-busy="loading">
    <div class="container catalog-inner">
      <header class="catalog-header">
        <div>
          <h1>{{ isSearch ? '영화 검색' : '영화 둘러보기' }}</h1> <span v-if="!loading && !error">{{ total.toLocaleString() }}편</span>
          <p v-if="query">‘{{ query }}’ 검색 결과</p>
        </div>
        <label v-if="!isSearch" for="catalog-genre">
          <span class="visually-hidden">장르</span>
          <select id="catalog-genre" v-model="genre" class="form-select">
            <option value="">전체 장르</option>
            <option v-for="item in store.genres" :key="item.id" :value="item.id">{{ item.genre }}</option>
          </select>
        </label>
        <label v-if="store.isLogin" class="unrated">
          <input type="checkbox" v-model="unrated"> 아직 평가 안 한 영화만
        </label>
        <label><span class="visually-hidden">정렬</span>
          <select v-model="sort" class="form-select">
            <option value="latest">최신순</option>
            <option value="rating">평점순</option>
          </select>
        </label>
      </header>

      <p v-if="store.isLogin && store.like_unlike_total < 10" class="catalog-hint">
        첫 추천까지 {{ 10 - store.like_unlike_total }}편
      </p>

      <p v-if="loading" role="status">영화 목록을 불러오는 중이에요.</p>
      <div v-else-if="error" role="alert">
        <p>영화 목록을 불러오지 못했어요.</p>
        <button class="btn btn-outline-light" type="button" @click="retry++">다시 시도</button>
      </div>
      <div v-else-if="!movies.length">
        <p>{{ isSearch && !query ? '상단에서 영화 제목이나 감독, 배우 이름을 입력해 주세요.' : '조건에 맞는 영화가 없어요.' }}</p>
        <RouterLink v-if="isSearch" class="btn btn-outline-light" :to="{ name: 'movie' }">전체 영화 보기</RouterLink>
      </div>
      <MovieCards v-else :movies="movies" @rated="unrated && retry++" />

      <nav v-if="!loading && !error && totalPages > 1" class="pagination-bar" aria-label="영화 목록 페이지">
        <button type="button" class="btn btn-outline-light" :disabled="page <= 1" @click="page--" aria-label="이전 페이지">←</button>
        <span>{{ page }} / {{ totalPages }}</span>
        <button type="button" class="btn btn-outline-light" :disabled="page >= totalPages" @click="page++" aria-label="다음 페이지">→</button>
      </nav>
    </div>
  </main>
</template>

<script setup>
import axios from 'axios';
import { computed, onMounted, ref, watch } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import MovieCards from '@/components/Main/MovieCards.vue';
import { useMovieStore } from '@/stores/counter';

const route = useRoute();
const store = useMovieStore();
const isSearch = computed(() => route.name === 'search');
const query = computed(() => typeof route.query.q === 'string' ? route.query.q.trim() : '');
const router = useRouter();
function navigate(values, replace = false) {
  const query = { ...route.query, page: undefined, ...values };
  router[replace ? 'replace' : 'push']({ name: route.name, query });
}
const genre = computed({
  get: () => route.query.genre || '',
  set: value => navigate({ genre: value || undefined }),
});
const sort = computed({
  get: () => route.query.sort === 'rating' ? 'rating' : 'latest',
  set: value => navigate({ sort: value }),
});
const unrated = computed({
  get: () => store.isLogin && route.query.unrated === '1',
  set: value => navigate({ unrated: value ? '1' : undefined }),
});
const page = computed({
  get: () => Math.max(1, parseInt(route.query.page, 10) || 1),
  set: value => navigate({ page: value }),
});
const total = ref(0);
const totalPages = ref(1);
const movies = ref([]);
const loading = ref(false);
const error = ref(false);
const retry = ref(0);

watch([isSearch, query, genre, sort, unrated, page, retry, () => store.Token], async (_, __, onCleanup) => {
  const controller = new AbortController();
  onCleanup(() => controller.abort());
  movies.value = [];
  error.value = false;
  total.value = 0;
  totalPages.value = 1;
  if (isSearch.value && !query.value) {
    loading.value = false;
    return;
  }

  loading.value = true;
  try {
    const { data } = await axios.get(`${store.API_URL}movies/`, {
      params: { page: page.value, q: query.value, genre: genre.value,
        sort: sort.value, unrated: unrated.value ? 1 : undefined },
      headers: store.Token ? { Authorization: `Token ${store.Token}` } : {},
      signal: controller.signal,
    });
    if (controller.signal.aborted) return;
    if (data.page !== page.value) navigate({ page: data.page }, true);
    movies.value = data.results;
    total.value = data.total ?? data.results?.length ?? 0;
    totalPages.value = data.total_pages;
  } catch {
    if (!controller.signal.aborted) error.value = true;
  } finally {
    if (!controller.signal.aborted) loading.value = false;
  }
}, { immediate: true });

onMounted(() => {
  if (!isSearch.value) store.getGenres();
  if (store.isLogin) store.getRecommendations();
});
</script>

<style scoped>
.catalog-header > div { margin-right:auto; }
.unrated { padding-bottom:8px; cursor:pointer; }
.unrated input { accent-color:#e6c587; }
.catalog { min-height: calc(100vh - 68px); color: #f3ecdf; background: #2b3342; }
.catalog-inner { padding-block: 32px 56px; }
.catalog-header { display: flex; flex-wrap: wrap; align-items: end; justify-content: space-between; gap: 16px; margin-bottom: 22px; }
.catalog-header h1 { font-size: clamp(1.7rem, 4vw, 2.5rem); font-weight: 700; }
.catalog-header p { margin: 0; color: #cbd4e4; }
.catalog-header select { min-width: 140px; margin-top: 4px; }
.catalog-hint { display: inline-block; margin: 0 0 20px; color: #d6deee; }
.pagination-bar { display: flex; justify-content: center; align-items: center; gap: 14px; margin-top: 28px; }
</style>
