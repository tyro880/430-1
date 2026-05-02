export function parseCSV(content) {
  const lines = content.split('\n').filter(line => line.trim())
  
  if (lines.length < 2) {
    throw new Error('CSV文件格式错误：至少需要表头和一行数据')
  }
  
  const headerLine = lines[0]
  const dataLines = lines.slice(1)
  
  const headers = parseCSVLine(headerLine)
  const data = []
  
  for (let i = 0; i < dataLines.length; i++) {
    const values = parseCSVLine(dataLines[i])
    
    if (values.length === 0) continue
    
    const row = {}
    for (let j = 0; j < headers.length && j < values.length; j++) {
      const key = headers[j].trim()
      const value = parseFloat(values[j].trim())
      row[key] = isNaN(value) ? values[j].trim() : value
    }
    data.push(row)
  }
  
  const channels = []
  const sampleRow = data[0]
  
  for (const [key, value] of Object.entries(sampleRow)) {
    if (typeof value === 'number' && !key.toLowerCase().includes('time') && !key.toLowerCase().includes('epoch')) {
      channels.push(key)
    }
  }
  
  const timeIndex = Object.keys(sampleRow).findIndex(key => 
    key.toLowerCase().includes('time')
  )
  
  if (timeIndex > -1) {
    const firstTime = Object.values(sampleRow)[timeIndex]
    if (typeof firstTime === 'number' && firstTime < 1) {
      console.log('检测到时间列，假设时间单位为秒')
    }
  }
  
  return {
    data,
    channels,
    headers
  }
}

function parseCSVLine(line) {
  const result = []
  let current = ''
  let inQuotes = false
  
  for (let i = 0; i < line.length; i++) {
    const char = line[i]
    
    if (char === '"') {
      inQuotes = !inQuotes
    } else if (char === ',' && !inQuotes) {
      result.push(current.trim())
      current = ''
    } else {
      current += char
    }
  }
  
  if (current.trim()) {
    result.push(current.trim())
  }
  
  return result
}

export function getChannelData(data, channelName) {
  return data.map(row => row[channelName])
}

export function getDataInTimeRange(data, startTime, endTime, samplingRate) {
  const startIndex = Math.floor(startTime * samplingRate)
  const endIndex = Math.floor(endTime * samplingRate)
  
  return data.slice(startIndex, endIndex)
}
