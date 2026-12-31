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
        <RouterLink :to="{ name: 'members' }">회원 찾기</RouterLink>
      </div>

      <MovieSearch />
      <div class="utilities">
        <button type="button" class="theme" :aria-label="light ? '다크 모드로 전환' : '라이트 모드로 전환'"
          @click="applyTheme(!light)">{{ light ? '☀' : '☾' }}</button>
      <details v-if="store.isLogin" ref="accountMenu" class="account-menu account-details">
        <summary><UserAvatar :user-id="store.userId" />{{ store.userNickname ? `${store.userNickname} 님` : '내 계정' }}</summary>
        <div class="account-links">
          <RouterLink :to="{ name: 'profile' }" @click="closeAccountMenu">내 프로필</RouterLink>
          <button type="button" @click="closeAccountMenu(); store.logout()">로그아웃</button>
        </div>
      </details>

      <div v-else class="account-menu guest-links">
        <RouterLink :to="{ name: 'login' }">로그인</RouterLink>
        <RouterLink :to="{ name: 'signup' }">회원가입</RouterLink>
      </div>
      </div>
    </nav>
  </header>

  <RouterView />
  <div class="notice-region" role="status" aria-live="polite" aria-atomic="true">
    <Transition name="toast-slide">
      <aside v-if="store.recommendationNotice" class="recommendation-notice">
        <div>
          <strong>{{ store.recommendationNotice.title }}</strong>
          <p>{{ store.recommendationNotice.body }}</p>
        </div>
        <button type="button" aria-label="알림 닫기" @click="store.dismissNotice()">×</button>
      </aside>
    </Transition>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import MovieSearch from "./components/MovieSearch.vue";
import "@/assets/social.css";
import { RouterLink, RouterView } from 'vue-router';
import { useMovieStore } from './stores/counter';


const store = useMovieStore();
const light = ref(false);
function applyTheme(value) {
  light.value = value;
  document.documentElement.dataset.theme = value ? 'light' : 'dark';
  try { localStorage.setItem('tripleh:theme', document.documentElement.dataset.theme); }
  catch { /* Session-only theme. */ }
}
try { applyTheme(localStorage.getItem('tripleh:theme') === 'light'); }
catch { applyTheme(false); }

const accountMenu = ref(null);

function closeAccountMenu() {
  if (accountMenu.value) accountMenu.value.open = false;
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

.utilities { display:flex; align-items:center; justify-self:end; gap:12px; }
.theme { font:22px/1 sans-serif; border:0; color:inherit; background:transparent; padding:7px; }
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

  .utilities { gap: 4px; }

  .site-brand {
    font-size: 1.2rem;
  }
}
.account-details { position: relative; }
.account-details summary { cursor: pointer; }
.account-links {
  position: absolute;
  z-index: 10;
  right: 0;
  top: calc(100% + 8px);
  display: grid;
  min-width: 140px;
  padding: 8px;
  border: 1px solid #48556a;
  border-radius: 10px;
  background: #1e2535;
}
.account-links a, .account-links button {
  padding: 8px;
  border: 0;
  background: transparent;
  color: inherit;
  text-align: left;
  text-decoration: none;
}
.account-links a:hover, .account-links button:hover { background: #303c52; }

.notice-region {
  position: fixed;
  z-index: 1070;
  right: 16px;
  bottom: calc(20px + env(safe-area-inset-bottom));
  width: min(370px, calc(100vw - 32px));
  pointer-events: none;
}
.recommendation-notice {
  pointer-events: auto;
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  padding: 17px 10px 17px 19px;
  color: #fff;
  background: #263449;
  border: 1px solid #52637c;
  border-radius: 14px;
  box-shadow: 0 10px 32px #0004;
  word-break: keep-all;
}
.recommendation-notice strong { color: #ffe3a9; }
.recommendation-notice p { margin: 5px 0 0; font-size: .9rem; line-height: 1.55; }
.recommendation-notice button {
  background: transparent;
  border: 0;
  color: inherit;
  font-size: 1.4rem;
  padding: 0 10px;
}
@media (prefers-reduced-motion: no-preference) {
  .toast-slide-enter-active, .toast-slide-leave-active { transition: opacity .2s, transform .2s; }
  .toast-slide-enter-from, .toast-slide-leave-to { opacity: 0; transform: translateY(10px); }
}
</style>