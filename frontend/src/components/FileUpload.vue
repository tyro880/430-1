<template>
  <div 
    class="file-upload"
    :class="{ 'drag-over': isDragOver, 'full-width': fullWidth }"
    @dragenter="handleDragEnter"
    @dragleave="handleDragLeave"
    @dragover="handleDragOver"
    @drop="handleDrop"
  >
    <input 
      type="file" 
      ref="fileInput"
      accept=".csv,.txt"
      @change="handleFileSelect"
      class="file-input"
    />
    <div class="upload-content">
      <svg class="upload-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
        <polyline points="17,8 12,3 7,8"/>
        <line x1="12" y1="3" x2="12" y2="15"/>
      </svg>
      <p v-if="!selectedFile">拖拽 CSV 文件到此处</p>
      <p v-else>已选择: {{ selectedFile.name }}</p>
      <button class="btn btn-secondary" @click="browseFiles">
        或点击选择文件
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const props = defineProps({
  fullWidth: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['file-loaded'])

const fileInput = ref(null)
const isDragOver = ref(false)
const selectedFile = ref(null)

function handleDragEnter(e) {
  e.preventDefault()
  e.stopPropagation()
  isDragOver.value = true
}

function handleDragLeave(e) {
  e.preventDefault()
  e.stopPropagation()
  isDragOver.value = false
}

function handleDragOver(e) {
  e.preventDefault()
  e.stopPropagation()
  isDragOver.value = true
}

function handleDrop(e) {
  e.preventDefault()
  e.stopPropagation()
  isDragOver.value = false
  
  const files = e.dataTransfer.files
  if (files.length > 0) {
    processFile(files[0])
  }
}

function handleFileSelect(e) {
  const files = e.target.files
  if (files.length > 0) {
    processFile(files[0])
  }
}

function browseFiles() {
  fileInput.value.click()
}

function processFile(file) {
  if (!file.name.endsWith('.csv') && !file.name.endsWith('.txt')) {
    alert('请选择 CSV 或 TXT 文件')
    return
  }
  
  selectedFile.value = file
  
  const reader = new FileReader()
  reader.onload = (e) => {
    const content = e.target.result
    emit('file-loaded', content, file.name)
  }
  reader.readAsText(file)
}
</script>

<style scoped>
.file-upload {
  border: 2px dashed var(--border);
  border-radius: 8px;
  padding: 16px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s ease;
  position: relative;
  background-color: var(--bg-tertiary);
}

.file-upload.full-width {
  padding: 40px;
}

.file-upload:hover {
  border-color: var(--accent);
  background-color: rgba(0, 212, 255, 0.05);
}

.file-upload.drag-over {
  border-color: var(--accent);
  background-color: rgba(0, 212, 255, 0.1);
  transform: scale(1.02);
}

.file-input {
  position: absolute;
  opacity: 0;
  width: 100%;
  height: 100%;
  cursor: pointer;
}

.upload-content {
  pointer-events: none;
}

.upload-icon {
  width: 48px;
  height: 48px;
  color: var(--accent);
  margin-bottom: 12px;
}

.file-upload.full-width .upload-icon {
  width: 64px;
  height: 64px;
}

.upload-content p {
  margin-bottom: 12px;
  color: var(--text-secondary);
}

.file-upload.full-width .upload-content p {
  font-size: 18px;
  margin-bottom: 20px;
}
</style>
