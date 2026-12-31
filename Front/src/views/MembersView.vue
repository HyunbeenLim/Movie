<template>
  <main class="social-page">
    <h1>회원 찾기</h1>
    <input class="form-control" aria-label="닉네임 검색" placeholder="닉네임으로 검색해 보세요" v-model="query" maxlength="30" type="search">
    <p v-if="error" role="alert">불러오지 못했어요. <button class="social-btn" @click="retry++">다시 시도</button></p>
    <p v-else-if="busy" role="status">불러오는 중이에요.</p>
    <section v-else-if="query.trim()">
      <p v-if="!rows.length">일치하는 회원이 없어요.</p>
      <RouterLink class="member-row" v-for="person in rows" :key="person.id" :to="memberRoute(person.id)">
        <span><UserAvatar :user-id="person.id" /><strong>{{ person.nickname }}</strong> 님</span>
        <small>팔로워 {{ person.fans }}명 →</small>
      </RouterLink>
      <p v-if="rows.length === 30">최대 30명까지 표시해요. 닉네임을 더 입력해 보세요.</p>
    </section>
    <section v-else-if="store.Token">
      <h2>팔로우한 회원의 컬렉션</h2>
      <CollectionList :items="rows" empty="팔로우한 회원의 공개 컬렉션이 여기에 표시돼요." />
    </section>
    <RouterLink v-else :to="{name:'login'}">로그인하고 취향이 맞는 회원을 팔로우해 보세요.</RouterLink>
  </main>
</template>
<script setup>
import { ref, watch } from 'vue';
import { useMovieStore } from '@/stores/counter';
import { social, memberRoute } from '@/components/Social/api';
import CollectionList from '@/components/Social/CollectionList.vue';
const store = useMovieStore();
const query = ref(''), rows = ref([]), error = ref(false), busy = ref(false), retry = ref(0);
watch([query, () => store.Token, retry], ([text, token], _, cleanup) => {
  const q = text.trim();
  const controller = new AbortController();
  rows.value = [];
  error.value = false;
  busy.value = Boolean(q || token);
  if (!busy.value) return;
  const timer = setTimeout(async () => {
    try {
      const data = await social(q ? 'members/' : 'collections/', 'get', q ? { q } : { scope:'following' }, controller.signal);
      if (!controller.signal.aborted) rows.value = data;
    } catch { if (!controller.signal.aborted) error.value = true; }
    finally { if (!controller.signal.aborted) busy.value = false; }
  }, q ? 220 : 0);
  cleanup(() => { clearTimeout(timer); controller.abort(); });
}, { immediate:true });
</script>
<style scoped>
input { margin:24px 0; padding:14px 16px; }
.member-row { display:flex; align-items:center; justify-content:space-between; gap:15px; padding:18px 0; border-bottom:1px solid var(--line); }
.member-row span { overflow-wrap:anywhere; }
small { flex:none; }
</style>
