<template>
  <main class="movie-detail">
    <div class="container detail-content">
      <button v-if="fromCatalog" class="back-link return" @click="router.back()">← 목록으로 돌아가기</button>
      <RouterLink v-else class="back-link" :to="{ name: 'movie' }">
        ← 영화 둘러보기
      </RouterLink>

      <p v-if="loading" role="status">영화 정보를 불러오는 중이에요.</p>
      <p v-else-if="!movie" role="alert">{{ movieError }}</p>

      <template v-else>
        <section class="detail-hero" :aria-label="movie.title">
          <div class="scene" aria-hidden="true">
            <img v-if="backgroundUrl" :key="backgroundUrl" :src="backgroundUrl"
              :class="{ fallback: !stillUrl }" alt="" @error="onBackgroundError">
          </div>
          <img v-if="posterUrl" class="detail-poster" :src="posterUrl"
            :alt="movie.title + ' 포스터'" @error="posterFailed = true">
          <div v-else class="detail-poster missing-art">포스터 준비 중</div>

          <div class="detail-copy">
            <h1>{{ movie.title }}</h1>

            <div class="detail-meta">
              <span v-if="movie.released_date">{{ movie.released_date.replaceAll('-', '.') }} 개봉</span>
              <span v-if="movie.running_time">{{ movie.running_time }}분</span>
              <span v-if="movie.avg_rating != null">평점 {{ ratingFormat.format(movie.avg_rating) }}</span>
              <span v-if="movie.language">{{ languageLabel(movie.language) }}</span>
            </div>

            <ul v-if="movie.genres?.length" class="genre-list">
              <li v-for="genre in movie.genres" :key="genre.id">
                {{ genre.genre }}
              </li>
            </ul>

            <p v-if="movie.directors?.length" class="film-credit"><strong>감독</strong> {{ movie.directors.join(", ") }}</p>
            <p v-if="movie.cast_names?.length" class="film-credit"><strong>출연</strong> {{ movie.cast_names.join(", ") }}</p>
            <p class="detail-overview">{{ movie.overview?.trim() || '아직 이 영화의 한국어 이야기가 도착하지 않았어요.' }}</p>

            <div class="film-actions">
            <button
              v-if="movie.youtube_key"
              type="button"
              class="btn btn-outline-light detail-action"
              :aria-expanded="showTrailer"
              @click="showTrailer = !showTrailer"
            >
              {{ showTrailer ? '예고편 닫기' : '예고편 보기' }}
            </button>
            <BookmarkButton :movie="movie" detail />
            <AddMovie v-if="store.isLogin" :key="movie.id" :movie-id="movie.id" />
            </div>
            <div class="film-votes">
              <MovieStars :key="movie.id" :movie="movie" @changed="updateScore" />
              <MovieRatingButtons :key="movie.id" class="detail-rating" :movie="movie" />
            </div>
          </div>
        </section>

        <iframe
          v-if="showTrailer && movie.youtube_key"
          class="detail-trailer"
          :src="`https://www.youtube.com/embed/${encodeURIComponent(movie.youtube_key)}?autoplay=1`"
          :title="`${movie.title} 예고편`"
          allow="autoplay; encrypted-media; picture-in-picture"
          allowfullscreen
        ></iframe>



        <section class="review-section">
          <div class="section-heading">
            <h2>한줄평</h2>
            <select v-model="sort" aria-label="한줄평 정렬" class="form-select" @change="page = 1">
              <option value="latest">최신순</option>
              <option value="helpful">도움돼요순</option>
            </select>
          </div>

          <p v-if="reviewError" class="review-error" role="alert">{{ reviewError }}</p>

          <template v-if="reviewsReady">
            <p v-if="!store.reviews.length" class="review-hint">아직 한줄평이 없어요.</p>

            <article v-for="review in visibleReviews" :key="review.id" class="review-card">
              <div class="review-header">
                <RouterLink
                  :to="isOwnReview(review)
                    ? { name: 'profile' }
                    : { name: 'otherprofile', params: { userId: review.user } }"
                >
                  <UserAvatar :user-id="review.user" />{{ review.nickname || review.username }}
                </RouterLink>
                <time>{{ review.created_at.slice(0,10).replaceAll('-', '.') }}</time>
                <span v-if="review.rating != null" class="review-rating">★ {{ review.rating }} / 5</span>
              </div>

              <ReviewText :review="review" />

              <button class="helpful" :aria-pressed="review.helpful"
                :disabled="isOwnReview(review) || review.pending" @click="vote(review)">
                {{ review.helpful ? '♥' : '♡' }} 도움돼요 {{ review.helpful_count }}
              </button>
              <div v-if="isOwnReview(review)" class="review-actions">
                <button type="button" class="btn btn-sm btn-outline-light" @click="editReview(review)">
                  수정
                </button>
                <button
                  type="button"
                  class="btn btn-sm btn-outline-light"
                  :disabled="deletingId === review.id"
                  @click="removeReview(review.id)"
                >
                  삭제
                </button>
              </div>
            </article>
            <nav v-if="pages > 1" class="arrows" aria-label="한줄평 페이지">
              <button aria-label="이전 한줄평" :disabled="page === 1" @click="page--">←</button>
              {{ page }} / {{ pages }}
              <button aria-label="다음 한줄평" :disabled="page === pages" @click="page++">→</button>
            </nav>
          </template>

          <form v-if="store.isLogin" class="review-form" @submit.prevent="saveReview">
            <label for="review-content">한줄평</label>
            <textarea
              ref="reviewInput"
              id="review-content"
              v-model.trim="draft.content"
              class="form-control"
              rows="3" maxlength="200"
              placeholder="이 영화 어땠나요?"
              required
            ></textarea>

            <label><input v-model="draft.spoiler" type="checkbox"> 스포일러 포함</label>
            <div class="review-actions">
              <small>{{ draft.content.length }} / 200</small>
              <button type="submit" class="btn btn-light" :disabled="saving">
                {{ editingId === null ? '한줄평 남기기' : '수정 저장' }}
              </button>
              <button
                v-if="editingId !== null"
                type="button"
                class="btn btn-outline-light"
                :disabled="saving"
                @click="resetDraft"
              >
                취소
              </button>
            </div>
          </form>

          <p v-else class="review-hint">
            <RouterLink :to="{ name: 'login' }">로그인</RouterLink>하면 한줄평을 남길 수 있어요.
          </p>
        </section>

        <section v-if="movie.similar.length" class="review-section">
          <div class="section-heading">
            <h2>{{ movie.title }}, 좋아하셨다면</h2>
            <div v-if="movie.similar.length > 5" class="arrows">
              <button aria-label="이전 유사 영화" :disabled="!offset" @click="offset = 0">←</button>
              <button aria-label="다음 유사 영화" :disabled="!!offset" @click="offset = 5">→</button>
            </div>
          </div>
          <MovieCards :movies="movie.similar.slice(offset, offset + 5)" />
        </section>
      </template>
    </div>
  </main>
