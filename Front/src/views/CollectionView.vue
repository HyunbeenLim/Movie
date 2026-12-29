<template>
  <main class="social-page">
    <p v-if="loading" role="status">컬렉션을 불러오는 중이에요.</p>
    <p v-else-if="!item" role="alert">컬렉션을 볼 수 없어요. 비공개로 바뀌었거나 삭제된 목록일 수 있어요.
      <button class="social-btn" @click="load">다시 시도</button>
    </p>
    <template v-else>
      <RouterLink :to="memberRoute(item.owner)">{{ item.nickname }} 님의 프로필 →</RouterLink>
      <h1>{{ item.title }}</h1>
      <p class="description">{{ item.description }}</p>
      <p>{{ item.public ? '공개' : '비공개' }} · 영화 {{ item.movies.length }}편</p>
      <div class="social-actions">
        <button v-if="item.public" class="social-btn" @click="share">링크 복사</button>
        <template v-if="own">
          <button class="social-btn" @click="editing = !editing">{{ editing ? '수정 취소' : '컬렉션 수정' }}</button>
          <button class="social-btn" :disabled="busy" @click="remove">삭제</button>
        </template>
        <button v-else-if="store.Token" class="social-btn" :aria-pressed="item.saved" :disabled="busy"
          @click="save">{{ item.saved ? '저장 취소' : '컬렉션 저장' }}</button>
        <RouterLink v-else :to="{name:'login'}">로그인하고 저장하기</RouterLink>
      </div>
      <p v-if="notice" role="status">{{ notice }}</p>
      <CollectionForm v-if="editing && own" :item="item" @saved="updated" />
      <p v-if="own" class="hint"><RouterLink :to="{name:'movie'}">영화 둘러보기 →</RouterLink>
        영화 상세에서 ‘컬렉션에 담기’를 눌러 추가하세요.</p>
      <p v-if="!item.movies.length">아직 담은 영화가 없어요.</p>
      <div class="collection-grid">
        <article v-for="movie in item.movies" :key="movie.id">
          <RouterLink :to="{name:'moviedetail',params:{movieId:movie.id}}">
            <img v-if="movie.poster" :src="'https://image.tmdb.org/t/p/w342/' + movie.poster.replace(/^\//,'')" alt="" loading="lazy">
            <span v-else>포스터 없음</span>
            {{ movie.title }}
          </RouterLink>
          <button v-if="own" :disabled="busy" class="social-btn" :aria-label="movie.title + ' 빼기'" @click="detach(movie)">빼기</button>
        </article>
      </div>
    </template>
  </main>
</template>
<script setup>
import { ref, watch, computed } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { social, memberRoute } from '@/components/Social/api';
import CollectionForm from '@/components/Social/CollectionForm.vue';
import { useMovieStore } from '@/stores/counter';
const store = useMovieStore(), route = useRoute(), router = useRouter();
const item = ref(null), editing = ref(false), busy = ref(false), loading = ref(false), notice = ref('');
const own = computed(() => item.value?.owner === Number(store.userId));
let version = 0;
async function load() {
  const id = ++version;
  item.value = null;
  notice.value = '';
  editing.value = false;
  loading.value = true;
  try {
    const data = await social('collections/' + route.params.id + '/');
    if (id === version) item.value = data;
  } catch { /* The same message covers private and missing lists. */ }
  finally { if (id === version) loading.value = false; }
}
watch(() => [route.params.id, store.Token], load, { immediate:true });
function updated(data) { item.value = data; editing.value = false; notice.value = '수정했어요.'; }
async function share() {
  try { await navigator.clipboard.writeText(location.href); notice.value = '링크를 복사했어요.'; }
  catch { notice.value = location.href; }
}
async function change(path, method, after) {
  const current = item.value;
  busy.value = true;
  notice.value = '';
  try {
    await social('collections/' + current.id + '/' + path, method);
    if (item.value === current) after(current);
  } catch (e) {
    if (e.response?.status === 404) await load();
    else notice.value = '요청을 처리하지 못했어요.';
  } finally { busy.value = false; }
}
function save() {
  change('save/', item.value.saved ? 'delete' : 'put', c => { c.saved = !c.saved; });
}
function remove() {
  if (confirm('이 컬렉션을 삭제할까요? 담았던 영화의 평가와 북마크는 유지돼요.')) {
    change('', 'delete', () => router.replace({name:'profile'}));
  }
}
function detach(movie) {
  change('movies/' + movie.id + '/', 'delete', c => { c.movies = c.movies.filter(m => m.id !== movie.id); });
}
</script>
<style scoped>
.description { white-space:pre-wrap; }
.hint { color:var(--muted); margin:24px 0; }
.collection-grid { display:grid; grid-template-columns:repeat(auto-fill,minmax(min(140px,100%),1fr)); gap:24px 16px; margin-top:24px; }
.collection-grid a { display:block; text-decoration:none; }
article img,article span { display:grid; place-items:center; background:var(--surface); aspect-ratio:2/3; width:100%; object-fit:cover; border-radius:10px; margin-bottom:8px; }
article button { font-size:.85rem; padding:4px 12px; margin-top:6px; }
</style>
