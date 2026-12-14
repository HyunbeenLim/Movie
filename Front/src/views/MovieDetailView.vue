<template>
  <main class="movie-detail">
    <div class="container detail-content">
      <RouterLink class="back-link" :to="{ name: 'movie' }">
        ← 영화 둘러보기
      </RouterLink>

      <p v-if="loading" role="status">영화 정보를 불러오는 중이에요.</p>
      <p v-else-if="!movie" role="alert">{{ movieError }}</p>

      <template v-else>
        <section class="detail-hero" :aria-label="movie.title">
          <img
            v-if="movie.poster"
            class="detail-poster"
            :src="`https://image.tmdb.org/t/p/w500/${movie.poster}`"
            :alt="`${movie.title} 포스터`"
          >

          <div class="detail-copy">
            <h1>{{ movie.title }}</h1>

            <div class="detail-meta">
              <span v-if="movie.released_date">{{ movie.released_date.replaceAll('-', '.') }} 개봉</span>
              <span v-if="movie.avg_rating != null">평점 {{ ratingFormat.format(movie.avg_rating) }}</span>
              <span v-if="movie.language">{{ languageLabel(movie.language) }}</span>
            </div>

            <ul v-if="movie.genres?.length" class="genre-list">
              <li v-for="genre in movie.genres" :key="genre.id">
                {{ genre.genre }}
              </li>
            </ul>

            <p v-if="movie.overview" class="detail-overview">{{ movie.overview }}</p>

            <button
              v-if="movie.youtube_key"
              type="button"
              class="btn btn-outline-light"
              :aria-expanded="showTrailer"
              @click="showTrailer = !showTrailer"
            >
              {{ showTrailer ? '예고편 닫기' : '예고편 보기' }}
            </button>
          </div>

          <MovieRatingButtons :key="movie.id" class="detail-rating" :movie="movie" />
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
          <h2>한줄평</h2>

          <form v-if="store.isLogin" class="review-form" @submit.prevent="saveReview">
            <label for="review-rating">별점</label>
            <select id="review-rating" v-model.number="draft.rating" class="form-select" required>
              <option disabled value="">별점을 선택해 주세요</option>
              <option v-for="rating in 5" :key="rating" :value="rating">
                {{ '★'.repeat(rating) }}
              </option>
            </select>

            <label for="review-content">한줄평</label>
            <textarea
              id="review-content"
              v-model.trim="draft.content"
              class="form-control"
              rows="3"
              placeholder="이 영화 어땠나요?"
              required
            ></textarea>

            <div class="review-actions">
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

          <p v-if="reviewError" class="review-error" role="alert">{{ reviewError }}</p>

          <template v-if="reviewsReady">
            <p v-if="!store.reviews.length" class="review-hint">아직 한줄평이 없어요.</p>

            <article v-for="review in store.reviews" :key="review.id" class="review-card">
              <div class="review-header">
                <RouterLink
                  :to="isOwnReview(review)
                    ? { name: 'profile' }
                    : { name: 'otherprofile', params: { userId: review.user } }"
                >
                  {{ review.username }}
                </RouterLink>
                <span class="review-rating">★ {{ review.rating }} / 5</span>
              </div>

              <p>{{ review.content }}</p>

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
          </template>
        </section>
      </template>
    </div>
  </main>
</template>

<script setup>
import axios from 'axios';
import { ref, watch } from 'vue';
import { RouterLink, useRoute } from 'vue-router';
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
const loading = ref(true);
const movieError = ref('');
const showTrailer = ref(false);
const reviewsReady = ref(false);
const reviewError = ref('');
const draft = ref({ rating: '', content: '' });
const editingId = ref(null);
const deletingId = ref(null);
const saving = ref(false);

function isOwnReview(review) {
  return store.isLogin && Number(review.user) === Number(store.userId);
}

function resetDraft() {
  draft.value = { rating: '', content: '' };
  editingId.value = null;
  reviewError.value = '';
}

function editReview(review) {
  editingId.value = review.id;
  draft.value = { rating: Number(review.rating), content: review.content };
  reviewError.value = '';
}

async function saveReview() {
  if (!draft.value.rating || !draft.value.content.trim() || saving.value) return;

  const movieId = movie.value.id;
  const payload = { ...draft.value };
  saving.value = true;
  reviewError.value = '';

  try {
    if (editingId.value === null) {
      await store.submitReview(movieId, payload);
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

    movie.value = null;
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
      await store.fetchReviews(movieId);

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
  position: absolute;
  right: clamp(16px, 4vw, 32px);
  bottom: 12px;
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

.review-form,
.review-card {
  display: grid;
  gap: 10px;
  margin-top: 12px;
  padding: 16px;
  border: 1px solid #46516a;
  border-radius: 12px;
  background: #202a3b;
}

.review-form select {
  max-width: 220px;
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