</template>

<script setup>
import ReviewText from '@/components/ReviewText.vue';
import axios from 'axios';
import AddMovie from "@/components/Social/AddMovie.vue";
import BookmarkButton from '@/components/Main/BookmarkButton.vue';
import MovieCards from '@/components/Main/MovieCards.vue';
import MovieStars from '@/components/Main/MovieStars.vue';
import { computed, ref, watch } from 'vue';
import { RouterLink, useRoute, useRouter } from 'vue-router';
import MovieRatingButtons from '@/components/Main/MovieRatingButtons.vue';
import { useMovieStore } from '@/stores/counter';

const route = useRoute();
const store = useMovieStore();
const languageNames = new Intl.DisplayNames(['ko'], { type: 'language' });
const ratingFormat = new Intl.NumberFormat('ko-KR', { maximumFractionDigits: 4 });

function languageLabel(code) {
  try {
    return languageNames.of(code) ?? code;
  } catch {
    return code;
  }
}

const movie = ref(null);
const stillFailed = ref(false);
const posterFailed = ref(false);
function tmdbImage(path, size) {
  return path ? 'https://image.tmdb.org/t/p/' + size + '/' + path.replace(/^\/+/, '') : '';
}
const posterUrl = computed(() => posterFailed.value ? '' : tmdbImage(movie.value?.poster, 'w500'));
const stillUrl = computed(() => stillFailed.value ? '' : tmdbImage(movie.value?.backdrop, 'w1280'));
const backgroundUrl = computed(() => stillUrl.value || posterUrl.value);
function onBackgroundError(event) {
  if (event.target.src !== backgroundUrl.value) return;
  if (stillUrl.value) stillFailed.value = true;
  else posterFailed.value = true;
}
const loading = ref(true);
const movieError = ref('');
const showTrailer = ref(false);
const reviewsReady = ref(false);
const reviewError = ref('');
const draft = ref({ content: '', spoiler: false });
const editingId = ref(null);
const deletingId = ref(null);
const saving = ref(false);

