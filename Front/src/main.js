import { createApp } from 'vue'
import { createPinia } from 'pinia'
import piniaPluginPersistedstate from 'pinia-plugin-persistedstate'

import App from './App.vue'
import Avatar from "./components/Profile/Avatar.vue"
import router from './router'
import './assets/style.css'

const app = createApp(App)
app.component("UserAvatar", Avatar)
const pinia = createPinia()
pinia.use(piniaPluginPersistedstate)
app.use(pinia)
app.use(router)
app.mount('#app')