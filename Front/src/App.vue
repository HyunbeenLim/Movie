<template>
  <header class="site-header">
    <nav class="container-fluid site-nav" aria-label="메인 메뉴">
      <div class="site-links">
        <RouterLink class="site-brand" :to="{ name: 'home' }">
          Triple H
        </RouterLink>
        <RouterLink class="browse-link" :to="{ name: 'movie' }">
          영화 둘러보기
        </RouterLink>
      </div>

      <form class="site-search" role="search" @submit.prevent="searchMovies">
        <button type="submit" aria-label="검색">
          <i class="fa-solid fa-magnifying-glass" aria-hidden="true"></i>
        </button>
        <input
          v-model="searchQuery"
          type="search"
          placeholder="영화 제목 검색"
          aria-label="영화 제목 검색"
        >
      </form>

      <div v-if="store.isLogin" class="dropdown account-menu">
        <button
          class="account-toggle dropdown-toggle"
          type="button"
          data-bs-toggle="dropdown"
          aria-expanded="false"
          :aria-label="`${store.userNickname || '내'} 계정 메뉴`"
        >
          {{ store.userNickname ? `${store.userNickname} 님` : '내 계정' }}
        </button>

        <ul class="dropdown-menu dropdown-menu-dark dropdown-menu-end">
          <li>
            <RouterLink class="dropdown-item" :to="{ name: 'profile' }">
              내 프로필
            </RouterLink>
          </li>
          <li>
            <button class="dropdown-item" type="button" @click="store.logout()">
              로그아웃
            </button>
          </li>
        </ul>
      </div>

      <div v-else class="account-menu guest-links">
        <RouterLink :to="{ name: 'login' }">로그인</RouterLink>
        <RouterLink :to="{ name: 'signup' }">회원가입</RouterLink>
      </div>
    </nav>
  </header>

  <RouterView />
</template>

<script setup>
import { ref } from 'vue';
import { RouterLink, RouterView, useRouter } from 'vue-router';
import { useMovieStore } from './stores/counter';

const router = useRouter();
const store = useMovieStore();
const searchQuery = ref('');

async function searchMovies() {
  const query = searchQuery.value.trim();
  if (!query) return;

  try {
    await store.getSearchMovies(query);
    await router.push({ name: 'search' });
    searchQuery.value = '';
  } catch (error) {
    console.error('영화 검색에 실패했습니다.', error);
  }
}
</script>

<style scoped>
.site-header {
  border-bottom: 1px solid #414b62;
  background: #1e2535;
  color: #f3ecdf;
}

.site-nav {
  display: grid;
  grid-template-columns: 1fr minmax(180px, 420px) 1fr;
  align-items: center;
  gap: 20px;
  min-height: 68px;
  padding: 10px clamp(16px, 3vw, 48px);
}
.browse-link {
  padding-left: 16px;
  border-left: 1px solid #596276;
}

.site-links,
.guest-links {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px 16px;
}

.site-links a,
.guest-links a {
  color: inherit;
  text-decoration: none;
}

.site-brand {
  font-size: 1.45rem;
  font-weight: 700;
  white-space: nowrap;
}

.browse-link,
.guest-links {
  font-size: .9rem;
}

.browse-link:hover,
.guest-links a:hover {
  text-decoration: underline;
  text-underline-offset: 4px;
}

.site-search {
  display: flex;
  align-items: center;
  min-width: 0;
  border: 1px solid #566078;
  border-radius: 10px;
  background: #2c3549;
}

.site-search:focus-within {
  border-color: #c6cfe4;
}

.site-search button,
.account-toggle {
  border: 0;
  background: transparent;
  color: inherit;
  font: inherit;
}

.site-search button {
  padding: 8px 12px;
}

.site-search input {
  width: 100%;
  min-width: 0;
  padding: 8px 12px 8px 0;
  border: 0;
  outline: none;
  background: transparent;
  color: inherit;
  font: inherit;
}

.site-search input::placeholder {
  color: #c2cada;
}

.account-menu {
  justify-self: end;
}

.account-toggle {
  padding: 6px 0;
}

@media (max-width: 767px) {
  .site-nav {
    grid-template-columns: minmax(0, 1fr) auto;
    gap: 10px 16px;
  }

  .site-search {
    grid-column: 1 / -1;
    grid-row: 2;
  }

  .site-brand {
    font-size: 1.2rem;
  }
}
</style>