const router = useRouter();
const fromCatalog = computed(() => {
  const back = router.options.history.state.back;
  return route.params.movieId && back && ['movie', 'search'].includes(router.resolve(back).name);
});
const offset = ref(0);
const sort = ref('latest');
const page = ref(1);
const reviewsPerPage = 5;
const pages = computed(() => Math.max(1, Math.ceil(store.reviews.length / reviewsPerPage)));
watch(pages, count => { page.value = Math.min(page.value, count); });
const visibleReviews = computed(() => {
  const rows = [...store.reviews];
  // Stable sort preserves the API's newest-first order on ties.
  if (sort.value === 'helpful') rows.sort((a,b) => b.helpful_count - a.helpful_count);
  return rows.slice((page.value - 1) * reviewsPerPage, page.value * reviewsPerPage);
});

function updateScore(score) {
  movie.value.score = score;
  for (const review of store.reviews.filter(isOwnReview)) review.rating = score;
}

async function vote(review) {
  if (!store.isLogin) return router.push({ name: 'login' });
  if (review.pending || isOwnReview(review)) return;
  review.pending = true;
  reviewError.value = '';
  try {
    const { data } = await axios({
      url: store.API_URL + 'movies/' + review.movie + '/reviews/' + review.id + '/helpful/',
      method: review.helpful ? 'delete' : 'put',
      headers: { Authorization: 'Token ' + store.Token },
    });
    review.helpful = !review.helpful;
    review.helpful_count = data.count;
  } catch { reviewError.value = '도움돼요를 저장하지 못했어요.'; }
  finally { review.pending = false; }
}

function isOwnReview(review) {
  return store.isLogin && Number(review.user) === Number(store.userId);
}

function resetDraft() {
  draft.value = { content: '', spoiler: false };
  editingId.value = null;
  reviewError.value = '';
}

const reviewInput = ref(null);
function editReview(review) {
  reviewInput.value?.focus();
  editingId.value = review.id;
  draft.value = { content: review.content, spoiler: review.spoiler };
  reviewError.value = '';
}

async function saveReview() {
  if (!draft.value.content.trim() || saving.value) return;

  const movieId = movie.value.id;
  const payload = { ...draft.value };
  saving.value = true;
  reviewError.value = '';

  try {
    if (editingId.value === null) {
      await store.submitReview(movieId, payload);
      page.value = 1;
      sort.value = 'latest';
    } else {
      await store.updateReview(movieId, editingId.value, payload);
    }

    if (movie.value?.id === movieId) resetDraft();
  } catch {
    if (movie.value?.id === movieId) {
      reviewError.value = '한줄평을 저장하지 못했어요. 다시 시도해 주세요.';
    }
  } finally {
    saving.value = false;
  }
}

async function removeReview(reviewId) {
  const movieId = movie.value.id;
  deletingId.value = reviewId;
  reviewError.value = '';

  try {
    await store.deleteReview(movieId, reviewId);
    if (movie.value?.id !== movieId) return;

    // 기존 삭제 함수는 실패를 콘솔에만 남겨서, 목록에서도 삭제 결과를 확인합니다.
    if (store.reviews.some(review => review.id === reviewId)) {
      reviewError.value = '한줄평을 삭제하지 못했어요. 다시 시도해 주세요.';
    } else if (editingId.value === reviewId) {
      resetDraft();
    }
  } finally {
    deletingId.value = null;
  }
}

