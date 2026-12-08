<template>
  <section class="recommendations">
    <h2>{{ store.userNickname }}님을 위한 영화 추천</h2>
    <p class="recommendation-intro">평가한 영화를 바탕으로 골랐어요</p>

    <div class="poster-grid">
      <article v-for="movie in recommendationMovies" :key="movie.id">
        <RouterLink
          class="movie-link"
          :to="{ name: 'moviedetail', params: { movieId: movie.id } }"
        >
          <div class="poster">
            <img
              v-if="movie.poster"
              :src="'https://image.tmdb.org/t/p/w342/' + movie.poster"
              alt=""
              loading="lazy"
            >
          </div>

          <h3>{{ movie.title }}</h3>
          <span v-if="movie.released_date" class="year">
            {{ movie.released_date.slice(0, 4) }}
          </span>
        </RouterLink>

        <div class="rating-buttons">
          <button
            type="button"
            :aria-label="`${movie.title} 좋아요`"
            :aria-pressed="Boolean(movie.is_liked)"
            @click="store.movieLike(movie.id, 1)"
          >
            <i
              class="fa-thumbs-up"
              :class="movie.is_liked ? 'fa-solid' : 'fa-regular'"
              aria-hidden="true"
            ></i>
          </button>

          <button
            type="button"
            :aria-label="`${movie.title} 싫어요`"
            :aria-pressed="Boolean(movie.is_disliked)"
            @click="store.movieLike(movie.id, 0)"
          >
            <i
              class="fa-thumbs-down"
              :class="movie.is_disliked ? 'fa-solid' : 'fa-regular'"
              aria-hidden="true"
            ></i>
          </button>
        </div>
      </article>
    </div>

    <details class="model-guide">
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
          <span class="step-arrow" aria-hidden="true">→</span>
        </li>

        <li>
          <h3>02. LDA로 취향의 패턴 찾기</h3>
          <p>
            LDA 기반 추천 모델을 Python으로 구현했어요.
            여러 사용자의 평가에서 함께 선호되는 영화의 패턴을
            찾아, 어떤 영화들이 비슷한 취향에 속하는지 학습해요.
          </p>
          <span class="step-arrow" aria-hidden="true">→</span>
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
  </section>
</template>

<script setup>
import { useMovieStore } from '@/stores/counter';

defineProps({
  recommendationMovies: { type: Array, required: true },
});

const store = useMovieStore();
</script>

<style scoped>
.recommendations {
  color: #f5f5f7;
}

h2 {
  margin-bottom: 8px;
  font-size: clamp(1.25rem, 2.5vw, 1.6rem);
  font-weight: 700;
}

.recommendation-intro {
  margin: 0;
  color: #d1d7e4;
}

.poster-grid {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 24px 16px;
  margin-top: 18px;
}

.movie-link {
  display: block;
  color: inherit;
  text-decoration: none;
}

.poster {
  overflow: hidden;
  aspect-ratio: 2 / 3;
  border-radius: 10px;
  background: #222531;
}

.poster img {
  display: block;
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: opacity .2s;
}

.movie-link:hover img {
  opacity: .85;
}

.movie-link h3 {
  margin: 9px 0 2px;
  font-size: .95rem;
  font-weight: 700;
}

.year {
  color: #b0b7c7;
  font-size: .8rem;
}

.rating-buttons {
  display: flex;
  gap: 6px;
  margin-top: 6px;
}

.rating-buttons button {
  display: grid;
  place-items: center;
  width: 44px;
  height: 44px;
  border: 0;
  border-radius: 8px;
  background: transparent;
  color: #c7cad4;
}

.rating-buttons button:hover,
.rating-buttons button[aria-pressed="true"] {
  background: #303a50;
  color: #fff;
}

.model-guide {
  margin-top: 24px;
  border-top: 1px solid #414b62;
}

.model-guide summary {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 15px 4px;
  color: #d8dce8;
  font-size: .95rem;
  font-weight: 700;
  list-style: none;
  cursor: pointer;
}

.model-guide summary::-webkit-details-marker {
  display: none;
}

.model-guide summary:hover,
.model-guide summary:focus-visible {
  color: #fff;
}

.summary-chevron {
  flex-shrink: 0;
  width: 9px;
  height: 9px;
  margin-right: 4px;
  border-right: 2px solid currentColor;
  border-bottom: 2px solid currentColor;
  transform: rotate(45deg);
}

.model-guide[open] .summary-chevron {
  transform: rotate(225deg);
}

.model-steps {
  --step-gap: 36px;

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
  border: 1px solid #414b62;
  border-radius: 12px;
  background: #2c3549;
}

.model-steps h3 {
  margin: 0 0 9px;
  color: #f5f5f7;
  font-size: 1rem;
  line-height: 1.4;
}

.model-steps p {
  margin: 0;
  color: #d1d7e4;
  font-size: .9rem;
  line-height: 1.7;
  word-break: keep-all;
}

.step-arrow {
  position: absolute;
  top: 50%;
  left: calc(100% + 1px);
  width: var(--step-gap);
  color: #bac4d9;
  font-family: system-ui, sans-serif;
  font-size: 1.25rem;
  line-height: var(--step-gap);
  text-align: center;
  transform: translateY(-50%);
}

@media (max-width: 991px) {
  .poster-grid {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
}

@media (max-width: 767px) {
  .model-steps {
    grid-template-columns: 1fr;
  }

  .step-arrow {
    top: calc(100% + 1px);
    left: 50%;
    transform: translateX(-50%) rotate(90deg);
  }
}

@media (max-width: 575px) {
  .poster-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}
.model-update-note {
  margin: 14px 0 0;
  padding: 12px 0;
  color: #c7cfdf;
  font-size: .875rem;
  line-height: 1.8;
}

.model-update-note strong {
  color: #f5f5f7;
}
</style>