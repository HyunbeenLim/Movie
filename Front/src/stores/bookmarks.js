import { defineStore } from 'pinia';
import { ref, watch } from 'vue';
import axios from 'axios';
import { useMovieStore } from './counter';

export const useBookmarks = defineStore('bookmarks', () => {
  const store = useMovieStore();
  const ids = ref(new Set());
  const pending = ref(new Set());
  const ready = ref(false);
  const revision = ref(0);
  const failed = ref(false);

  async function load() {
    const token = store.Token;
    ids.value.clear();
    pending.value.clear();
    ready.value = failed.value = false;
    if (!token) return;
    try {
      const { data } = await axios.get(store.API_URL + 'movies/bookmarks/?ids=1', {
        headers: { Authorization: 'Token ' + token },
      });
      if (token === store.Token) {
        ids.value = new Set(data);
        ready.value = true;
      }
    } catch {
      if (token === store.Token) failed.value = true;
    }
  }
  watch(() => store.Token, load, { immediate: true });

  async function toggle(id) {
    if (!ready.value || pending.value.has(id)) return;
    const token = store.Token;
    const saved = ids.value.has(id);
    pending.value.add(id);
    try {
      const { data } = await axios({
        url: store.API_URL + 'movies/' + id + '/bookmark/',
        method: saved ? 'delete' : 'put',
        headers: { Authorization: 'Token ' + token },
      });
      if (token !== store.Token) return;
      if (saved) ids.value.delete(id);
      else ids.value.add(id);
      revision.value++;
      return data.count;
    } finally {
      if (token === store.Token) pending.value.delete(id);
    }
  }
  return { ids, pending, revision, ready, failed, load, toggle };
});
