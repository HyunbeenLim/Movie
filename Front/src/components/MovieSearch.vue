<template>
  <form class="search" role="search" @submit.prevent="submit" @focusout="leave">
    <button type="submit" aria-label="검색" @mousedown.prevent>
      <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <circle cx="10" cy="10" r="7"/><path d="M15 15l6 6"/>
      </svg>
    </button>
    <input ref="field" v-model="query" role="combobox" aria-label="영화 제목, 감독, 배우 검색"
      placeholder="영화 제목, 감독, 배우 검색" autocomplete="off" aria-autocomplete="list"
      aria-controls="suggestions" :aria-expanded="open && rows.length > 0"
      :aria-activedescendant="open && active >= 0 ? 'movie-option-' + active : undefined"
      @focus="open = true" @keydown="navigate" />
    <ul v-show="open && rows.length" id="suggestions" role="listbox">
      <li v-for="(row, i) in rows" :id="'movie-option-' + i" :key="row.id"
        role="option" :aria-selected="active === i" @mousedown.prevent
        @mouseenter="active = i" @click="choose(row)">
        <img v-if="row.poster" :src="'https://image.tmdb.org/t/p/w92/' + row.poster" alt="">
        <div>{{ row.title }} <small>{{ row.released_date?.slice(0,4) }}</small>
          <small v-if="people(row)" class="credit">{{ people(row) }}</small>
        </div>
      </li>
    </ul>
  </form>
</template>

<script setup>
import { ref, watch } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import axios from 'axios';
import { useMovieStore } from '@/stores/counter';
const route = useRoute(), router = useRouter(), store = useMovieStore();
const field = ref(null)
const query = ref(''), rows = ref([]), open = ref(false), active = ref(-1);
function close() { open.value = false; active.value = -1; }
function leave(event) {
  if (!event.currentTarget.contains(event.relatedTarget)) close();
}
function people(row) {
  return [...row.directors, ...row.cast_names]
    .filter(name => name.replace(/\s/g, "").toLowerCase().includes(query.value.replace(/\s/g, "").toLowerCase())).join(', ');
}
function choose(row) {
  close();
  router.push({ name: 'moviedetail', params: { movieId: row.id } });
}
function submit() {
  if (!query.value.trim()) return field.value.focus()
  if (open.value && rows.value[active.value]) return choose(rows.value[active.value]);
  const q = query.value.trim();
  close();
  if (q) router.push({ name: 'search', query: { q } });
}
function navigate(event) {
  if (event.isComposing) return;
  if (event.key === 'Escape') close();
  if (['ArrowUp', 'ArrowDown'].includes(event.key) && rows.value.length) {
    event.preventDefault();
    open.value = true;
    const n = rows.value.length;
    active.value = event.key === 'ArrowDown' ? (active.value + 1) % n
      : active.value <= 0 ? n - 1 : active.value - 1;
    document.getElementById('movie-option-' + active.value)?.scrollIntoView({ block: 'nearest' });
  }
}
watch(() => route.fullPath, close);
watch(query, (text, _, cleanup) => {
  rows.value = [];
  active.value = -1;
  open.value = true;
  if (!text.trim()) return;
  const controller = new AbortController();
  const timer = setTimeout(async () => {
    try {
      const { data } = await axios.get(store.API_URL + 'movies/suggestions/', {
        params: { q: text.trim() }, signal: controller.signal,
      });
      if (!controller.signal.aborted) rows.value = data;
    } catch { /* Enter still opens the complete search results. */ }
  }, 220);
  cleanup(() => { clearTimeout(timer); controller.abort(); });
});
</script>

<style scoped>
.search { display:flex; position:relative; min-width:0; border:1px solid #7a889e; border-radius:10px; background:var(--surface,#2c3549); }
.search:focus-within { box-shadow:0 0 0 2px #8aabd866; }
button,input { border:0; background:none; color:inherit; padding:9px 12px; }
input { width:100%; min-width:0; padding-left:0; outline:0; }
input::placeholder { color:inherit; opacity:.75; }
ul { position:absolute; top:calc(100% + 6px); left:0; right:0; z-index:1050; max-height:55vh; overflow:auto; margin:0; padding:6px; border:1px solid #8392ab88; border-radius:12px; background:var(--surface,#242e40); box-shadow:0 10px 32px #0003; }
li { display:flex; align-items:center; gap:12px; padding:7px; border-radius:8px; cursor:pointer; }
li[aria-selected=true] { background:#839bc333; }
img { width:36px; height:54px; border-radius:4px; object-fit:cover; }
small { opacity:.75; }
.credit { display:block; }
@media(max-width:767px) { .search { grid-column:1/-1; grid-row:2; } }
</style>
