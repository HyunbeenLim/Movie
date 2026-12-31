<template>
  <main class="profile">
    <div class="container profile-inner">
      <header class="profile-header">
        <UserAvatar :user-id="userId" />
        <div class="identity">
          <h1>{{ nickname ? nickname + ' 님의 프로필' : '내 프로필' }}</h1>
          <ProfileSocial :user-id="userId" :collections="active === 'collections'" />
        </div>
        <RouterLink v-if="isOwn" class="profile-action" :to="{ name: 'update' }">프로필 수정 ↗</RouterLink>
      </header>
      <div class="profile-body">
      <aside>
      <h2>{{ isOwn ? '내 취향 분석' : '취향 분석' }}</h2>
      <dl v-if="taste" class="taste">
        <div><dt>평가한 영화</dt><dd>{{ taste.rated }}편</dd></div>
        <div><dt>좋아요한 영화</dt><dd>{{ taste.liked }}편</dd></div>
        <div><dt>최애 장르</dt><dd>{{ taste.genre || '—' }}</dd></div>
      </dl>


      <TastePanel v-if="tasteReady" :user-id="userId" :is-own="isOwn" :revision="taste?.rated" />
      </aside>
      <div class="shelf">
        <nav class="shelf-tabs" aria-label="프로필 목록">
          <button v-for="item in sections" :key="item.key" :aria-pressed="active===item.key" @click="choose(item.key)">{{ item.title }}</button>
        </nav>
        <div id="collection-shelf"></div>
        <template v-for="section in sections" :key="section.key">
          <template v-if="active === section.key && active !== 'collections'">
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
              <button type="button" class="profile-action" aria-label="이전 페이지" :disabled="section.page === 1" @click="section.page--">
                ←
              </button>
              <span aria-live="polite">{{ section.page }} / {{ pageCount(section) }}</span>
              <button type="button" class="profile-action" aria-label="다음 페이지" :disabled="section.page === pageCount(section)" @click="section.page++">
                →
              </button>
            </nav>
          </template>
        </div>
          </template>
        </template>
      </div>
      </div>
    </div>
  </main>
</template>

<script setup>
import { useRoute, useRouter } from 'vue-router'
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
const tasteReady = ref(false);
async function loadTaste() {
  try {
    taste.value = (await axios.get(store.API_URL + 'movies/taste/' + props.userId + '/')).data;
  } catch { taste.value = null; }
  finally { tasteReady.value = true; }
}
loadTaste();
watch(() => marks.revision, () => {
  if (sections.some(item => item.key === 'saved' && item.open)) loadSection('saved');
});
const sections = reactive([
  { key: 'liked', pageSize: 10, title: '좋아요한 영화', empty: '아직 좋아요한 영화가 없어요.' },
  { key: 'recommended', title: '추천 영화', empty: '지금 추천할 수 있는 영화가 없어요.' },
  { key: 'saved', pageSize: 10, title: '보고 싶어요', empty: '포스터의 북마크를 눌러 보고 싶은 영화를 모아 보세요.' },
  { key: 'collections', title: '컬렉션' },
  { key: 'reviews', pageSize: 5, title: '한줄평', empty: '아직 남긴 리뷰가 없어요.' },
].filter(section => props.isOwn || ['liked', 'reviews', 'collections'].includes(section.key)).map(section => ({ ...section, items: [], page: 1, open: false, loading: false, loaded: false, error: '' })));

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

const route = useRoute()
const router = useRouter()
const active = ref('liked')
function choose(key) {
  if (props.isOwn && (route.query.tab || 'liked') !== key) {
    router.replace({ query: { ...route.query, tab: key === 'liked' ? undefined : key } })
  }
  active.value = key
  for (const item of sections) item.open = item.key === key
  if (key !== 'collections') loadSection(key)
}
choose(props.isOwn && sections.some(item => item.key === route.query.tab) ? route.query.tab : 'liked')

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

h1 {
  flex: 1 1 160px;
  margin: 0;
  font-size: clamp(1.5rem, 4vw, 2.4rem);
  font-weight: 700;
  overflow-wrap: anywhere;
}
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
.review-list li + li { border-top: 1px solid var(--line); margin-top: 14px; padding-top: 14px; }
.review-list a { color: inherit; font-weight: 700; text-underline-offset: 3px; }
.review-list p { margin: 8px 0 0; overflow-wrap: anywhere; white-space: pre-wrap; }
.review-rating { margin-left: 12px; color: #f3d39b; }
</style>

<style scoped>
.profile-header { padding-bottom:24px; border-bottom:1px solid var(--line) }
.profile-header > .avatar { width:clamp(72px,8vw,120px); height:auto }
.identity { flex:1 1 200px; min-width:0 }
.identity :deep(.social-actions) { justify-content:flex-start; gap:16px; margin:8px 0 0 }
.identity :deep(.social-btn) { border:0; color:var(--accent); padding:4px 0 }
.profile-body { display:grid; grid-template-columns:26% minmax(0,1fr); gap:2.5vw }
aside { padding-right:2.5vw; border-right:1px solid var(--line); min-width:0 }
.taste { display:block; margin:24px 0 }
.taste div { display:flex; justify-content:space-between; align-items:center; margin:8px 0 }
.taste div + div { border:0 }
.taste dt,.taste dd { font-size:1rem; margin:0 }
aside :deep(.analysis) { padding:0 }
aside :deep(.bar) { grid-template-columns:5em 1fr 3em; gap:6px }
aside :deep(.bar i) { height:9px; border-radius:0; background:var(--accent) }
aside :deep(.shared-posters) { grid-template-columns:repeat(2,minmax(0,1fr)) }
aside :deep(.person) { align-items:center }
aside :deep(.person .avatar) { width:26px; height:26px }
.shelf-tabs { display:flex; flex-wrap:wrap; gap:4px clamp(12px,3vw,54px); border-bottom:1px solid var(--line) }
.shelf-tabs button { background:none; border:0; border-bottom:3px solid transparent; padding:6px 2px 12px; color:inherit; font-size:1.05rem }
.shelf-tabs button[aria-pressed=true] { font-weight:700; border-color:var(--tab-line,var(--accent)) }
.profile-section { padding:24px 0; border:0 }
@media(max-width:900px) {
  .profile-body { grid-template-columns:minmax(0,1fr); gap:22px }
  aside { border:0; padding:0 }
  .shelf-tabs button { font-size:.92rem }
}
</style>
