<template>
  <button v-if="review.spoiler" type="button" class="spoiler" :aria-expanded="visible" @click="visible = !visible">
    {{ visible ? '스포일러 숨기기' : '스포일러가 포함된 한줄평이에요 · 보기' }}
  </button>
  <p v-if="!review.spoiler || visible">{{ review.content }}</p>
</template>
<script setup>
import { ref, watch } from 'vue';
const props = defineProps({ review: Object });
const visible = ref(false);
watch(() => props.review, () => { visible.value = false; });
</script>
<style scoped>
.spoiler { background: transparent; color: inherit; padding: 8px 0; border: 0; text-decoration: underline; text-underline-offset: 4px; }
p { white-space: pre-wrap; overflow-wrap: anywhere; margin: 8px 0 12px; }
</style>
