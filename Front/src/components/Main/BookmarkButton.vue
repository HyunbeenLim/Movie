<template>
  <div :class="detail ? 'save-detail' : 'save-corner'">
    <button type="button" :aria-pressed="saved" :aria-label="label" :title="label"
      :disabled="store.isLogin && ((!marks.ready && !marks.failed) || marks.pending.has(movie.id))"
      @click="save">
      <svg width="18" height="22" viewBox="0 0 18 22" aria-hidden="true">
        <path d="M2 20V2H16V20L9 16Z" :fill="saved ? 'currentColor' : 'none'"
          stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>
      </svg>
      <span v-if="detail">보고 싶어요</span>
    </button>
    <small v-if="detail" aria-live="polite">{{ movie.bookmark_count.toLocaleString() }}명이 이 영화를 보고 싶어 해요.</small>
    <small v-if="error || (detail && marks.failed)" role="alert">북마크 오류 · 다시 눌러 주세요.</small>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue';
import { useRouter } from 'vue-router';
import { useBookmarks } from '@/stores/bookmarks';
import { useMovieStore } from '@/stores/counter';

const props = defineProps({ movie: { type: Object, required: true }, detail: Boolean });
const router = useRouter();
const store = useMovieStore();
const marks = useBookmarks();
const saved = computed(() => marks.ids.has(props.movie.id));
const error = ref(false);
const label = computed(() => props.movie.title + (saved.value ? ' 북마크 해제' : ' 북마크 추가'));
async function save() {
  if (!store.isLogin) return router.push({ name: 'login' });
  const movie = props.movie;
  error.value = false;
  try {
    if (marks.failed) await marks.load();
    if (!marks.ready) throw new Error();
    const count = await marks.toggle(movie.id);
    if (props.detail && count != null) movie.bookmark_count = count;
  } catch {
    error.value = true;
  }
}
</script>

<style scoped>
.save-corner { position:absolute; right:9px; top:9px; }
button { display:flex; align-items:center; justify-content:center; gap:8px; color:white; background:#101622ad; border:0; border-radius:50%; width:38px; height:38px; }
button:hover { background:#101622ed; }
button[aria-pressed=true] { color:#f2ce86; }
.save-detail { margin-top:12px; display:grid; justify-items:start; gap:7px; }
.save-detail button { background:transparent; border:1px solid currentColor; border-radius:6px; width:auto; padding:0 12px; }
small { color:#c1cadb; font-size:.82rem; }
small[role=alert] { background:#202a3b; color:#ffb9b9; }
.save-corner small { position:absolute; right:0; width:120px; padding:6px; }
</style>
