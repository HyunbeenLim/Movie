<template>
  <section class="editor">
    <button type="button" aria-label="프로필 사진 선택" @click="file.click()">
      <img v-if="image" :src="preview" alt="원형 미리보기">
      <img v-else-if="choice !== null" :src="presets[choice].src" alt="선택한 사진">
      <Avatar v-else :user-id="store.userId" />
    </button>
    <div>
      <input hidden ref="file" type="file" accept="image/jpeg,image/png,image/webp" @change="pick">
      <button class="social-btn" @click="file.click()">사진 업로드</button>
      <button @click="select(0)">기본 사진으로</button>
      <div v-if="image">
        <label v-for="(_,key) in crop" :key="key">{{ labels[key] }}
          <input type="range" v-model.number="crop[key]" :min="key==='zoom'?1:0" :max="key==='zoom'?3:1" step=".01">
        </label>
      </div>
      <div class="choices">
        <button v-for="(item,i) in presets" :key="i" :aria-label="item.name" :aria-pressed="choice===i" @click="select(i)">
          <img :src="item.src" alt="">
        </button>
      </div>
      <button v-if="image || choice!==null" class="social-btn" :disabled="busy" @click="save">사진 저장</button>
      <span role="status">{{ message }}</span>
    </div>
  </section>
</template>
<script setup>
import { computed, onUnmounted, reactive, ref, shallowRef } from 'vue'
import axios from 'axios'
import Avatar from './Avatar.vue'
import { pictures, presets } from './avatars'
import { useMovieStore } from '@/stores/counter'
const store = useMovieStore()
const image = shallowRef(null), file = ref(), choice = ref(null), message = ref(''), busy = ref(false)
const crop = reactive({zoom:1,x:.5,y:.5})
const labels = {zoom:'확대',x:'좌우',y:'상하'}
onUnmounted(() => image.value?.close())
function select(i) {
  image.value?.close()
  choice.value=i
  image.value=null
  message.value=''
}
async function pick() {
  const blob=file.value.files[0]
  file.value.value=''
  if (!blob) return
  if (blob.size>10*1024*1024 || !['image/jpeg','image/png','image/webp'].includes(blob.type)) {
    message.value='10MB 이하 JPG, PNG, WebP 파일을 선택해 주세요.'
    return
  }
  try {
    const bitmap=await createImageBitmap(blob)
    select(null)
    Object.assign(crop,{zoom:1,x:.5,y:.5})
    image.value=bitmap
  } catch { message.value='사진을 읽을 수 없어요.' }
}
const canvas=computed(()=>{
  const el=document.createElement('canvas')
  el.width=el.height=320
  const {width,height}=image.value
  const side=Math.min(width,height)/crop.zoom
  el.getContext('2d').drawImage(image.value,(width-side)*crop.x,(height-side)*crop.y,side,side,0,0,320,320)
  return el
})
const preview=computed(()=>canvas.value.toDataURL('image/jpeg',.92))
async function save() {
  busy.value=true
  const id=store.userId, preset=choice.value
  const src=image.value ? preview.value : presets[preset].src
  try {
    const data=new FormData()
    if (image.value) data.append('photo',await new Promise(resolve=>canvas.value.toBlob(resolve,'image/jpeg',.92)),'avatar.jpg')
    else data.append('preset',preset)
    await axios({url:store.API_URL+'accounts/avatar/'+id+'/',method:preset===0?'delete':'put',
      data,headers:{Authorization:'Token '+store.Token}})
    pictures[id]=src
    select(null)
    message.value='사진을 저장했어요.'
  } catch { message.value='사진을 저장하지 못했어요.' }
  finally { busy.value=false }
}
</script>
<style scoped>
.editor { display:flex; flex-wrap:wrap; gap:20px; align-items:center; margin:25px 0 }
button { background:none; color:inherit; border:none; padding:6px }
.social-btn { border:1px solid var(--line); padding:8px 12px }
.editor > button :deep(img) { width:112px; height:112px; border-radius:50% }
.choices img { width:38px; border-radius:50% }
[aria-pressed=true] img { outline:2px solid var(--accent); outline-offset:2px }
label { display:flex; gap:8px }
</style>
