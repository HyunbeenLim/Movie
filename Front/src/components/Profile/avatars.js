import axios from 'axios'
import { reactive } from 'vue'

const colors = [
  ['달빛 바다','#09172d','#759db3','#ffefc2'],
  ['노을','#6c314f','#fba16c','#ffdf91'],
  ['새벽','#242342','#ba9fd2','#f7eafa'],
  ['숲의 호수','#103632','#73b5a0','#f5ffcc'],
  ['흑백','#181818','#aaa','#fff']
]
export const presets = colors.map(([name,sky,horizon,sun],i) => {
  const x = [55,32,72,43,60][i]
  const y = [29,58,40,48,32][i]
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">
    <linearGradient id="s" x2="0" y2="1"><stop stop-color="${sky}"/><stop offset=".64" stop-color="${horizon}"/><stop offset="1" stop-color="${sky}"/></linearGradient>
    <rect width="100" height="100" fill="url(#s)"/>
    <circle cx="${x}" cy="${y}" r="${10+i}" fill="${sun}"/>
    <path fill="${sky}" d="M0 38L24 53L45 61L74 54L100 39V64H0Z" opacity=".8"/>
    <path fill="${sky}" d="M0 48L38 64H0ZM100 52L64 64H100Z"/>
    <path stroke="${sun}" opacity=".7" d="M${x-8} 66h17m-14 3h11m-13 4h18m-16 5h12m-10 6h6"/>
  </svg>`
  return {name, src:'data:image/svg+xml,' + encodeURIComponent(svg)}
})
export const pictures = reactive({})
const loading = new Set()
export async function loadAvatar(base,id) {
  if (!id || pictures[id] || loading.has(id)) return
  loading.add(id)
  try {
    const {data} = await axios.get(base + 'accounts/avatar/' + id + '/')
    pictures[id] ??= data.photo ? 'data:image/jpeg;base64,' + data.photo : presets[data.preset].src
  } catch { /* Keep default artwork when offline. */ }
  finally { loading.delete(id) }
}
