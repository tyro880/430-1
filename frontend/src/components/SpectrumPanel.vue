<template>
  <div class="spectrum-panel">
    <h3>频谱分析 (FFT)</h3>
    <div class="spectrum-info">
      <div class="info-item">
        <span class="info-label">采样率:</span>
        <span class="info-value">{{ samplingRate }} Hz</span>
      </div>
      <div class="info-item">
        <span class="info-label">窗大小:</span>
        <span class="info-value">{{ windowSize }} 点</span>
      </div>
      <div class="info-item">
        <span class="info-label">频率分辨率:</span>
        <span class="info-value">{{ freqResolution.toFixed(2) }} Hz</span>
      </div>
    </div>
    
    <div class="spectrum-canvas-container">
      <canvas ref="spectrumCanvas" class="spectrum-canvas"></canvas>
    </div>
    
    <div class="band-powers">
      <h4>频段功率</h4>
      <div class="band-list">
        <div 
          v-for="band in bands" 
          :key="band.name"
          class="band-item"
          :style="{ borderLeftColor: band.color }"
        >
          <div class="band-header">
            <span class="band-name">{{ band.name }}</span>
            <span class="band-range">{{ band.range }}</span>
          </div>
          <div class="band-power-bar">
            <div 
              class="band-power-fill"
              :style="{ 
                width: getBandPowerPercent(band) + '%',
                backgroundColor: band.color
              }"
            ></div>
          </div>
          <div class="band-value">
            {{ getBandPower(band).toFixed(2) }}
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch, computed } from 'vue'
import { computeSpectrum, getBandPower } from '../utils/fft.js'

const props = defineProps({
  eegData: {
    type: Array,
    required: true
  },
  channels: {
    type: Array,
    required: true
  },
  currentTime: {
    type: Number,
    required: true
  },
  samplingRate: {
    type: Number,
    required: true
  },
  windowSize: {
    type: Number,
    default: 2048
  }
})

const spectrumCanvas = ref(null)
const ctx = ref(null)
const animationId = ref(null)
const currentSpectrum = ref(null)
const currentFreqs = ref([])

const bands = [
  { name: 'Delta', range: '0.5-4 Hz', low: 0.5, high: 4, color: '#9b59b6' },
  { name: 'Theta', range: '4-8 Hz', low: 4, high: 8, color: '#3498db' },
  { name: 'Alpha', range: '8-13 Hz', low: 8, high: 13, color: '#2ecc71' },
  { name: 'Beta', range: '13-30 Hz', low: 13, high: 30, color: '#f39c12' },
  { name: 'Gamma', range: '30-50 Hz', low: 30, high: 50, color: '#e74c3c' }
]

const freqResolution = computed(() => props.samplingRate / props.windowSize)

onMounted(() => {
  resizeCanvas()
  window.addEventListener('resize', resizeCanvas)
  startAnimation()
})

onUnmounted(() => {
  window.removeEventListener('resize', resizeCanvas)
  stopAnimation()
})

watch(() => [props.currentTime, props.channels], computeCurrentSpectrum, { deep: true })

