<template>
  <div class="annotation-panel">
    <h3>睡眠分期标注</h3>
    
    <div class="add-annotation-section">
      <h4>添加标注</h4>
      <div class="stage-buttons">
        <button 
          v-for="stage in sleepStages" 
          :key="stage.id"
          class="stage-btn"
          :style="{ 
            backgroundColor: stage.color + '40',
            borderColor: stage.color,
            color: stage.color
          }"
          @click="addAnnotation(stage.id)"
        >
          {{ stage.label }}
        </button>
      </div>
      <p class="hint">点击按钮在当前时间位置添加30秒标注</p>
    </div>
    
    <div class="annotation-list-section">
      <h4>标注列表 ({{ annotations.length }})</h4>
      <div class="annotation-list" v-if="annotations.length > 0">
        <div 
          v-for="annotation in sortedAnnotations" 
          :key="annotation.id"
          class="annotation-item"
          :class="{ active: isActiveAnnotation(annotation) }"
          @click="selectAnnotation(annotation)"
        >
          <div class="annotation-header">
            <div class="annotation-stage" :style="{ backgroundColor: getStageColor(annotation.stage) }">
              {{ annotation.stage }}
            </div>
            <div class="annotation-actions">
              <button 
                class="action-btn delete-btn"
                @click.stop="deleteAnnotation(annotation.id)"
                title="删除标注"
              >
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <polyline points="3,6 5,6 21,6"/>
                  <path d="M19,6v14a2,2,0,0,1-2,2H7a2,2,0,0,1-2-2V6M8,6V4a2,2,0,0,1,2-2h4a2,2,0,0,1,2,2v2"/>
                </svg>
              </button>
            </div>
          </div>
          <div class="annotation-time">
            <span class="time-label">开始:</span>
            <span class="time-value">{{ formatTime(annotation.startTime) }}</span>
          </div>
          <div class="annotation-time">
            <span class="time-label">结束:</span>
            <span class="time-value">{{ formatTime(annotation.endTime) }}</span>
          </div>
          <div class="annotation-duration">
            <span>时长: {{ formatDuration(annotation.endTime - annotation.startTime) }}</span>
          </div>
        </div>
      </div>
      <div class="no-annotations" v-else>
        <p>暂无标注</p>
        <p class="hint-small">点击上方按钮添加标注，或直接在波形上点击</p>
      </div>
    </div>
    
    <div class="statistics-section">
      <h4>统计信息</h4>
      <div class="stats-list">
        <div 
          v-for="stage in sleepStages" 
          :key="stage.id"
          class="stat-item"
        >
          <div class="stat-color" :style="{ backgroundColor: getStageColor(stage.id) }"></div>
          <div class="stat-info">
            <span class="stat-label">{{ stage.label }}</span>
            <span class="stat-value">{{ getStageCount(stage.id) }} 段</span>
            <span class="stat-duration">{{ formatDuration(getStageTotalDuration(stage.id)) }}</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  annotations: {
    type: Array,
    required: true
  },
  currentTime: {
    type: Number,
    required: true
  },
  sleepStages: {
    type: Array,
    required: true
  }
})

const emit = defineEmits(['select-annotation', 'delete-annotation', 'add-annotation'])

const sortedAnnotations = computed(() => {
  return [...props.annotations].sort((a, b) => a.startTime - b.startTime)
})

function getStageColor(stageId) {
  const stage = props.sleepStages.find(s => s.id === stageId)
  return stage ? stage.color : '#666'
}

function isActiveAnnotation(annotation) {
  return props.currentTime >= annotation.startTime && props.currentTime <= annotation.endTime
}

function selectAnnotation(annotation) {
  emit('select-annotation', annotation)
}

function deleteAnnotation(id) {
  emit('delete-annotation', id)
}

function addAnnotation(stageId) {
  emit('add-annotation', stageId)
}

function formatTime(seconds) {
  const mins = Math.floor(seconds / 60)
  const secs = Math.floor(seconds % 60)
  return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`
}

function formatDuration(seconds) {
  const mins = Math.floor(seconds / 60)
  const secs = Math.floor(seconds % 60)
  if (mins > 0) {
    return `${mins}分${secs}秒`
  }
  return `${secs}秒`
}

function getStageCount(stageId) {
  return props.annotations.filter(a => a.stage === stageId).length
}

function getStageTotalDuration(stageId) {
  return props.annotations
    .filter(a => a.stage === stageId)
    .reduce((total, a) => total + (a.endTime - a.startTime), 0)
}
</script>

<style scoped>
.annotation-panel {
  background-color: var(--bg-secondary);
  border-radius: 8px;
  border: 1px solid var(--border);
  padding: 16px;
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 20px;
  overflow-y: auto;
}

.annotation-panel h3 {
  font-size: 16px;
  color: var(--accent);
}

.add-annotation-section h4,
.annotation-list-section h4,
.statistics-section h4 {
  font-size: 14px;
  color: var(--text-secondary);
  margin-bottom: 12px;
}

.stage-buttons {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 8px;
  margin-bottom: 8px;
}

.stage-btn {
  padding: 10px 12px;
  border: 2px solid;
  border-radius: 6px;
  background-color: transparent;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s ease;
}

.stage-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.3);
}

.hint {
  font-size: 12px;
  color: var(--text-secondary);
  text-align: center;
}

.annotation-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
  max-height: 250px;
  overflow-y: auto;
  padding-right: 4px;
}

.annotation-item {
  padding: 12px;
  background-color: var(--bg-tertiary);
  border-radius: 6px;
  border: 1px solid var(--border);
  cursor: pointer;
  transition: all 0.2s ease;
}

.annotation-item:hover {
  border-color: var(--accent);
}

.annotation-item.active {
  border-color: var(--accent);
  box-shadow: 0 0 0 2px rgba(0, 212, 255, 0.3);
}

.annotation-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.annotation-stage {
  padding: 4px 10px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 600;
  color: var(--bg-primary);
}

.annotation-actions {
  display: flex;
  gap: 4px;
}

.action-btn {
  width: 28px;
  height: 28px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s ease;
}

.action-btn svg {
  width: 16px;
  height: 16px;
}

.delete-btn {
  background-color: var(--bg-primary);
  color: var(--error);
}

.delete-btn:hover {
  background-color: var(--error);
  color: var(--bg-primary);
}

.annotation-time {
  display: flex;
  gap: 8px;
  font-size: 12px;
  margin-bottom: 4px;
}

.time-label {
  color: var(--text-secondary);
}

.time-value {
  color: var(--text-primary);
  font-family: 'Consolas', monospace;
}

.annotation-duration {
  font-size: 11px;
  color: var(--text-secondary);
  margin-top: 4px;
  padding-top: 4px;
  border-top: 1px solid var(--border);
}

.no-annotations {
  text-align: center;
  padding: 20px;
  color: var(--text-secondary);
}

.hint-small {
  font-size: 12px;
  margin-top: 8px;
}

.stats-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.stat-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 8px;
  background-color: var(--bg-tertiary);
  border-radius: 4px;
}

.stat-color {
  width: 12px;
  height: 12px;
  border-radius: 3px;
}

.stat-info {
  display: flex;
  flex-direction: column;
  flex: 1;
}

.stat-label {
  font-size: 13px;
  font-weight: 600;
  color: var(--text-primary);
}

.stat-value,
.stat-duration {
  font-size: 11px;
  color: var(--text-secondary);
}
</style>
