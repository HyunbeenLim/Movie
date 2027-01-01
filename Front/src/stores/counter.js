import { ref, computed } from 'vue'
import { defineStore } from 'pinia'
import axios from 'axios'
import router from '@/router'

export const useMovieStore = defineStore('movie', () => {

const API_URL = (import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000').replace(/\/+$/, '') + '/'
const Token = ref(null)
const userId = ref(null)
const userName = ref(null)
const userEmail = ref(null)
const userNickname = ref(null)


const isLogin = computed(() => {
  if (Token.value === null) {
    return false
  } else {
    return true
  }
})

const movies = ref([])
const getMovies = function () {
  const headers = Token.value
  ? { Authorization: `Token ${Token.value}` } // Token이 있는 경우 Authorization 헤더 추가
  : {}; // Token이 없는 경우 빈 객체
  axios({
    method:'get',
    url: `${API_URL}movies/`,
    headers: headers
  })
  .then(res => {
    console.log("영화 데이터 가져오기 성공:", res.data);
    // console.log(res.data)
    movies.value = res.data
  })
  .catch(err => {
    console.error("영화 데이터 가져오기 실패:", err);
  })
}

const getMovieDetail = function (movieId) {
  const movie = movies.value.find((element) => element.id == movieId)
  console.log('영화찾음 영화id:',movie.id)
  return movie
}

const genres = ref([])
const getGenres = function () {
  axios({
    method:'get',
    url: `${API_URL}movies/genre/`,
  }) .then((res) => {
    genres.value = res.data
    console.log("장르 데이터 가져오기 성공:", res.data);
  }) .catch((err) => {
    console.error("장르 데이터 가져오기 실패:", err);
  })
}

const selectedGenreMovies = ref([])
const getGenreMovies = function (selectedGenreId) {
  if (!movies.value || movies.value?.length === 0) {
    console.error("영화 데이터가 비어 있습니다.");
    return [];
  }
  if (!selectedGenreId) {
    return movies.value; // 선택된 장르가 없으면 전체 영화 반환
  }
  return movies.value.filter((movie) =>
    movie.genres.some((genre) => genre.id == selectedGenreId)
  );
};

const createSignUp = async function ({ username, email, password1, nickname }) {
  await axios.post(`${API_URL}accounts/signup/`, {
    username, email, password: password1, nickname,
  })
  await logIn({ username, password: password1 })
}

const logIn = async function (payload) {
  const { data } = await axios.post(`${API_URL}dj-rest-auth/login/`, payload)
  startSession(data)
  await router.push({ name: 'home' })
}

// 유저 이름과 이메일 정보 갱신을 위한 요청
const fetchUserInfo = async function() {
  if (!Token.value || !userId.value) return
  try {
    const response = await axios.get(`${API_URL}accounts/user/`, {
      headers: { Authorization: `Token ${Token.value}` }
    })
    userName.value = response.data.username
    userEmail.value = response.data.email
    userNickname.value = response.data.nickname
    console.log('닉네임: ', response.data.nickname)
    console.log('유저 정보 받기 성공:', response.data)
  } catch (error) {
    console.error('유저 정보 받기 실패:', error)
  }
}

// 남의 프로필 방문시 필요한 다른 유저의 정보
const userData = ref(null)
const fetchOtherInfo = async function(user_id) {
  try {
    console.log('fetchOtherInfo 요청시작 유저id:',user_id)
    const response = await axios({
      method: 'get',
      url: `${API_URL}dj-rest-auth/${user_id}/`,
    });
    console.log('타 유저 정보 GET: ', response.data);
    userData.value = response.data; // 성공적으로 데이터를 받아오면 userData 업데이트
  } catch (error) {
    console.error('타 유저 정보 실패: ', error); // 에러 처리
  }
};

const updateUserInfo = async function(updatedInfo) {
  if (!Token.value) return
  try {
    const response = await axios.patch(`${API_URL}accounts/user/`, updatedInfo, {
      headers: { Authorization: `Token ${Token.value}` }
    })
    userName.value = response.data.username
    userEmail.value = response.data.email
    console.log('유저 정보 수정 성공', response.data)
  } catch (error) {
    console.error('유저 정보 수정 실패', error)
  }
}

// Default sessions belong to this tab. Only explicit remembered logins persist.
const sessionKey = 'tripleh:login:v2'
const idleMs = 2 * 60 * 60 * 1000
let session = null
let timer
function scheduleExpiry() {
  clearTimeout(timer)
  if (!session) return
  const remaining = session.deadline - Date.now()
  if (remaining <= 0) return clearSession()
  timer = window.setTimeout(scheduleExpiry, remaining)
}

function startSession(data) {
  if (data.remember) localStorage.setItem(sessionKey, JSON.stringify(data))
  else localStorage.removeItem(sessionKey)
  sessionStorage.removeItem(sessionKey)
  restore(data)
}

function restore(data) {
  session = { ...data, deadline: data.deadline ?? Date.parse(data.expires_at) }
  if (!session.key || !(session.deadline > Date.now())) return clearSession()
  if (!session.remember) sessionStorage.setItem(sessionKey, JSON.stringify(session))
  userId.value = data.user_id
  userName.value = data.user_name
  userEmail.value = data.user_email
  userNickname.value = data.nickname
  Token.value = data.key
  scheduleExpiry()
}

function clearSession() {
  clearTimeout(timer)
  const key = session?.remember ? localStorage : sessionStorage
  if (session && JSON.parse(key.getItem(sessionKey) || 'null')?.key === session.key) {
    key.removeItem(sessionKey)
  }
  session = null
  dismissNotice()
  Token.value = userId.value = userName.value = userEmail.value = userNickname.value = null
  movies.value = []
  likedMovies.value = []
  reviews.value = []
  userReviews.value = []
  userData.value = null
  recommendationReasons.value = {}
  recommendationsIds.value = null
  like_unlike_total.value = lastRecommendationCount.value = 0
  recommendationVersion.value = null
  if (router.currentRoute.value.name) router.replace({ name: 'home' })
}

async function logout() {
  const token = Token.value
  clearSession()
  if (!token) return
  try {
    await axios.post(API_URL + 'accounts/logout/', {}, {headers: {Authorization: 'Token ' + token}})
  } catch (error) {
    if (error.response?.status !== 401) window.alert('이 기기에서 로그아웃했지만 서버에 연결하지 못했어요.')
  }
}

function setupSession() {
  localStorage.removeItem('movie')
  const raw = sessionStorage.getItem(sessionKey) || localStorage.getItem(sessionKey)
  if (raw) {
    try { restore(JSON.parse(raw)) }
    catch {
      sessionStorage.removeItem(sessionKey)
      localStorage.removeItem(sessionKey)
    }
  }
  const current = config => session && config?.url?.startsWith(API_URL) &&
    config.headers?.Authorization === 'Token ' + session.key
  axios.interceptors.response.use(response => {
    if (current(response.config) && !session.remember) {
      session.deadline = Date.now() + idleMs
      sessionStorage.setItem(sessionKey, JSON.stringify(session))
      scheduleExpiry()
    }
    return response
  }, error => {
    if (error.response?.status === 401 && current(error.config)) clearSession()
    return Promise.reject(error)
  })
  window.addEventListener('pageshow', scheduleExpiry)
  window.addEventListener('storage', event => {
    if (event.key === sessionKey && session?.remember && event.oldValue) clearSession()
  })
  if (Token.value) fetchUserInfo()
}

// 유저가 좋아요 누른 영화 정보 저장
const likedMovies = ref(null)

// 좋아요 기능
const movieLike = function (movieId, preference) {
  if (!Token.value) {
    // 로그인이 안 된 경우
    alert("로그인이 필요합니다.");
    router.push({name: 'login'})
    return;
  }
  return axios({
    method:'post',
    url:`${API_URL}movies/${movieId}/like/${preference}/`,
    headers: {
      'Authorization':`Token ${Token.value}`
    }
  })
    .then(res => {
      const movie = movies.value.find((element) => element.id == movieId)
      const {isLike, isDislike, userId} = res.data      
        if (movie) {
          movie.is_liked = isLike;
          movie.is_disliked = isDislike;
        }
      getRecommendations(true);
      return res.data;
    })
    .catch(err => {
      console.log(err)
    })
}

// 사용자의 좋아요 목록 찾기
const fetchLikedMovies = function(user_id) {
  // if (!Token.value) return

  axios({
    method: 'get',
    url: `${API_URL}movies/liked/${user_id}/`,
    // headers: { Authorization: `Token ${Token.value}` }
  })
  .then(res => {
    likedMovies.value = res.data
    console.log('좋아요 목록 가져오기 성공:', likedMovies.value)
  })
  .catch(err => {
    console.log('좋아요 목록 가져오기 실패:', err)
  })
}

// 리뷰 작성
const reviews = ref([])

// 해당 movieId에 해당하는 리뷰만 가져오기
let reviewRequest = 0
const fetchReviews = async function(movieId) {
  if (Number(router.currentRoute.value.params.movieId) !== Number(movieId)) return
  const request = ++reviewRequest
  const headers = Token.value ? { Authorization: 'Token ' + Token.value } : {}
  const response = await axios.get(API_URL + 'movies/' + movieId + '/reviews/', { headers })
  if (request === reviewRequest && Number(router.currentRoute.value.params.movieId) === Number(movieId)) {
    reviews.value = response.data
  }
}

const submitReview = async function(movieId, review) {
  if (!Token.value) return

  try {
    const response = await axios.post(`${API_URL}movies/${movieId}/reviews/create/`, review, {
      headers: { Authorization: `Token ${Token.value}` }
    })
    console.log('Review submitted successfully:', response.data)
    await fetchReviews(movieId)
    return response.data
  } catch (error) {
    console.error('Error submitting review:', error)
    throw error
  }
}

// 로그인한 사용자 본인이 작성한 리뷰들만 저장 
const userReviews = ref([])

const fetchUserReviews = async function(user_id) {
  // if (!Token.value) return

  try {
    const response = await axios.get(`${API_URL}movies/user-reviews/${user_id}/`, {
      // headers: { Authorization: `Token ${Token.value}` }
    })
    userReviews.value = response.data
    console.log('User reviews fetched successfully:', userReviews.value)
  } catch (error) {
    console.error('Error fetching user reviews:', error)
  }
}

// 리뷰 삭제
const deleteReview = async function(movieId, reviewId) {
  if (!Token.value) return

  try {
    await axios.delete(`${API_URL}movies/${movieId}/reviews/${reviewId}/`, {
      headers: { Authorization: `Token ${Token.value}` }
    })
    console.log('리뷰 삭제 성공')
    await fetchReviews(movieId)
  } catch (error) {
    console.error('리뷰 삭제 실패 ㅠㅠ', error)
  }
}
const searchMovieIds = ref([])
const getSearchMovies = async (query) => {
  console.log('검색시작!!!')
  try {
    const response = await axios.get(`${API_URL}movies/search/`, {
     params: { search: query }
    });
    console.log('검색완료!!!')
    // console.log(response.data)
    searchMovieIds.value = response.data.search_movie_ids; // API 응답 구조에 따라 조정 필요
    console.log(searchMovieIds.value)
  } catch (error) {
    console.error('Error searching movies:', error);
    // return [];
  }
};

const updateReview = async function(movieId, reviewId, review) {
  if (!Token.value) return

  try {
    const response = await axios.put(`${API_URL}movies/${movieId}/reviews/${reviewId}/update/`, review, {
      headers: { Authorization: `Token ${Token.value}` }
    })
    console.log('Review updated successfully:', response.data)
    await fetchReviews(movieId)
    return response.data
  } catch (error) {
    console.error('Error updating review:', error)
    throw error
  }
}

// 유저가 좋아요 누른 장르 빈도수 
const genreCountList = ref([])

// 유저가 좋아요 누른 장르 빈도수 총합 
const getLikedGenreCount = function () {
  if (!isLogin.value) return
  axios({
    method:'get',
    url:`${API_URL}movies/genre/count/`,
    headers:{ Authorization:`Token ${Token.value}`}
  })
  .then(res => {
    console.log('장르별 유저의 좋아요 빈도수 가져오기 성공')
    console.log(res.data)
    genreCountList.value = res.data
  })
  .catch(err => {
    console.log('장르별 좋아요수 실패사유:',err)
    genreCountList.value = []
  })
}
// 장르별 빈도수 중 가장 높은 장르id 찾기
const topGenreId = computed(() => {
  if (genreCountList.value.length == 0) return null;
  // 좋아요 수가 가장 높은 장르 ID 반환
  const topGenre = genreCountList.value.reduce((prev, current) =>
    prev.count > current.count ? prev : current
  );
  console.log('최빈수 장르id : ',topGenre.genre_id)
  return topGenre.genre_id;
});

// 협업필터링 추천리스트
const recommendationsIds = ref(null)
const recommendationReasons = ref(null);
const like_unlike_total = ref(0)
const lastRecommendationCount = ref(0);
const recommendationVersion = ref(null);
let recommendationRequest = null;
const recommendationError = ref(false);
const recommendationNotice = ref(null);
let noticeTimer;
let countSequence = 0;

function dismissNotice() {
  clearTimeout(noticeTimer);
  recommendationNotice.value = null;
}

function notify(title, body, pending = false) {
  dismissNotice();
  recommendationNotice.value = { title, body, pending };
  if (!pending) noticeTimer = setTimeout(dismissNotice, 4500);
}

function readHistory(key) {
  try { return JSON.parse(localStorage.getItem(key)) || {}; }
  catch { return {}; }
}

const getRecommendations = async function (fromRating = false) {
  const token = Token.value;
  if (!token) return;
  const sequence = ++countSequence;
  const headers = { Authorization: `Token ${token}` };
  const key = `tripleh:recommendation:${userId.value}`;
  try {
    recommendationError.value = false;
    const { data } = await axios.get(`${API_URL}movies/liked/count/`, { headers });
    if (Token.value !== token || sequence !== countSequence) return;

    const count = data.like_unlike_count;
    like_unlike_total.value = count;
    if (count < 10) {
      recommendationsIds.value = null;
      lastRecommendationCount.value = 0;
      recommendationVersion.value = null;
      dismissNotice();
      return;
    }
    if (recommendationRequest?.token === token) return;

    const cached = recommendationsIds.value?.length > 0;
    const changed = data.model_version && data.model_version !== recommendationVersion.value;
    const history = readHistory(key);
    const remember = (version, size, ratings) => {
      try { localStorage.setItem(key, JSON.stringify({ version, size, ratings })); }
      catch { /* Storage may be disabled. Recommendations still work. */ }
    };
    if (cached && recommendationReasons.value !== null && !changed && count - lastRecommendationCount.value < 10) {
      if (!history.version && data.model_version) {
        remember(data.model_version, data.catalog_size, lastRecommendationCount.value);
      }
      return;
    }
    const added = history.version && history.version !== data.model_version &&
      Number.isInteger(history.size) && data.catalog_size > history.size;
    const first = fromRating === true && count === 10 && !cached && !history.version;
    const more = count - (history.ratings ?? lastRecommendationCount.value) >= 10 &&
      (history.version || cached);
    if (changed) recommendationsIds.value = null;
    if (added) notify('새로운 영화가 도착했어요!', '취향에 맞는 영화를 다시 고르고 있어요.', true);

    const request = { token };
    recommendationRequest = request;
    try {
      const { data: result } = await axios.get(`${API_URL}movies/recommendations/`, { headers });
      if (Token.value !== token || like_unlike_total.value < 10) return;
      recommendationVersion.value = result.model_version;
      recommendationReasons.value = result.reasons || {};
      recommendationsIds.value = result.recommendations;
      lastRecommendationCount.value = result.rating_count ?? count;
      const size = result.catalog_size ?? data.catalog_size;
      remember(result.model_version, size, lastRecommendationCount.value);
      if (!result.recommendations.length) dismissNotice();
      else if (added) notify('새로운 영화가 도착했어요!', '취향에 맞는 영화로 추천 목록을 새로 꾸렸어요.');
      else if (first) notify('첫 추천이 도착했어요!', '영화 10편의 평가를 바탕으로 골랐어요.');
      else if (more) notify('새로운 평가를 반영했어요!', '영화 10편을 더 평가해 주셔서 추천 목록을 새로 꾸렸어요.');
    } finally {
      if (recommendationRequest === request) {
        recommendationRequest = null;
        if (recommendationNotice.value?.pending) dismissNotice();
      }
    }
  } catch (error) {
    if (Token.value === token) recommendationError.value = true;
  }
};

  return { 
    recommendationReasons, recommendationNotice, dismissNotice,
    setupSession, API_URL, movies, getMovies, getMovieDetail, genres, 
    getGenres, selectedGenreMovies, getGenreMovies, 
    createSignUp, logIn, isLogin, logout, Token, movieLike,
    likedMovies, reviews, fetchReviews, submitReview,
    userReviews, fetchUserReviews, userId, userName, deleteReview,
    fetchLikedMovies,searchMovieIds, getSearchMovies,updateReview,
    userEmail, fetchUserInfo, fetchOtherInfo, userData, updateUserInfo,
    getLikedGenreCount, topGenreId, getRecommendations, recommendationError, recommendationVersion,
    like_unlike_total, genreCountList, recommendationsIds, userNickname, lastRecommendationCount,
   }
})
