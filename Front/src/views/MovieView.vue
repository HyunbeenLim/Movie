<template>
  <main class="catalog">
    <div class="container catalog-inner">
      <header class="catalog-header">
        <div>
          <h1>{{ isSearch ? '영화 검색' : '영화 둘러보기' }}</h1>
          <p v-if="query">‘{{ query }}’ 검색 결과</p>
        </div>
        <label v-if="!isSearch" for="catalog-genre">
          장르
          <select id="catalog-genre" v-model="genre" class="form-select">
            <option value="">전체 장르</option>
            <option v-for="item in store.genres" :key="item.id" :value="item.id">{{ item.genre }}</option>
          </select>
        </label>
      </header>

      <p v-if="store.isLogin && store.like_unlike_total < 10" class="catalog-hint">
        첫 추천까지 {{ 10 - store.like_unlike_total }}편
      </p>
      <RouterLink v-else-if="store.isLogin" class="catalog-hint" :to="{ name: 'home', hash: '#recommendations' }">
        내 추천 보기
      </RouterLink>

      <p v-if="loading" role="status">영화 목록을 불러오는 중이에요.</p>
      <div v-else-if="error" role="alert">
        <p>영화 목록을 불러오지 못했어요.</p>
        <button class="btn btn-outline-light" type="button" @click="retry++">다시 시도</button>
      </div>
      <div v-else-if="!movies.length">
        <p>{{ isSearch && !query ? '상단에서 영화 제목을 입력해 주세요.' : '조건에 맞는 영화가 없어요.' }}</p>
        <RouterLink v-if="isSearch" class="btn btn-outline-light" :to="{ name: 'movie' }">전체 영화 보기</RouterLink>
      </div>
      <MovieCards v-else :movies="movies" />

      <nav v-if="!loading && !error && totalPages > 1" class="pagination-bar" aria-label="영화 목록 페이지">
        <button type="button" class="btn btn-outline-light" :disabled="page <= 1" @click="page--">이전</button>
        <span>{{ page }} / {{ totalPages }}</span>
        <button type="button" class="btn btn-outline-light" :disabled="page >= totalPages" @click="page++">다음</button>
      </nav>
    </div>
  </main>
</template>

<script setup>
import axios from 'axios';
import { computed, onMounted, ref, watch } from 'vue';
import { useRoute } from 'vue-router';
import MovieCards from '@/components/Main/MovieCards.vue';
import { useMovieStore } from '@/stores/counter';

const route = useRoute();
const store = useMovieStore();
const isSearch = computed(() => route.name === 'search');
const query = computed(() => typeof route.query.q === 'string' ? route.query.q.trim() : '');
const genre = ref('');
const page = ref(1);
const totalPages = ref(1);
const movies = ref([]);
const loading = ref(false);
const error = ref(false);
const retry = ref(0);

watch([isSearch, query, genre], () => { page.value = 1; }, { flush: 'sync' });
watch([isSearch, query, genre, page, retry, () => store.Token], async (_, __, onCleanup) => {
  const controller = new AbortController();
  onCleanup(() => controller.abort());
  movies.value = [];
  error.value = false;
  totalPages.value = 1;
  if (isSearch.value && !query.value) {
    loading.value = false;
    return;
  }

  loading.value = true;
  try {
    const { data } = await axios.get(`${store.API_URL}movies/`, {
      params: isSearch.value ? { page: page.value, q: query.value } : { page: page.value, genre: genre.value },
      headers: store.Token ? { Authorization: `Token ${store.Token}` } : {},
      signal: controller.signal,
    });
    if (controller.signal.aborted) return;
    movies.value = data.results;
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
.catalog { min-height: calc(100vh - 68px); color: #f3ecdf; background: #2b3342; }
.catalog-inner { padding-block: 32px 56px; }
.catalog-header { display: flex; flex-wrap: wrap; align-items: end; justify-content: space-between; gap: 16px; margin-bottom: 22px; }
.catalog-header h1 { font-size: clamp(1.7rem, 4vw, 2.5rem); font-weight: 700; }
.catalog-header p { margin: 0; color: #cbd4e4; }
.catalog-header select { min-width: 140px; margin-top: 4px; }
.catalog-hint { display: inline-block; margin: 0 0 20px; color: #d6deee; }
.pagination-bar { display: flex; justify-content: center; align-items: center; gap: 14px; margin-top: 28px; }
</style>
