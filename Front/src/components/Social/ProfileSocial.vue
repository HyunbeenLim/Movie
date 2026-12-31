<template>
  <section class="connections">
    <div class="social-actions">
      <button v-for="(label, key) in labels" :key="key" class="social-btn"
        :aria-expanded="opened === key" @click="opened = opened === key ? '' : key">
        {{ label }} <b>{{ network[key].length }}</b>
      </button>
      <button v-if="!own && store.Token && ready" class="social-btn follow" :disabled="busy"
        :aria-pressed="following" @click="follow">{{ following ? '팔로우 취소' : '팔로우' }}</button>
    </div>
    <div v-if="opened" class="names">
      <RouterLink v-for="person in network[opened]" :key="person.id" :to="memberRoute(person.id)">
        <UserAvatar :user-id="person.id" /><strong>{{ person.nickname }}</strong> 님
      </RouterLink>
      <p v-if="!network[opened].length">아직 {{ labels[opened] }} 목록이 비어 있어요.</p>
    </div>
    <p v-if="error" role="alert">요청을 처리하지 못했어요. <button class="social-btn" @click="load">다시 시도</button></p>
    <Teleport v-if="collections && mounted" to="#collection-shelf">
      <details class="social-panel">
        <summary>{{ own ? '내 컬렉션' : '공개 컬렉션' }}</summary>
        <div v-if="ready">
          <CollectionList :items="items" :empty="own ? '아직 만든 컬렉션이 없어요.' : '아직 공개한 컬렉션이 없어요.'" />
          <RouterLink v-if="own" class="create-link" :to="{name:'new-collection'}">
            <span aria-hidden="true">＋</span> 새 컬렉션 만들기
          </RouterLink>
        </div>
        <p v-else-if="!error" role="status">불러오는 중이에요.</p>
      </details>
      <details v-if="own" class="social-panel">
        <summary>저장한 컬렉션</summary>
        <div v-if="ready"><CollectionList :items="saved" empty="다른 회원의 공개 컬렉션을 저장해 보세요." /></div>
        <p v-else-if="!error" role="status">불러오는 중이에요.</p>
      </details>
    </Teleport>
  </section>
</template>
<script setup>
import { computed, ref, watch, onMounted } from 'vue';
import { useMovieStore } from '@/stores/counter';
import { social, memberRoute } from './api';
import CollectionList from './CollectionList.vue';
const mounted = ref(false);
onMounted(() => { mounted.value = true });

const props = defineProps({ collections:Boolean, userId: [Number, String] });
const store = useMovieStore();
const own = computed(() => String(store.userId) === String(props.userId));
const labels = { followers: '팔로워', following: '팔로잉' };
const network = ref({ followers: [], following: [] });
const following = computed(() => network.value.followers.some(p => p.id === Number(store.userId)));
const items = ref([]), saved = ref([]), opened = ref('');
const busy = ref(false), error = ref(false), ready = ref(false);
let version = 0;
async function load() {
  const seq = ++version;
  items.value = [];
  saved.value = [];
  ready.value = error.value = false;
  try {
    const results = await Promise.all([
      social('members/' + props.userId + '/'),
      social('collections/', 'get', { owner:props.userId }),
      own.value ? social('collections/', 'get', { scope:'saved' }) : [],
    ]);
    if (seq !== version) return;
    [network.value, items.value, saved.value] = results;
    ready.value = true;
  } catch { if (seq === version) error.value = true; }
}
watch(() => [store.Token, props.userId], load, { immediate:true });
async function follow() {
  busy.value = true;
  error.value = false;
  try { network.value = await social('members/' + props.userId + '/', following.value ? 'delete' : 'put'); }
  catch { error.value = true; }
  finally { busy.value = false; }
}
</script>
<style scoped>
.social-actions { justify-content:center; margin-bottom:24px; }
.follow { color:var(--accent); }
.names { display:flex; flex-wrap:wrap; gap:16px; margin:16px 0; overflow-wrap:anywhere; }
.names a { color:inherit; }
.social-panel :deep(.shelf > p) { margin:0; color:var(--muted); font-size:.95rem; }
.create-link {
  display:inline-flex; gap:5px; align-items:center; margin-top:14px;
  padding:7px 12px; border:1px solid var(--line); border-radius:4px;
  color:var(--ink); text-decoration:none; font-weight:600; font-size:.9rem;
}
.create-link:is(:hover,:focus-visible) { background:var(--ink); color:var(--page); }
</style>
