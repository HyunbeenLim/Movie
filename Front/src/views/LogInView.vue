<template>
  <div class="container d-flex justify-content-center align-items-center py-5">
    <div class="card p-5 shadow-lg login-card">
      <h1 class="text-center mb-4">로그인</h1>
      <form @submit.prevent="logIn">
        <!-- Username -->
        <div class="mb-4">
          <label for="username" class="form-label">아이디</label>
          <input
            type="text"
            id="username"
            v-model.trim="username"
            :class="['form-control', 'form-control-lg', { 'is-invalid': submitted && !username }]"
            placeholder="아이디를 입력해주세요"
          />
          <div v-if="submitted && !username" class="invalid-feedback">아이디를 입력해주세요.</div>
        </div>
        <!-- Password -->
        <div class="mb-4">
          <label for="password" class="form-label">비밀번호</label>
          <input
            type="password"
            id="password"
            v-model.trim="password"
            :class="['form-control', 'form-control-lg', { 'is-invalid': submitted && !password }]"
            placeholder="비밀번호를 입력해주세요"
          />
          <div v-if="submitted && !password" class="invalid-feedback">비밀번호를 입력해주세요.</div>
        </div>
        <p v-if="serverError" class="text-danger" role="alert">{{ serverError }}</p>
        <label class="remember">
          <input type="checkbox" v-model="remember"> 로그인 상태 유지 (14일)
        </label>
        <p class="session-note">{{ remember ? '개인 기기에서만 사용해 주세요.' : '탭을 닫거나 2시간 동안 활동이 없으면 로그아웃돼요.' }}</p>
        <button type="submit" :disabled="pending" class="btn btn-dark btn-lg w-100">로그인</button>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref } from "vue";
import { useMovieStore } from "@/stores/counter";

const store = useMovieStore();
const username = ref("");
const password = ref("");
const submitted = ref(false);

const remember = ref(false);
const pending = ref(false);
const serverError = ref('');

const logIn = async () => {
  if (pending.value) return;
  serverError.value = '';
  submitted.value = true;
  if (!username.value || !password.value) {
    console.log("입력값 확인 필요");
    return;
  }

  const payload = {
    username: username.value,
    password: password.value,
    remember: remember.value,
  };
  pending.value = true;
  try {
    await store.logIn(payload);
  } catch (error) {
    serverError.value = error.response?.status === 400
      ? '아이디 또는 비밀번호를 확인해 주세요.'
      : '서버에 연결하지 못했어요. 잠시 후 다시 시도해 주세요.';
  } finally {
    pending.value = false;
  }
};
</script>

<style scoped>
.remember { display:flex; align-items:center; gap:8px; cursor:pointer }
.session-note { font-size:.85rem; color:var(--muted); margin:8px 0 18px; word-break:keep-all }
/* 전체 컨테이너 */
.container {
  max-width: 80%; /* 화면 너비의 80% */
}

/* 로그인 카드 */
.login-card {
  width: 100%;
  max-width: 480px; /* 최대 너비 설정 */
  height: auto;
  border-radius: 12px;
  background-color: #fff; /* 흰색 배경 */
}

/* 입력 필드 */
.form-control-lg {
  font-size: 18px; /* 폰트 크기 증가 */
  height: calc(2.5rem + 2px); /* 높이 증가 */
  padding: 10px; /* 내부 여백 증가 */
}

.is-invalid {
  border-color: #f46c79; /* 빨간 테두리 */
}

.invalid-feedback {
  color: #f46c79;
}

/* 버튼 */
.btn-dark {
  background-color: #000; /* 검은색 배경 */
  color: #fff; /* 흰색 텍스트 */
}

.btn-dark:hover {
  background-color: #333; /* hover 시 더 밝은 검은색 */
}

.btn-lg {
  font-size: 18px; /* 버튼 텍스트 크기 증가 */
}
</style>