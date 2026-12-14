<template>
  <main class="profile">
    <div class="container profile-inner">
      <header class="profile-header">
        <h1>{{ store.userNickname || store.userName || '내' }}{{ store.userNickname || store.userName ? ' 님의 프로필' : ' 프로필' }}</h1>
        <RouterLink class="profile-action" :to="{ name: 'update' }">프로필 수정</RouterLink>
      </header>

      <details v-for="section in sections" :key="section.key" @toggle="openSection(section.key, $event)">
        <summary>{{ section.title }}</summary>
        <div class="profile-section">
          <p v-if="section.loading" role="status">불러오는 중이에요.</p>
          <div v-else-if="section.error" role="alert">
            <p>{{ section.error }}</p>
            <button type="button" class="profile-action" @click="loadSection(section.key)">다시 시도</button>
          </div>
          <template v-else-if="section.loaded">
            <ul v-if="section.key === 'reviews' && section.items.length" class="review-list">
              <li v-for="review in section.items" :key="review.id">
                <RouterLink :to="{ name: 'moviedetail', params: { movieId: review.movie.id } }">
                  {{ review.movie.title }}
                </RouterLink>
                <span class="review-rating">★ {{ review.rating }} / 5</span>
                <p>{{ review.content }}</p>
              </li>
            </ul>
            <MovieCards
              v-else-if="section.items.length"
              :movies="section.items"
              @rated="updateLikedMovies"
            />
            <div v-else>
              <p>{{ section.key === 'recommended' && store.like_unlike_total < 10
                ? `첫 추천까지 영화 ${10 - store.like_unlike_total}편 남았어요.`
                : section.empty }}</p>
              <RouterLink v-if="section.key !== 'reviews'" class="profile-action" :to="{ name: 'movie' }">
                영화 둘러보기
              </RouterLink>
            </div>
          </template>
        </div>
      </details>
    </div>
  </main>
</template>

<script setup>
import axios from 'axios';
import { reactive, watch } from 'vue';
import MovieCards from '@/components/Main/MovieCards.vue';
import { useMovieStore } from '@/stores/counter';

const store = useMovieStore();
const sections = reactive([
  { key: 'liked', title: '좋아요한 영화', empty: '아직 좋아요한 영화가 없어요.' },
  { key: 'recommended', title: '나를 위한 영화 추천', empty: '지금 추천할 수 있는 영화가 없어요.' },
  { key: 'reviews', title: '내가 쓴 리뷰', empty: '아직 남긴 리뷰가 없어요.' },
].map(section => ({ ...section, items: [], open: false, loading: false, loaded: false, error: '' })));

async function loadSection(key) {
  const section = sections.find(item => item.key === key);
  if (section.loading || !store.userId) return;

  section.loading = true;
  section.error = '';
  const headers = { Authorization: `Token ${store.Token}` };
  try {
    if (key === 'recommended') {
      await store.getRecommendations();
      if (store.recommendationError) throw new Error('Recommendation unavailable');
      const ids = store.recommendationsIds ?? [];
      section.items = ids.length
        ? (await axios.get(`${store.API_URL}movies/`, { headers, params: { ids: ids.join(',') } })).data
        : [];
    } else {
      const endpoint = key === 'liked' ? 'liked' : 'user-reviews';
      const { data } = await axios.get(`${store.API_URL}movies/${endpoint}/${store.userId}/`, { headers });
      section.items = key === 'liked' ? data.map(movie => ({ ...movie, is_liked: true })) : data;
    }
    section.loaded = true;
  } catch {
    section.error = '목록을 불러오지 못했어요.';
  } finally {
    section.loading = false;
  }
}

function openSection(key, event) {
  const section = sections.find(item => item.key === key);
  section.open = event.currentTarget.open;
  if (section.open) loadSection(key);
}

function updateLikedMovies(movie) {
  const liked = sections[0];
  const index = liked.items.findIndex(item => item.id === movie.id);
  if (movie.is_liked && index === -1) liked.items.unshift(movie);
  if (!movie.is_liked && index !== -1) liked.items.splice(index, 1);
}

watch(() => store.recommendationsIds, () => {
  const recommended = sections[1];
  if (recommended.open) loadSection('recommended');
});
</script>

<style scoped>
.profile { min-height: calc(100vh - 68px); background: #2b3342; color: #f3ecdf; }
.profile-inner { max-width: 1060px; padding-block: 36px 64px; }
.profile-header { display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 12px; margin-bottom: 24px; }
h1 { margin: 0; font-size: clamp(1.65rem, 4vw, 2.45rem); font-weight: 700; }
details { border-top: 1px solid #536077; }
details:last-child { border-bottom: 1px solid #536077; }
summary { cursor: pointer; padding: 18px 0; font-size: 1.15rem; font-weight: 700; }
.profile-section { padding: 4px 0 22px; }
.profile-section p { color: #d1d7e4; }
.profile-action { display: inline-block; padding: 7px 12px; border: 1px solid #637086; border-radius: 8px; color: inherit; background: transparent; text-decoration: none; }
.review-list { padding: 0; margin: 0; list-style: none; }
.review-list li { padding: 14px 0; border-bottom: 1px solid #485469; }
.review-list a { color: inherit; }
.review-list p { margin: 8px 0 0; overflow-wrap: anywhere; white-space: pre-wrap; }
.review-rating { margin-left: 12px; color: #f3d39b; }
</style>
