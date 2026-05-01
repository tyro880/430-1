<template>
  <div class="control-panel">
    <div class="control-section">
      <h3>通道选择</h3>
      <div class="channel-list">
        <div 
          v-for="channel in channels" 
          :key="channel"
          class="channel-item"
          :class="{ active: visibleChannels.includes(channel) }"
          @click="toggleChannel(channel)"
        >
          <div class="channel-indicator" :style="{ backgroundColor: getChannelColor(channel) }"></div>
          <span class="channel-name">{{ channel }}</span>
        </div>
      </div>
    </div>
    
    <div class="control-section">
      <h3>播放控制</h3>
      <div class="playback-controls">
        <button class="play-btn" @click="emit('play-pause')">
          <svg v-if="!isPlaying" viewBox="0 0 24 24" fill="currentColor">
            <polygon points="5,3 19,12 5,21"/>
          </svg>
          <svg v-else viewBox="0 0 24 24" fill="currentColor">
            <rect x="6" y="4" width="4" height="16"/>
            <rect x="14" y="4" width="4" height="16"/>
          </svg>
        </button>
        
        <div class="speed-controls">
          <span class="speed-label">速度:</span>
          <div class="speed-buttons">
            <button 
              v-for="speed in [0.5, 1, 2, 4]" 
              :key="speed"
              class="speed-btn"
              :class="{ active: playbackSpeed === speed }"
              @click="emit('speed-change', speed)"
            >
              {{ speed }}x
            </button>
          </div>
        </div>
      </div>
      
      <div class="time-slider-container">
        <div class="time-info">
          <span class="current-time">{{ formatTime(currentTime) }}</span>
          <span class="time-divider">/</span>
          <span class="total-time">{{ formatTime(totalDuration) }}</span>
        </div>
        <input 
          type="range" 
          class="time-slider"
          :min="0"
          :max="totalDuration"
          :step="1/samplingRate"
          :value="currentTime"
          @input="handleSeek"
        />
      </div>
    </div>
    
    <div class="control-section">
      <h3>缩放控制</h3>
      <div class="zoom-controls">
        <button class="zoom-btn" @click="emit('zoom', -1)">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="11" cy="11" r="8"/>
            <line x1="21" y1="21" x2="16.65" y2="16.65"/>
            <line x1="8" y1="11" x2="14" y2="11"/>
          </svg>
        </button>
        <span class="zoom-level">{{ zoomLevel.toFixed(1) }}x</span>
        <button class="zoom-btn" @click="emit('zoom', 1)">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="11" cy="11" r="8"/>
            <line x1="21" y1="21" x2="16.65" y2="16.65"/>
            <line x1="8" y1="11" x2="14" y2="11"/>
            <line x1="11" y1="8" x2="11" y2="14"/>
          </svg>
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  channels: {
    type: Array,
    required: true
  },
  visibleChannels: {
    type: Array,
    required: true
  },
  playbackSpeed: {
    type: Number,
    required: true
  },
  isPlaying: {
    type: Boolean,
    required: true
  },
  currentTime: {
    type: Number,
    required: true
  },
  totalDuration: {
    type: Number,
    required: true
  },
  samplingRate: {
    type: Number,
    required: true
  }
})

const emit = defineEmits([
  'toggle-channel',
  'speed-change',
  'play-pause',
  'seek',
  'zoom'
])

const zoomLevel = computed(() => {
  return 1
})

const channelColors = [
  '#ff6b6b', '#4ecdc4', '#45b7d1', '#96ceb4', 
  '#ffeaa7', '#dfe6e9', '#fd79a8', '#a29bfe'
]

function getChannelColor(channel) {
  const index = props.channels.indexOf(channel)
  return channelColors[index % channelColors.length]
}

function toggleChannel(channel) {
  emit('toggle-channel', channel)
}

function handleSeek(e) {
  const time = parseFloat(e.target.value)
  emit('seek', time)
}

function formatTime(seconds) {
  const mins = Math.floor(seconds / 60)
  const secs = Math.floor(seconds % 60)
  const ms = Math.floor((seconds % 1) * 1000)
  return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}.${ms.toString().padStart(3, '0')}`
}
</script>

<style scoped>
.control-panel {
  display: flex;
  gap: 24px;
  padding: 16px;
  background-color: var(--bg-secondary);
  border-radius: 8px;
  border: 1px solid var(--border);
}

.control-section {
  flex: 1;
}

.control-section h3 {
  font-size: 14px;
  color: var(--text-secondary);
  margin-bottom: 12px;
  font-weight: 600;
}

.channel-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.channel-item {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  background-color: var(--bg-tertiary);
  border: 1px solid var(--border);
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.2s ease;
  font-size: 13px;
}

.channel-item:hover {
  border-color: var(--accent);
}

.channel-item.active {
  background-color: var(--accent);
  color: var(--bg-primary);
  border-color: var(--accent);
}

.channel-indicator {
  width: 10px;
  height: 10px;
  border-radius: 50%;
}

.playback-controls {
  display: flex;
  align-items: center;
  gap: 24px;
  margin-bottom: 16px;
}

.play-btn {
  width: 48px;
  height: 48px;
  border-radius: 50%;
  border: none;
  background-color: var(--accent);
  color: var(--bg-primary);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s ease;
}

.play-btn:hover {
  transform: scale(1.1);
}

.play-btn svg {
  width: 20px;
  height: 20px;
}

.speed-controls {
  display: flex;
  align-items: center;
  gap: 12px;
}

.speed-label {
  color: var(--text-secondary);
  font-size: 14px;
}

.speed-buttons {
  display: flex;
  gap: 4px;
}

.speed-btn {
  padding: 6px 12px;
  border: 1px solid var(--border);
  background-color: var(--bg-tertiary);
  color: var(--text-primary);
  border-radius: 4px;
  cursor: pointer;
  font-size: 13px;
  transition: all 0.2s ease;
}

.speed-btn:hover {
  border-color: var(--accent);
}

.speed-btn.active {
  background-color: var(--accent);
  color: var(--bg-primary);
  border-color: var(--accent);
}

.time-slider-container {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.time-info {
  display: flex;
  justify-content: center;
  gap: 8px;
  font-family: 'Consolas', monospace;
  font-size: 14px;
}

.current-time {
  color: var(--accent);
}

.time-divider {
  color: var(--text-secondary);
}

.total-time {
  color: var(--text-secondary);
}

.time-slider {
  width: 100%;
  height: 6px;
  -webkit-appearance: none;
  background: var(--bg-tertiary);
  border-radius: 3px;
  outline: none;
}

.time-slider::-webkit-slider-thumb {
  -webkit-appearance: none;
  width: 16px;
  height: 16px;
  border-radius: 50%;
  background: var(--accent);
  cursor: pointer;
  transition: all 0.2s ease;
}

.time-slider::-webkit-slider-thumb:hover {
  transform: scale(1.2);
}

.zoom-controls {
  display: flex;
  align-items: center;
  gap: 12px;
}

.zoom-btn {
  width: 36px;
  height: 36px;
  border: 1px solid var(--border);
  background-color: var(--bg-tertiary);
  color: var(--text-primary);
  border-radius: 4px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s ease;
}

.zoom-btn:hover {
  border-color: var(--accent);
  background-color: var(--accent);
  color: var(--bg-primary);
}

.zoom-btn svg {
  width: 18px;
  height: 18px;
}

.zoom-level {
  font-family: 'Consolas', monospace;
  font-size: 16px;
  color: var(--accent);
  min-width: 50px;
  text-align: center;
}
</style>
