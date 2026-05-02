<template>
  <div class="eeg-canvas-container">
    <canvas 
      ref="canvas"
      class="eeg-canvas"
      @mousedown="handleMouseDown"
      @mousemove="handleMouseMove"
      @mouseup="handleMouseUp"
      @mouseleave="handleMouseLeave"
      @wheel="handleWheel"
    ></canvas>
    
    <div class="channel-labels" v-if="visibleChannels.length">
      <div 
        v-for="(channel, index) in visibleChannels" 
        :key="channel"
        class="channel-label"
        :style="{ top: getChannelLabelTop(index) + 'px' }"
      >
        <div class="color-indicator" :style="{ backgroundColor: getChannelColor(channel) }"></div>
        <span>{{ channel }}</span>
      </div>
    </div>
    
    <div class="time-indicator" v-if="currentTime !== null">
      <div class="time-marker" :style="{ left: getTimeMarkerPosition() + '%' }"></div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch, nextTick, computed } from 'vue'

const props = defineProps({
  eegData: {
    type: Array,
    required: true
  },
  channels: {
    type: Array,
    required: true
  },
  visibleChannels: {
    type: Array,
    required: true
  },
  currentTime: {
    type: Number,
    required: true
  },
  zoomLevel: {
    type: Number,
    default: 1
  },
  annotations: {
    type: Array,
    default: () => []
  },
  isPlaying: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits([
  'time-change',
  'add-annotation',
  'update-annotation',
  'delete-annotation'
])

const canvas = ref(null)
const ctx = ref(null)
const animationId = ref(null)
const isMouseDown = ref(false)
const mousePos = ref({ x: 0, y: 0 })
const dragState = ref(null)
const viewport = ref({
  startTime: 0,
  endTime: 10,
  visibleDuration: 10
})

const channelColors = [
  '#ff6b6b', '#4ecdc4', '#45b7d1', '#96ceb4', 
  '#ffeaa7', '#dfe6e9', '#fd79a8', '#a29bfe'
]

const sleepStageColors = {
  'Wake': '#ff6b6b',
  'REM': '#4ecdc4',
  'N1': '#45b7d1',
  'N2': '#96ceb4',
  'N3': '#ffeaa7'
}

const totalSamples = computed(() => props.eegData.length)
const totalDuration = computed(() => props.eegData.length / 256)

onMounted(() => {
  resizeCanvas()
  window.addEventListener('resize', resizeCanvas)
  startAnimation()
})

onUnmounted(() => {
  window.removeEventListener('resize', resizeCanvas)
  stopAnimation()
})

watch(() => [props.currentTime, props.zoomLevel, props.visibleChannels, props.annotations], () => {
  updateViewport()
}, { deep: true })

function resizeCanvas() {
  if (!canvas.value) return
  
  const container = canvas.value.parentElement
  canvas.value.width = container.clientWidth
  canvas.value.height = container.clientHeight
  ctx.value = canvas.value.getContext('2d')
  
  updateViewport()
}

function updateViewport() {
  const visibleDuration = 10 / props.zoomLevel
  viewport.value.visibleDuration = visibleDuration
  
  let startTime = props.currentTime - visibleDuration / 2
  startTime = Math.max(0, Math.min(startTime, totalDuration.value - visibleDuration))
  
  viewport.value.startTime = startTime
  viewport.value.endTime = startTime + visibleDuration
}

function startAnimation() {
  function animate() {
    render()
    animationId.value = requestAnimationFrame(animate)
  }
  animationId.value = requestAnimationFrame(animate)
}

function stopAnimation() {
  if (animationId.value) {
    cancelAnimationFrame(animationId.value)
  }
}

function render() {
  if (!ctx.value || !canvas.value) return
  
  const width = canvas.value.width
  const height = canvas.value.height
  
  ctx.value.fillStyle = '#1a1a2e'
  ctx.value.fillRect(0, 0, width, height)
  
  drawGrid(width, height)
  drawAnnotations(width, height)
  drawWaveforms(width, height)
  drawTimeMarker(width, height)
  drawCursor(width, height)
}

function drawGrid(width, height) {
  const ctx = ctx.value
  
  ctx.strokeStyle = '#2a2a4e'
  ctx.lineWidth = 0.5
  
  const channelCount = props.visibleChannels.length
  const channelHeight = height / (channelCount + 1)
  
  for (let i = 1; i <= channelCount; i++) {
    const y = i * channelHeight
    ctx.beginPath()
    ctx.moveTo(0, y)
    ctx.lineTo(width, y)
    ctx.stroke()
  }
  
  const visibleDuration = viewport.value.endTime - viewport.value.startTime
  const timeStep = visibleDuration > 10 ? 2 : visibleDuration > 5 ? 1 : 0.5
  const startTime = Math.floor(viewport.value.startTime / timeStep) * timeStep
  
  ctx.strokeStyle = '#2a2a4e'
  for (let t = startTime; t < viewport.value.endTime; t += timeStep) {
    const x = timeToX(t, width)
    ctx.beginPath()
    ctx.moveTo(x, 0)
    ctx.lineTo(x, height)
    ctx.stroke()
  }
}

function drawAnnotations(width, height) {
  const ctx = ctx.value
  
  props.annotations.forEach(annotation => {
    let startX = timeToX(annotation.startTime, width)
    let endX = timeToX(annotation.endTime, width)
    
    if (endX < 0 || startX > width) return
    
    startX = Math.max(0, startX)
    endX = Math.min(width, endX)
    
    const color = sleepStageColors[annotation.stage] || '#666'
    
    ctx.fillStyle = color + '40'
    ctx.fillRect(startX, 0, endX - startX, height)
    
    ctx.fillStyle = color
    const labelWidth = 60
    const labelHeight = 24
    const labelX = startX + (endX - startX) / 2 - labelWidth / 2
    
    if (labelX > -labelWidth && labelX < width) {
      ctx.fillRect(labelX, 5, labelWidth, labelHeight)
      ctx.fillStyle = '#1a1a2e'
      ctx.font = 'bold 12px sans-serif'
      ctx.textAlign = 'center'
      ctx.fillText(annotation.stage, labelX + labelWidth / 2, 21)
    }
  })
}

function drawWaveforms(width, height) {
  const ctx = ctx.value
  const channelCount = props.visibleChannels.length
  
  if (channelCount === 0) return
  
  const channelHeight = height / (channelCount + 1)
  const samplingRate = 256
  
  const startSample = Math.floor(viewport.value.startTime * samplingRate)
  const endSample = Math.floor(viewport.value.endTime * samplingRate)
  const visibleSamples = endSample - startSample
  
  if (visibleSamples <= 0) return
  
  props.visibleChannels.forEach((channel, channelIndex) => {
    const color = getChannelColor(channel)
    const centerY = (channelIndex + 1) * channelHeight
    const amplitude = channelHeight * 0.4
    
    ctx.strokeStyle = color
    ctx.lineWidth = 1.5
    ctx.beginPath()
    
    const data = props.eegData
    let minVal = Infinity
    let maxVal = -Infinity
    
    for (let i = startSample; i < endSample && i < data.length; i++) {
      const val = data[i][channel]
      if (val < minVal) minVal = val
      if (val > maxVal) maxVal = val
    }
    
    const dataRange = maxVal - minVal || 1
    const samplesPerPixel = visibleSamples / width
    
    let isFirstPoint = true
    
    for (let x = 0; x < width; x++) {
      const sampleIndex = startSample + Math.floor(x * samplesPerPixel)
      
      if (sampleIndex < 0 || sampleIndex >= data.length) continue
      
      const val = data[sampleIndex][channel]
      const normalizedVal = ((val - minVal) / dataRange - 0.5) * 2
      const y = centerY - normalizedVal * amplitude
      
      if (isFirstPoint) {
        ctx.moveTo(x, y)
        isFirstPoint = false
      } else {
        ctx.lineTo(x, y)
      }
    }
    
    ctx.stroke()
    
    ctx.strokeStyle = color + '60'
    ctx.setLineDash([5, 5])
    ctx.beginPath()
    ctx.moveTo(0, centerY)
    ctx.lineTo(width, centerY)
    ctx.stroke()
    ctx.setLineDash([])
  })
}

function drawTimeMarker(width, height) {
  const ctx = ctx.value
  const x = timeToX(props.currentTime, width)
  
  if (x < 0 || x > width) return
  
  ctx.strokeStyle = '#ff6b6b'
  ctx.lineWidth = 2
  ctx.beginPath()
  ctx.moveTo(x, 0)
  ctx.lineTo(x, height)
  ctx.stroke()
  
  ctx.fillStyle = '#ff6b6b'
  ctx.beginPath()
  ctx.moveTo(x - 6, 0)
  ctx.lineTo(x + 6, 0)
  ctx.lineTo(x, 10)
  ctx.fill()
  
  ctx.beginPath()
  ctx.moveTo(x - 6, height)
  ctx.lineTo(x + 6, height)
  ctx.lineTo(x, height - 10)
  ctx.fill()
}

function drawCursor(width, height) {
  if (!isMouseDown.value && !mousePos.value) return
  
  const ctx = ctx.value
  const x = mousePos.value.x
  
  ctx.strokeStyle = 'rgba(255, 255, 255, 0.5)'
  ctx.lineWidth = 1
  ctx.setLineDash([3, 3])
  ctx.beginPath()
  ctx.moveTo(x, 0)
  ctx.lineTo(x, height)
  ctx.stroke()
  ctx.setLineDash([])
  
  const time = xToTime(x, width)
  ctx.fillStyle = 'rgba(0, 0, 0, 0.8)'
  ctx.fillRect(x - 50, height - 30, 100, 25)
  ctx.fillStyle = '#fff'
  ctx.font = '12px sans-serif'
  ctx.textAlign = 'center'
  ctx.fillText(formatTime(time), x, height - 12)
}

function timeToX(time, width) {
  const visibleDuration = viewport.value.endTime - viewport.value.startTime
  return ((time - viewport.value.startTime) / visibleDuration) * width
}

function xToTime(x, width) {
  const visibleDuration = viewport.value.endTime - viewport.value.startTime
  return viewport.value.startTime + (x / width) * visibleDuration
}

function getChannelColor(channel) {
  const index = props.channels.indexOf(channel)
  return channelColors[index % channelColors.length]
}

function getChannelLabelTop(index) {
  const channelCount = props.visibleChannels.length
  const channelHeight = canvas.value ? canvas.value.height / (channelCount + 1) : 0
  return (index + 1) * channelHeight - 10
}

function getTimeMarkerPosition() {
  if (!canvas.value) return 50
  const width = canvas.value.width
  const x = timeToX(props.currentTime, width)
  return (x / width) * 100
}

function formatTime(seconds) {
  const mins = Math.floor(seconds / 60)
  const secs = Math.floor(seconds % 60)
  const ms = Math.floor((seconds % 1) * 1000)
  return `${mins}:${secs.toString().padStart(2, '0')}.${ms.toString().padStart(3, '0')}`
}

function handleMouseDown(e) {
  const rect = canvas.value.getBoundingClientRect()
  const x = e.clientX - rect.left
  const y = e.clientY - rect.top
  
  isMouseDown.value = true
  mousePos.value = { x, y }
  
  const clickTime = xToTime(x, canvas.value.width)
  
  const clickedAnnotation = props.annotations.find(anno => {
    return clickTime >= anno.startTime && clickTime <= anno.endTime
  })
  
  if (clickedAnnotation) {
    const distToStart = Math.abs(clickTime - clickedAnnotation.startTime)
    const distToEnd = Math.abs(clickTime - clickedAnnotation.endTime)
    
    if (distToStart < 0.5) {
      dragState.value = {
        type: 'resize-start',
        annotationId: clickedAnnotation.id,
        initialValue: clickedAnnotation.startTime
      }
    } else if (distToEnd < 0.5) {
      dragState.value = {
        type: 'resize-end',
        annotationId: clickedAnnotation.id,
        initialValue: clickedAnnotation.endTime
      }
    } else {
      dragState.value = {
        type: 'move',
        annotationId: clickedAnnotation.id,
        initialStartTime: clickedAnnotation.startTime,
        initialEndTime: clickedAnnotation.endTime,
        initialClickTime: clickTime
      }
    }
  }
}

function handleMouseMove(e) {
  const rect = canvas.value.getBoundingClientRect()
  const x = e.clientX - rect.left
  const y = e.clientY - rect.top
  
  mousePos.value = { x, y }
  
  if (isMouseDown.value && dragState.value) {
    const currentTime = xToTime(x, canvas.value.width)
    
    if (dragState.value.type === 'resize-start') {
      const anno = props.annotations.find(a => a.id === dragState.value.annotationId)
      if (anno && currentTime < anno.endTime) {
        emit('update-annotation', anno.id, { startTime: currentTime })
      }
    } else if (dragState.value.type === 'resize-end') {
      const anno = props.annotations.find(a => a.id === dragState.value.annotationId)
      if (anno && currentTime > anno.startTime) {
        emit('update-annotation', anno.id, { endTime: currentTime })
      }
    } else if (dragState.value.type === 'move') {
      const anno = props.annotations.find(a => a.id === dragState.value.annotationId)
      if (anno) {
        const delta = currentTime - dragState.value.initialClickTime
        const newStartTime = dragState.value.initialStartTime + delta
        const newEndTime = dragState.value.initialEndTime + delta
        
        if (newStartTime >= 0 && newEndTime <= totalDuration.value) {
          emit('update-annotation', anno.id, {
            startTime: newStartTime,
            endTime: newEndTime
          })
        }
      }
    }
  } else if (isMouseDown.value) {
    const currentTime = xToTime(x, canvas.value.width)
    emit('time-change', currentTime)
  }
}

function handleMouseUp(e) {
  isMouseDown.value = false
  dragState.value = null
}

function handleMouseLeave() {
  isMouseDown.value = false
  dragState.value = null
  mousePos.value = null
}

function handleWheel(e) {
  e.preventDefault()
  const delta = e.deltaY > 0 ? -1 : 1
}
</script>

<style scoped>
.eeg-canvas-container {
  position: relative;
  flex: 1;
  background-color: var(--bg-primary);
  border-radius: 8px;
  border: 1px solid var(--border);
  overflow: hidden;
  min-height: 400px;
}

.eeg-canvas {
  width: 100%;
  height: 100%;
  cursor: crosshair;
}

.channel-labels {
  position: absolute;
  top: 0;
  left: 0;
  pointer-events: none;
  padding: 8px;
}

.channel-label {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 4px 8px;
  background-color: rgba(26, 26, 46, 0.9);
  border-radius: 4px;
  font-size: 12px;
  position: absolute;
}

.color-indicator {
  width: 8px;
  height: 8px;
  border-radius: 50%;
}

.time-indicator {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  pointer-events: none;
}

.time-marker {
  position: absolute;
  top: 0;
  bottom: 0;
  width: 2px;
  background-color: rgba(255, 107, 107, 0.5);
  transform: translateX(-50%);
}
</style>
