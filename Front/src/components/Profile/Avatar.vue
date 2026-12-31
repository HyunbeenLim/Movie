<template>
  <img class="avatar" :src="pictures[userId] || presets[0].src" alt="">
</template>
<script setup>
import { watch } from 'vue'
import { useMovieStore } from '@/stores/counter'
import { pictures, presets, loadAvatar } from './avatars'
const props = defineProps({userId: [String, Number]})
const store = useMovieStore()
watch(() => props.userId, id => loadAvatar(store.API_URL,id), {immediate:true})
</script>
<style scoped>
.avatar { width:2rem; height:2rem; border-radius:50%; object-fit:cover; margin-right:.5rem; }
</style>
