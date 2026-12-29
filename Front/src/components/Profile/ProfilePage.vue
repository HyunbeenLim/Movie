<template>
  <main class="profile">
    <div class="container profile-inner">
      <header class="profile-header">
        <div class="profile-monogram" aria-hidden="true">{{ nickname?.trim().slice(0, 1) || 'T' }}</div>
        <h1>{{ nickname ? nickname + ' 님의 프로필' : '내 프로필' }}</h1>
        <RouterLink v-if="isOwn" class="profile-action" :to="{ name: 'update' }">프로필 수정</RouterLink>
      </header>
      <dl v-if="taste" class="taste">
        <div><dt>평가한 영화</dt><dd>{{ taste.rated }}편</dd></div>
        <div><dt>좋아요한 영화</dt><dd>{{ taste.liked }}편</dd></div>
        <div><dt>최애 장르</dt><dd>{{ taste.genre || '—' }}</dd></div>
      </dl>

      <ProfileSocial :user-id="userId" />
      <TastePanel :user-id="userId" :is-own="isOwn" :revision="taste?.rated" />
      <details v-for="section in sections" :key="section.key" @toggle="openSection(section.key, $event)">
        <summary>
          <span>{{ section.title }}</span>
          <span class="disclosure-chevron" aria-hidden="true"></span>
        </summary>
        <div class="profile-section">
          <p v-if="section.loading" role="status">불러오는 중이에요.</p>
          <div v-else-if="section.error" role="alert">
            <p>{{ section.error }}</p>
            <button type="button" class="profile-action" @click="loadSection(section.key)">다시 시도</button>
          </div>
          <template v-else-if="section.loaded">
            <ul v-if="section.key === 'reviews' && section.items.length" class="review-list">
              <li v-for="review in visibleItems(section)" :key="review.id">
                <RouterLink :to="{ name: 'moviedetail', params: { movieId: review.movie.id } }">
                  {{ review.movie.title }}
                </RouterLink>
                <span v-if="review.rating != null" class="review-rating">★ {{ review.rating }} / 5</span>
                <ReviewText :review="review" />
              </li>
            </ul>
            <MovieCards
              v-else-if="section.items.length"
              :movies="visibleItems(section)"
              :show-ratings="isOwn && section.key === 'recommended'"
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
            <nav
              v-if="pageCount(section) > 1"
              class="profile-pagination"
              :aria-label="section.title + ' 페이지'"
            >
              <button type="button" class="profile-action" :disabled="section.page === 1" @click="section.page--">
                이전
              </button>
              <span aria-live="polite">{{ section.page }} / {{ pageCount(section) }}</span>
              <button type="button" class="profile-action" :disabled="section.page === pageCount(section)" @click="section.page++">
                다음
              </button>
            </nav>
          </template>
        </div>
      </details>
    </div>
  </main>
</template>

<script setup>
import ProfileSocial from "@/components/Social/ProfileSocial.vue";
import TastePanel from './TastePanel.vue';
import ReviewText from '@/components/ReviewText.vue';
import axios from 'axios';
import { useBookmarks } from '@/stores/bookmarks';
import { reactive, ref, watch } from 'vue';
import MovieCards from '@/components/Main/MovieCards.vue';
import { useMovieStore } from '@/stores/counter';

const props = defineProps({
  userId: { type: [Number, String], required: true },
  nickname: { type: String, default: '' },
  isOwn: { type: Boolean, default: false },
});

const store = useMovieStore();
const marks = useBookmarks();
const taste = ref(null);
async function loadTaste() {
  try {
    taste.value = (await axios.get(store.API_URL + 'movies/taste/' + props.userId + '/')).data;
  } catch { taste.value = null; }
}
loadTaste();
watch(() => marks.revision, () => {
  if (sections.some(item => item.key === 'saved' && item.open)) loadSection('saved');
});
const sections = reactive([
  { key: 'liked', pageSize: 10, title: '좋아요한 영화', empty: '아직 좋아요한 영화가 없어요.' },
  { key: 'recommended', title: '나를 위한 영화 추천', empty: '지금 추천할 수 있는 영화가 없어요.' },
  { key: 'saved', pageSize: 10, title: '보고 싶은 영화', empty: '포스터의 북마크를 눌러 보고 싶은 영화를 모아 보세요.' },
  { key: 'reviews', pageSize: 5, title: props.isOwn ? '내가 쓴 리뷰' : '작성한 리뷰', empty: '아직 남긴 리뷰가 없어요.' },
].filter(section => props.isOwn || ['liked', 'reviews'].includes(section.key)).map(section => ({ ...section, items: [], page: 1, open: false, loading: false, loaded: false, error: '' })));

function pageCount(section) {
  return section.pageSize ? Math.max(1, Math.ceil(section.items.length / section.pageSize)) : 1;
}

