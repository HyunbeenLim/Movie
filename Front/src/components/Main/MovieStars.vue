<template>
  <section v-if="store.isLogin" class="stars-panel">
    <h2>이 영화는 어떠셨나요?</h2>
    <div class="line">
      <div class="stars" role="group" aria-label="내 별점" @mouseleave="preview = null">
        <span v-for="n in 5" :key="n" aria-hidden="true">
          ★<i :style="{width: Math.min(100, Math.max(0, (display - n + 1) * 100)) + '%'}">★</i>
        </span>
        <div class="hits">
          <button v-for="n in 10" :key="n" :aria-label="n / 2 + '점'" :aria-pressed="movie.score === n / 2"
            :disabled="busy" @mouseenter="preview = n / 2" @focus="preview = n / 2"
            @blur="preview = null" @click="rate(n / 2)"></button>
        </div>
      </div>
      <strong aria-live="polite">{{ display ? display.toFixed(1) + ' / 5' : '별을 눌러 평가해 주세요' }}</strong>
      <button v-if="movie.score" class="cancel" :disabled="busy" @click="rate(null)">평가 취소</button>
    </div>
    <small v-if="error" role="alert">별점을 저장하지 못했어요. 다시 시도해 주세요.</small>
  </section>
</template>

<script setup>
import { computed, ref } from 'vue';
import axios from 'axios';
import { useMovieStore } from '@/stores/counter';
const props = defineProps({ movie: { type: Object, required: true } });
const emit = defineEmits(['changed']);
const store = useMovieStore();
const busy = ref(false);
const error = ref(false);
const preview = ref(null);
const display = computed(() => preview.value ?? props.movie.score ?? 0);

async function rate(score) {
  if (busy.value) return;
  busy.value = true;
  error.value = false;
  try {
    await axios({
      url: store.API_URL + 'movies/' + props.movie.id + '/stars/',
      method: score == null ? 'delete' : 'put',
      data: { score }, headers: { Authorization: 'Token ' + store.Token },
    });
    emit('changed', score);
  } catch { error.value = true; }
  finally { busy.value = false; preview.value = null; }
}
</script>

<style scoped>
.stars-panel { margin:26px 0; border-bottom:1px solid #49556c; padding:0 0 20px; }
h2 { font-size:1.1rem; }
.line { display:flex; flex-wrap:wrap; align-items:center; gap:12px; color:#cad4e2; font-size:.9rem; }
.stars { position:relative; display:flex; font:40px/1.2 Arial,sans-serif; color:#606c80; }
span { position:relative; }
i { position:absolute; top:0; left:0; overflow:hidden; color:#f2ce86; font-style:normal; }
.hits { position:absolute; inset:0; display:grid; grid-template-columns:repeat(10,1fr); }
button { border:none; background:transparent; color:inherit; }
.cancel { text-decoration:underline; text-underline-offset:4px; }
small { color:#ffb9b9; }
</style>
