<template>
  <div class="container py-4">
    <UserInfo />
    <p v-if="!likeMovies.length">아직 좋아요를 누른 영화가 없어요.</p>
    <UserLikeMovie 
    v-if="likeMovies.length"
    :like-movies="likeMovies"
    />
    <UserReview v-if="store.userId"
    :user-id="store.userId"/>
  </div>
</template>

<script setup>
import { useMovieStore } from '@/stores/counter';
import { computed, onMounted } from 'vue';
import UserInfo from '@/components/Profile/UserInfo.vue';
import UserLikeMovie from '@/components/Profile/UserLikeMovie.vue';
import UserReview from '@/components/Profile/UserReview.vue';

const store = useMovieStore();
const likeMovies = computed(() => store.likedMovies ?? []);
onMounted(() => {
  if (store.userId) store.fetchLikedMovies(store.userId);
});
</script>

<style scoped>

</style>