function visibleItems(section) {
  if (!section.pageSize) return section.items;
  const start = (section.page - 1) * section.pageSize;
  return section.items.slice(start, start + section.pageSize);
}

async function loadSection(key) {
  const section = sections.find(item => item.key === key);
  if (section.loading || !props.userId) return;

  section.loading = true;
  section.error = '';
  const headers = store.Token ? { Authorization: `Token ${store.Token}` } : {};
  try {
    if (key === 'recommended') {
      await store.getRecommendations();
      if (store.recommendationError) throw new Error('Recommendation unavailable');
      const ids = store.recommendationsIds ?? [];
      section.items = ids.length
        ? (await axios.get(`${store.API_URL}movies/`, { headers, params: { ids: ids.join(',') } })).data
        : [];
    } else if (key === 'saved') {
      section.items = (await axios.get(store.API_URL + 'movies/bookmarks/', { headers })).data;
    } else {
      const endpoint = key === 'liked' ? 'liked' : 'user-reviews';
      const { data } = await axios.get(`${store.API_URL}movies/${endpoint}/${props.userId}/`, { headers });
      section.items = key === 'liked' ? data.map(movie => ({ ...movie, is_liked: true })) : data;
    }
    section.page = Math.min(section.page, pageCount(section));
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
  loadTaste();
  const liked = sections.find(item => item.key === 'liked');
  const index = liked.items.findIndex(item => item.id === movie.id);
  if (movie.is_liked && index === -1) liked.items.unshift(movie);
  if (!movie.is_liked && index !== -1) liked.items.splice(index, 1);
  liked.page = Math.min(liked.page, pageCount(liked));
}

watch(() => store.recommendationsIds, () => {
  const recommended = sections.find(item => item.key === 'recommended');
  if (recommended?.open) loadSection('recommended');
});
</script>

<style scoped>
.taste { display:grid; grid-template-columns:repeat(3,1fr); margin:0 auto 32px; text-align:center; }
.taste div + div { border-left:1px solid #49556c; }
.taste dt { font-weight:400; color:#c3cede; font-size:clamp(.72rem,2vw,.93rem); }
.taste dd { margin:6px 0 0; font-weight:700; font-size:clamp(1rem,3vw,1.45rem); }
.profile {
  min-height: calc(100vh - 68px);
  background: #2b3342;
  color: #f3ecdf;
}
.profile-inner { max-width: 1060px; padding-block: clamp(22px, 5vw, 52px) 64px; }
.profile-header {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 16px;
  margin-bottom: 24px;
}
.profile-monogram {
  display: grid;
  place-items: center;
  flex: 0 0 auto;
  width: 56px;
  height: 56px;
  border: 1px solid #788499;
  border-radius: 50%;
  color: #fff;
  background: #414f66;
  font-size: 1.5rem;
}
h1 {
  flex: 1 1 160px;
  margin: 0;
  font-size: clamp(1.5rem, 4vw, 2.4rem);
  font-weight: 700;
  overflow-wrap: anywhere;
}
details {
  margin-bottom: 12px;
  border: 1px solid #4b5870;
  border-radius: 14px;
  background: #242e40;
}
summary {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 17px 20px;
  list-style: none;
  cursor: pointer;
  font-size: 1.05rem;
  font-weight: 700;
}
summary::-webkit-details-marker { display: none; }
summary:hover { color: #fff; }
summary:focus-visible { outline: 2px solid #c6d3ea; outline-offset: -4px; border-radius: 14px; }
.disclosure-chevron {
  width: 8px;
  height: 8px;
  margin-left: auto;
  border: solid #cfd9ea;
  border-width: 0 2px 2px 0;
  transform: rotate(45deg);
}
details[open] .disclosure-chevron { transform: rotate(225deg); }
.profile-section { padding: 16px 20px 22px; border-top: 1px solid #46536a; }
.profile-section p { color: #d1d7e4; }
.profile-action {
  display: inline-block;
  padding: 7px 12px;
  border: 1px solid #77849a;
  border-radius: 8px;
  color: inherit;
  background: transparent;
  text-decoration: none;
}
.profile-action:hover { background: #414f66; }
.profile-pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 12px;
  margin-top: 20px;
}
.profile-pagination button:disabled { opacity: .45; cursor: default; }
.review-list { padding: 0; margin: 0; list-style: none; }
.review-list li + li { border-top: 1px solid #485469; margin-top: 14px; padding-top: 14px; }
.review-list a { color: inherit; font-weight: 700; text-underline-offset: 3px; }
.review-list p { margin: 8px 0 0; overflow-wrap: anywhere; white-space: pre-wrap; }
.review-rating { margin-left: 12px; color: #f3d39b; }
</style>
