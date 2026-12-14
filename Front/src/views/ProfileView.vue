<template>
  <ProfilePage
    v-if="store.userId"
    :key="store.userId"
    :user-id="store.userId"
    :nickname="store.userNickname || store.userName || ''"
    is-own
  />
</template>

<script setup>
import ProfilePage from '@/components/Profile/ProfilePage.vue';
import { useMovieStore } from '@/stores/counter';

const store = useMovieStore();
</script>