function resizeCanvas() {
  if (!spectrumCanvas.value) return
  
  const container = spectrumCanvas.value.parentElement
  spectrumCanvas.value.width = container.clientWidth
  spectrumCanvas.value.height = 200
  ctx.value = spectrumCanvas.value.getContext('2d')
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

function computeCurrentSpectrum() {
  if (!props.eegData || props.eegData.length === 0) return
  
  const startSample = Math.floor(props.currentTime * props.samplingRate)
  const halfWindow = props.windowSize / 2
  let dataStart = Math.max(0, startSample - halfWindow)
  let dataEnd = Math.min(props.eegData.length, startSample + halfWindow)
  
  if (dataEnd - dataStart < props.windowSize) {
    if (dataStart === 0) {
      dataEnd = Math.min(props.eegData.length, props.windowSize)
    } else {
      dataStart = Math.max(0, props.eegData.length - props.windowSize)
    }
  }
  
  const channelData = []
  props.channels.forEach(channel => {
    const channelValues = []
    for (let i = dataStart; i < dataEnd; i++) {
      channelValues.push(props.eegData[i][channel] || 0)
    }
    channelData.push(channelValues)
  })
  
  if (channelData.length === 0 || channelData[0].length === 0) return
  
  const avgData = new Array(channelData[0].length).fill(0)
  for (let i = 0; i < channelData.length; i++) {
    for (let j = 0; j < channelData[i].length; j++) {
      avgData[j] += channelData[i][j] / channelData.length
    }
  }
  
  const result = computeSpectrum(avgData, props.samplingRate, props.windowSize)
  currentSpectrum.value = result.spectrum
  currentFreqs.value = result.freqs
}

function render() {
  if (!ctx.value || !spectrumCanvas.value) return
  if (!currentSpectrum.value || currentSpectrum.value.length === 0) return
  
  const width = spectrumCanvas.value.width
  const height = spectrumCanvas.value.height
  
  ctx.value.fillStyle = '#16213e'
  ctx.value.fillRect(0, 0, width, height)
  
  drawGrid(width, height)
  drawSpectrum(width, height)
  drawBandMarkers(width, height)
}

function drawGrid(width, height) {
  const ctx = ctx.value
  
  ctx.strokeStyle = '#2a3a5a'
  ctx.lineWidth = 0.5
  
  const freqMarkers = [0, 10, 20, 30, 40, 50]
  const maxFreq = 50
  
  freqMarkers.forEach(freq => {
    const x = (freq / maxFreq) * width
    ctx.beginPath()
    ctx.moveTo(x, 0)
    ctx.lineTo(x, height)
    ctx.stroke()
    
    ctx.fillStyle = '#888'
    ctx.font = '10px sans-serif'
    ctx.textAlign = 'center'
    ctx.fillText(freq + ' Hz', x, height - 5)
  })
  
  for (let i = 0; i <= 4; i++) {
    const y = (height / 4) * i
    ctx.beginPath()
    ctx.moveTo(0, y)
    ctx.lineTo(width, y)
    ctx.stroke()
  }
}

function drawSpectrum(width, height) {
  const ctx = ctx.value
  const spectrum = currentSpectrum.value
  const freqs = currentFreqs.value
  
  if (!spectrum || !freqs || spectrum.length === 0) return
  
  const maxFreq = 50
  let maxMagnitude = 0
  let targetIndices = []
  
  for (let i = 0; i < freqs.length; i++) {
    if (freqs[i] <= maxFreq) {
      targetIndices.push(i)
      if (spectrum[i] > maxMagnitude) {
        maxMagnitude = spectrum[i]
      }
    }
  }
  
  if (maxMagnitude === 0) maxMagnitude = 1
  
  const gradient = ctx.createLinearGradient(0, 0, 0, height)
  gradient.addColorStop(0, 'rgba(0, 212, 255, 0.8)')
  gradient.addColorStop(1, 'rgba(0, 212, 255, 0.1)')
  
  ctx.fillStyle = gradient
  ctx.beginPath()
  ctx.moveTo(0, height)
  
  targetIndices.forEach((i, idx) => {
    const x = (freqs[i] / maxFreq) * width
    const normalizedValue = spectrum[i] / maxMagnitude
    const y = height - normalizedValue * (height - 30)
    
    if (idx === 0) {
      ctx.moveTo(x, y)
    } else {
      ctx.lineTo(x, y)
    }
  })
  
  ctx.lineTo(width, height)
  ctx.closePath()
  ctx.fill()
  
  ctx.strokeStyle = '#00d4ff'
  ctx.lineWidth = 2
  ctx.beginPath()
  
  targetIndices.forEach((i, idx) => {
    const x = (freqs[i] / maxFreq) * width
    const normalizedValue = spectrum[i] / maxMagnitude
    const y = height - normalizedValue * (height - 30)
    
    if (idx === 0) {
      ctx.moveTo(x, y)
    } else {
      ctx.lineTo(x, y)
    }
  })
  
  ctx.stroke()
}

function drawBandMarkers(width, height) {
  const ctx = ctx.value
  const maxFreq = 50
  
  bands.forEach(band => {
    const startX = (band.low / maxFreq) * width
    const endX = (band.high / maxFreq) * width
    const centerX = (startX + endX) / 2
    
    ctx.fillStyle = band.color + '20'
    ctx.fillRect(startX, 5, endX - startX, 20)
    
    ctx.fillStyle = band.color
    ctx.font = 'bold 10px sans-serif'
    ctx.textAlign = 'center'
    ctx.fillText(band.name, centerX, 18)
  })
}

function getBandPower(band) {
  if (!currentSpectrum.value || !currentFreqs.value) return 0
  return getBandPower(currentSpectrum.value, currentFreqs.value, band.low, band.high)
}

function getBandPowerPercent(band) {
  const power = getBandPower(band)
  let maxPower = 0
  
  bands.forEach(b => {
    const p = getBandPower(b)
    if (p > maxPower) maxPower = p
  })
  
  if (maxPower === 0) return 0
  return Math.min(100, (power / maxPower) * 100)
}
</script>

<style scoped>
.spectrum-panel {
  background-color: var(--bg-secondary);
  border-radius: 8px;
  border: 1px solid var(--border);
  padding: 16px;
}

.spectrum-panel h3 {
  font-size: 16px;
  color: var(--accent);
  margin-bottom: 16px;
}

.spectrum-info {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
  margin-bottom: 16px;
}

.info-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.info-label {
  font-size: 12px;
  color: var(--text-secondary);
}

.info-value {
  font-size: 14px;
  font-family: 'Consolas', monospace;
  color: var(--text-primary);
}

.spectrum-canvas-container {
  width: 100%;
  height: 200px;
  background-color: var(--bg-primary);
  border-radius: 4px;
  overflow: hidden;
  margin-bottom: 16px;
}

.spectrum-canvas {
  width: 100%;
  height: 100%;
}

.band-powers h4 {
  font-size: 14px;
  color: var(--text-secondary);
  margin-bottom: 12px;
}

.band-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.band-item {
  padding: 8px 12px;
  background-color: var(--bg-tertiary);
  border-radius: 4px;
  border-left: 3px solid;
}

.band-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.band-name {
  font-size: 13px;
  font-weight: 600;
  color: var(--text-primary);
}

.band-range {
  font-size: 11px;
  color: var(--text-secondary);
}

.band-power-bar {
  height: 8px;
  background-color: var(--bg-primary);
  border-radius: 4px;
  overflow: hidden;
  margin-bottom: 4px;
}

.band-power-fill {
  height: 100%;
  border-radius: 4px;
  transition: width 0.1s ease;
}

.band-value {
  font-size: 11px;
  font-family: 'Consolas', monospace;
  color: var(--text-secondary);
}
</style>
