<template>
  <main class="guide">
    <RouterLink :to="{name:'home'}">← 홈으로</RouterLink>
    <h1>이 영화들은 어떻게 골랐나요?</h1>
    <p>여러 사람이 함께 좋아한 영화에서 취향의 공통점을 찾고, 내가 좋아한 영화와 연결해요.</p>

    <section>
      <h2><span>01</span>좋아요에서 시작해요</h2>
      <p>영화 10편에 좋아요나 싫어요를 누르면 첫 추천을 받을 수 있어요.
        취향을 계산할 때는 좋아요를 누른 영화 중 모델이 학습한 작품을 사용해요.
        좋아요와 싫어요를 누른 영화는 모두 추천 목록에서 빼요.</p>
    </section>
    <section>
      <h2><span>02</span>함께 좋아한 영화에서 패턴을 찾아요</h2>
      <p>예를 들어 〈인터스텔라〉를 좋아한 사람 중에는 〈인셉션〉을 좋아한 사람도,
        〈그래비티〉를 좋아한 사람도 있을 수 있어요.
        이렇게 한 영화가 여러 취향에 걸쳐 있을 때, 내가 좋아한 다른 영화들도 함께 살펴봐요.</p>
      <details v-if="topics.length">
        <summary>내 취향 분포</summary>
        <p>사람들이 함께 좋아하는 영화에서 찾은 취향 패턴을 토픽(TOPIC)이라고 해요.</p>
        <p>좋아요를 누른 영화로 내 취향을 추정했어요. <strong>내 취향 전체를 100%로 보면</strong>,
          TOPIC 01의 비중은 <strong class="highlight">{{ topics[0].percent.toFixed(1) }}%</strong>예요.</p>
        <div v-for="(topic,i) in topics" :key="i" class="topic">
          <strong>TOPIC {{ String(i + 1).padStart(2, '0') }}</strong>
          <strong class="share">{{ topic.percent.toFixed(1) }}%</strong>
          <span v-for="(title, index) in topic.examples" :key="index">{{ title }}</span>
        </div>
        <p class="caption">각 토픽의 대표작을 함께 표시했어요. 한 영화가 여러 토픽에 속할 수 있어요.</p>
      </details>
    </section>
    <section>
      <h2><span>03</span>내 취향에 가까운 영화부터 골라요</h2>
      <p>각 취향이 내게서 차지하는 비중과 그 취향에서 영화가 갖는 비중을 곱해요.
        이 값을 모든 취향에 걸쳐 더한 뒤 점수가 높은 영화부터 최대 10편을 골라요.</p>
      <p v-if="!store.isLogin"><RouterLink :to="{name:'login'}">로그인하고 내 추천 예시 보기 →</RouterLink></p>
      <p v-else-if="busy" role="status">내 추천을 살펴보고 있어요.</p>
      <button v-else-if="failed" @click="load">추천을 불러오지 못했어요. 다시 시도</button>
      <p v-else-if="store.like_unlike_total < 10">
        첫 추천까지 {{ 10 - store.like_unlike_total }}편 남았어요.
        <RouterLink :to="{name:'movie'}">영화 둘러보기 →</RouterLink>
      </p>
      <article v-else-if="example">
        <h3>{{ store.userNickname }} 님의 추천을 예로 들면</h3>
        <p>추천을 만들 때 좋아요를 눌러 둔 <strong>〈{{ example.source }}〉</strong>과 함께 선호되는 패턴이
          아래 {{ example.films.length }}편의 추천 점수에 가장 크게 기여했어요.</p>
        <div class="films">
          <RouterLink v-for="film in example.films" :key="film.id"
            :to="{name:'moviedetail',params:{movieId:film.id}}">
            <img v-if="film.poster" :src="'https://image.tmdb.org/t/p/w342/' + film.poster.replace(/^\//, '')" alt="">
            {{ film.title }}
          </RouterLink>
        </div>
      </article>
      <p v-else>지금은 추천과 연결할 수 있는 좋아요 영화가 없어요.</p>
    </section>
    <p>새로 10편을 더 평가하거나 추천 모델이 바뀌면 최신 평가를 반영해 다시 골라요.</p>
  </main>
