import { createApp } from 'vue'
import { createPinia } from 'pinia'
import { useMovieStore } from './stores/counter'

import App from './App.vue'
import Avatar from "./components/Profile/Avatar.vue"
import router from './router'
import './assets/style.css'

const app = createApp(App)
app.component("UserAvatar", Avatar)
const pinia = createPinia()
app.use(pinia)
useMovieStore(pinia).setupSession()
app.use(router)
app.mount('#app')