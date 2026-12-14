<template>
  <ProfilePage v-if="person" :key="userId" :user-id="userId" :nickname="person.nickname || person.username || ''" />
  <main v-else class="profile-status">
    <div class="container py-4">
      <p v-if="loading" role="status">프로필을 불러오는 중이에요.</p>
      <template v-else>
        <p role="alert">프로필을 불러오지 못했어요.</p>
        <RouterLink class="btn btn-outline-light" :to="{ name: 'movie' }">영화 둘러보기</RouterLink>
      </template>
    </div>
  </main>
</template>

<script setup>
import axios from 'axios';
import { computed, ref, watch } from 'vue';
import { useRoute } from 'vue-router';
import ProfilePage from '@/components/Profile/ProfilePage.vue';
import { useMovieStore } from '@/stores/counter';

const route = useRoute();
const store = useMovieStore();
const userId = computed(() => route.params.userId);
const person = ref(null);
const loading = ref(false);

watch(userId, async (id, _, onCleanup) => {
  const controller = new AbortController();
  onCleanup(() => controller.abort());
  person.value = null;
  loading.value = /^\d+$/.test(String(id));
  if (!loading.value) return;

  try {
    const { data } = await axios.get(`${store.API_URL}dj-rest-auth/${id}/`, { signal: controller.signal });
    if (!controller.signal.aborted) person.value = data;
  } catch {
    if (!controller.signal.aborted) person.value = null;
  } finally {
    if (!controller.signal.aborted) loading.value = false;
  }
}, { immediate: true });
</script>

<style scoped>
.profile-status { min-height: calc(100vh - 68px); background: #2b3342; color: #f3ecdf; }
</style>
