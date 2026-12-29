<template>
  <form class="collection-form" @submit.prevent="submit">
    <label>컬렉션 이름
      <input v-model.trim="draft.title" maxlength="60" class="form-control" required placeholder="예시) 비 오는 날 다시 보고 싶은 영화">
    </label>
    <label>소개 <small>선택</small>
      <textarea v-model.trim="draft.description" maxlength="300" class="form-control" rows="2"></textarea>
    </label>
    <label><input v-model="draft.public" type="checkbox"> 공개하기</label>
    <small>{{ draft.public ? '누구나 보고 링크를 공유할 수 있어요.' : '나만 볼 수 있어요.' }}</small>
    <div><button class="social-btn" :disabled="busy || !draft.title">{{ item ? '변경 사항 저장' : movieId ? '만들고 담기' : '컬렉션 만들기' }}</button></div>
    <p v-if="failed" role="alert">저장하지 못했어요. 다시 시도해 주세요.</p>
  </form>
</template>
<script setup>
import { ref } from 'vue';
import { social } from './api';
const props = defineProps({ item: Object, movieId: Number });
const emit = defineEmits(['saved']);
const draft = ref({ title: props.item?.title || '', description: props.item?.description || '', public: props.item?.public || false });
const busy = ref(false), failed = ref(false);
async function submit() {
  if (busy.value || !draft.value.title) return;
  busy.value = true;
  failed.value = false;
  try {
    const result = props.item
      ? await social('collections/' + props.item.id + '/', 'patch', draft.value)
      : await social('collections/', 'post', { ...draft.value, movie_id: props.movieId });
    draft.value = { title: '', description: '', public: false };
    emit('saved', result);
  } catch { failed.value = true; }
  finally { busy.value = false; }
}
</script>
<style scoped>
.collection-form { display:grid; gap:12px; margin:16px 0; }
.form-control { margin-top:5px; }
</style>
