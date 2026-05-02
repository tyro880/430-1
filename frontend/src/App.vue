<template>
  <div class="app-container">
    <header class="header">
      <h1>EEG Viewer - 睡眠分期标注工具</h1>
      <div class="header-controls">
        <FileUpload @file-loaded="handleFileLoaded" />
      </div>
    </header>

    <main class="main-content" v-if="eegData">
      <div class="left-panel">
        <ControlPanel
          :channels="channels"
          :visibleChannels="visibleChannels"
          :playbackSpeed="playbackSpeed"
          :isPlaying="isPlaying"
          :currentTime="currentTime"
          :totalDuration="totalDuration"
          :samplingRate="samplingRate"
          @toggle-channel="toggleChannel"
          @speed-change="updatePlaybackSpeed"
          @play-pause="togglePlay"
          @seek="seekTo"
          @zoom="handleZoom"
        />
        
        <EEGCanvas
          ref="eegCanvas"
          :eegData="eegData"
          :channels="channels"
          :visibleChannels="visibleChannels"
          :currentTime="currentTime"
          :zoomLevel="zoomLevel"
          :annotations="annotations"
          :isPlaying="isPlaying"
          @time-change="handleTimeChange"
          @add-annotation="addAnnotation"
          @update-annotation="updateAnnotation"
          @delete-annotation="deleteAnnotation"
        />
      </div>

      <div class="right-panel">
        <SpectrumPanel
          :eegData="eegData"
          :channels="visibleChannels"
          :currentTime="currentTime"
          :samplingRate="samplingRate"
          :windowSize="2048"
        />
        
        <AnnotationPanel
          :annotations="annotations"
          :currentTime="currentTime"
          :sleepStages="sleepStages"
          @select-annotation="selectAnnotation"
          @delete-annotation="deleteAnnotation"
          @add-annotation="addAnnotationAtCurrentTime"
        />
      </div>
    </main>

    <div class="welcome-screen" v-else>
      <div class="welcome-content">
        <h2>欢迎使用 EEG Viewer</h2>
        <p>拖拽 CSV 文件到此处或点击下方按钮开始查看波形</p>
        <FileUpload @file-loaded="handleFileLoaded" :full-width="true" />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import FileUpload from './components/FileUpload.vue'
import ControlPanel from './components/ControlPanel.vue'
import EEGCanvas from './components/EEGCanvas.vue'
import SpectrumPanel from './components/SpectrumPanel.vue'
import AnnotationPanel from './components/AnnotationPanel.vue'
import { parseCSV } from './utils/csvParser.js'

const eegData = ref(null)
const channels = ref([])
const visibleChannels = ref([])
const currentTime = ref(0)
const zoomLevel = ref(1)
const playbackSpeed = ref(1)
const isPlaying = ref(false)
const samplingRate = ref(256)
const annotations = ref([])
const selectedAnnotation = ref(null)

const sleepStages = [
  { id: 'Wake', label: 'Wake', color: '#ff6b6b' },
  { id: 'REM', label: 'REM', color: '#4ecdc4' },
  { id: 'N1', label: 'N1', color: '#45b7d1' },
  { id: 'N2', label: 'N2', color: '#96ceb4' },
  { id: 'N3', label: 'N3', color: '#ffeaa7' }
]

const totalDuration = computed(() => {
  if (!eegData.value || !eegData.value.length) return 0
  return eegData.value.length / samplingRate.value
})

function handleFileLoaded(fileContent, fileName) {
  const result = parseCSV(fileContent)
  eegData.value = result.data
  channels.value = result.channels
  visibleChannels.value = [...result.channels]
  currentTime.value = 0
  annotations.value = []
}

function toggleChannel(channel) {
  const index = visibleChannels.value.indexOf(channel)
  if (index > -1) {
    visibleChannels.value.splice(index, 1)
  } else {
    visibleChannels.value.push(channel)
  }
}

function updatePlaybackSpeed(speed) {
  playbackSpeed.value = speed
}

function togglePlay() {
  isPlaying.value = !isPlaying.value
}

function seekTo(time) {
  currentTime.value = Math.max(0, Math.min(time, totalDuration.value))
}

function handleTimeChange(time) {
  currentTime.value = time
}

function handleZoom(delta) {
  zoomLevel.value = Math.max(0.1, Math.min(10, zoomLevel.value + delta * 0.1))
}

function addAnnotation(annotation) {
  annotations.value.push({
    id: Date.now(),
    ...annotation
  })
}

function addAnnotationAtCurrentTime(stage) {
  const duration = 30
  addAnnotation({
    stage: stage,
    startTime: currentTime.value,
    endTime: currentTime.value + duration
  })
}

function updateAnnotation(id, updates) {
  const annotation = annotations.value.find(a => a.id === id)
  if (annotation) {
    Object.assign(annotation, updates)
  }
}

function deleteAnnotation(id) {
  const index = annotations.value.findIndex(a => a.id === id)
  if (index > -1) {
    annotations.value.splice(index, 1)
  }
}

function selectAnnotation(annotation) {
  selectedAnnotation.value = annotation
  if (annotation) {
    currentTime.value = annotation.startTime
  }
}

watch(isPlaying, (playing) => {
  if (!playing) return
  
  let lastTime = performance.now()
  let animationId = null
  
  function animate(currentTimeMs) {
    if (!isPlaying.value) return
    
    const deltaTime = (currentTimeMs - lastTime) / 1000
    lastTime = currentTimeMs
    
    currentTime.value += deltaTime * playbackSpeed.value
    
    if (currentTime.value >= totalDuration.value) {
      currentTime.value = 0
      isPlaying.value = false
      return
    }
    
    animationId = requestAnimationFrame(animate)
  }
  
  animationId = requestAnimationFrame(animate)
})
</script>

<style scoped>
.app-container {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background-color: var(--bg-primary);
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 24px;
  background-color: var(--bg-secondary);
  border-bottom: 1px solid var(--border);
}

.header h1 {
  font-size: 24px;
  color: var(--accent);
}

.main-content {
  display: flex;
  flex: 1;
  overflow: hidden;
}

.left-panel {
  flex: 1;
  display: flex;
  flex-direction: column;
  padding: 16px;
  gap: 16px;
  overflow: hidden;
}

.right-panel {
  width: 350px;
  display: flex;
  flex-direction: column;
  padding: 16px;
  gap: 16px;
  border-left: 1px solid var(--border);
  background-color: var(--bg-secondary);
  overflow-y: auto;
}

.welcome-screen {
  flex: 1;
  display: flex;
  justify-content: center;
  align-items: center;
}

.welcome-content {
  text-align: center;
  padding: 40px;
}

.welcome-content h2 {
  font-size: 32px;
  color: var(--accent);
  margin-bottom: 16px;
}

.welcome-content p {
  color: var(--text-secondary);
  margin-bottom: 24px;
  font-size: 16px;
}
</style>