</template>
<script setup>
import { ref, watch } from 'vue';
import axios from 'axios';
import { useMovieStore } from '@/stores/counter';
const store = useMovieStore();
const topics = ref([]), example = ref(null), busy = ref(false), failed = ref(false);
let sequence = 0;
async function load() {
  const request = ++sequence;
  const token = store.Token;
  example.value = null;
  topics.value = [];
  if (!token) return;
  busy.value = true;
  failed.value = false;
  const headers = { Authorization: 'Token ' + token };
  try {
    await store.getRecommendations();
    if (request !== sequence) return;
    if (store.recommendationError) throw new Error();
    const groups = new Map();
    for (const id of store.recommendationsIds || []) {
      const source = store.recommendationReasons?.[id];
      if (!source) continue;
      if (!groups.has(source)) groups.set(source, []);
      groups.get(source).push(id);
    }
    const group = [...groups].sort((a,b) => b[1].length - a[1].length)[0];
    const [analysis, films] = await Promise.all([
      axios.get(store.API_URL + 'movies/insights/' + store.userId + '/', {headers, params:{guide:1}}),
      group && axios.get(store.API_URL + 'movies/', {headers, params:{ids:group[1].slice(0,3).join(',')}}),
    ]);
    if (request !== sequence) return;
    topics.value = analysis.data.topics;
    if (films?.data.length) example.value = { source:group[0], films:films.data };
  } catch { if (request === sequence) failed.value = true; }
  finally { if (request === sequence) busy.value = false; }
}
watch(() => store.Token, load, {immediate:true});
</script>
<style scoped>
.guide { max-width: 960px; margin:auto; padding:36px 22px 80px; line-height:1.85; word-break:keep-all; }
a,button { color:inherit; text-underline-offset:4px; }
button { background:none; border:1px solid currentColor; border-radius:8px; padding:8px 14px; }
h1,h2,h3,strong,summary { font-weight:700; }
h1 { font-size:clamp(1.65rem,4vw,2.5rem); margin:36px 0 14px; }
h2 { font-size:1.21rem; margin-bottom:14px; }
h3 { font-size:1.13rem; margin-bottom:14px; }
section { padding:32px 0 18px; border-top:1px solid var(--line); }
.guide > p:first-of-type { margin-bottom:36px }
p { color:var(--muted); overflow-wrap:anywhere }
h2 { display:flex; align-items:baseline; gap:16px; line-height:1.45 }
h2 span { font:italic 1.35rem Georgia,serif; color:var(--accent) }
details,article { border-top:1px solid var(--line); margin:24px 0 0 }
article { padding:24px 0 12px }
details p { margin:10px 0 18px }
.topic { font-size:.95rem }
.topic .share { font-weight:800; }
.topic strong:first-child { color:var(--muted); font-size:.82rem; letter-spacing:.04em }
.topic {
  display:grid;
  grid-template-columns: 5.5rem 4.5rem repeat(3, minmax(0, 1fr));
  align-items:center;
  padding:14px 0;
  line-height:1.55;
}
.topic + .topic { border-top:1px solid var(--line,#8493ab55); }
.topic strong { white-space:nowrap; font-variant-numeric:tabular-nums; color:var(--ink); }
.topic .share { text-align:right; }
.topic .share, .highlight { color:var(--accent); }
.caption { font-size:.92rem; color:var(--muted); }
.topic span { padding:0 12px; text-align:center; overflow-wrap:anywhere; }
.topic span + span { border-left:1px solid var(--line,#8493ab55); }
@media (max-width: 700px) {
  .topic { grid-template-columns:1fr auto; row-gap:5px; }
  .topic strong { margin-bottom:4px; }
  .topic span { grid-column:1/-1; text-align:left; padding:0; }
  .topic span + span { border:0; }
}
.films { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:14px; }
.films a { font-size:.94rem; text-decoration:none; overflow-wrap:anywhere; }
img { display:block; width:100%; aspect-ratio:2/3; object-fit:cover; border-radius:2px; margin-bottom:8px; }
</style>
