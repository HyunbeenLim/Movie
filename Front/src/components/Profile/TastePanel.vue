<template>
  <component :is="isOwn ? 'div' : 'details'" v-if="store.Token" @toggle="toggle">
    <summary v-if="!isOwn">나와의 취향 유사도 <span aria-hidden="true">⌄</span></summary>
    <div class="analysis">
      <p v-if="busy" role="status">취향을 살펴보고 있어요.</p>
      <button v-else-if="failed" @click="load">분석을 불러오지 못했어요. 다시 시도</button>
      <template v-else-if="data">
        <div v-if="isOwn && data.genres.length" class="block" aria-label="좋아요가 많은 장르">
          <div v-for="[name, count] in data.genres.slice(0,5)" :key="name" class="bar">
            <span>{{ name }}</span>
            <div><i :style="{ width: count / data.genres[0][1] * 100 + '%' }" /></div>
            <b>{{ count }}편</b>
          </div>
        </div>
        <p v-if="data.unavailable">추천 모델을 준비하고 있어요.</p>
        <p v-else-if="data.used < data.minimum">
          모델에서 확인한 내 좋아요는 {{ data.used }}편이에요. {{ data.minimum }}편부터 취향을 분석해요.
        </p>
        <template v-else-if="isOwn">
          <h3>나와 취향이 가까운 회원</h3>
          <p v-if="!data.matches.length">아직 비교할 수 있는 회원이 없어요.</p>
          <RouterLink v-for="person in data.matches" :key="person.id" class="person"
            :to="{ name: 'otherprofile', params: { userId: person.id } }">
            <span><UserAvatar :user-id="person.id" /><strong>{{ person.name }}</strong> 님</span> <b>{{ person.score }}점 ›</b>
          </RouterLink>
        </template>
        <template v-else-if="data.score != null">
          <strong class="score">{{ data.score }}점</strong>
        </template>
        <p v-else>상대방의 좋아요가 모델에 {{ data.minimum }}편 이상 반영되면 비교할 수 있어요.</p>
        <small v-if="data.score != null || data.matches.length">
          유사도는 두 취향 분포의 코사인 유사도를 100점으로 환산한 값이에요. 좋아요가 적으면 점수가 크게 바뀔 수 있어요.
        </small>
        <details v-if="!isOwn && data.common?.length" class="common">
          <summary>같이 좋아한 영화 <span aria-hidden="true">⌄</span></summary>
          <div class="shared-posters">
            <RouterLink v-for="movie in data.common" :key="movie.id"
              :to="{ name: 'moviedetail', params: { movieId: movie.id } }">
              <img v-if="movie.poster" :src="'https://image.tmdb.org/t/p/w342' + (movie.poster.startsWith('/') ? '' : '/') + movie.poster"
                loading="lazy" alt="">
              <span v-else>포스터 없음</span>
              {{ movie.title }}
            </RouterLink>
          </div>
        </details>
        <p v-else-if="!isOwn">아직 두 분이 함께 좋아한 영화가 없어요.</p>
        <RouterLink v-if="isOwn" class="guide-link" :to="{ name: 'guide' }">내 추천이 만들어지는 과정 →</RouterLink>
      </template>
    </div>
  </component>
</template>

<script setup>
import { ref, watch } from 'vue';
import axios from 'axios';
import { useMovieStore } from '@/stores/counter';

const props = defineProps({ userId: [String, Number], isOwn: Boolean, revision: Number });
const store = useMovieStore();
const data = ref(null), busy = ref(false), failed = ref(false), opened = ref(props.isOwn);
let sequence = 0;
function toggle(event) {
  opened.value = event.target.open;
  if (opened.value) load();
}
watch(() => props.revision, () => { if (opened.value && store.Token) load(); }, { immediate: true });
async function load() {
  const id = ++sequence;
  busy.value = true;
  failed.value = false;
  try {
    const response = await axios.get(store.API_URL + 'movies/insights/' + props.userId + '/', {
      headers: { Authorization: 'Token ' + store.Token },
    });
    if (id === sequence) data.value = response.data;
  } catch { if (id === sequence) failed.value = true; }
  finally { if (id === sequence) busy.value = false; }
}
</script>

<style scoped>
summary { display:flex; align-items:center; justify-content:space-between; cursor:pointer; padding:17px 20px; font-size:1.05rem; font-weight:700; }
details[open] > summary span { transform:rotate(180deg); }
.analysis { padding: 18px 22px 24px; word-break: keep-all; }
.block { margin-bottom: 26px; }
h3 { font-size: 1.15rem; font-weight: 700; }
p, small { font-size: .9rem; line-height: 1.65; opacity: .85; }
small { display: block; margin-top: 16px; }
.bar { display: grid; grid-template-columns: 6em 1fr 4em; gap: 12px; align-items: center; font-size: .9rem; margin: 10px 0; }
.bar div { background: #839abe40; border-radius: 8px; }
.bar i { display: block; height: 9px; border-radius: inherit; background: var(--accent, #ebc883); }
.bar b { text-align: right; }
 .common, .guide-link { display:block; margin-top:20px; border-top:1px solid #8493ab55; }
.common summary { padding:16px 0; }
.guide-link { padding-top:16px; color:inherit; }
.shared-posters { display:grid; grid-template-columns:repeat(5,minmax(0,1fr)); gap:18px; }
.shared-posters a { color:inherit; text-decoration:none; font-size:.93rem; }
.shared-posters img,.shared-posters span { display:grid; place-items:center; width:100%; aspect-ratio:2/3; object-fit:cover; border-radius:9px; margin-bottom:7px; background:#8997ae33; }
@media(max-width:760px){ .shared-posters { grid-template-columns:repeat(3,minmax(0,1fr)); } }
@media(max-width:480px){ .shared-posters { grid-template-columns:repeat(2,minmax(0,1fr)); } }
.person { display: flex; justify-content: space-between; padding: 12px 0; border-bottom: 1px solid #8493ab55; color: inherit; text-decoration: none; }
.person span { min-width:0; overflow-wrap:anywhere; }
.person b { flex:none; margin-left:12px; }
.person strong { font-weight:700; text-decoration:underline; text-underline-offset:4px; text-decoration-thickness:1px; }
.person:is(:hover,:focus-visible) strong { color:var(--accent); text-decoration-thickness:2px; }
.score { font-size: 2rem; color: var(--accent, #ebc883); }
button { background: none; border: 0; color: inherit; }
</style>
