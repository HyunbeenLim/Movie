import axios from 'axios';
import { useMovieStore } from '@/stores/counter';

export async function social(path, method = 'get', data, signal) {
  const store = useMovieStore();
  const headers = store.Token ? { Authorization: 'Token ' + store.Token } : {};
  const response = await axios({
    url: store.API_URL + 'movies/' + path, headers, method, signal,
    ...(method === 'get' ? { params: data } : { data }),
  });
  return response.data;
}

export function memberRoute(id) {
  return Number(useMovieStore().userId) === Number(id)
    ? { name: 'profile' } : { name: 'otherprofile', params: { userId: id } };
}