watch(
  () => route.params.movieId,
  async (movieId, _previousId, onCleanup) => {
    const controller = new AbortController();
    onCleanup(() => controller.abort());

    offset.value = 0;
    page.value = 1;
    sort.value = 'latest';
    movie.value = null;
    stillFailed.value = posterFailed.value = false;
    movieError.value = '';
    showTrailer.value = false;
    reviewsReady.value = false;
    loading.value = true;
    resetDraft();

    if (!/^\d+$/.test(String(movieId))) {
      movieError.value = '영화를 찾을 수 없어요.';
      loading.value = false;
      return;
    }

    try {
      const { data } = await axios.get(`${store.API_URL}movies/${movieId}/`, {
        signal: controller.signal,
        headers: store.Token ? { Authorization: `Token ${store.Token}` } : {},
      });
      if (controller.signal.aborted) return;

      movie.value = data;
      loading.value = false;
      store.reviews = [];
      try { await store.fetchReviews(movieId); }
      catch {
        if (!controller.signal.aborted) reviewError.value = '한줄평을 불러오지 못했어요.';
        return;
      }

      if (!controller.signal.aborted) reviewsReady.value = true;
    } catch (error) {
      if (!controller.signal.aborted) {
        movieError.value = error.response?.status === 404
          ? '영화를 찾을 수 없어요.'
          : '영화 정보를 불러오지 못했어요.';
      }
    } finally {
      if (!controller.signal.aborted) loading.value = false;
    }
  },
  { immediate: true },
);
</script>

