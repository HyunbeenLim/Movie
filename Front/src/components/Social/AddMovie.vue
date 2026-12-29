<template>
  <details class="picker" @toggle="toggle">
    <summary>＋ 컬렉션에 담기</summary>
    <div class="picker-box">
      <p v-if="busy" role="status">불러오는 중이에요.</p>
      <p v-if="error" role="alert">요청을 처리하지 못했어요. <button class="social-btn" @click="load">다시 시도</button></p>
      <label v-for="item in items" :key="item.id">
        <input type="checkbox" :checked="item.contains" :disabled="busy" @change="change(item, $event)">
        {{ item.title }} {{ item.public ? '(공개)' : '' }}
      </label>
      <p role="status">{{ notice }}</p>
      <details ref="form"><summary>새 컬렉션 만들기</summary>
        <CollectionForm :movie-id="movieId" @saved="created" />
      </details>
    </div>
  </details>
</template>
<script setup>
import { ref } from 'vue';
import { useMovieStore } from '@/stores/counter';
import { social } from './api';
import CollectionForm from './CollectionForm.vue';
const props = defineProps({ movieId:Number });
const store = useMovieStore();
const items = ref([]), busy = ref(false), error = ref(false), form = ref(null), notice = ref('');
function toggle(e) {
  if (e.target.open) { notice.value = ''; load(); }
}
async function load() {
  busy.value = true;
  error.value = false;
  try { items.value = await social('collections/', 'get', { owner:store.userId, movie:props.movieId }); }
  catch { error.value = true; }
  finally { busy.value = false; }
}
async function change(item, event) {
  const input = event.target, add = input.checked;
  busy.value = true;
  error.value = false;
  notice.value = '';
  try {
    await social('collections/' + item.id + '/movies/' + props.movieId + '/', add ? 'put' : 'delete');
    item.contains = add;
    notice.value = add ? '컬렉션에 담았어요.' : '컬렉션에서 뺐어요.';
  } catch { input.checked = item.contains; error.value = true; }
  finally { busy.value = false; }
}
function created() {
  form.value.open = false;
  notice.value = '새 컬렉션에 담았어요.';
  load();
}
</script>
<style scoped>
.picker { margin-top:16px; max-width:440px; }
.picker > summary { color:var(--accent); list-style:none; font-weight:700; }
.picker-box { margin-top:14px; padding:16px; border:1px solid var(--line); border-radius:12px; }
.picker-box > label { display:block; padding:6px 0; overflow-wrap:anywhere; }
.picker-box p { margin:6px 0; }
</style>