<style scoped>
.section-heading, .arrows { display:flex; align-items:center; justify-content:space-between; gap:10px; margin:16px 0; }
.section-heading h2 { margin:0; word-break:keep-all; }
.section-heading select { width:auto; }
.arrows { justify-content:center; flex-shrink:0; }
.arrows button, .helpful { color:#d9e1ee; background:transparent; border:1px solid #5c6881; border-radius:18px; padding:6px 13px; }
.arrows button:disabled { opacity:.4; }
.helpful { justify-self:start; font-size:.88rem; }
.helpful[aria-pressed=true] { color:#f2ce86; border-color:currentColor; }
time, .review-actions small { color:#b7c2d5; font-size:.82rem; }
.review-actions small { margin-right:auto; }
.review-card { grid-template-columns:minmax(0,1fr); }

.movie-detail {
  min-height: calc(100vh - 68px);
  background: #2b3342;
  color: #f5f5f7;
}

.detail-content {
  max-width: 1000px;
  padding-block: 24px 48px;
}

.back-link,
.review-section a {
  color: #d6deee;
  text-underline-offset: 4px;
}

.return { background:none; border:0; padding:0; text-decoration:underline; }
.back-link {
  display: inline-block;
  margin-bottom: 18px;
}

.detail-hero {
  position: relative;
  display: flex;
  align-items: flex-start;
  gap: clamp(16px, 4vw, 40px);
  padding: clamp(16px, 4vw, 32px);
  padding-bottom: 64px;
  border-radius: 16px;
  background: #202a3b;
}

.detail-rating {
  text-align: right;
}

.detail-poster {
  flex: 0 0 auto;
  width: min(32%, 220px);
  aspect-ratio: 2 / 3;
  object-fit: cover;
  border-radius: 10px;
}

.detail-copy {
  min-width: 0;
}

.detail-copy h1 {
  margin: 0 0 10px;
  color: #f3ecdf;
  font-size: clamp(1.7rem, 4vw, 3rem);
  font-weight: 700;
}

.detail-meta,
.genre-list,
.review-header,
.review-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px 12px;
}

.detail-meta,
.review-hint {
  color: #c7d1e3;
}

.genre-list {
  margin: 14px 0;
  padding: 0;
  list-style: none;
}

.genre-list li {
  padding: 4px 10px;
  border-radius: 999px;
  background: #354157;
  font-size: 0.85rem;
}

.film-credit { margin: 0 0 6px; color: inherit; font-size: .94rem; }
.film-credit strong { margin-right: .65em; }

.detail-overview {
  line-height: 1.75;
  word-break: keep-all;
}

.detail-trailer {
  display: block;
  width: 100%;
  aspect-ratio: 16 / 9;
  margin-top: 16px;
  border: 0;
  border-radius: 12px;
  background: #141b27;
}

.review-section {
  margin-top: 28px;
}

.review-section h2 {
  font-size: 1.4rem;
  font-weight: 700;
}

.review-form {
  display: grid;
  gap: 10px;
  margin-top: 12px;
  padding: 16px;
  border: 1px solid #46516a;
  border-radius: 12px;
  background: #202a3b;
}

.review-card {
  display: grid;
  gap: 10px;
  padding: 18px 0;
  border-bottom: 1px solid #46516a;
}


.review-card p {
  margin: 0;
  overflow-wrap: anywhere;
  white-space: pre-wrap;
}

.review-rating {
  color: #f0d19a;
}

.review-error {
  margin-top: 12px;
  color: #ffb9b9;
}

@media (max-width: 575px) {
  .detail-hero {
    flex-direction: column;
  }

  .detail-poster {
    width: min(55%, 160px);
  }
}
</style>
<style scoped>
[data-theme] #app .movie-detail .detail-hero {
  --ink:#fff; --muted:#e6e6e6; --accent:#ffa35c; --hover:#ffffff18; --line:#ffffff45;
  isolation:isolate; background:#111214; color:white; border-radius:0;
  margin-inline:calc(-1 * var(--gutter)); padding:clamp(24px,3vw,50px) var(--gutter);
}
.scene { position:absolute; inset:0; overflow:hidden; z-index:-1; background:#111214 }
.scene img { width:100%; height:100%; object-fit:cover; object-position:70% 40% }
.scene .fallback { position:absolute; right:0; width:68%; object-position:center 32%; filter:blur(6px) brightness(.72); transform:scale(1.04) }
.scene::after { content:""; position:absolute; inset:0; background:linear-gradient(90deg,#101013 4%,#101013f5 33%,#101013ce 66%,#101013b8 75%,#10101330 97%) }
.missing-art { display:grid; place-items:center; background:#242528; color:#ddd }
#app .detail-poster { width:min(23%,300px); border-radius:1px }
.detail-copy { max-width: min(660px,52%); overflow-wrap:anywhere }
.film-actions,.film-votes,.film-votes :deep(.stars-panel) { display:flex; align-items:center; flex-wrap:wrap; gap:12px }
.film-actions { align-items:flex-start }
.film-actions :deep(.save-detail) { margin:0 }
.film-actions :deep(.picker) { margin:8px 0; max-width:100% }
.film-actions :deep(.picker > summary) { color:white; font-weight:400 }
#app .film-actions :deep(.detail-action) { color:white; border:1px solid #fffd; border-radius:3px; background:transparent }
#app .film-actions :deep(.detail-action:hover) { color:#121212; background:white }
.film-votes { margin-top:14px }
.film-votes :deep(.stars-panel) { margin:0; padding:0; border:0 }
.film-votes :deep(h2) { margin:0; font-size:1rem }
.film-votes :deep(.stars) { font-size:30px }
#app .film-votes :deep(.stars i) { color:#ffd56e }
#app .film-votes :deep(.rating-buttons button) { color:white }
#app .detail-rating { position:static; border-left:1px solid #fff6; padding-left:10px }
[data-theme] #app .detail-hero .genre-list li { background:none; padding:0; font-size:.95rem }
[data-theme] #app .movie-detail .review-form { background:transparent; border:0; padding:12px 0 }
.review-card { border-color:var(--line) }
.review-header a { font-weight:700; text-decoration:none }
@media(max-width:800px) {
  .detail-copy { max-width:100% }
  .scene::after { background:#101013de }
  .scene .fallback { width:100% }
  #app .detail-poster { width:min(38%,164px) }
}
</style>
