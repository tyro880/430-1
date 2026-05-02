export class FFT {
  constructor(size) {
    this.size = size
    this.reverseTable = new Uint32Array(size)
    
    let limit = 1
    let bit = size >> 1
    
    while (limit < size) {
      for (let i = 0; i < limit; i++) {
        this.reverseTable[i + limit] = this.reverseTable[i] + bit
      }
      limit <<= 1
      bit >>= 1
    }
    
    this.sinTable = new Float32Array(size)
    this.cosTable = new Float32Array(size)
    
    for (let i = 0; i < size; i++) {
      this.sinTable[i] = Math.sin(-Math.PI / i)
      this.cosTable[i] = Math.cos(-Math.PI / i)
    }
  }
  
  transform(real, imag) {
    const n = this.size
    const cos = this.cosTable
    const sin = this.sinTable
    const rev = this.reverseTable
    
    for (let i = 0; i < n; i++) {
      const j = rev[i]
      if (j > i) {
        let temp = real[i]
        real[i] = real[j]
        real[j] = temp
        temp = imag[i]
        imag[i] = imag[j]
        imag[j] = temp
      }
    }
    
    let halfSize = 1
    while (halfSize < n) {
      const phaseShiftStepReal = cos[halfSize]
      const phaseShiftStepImag = sin[halfSize]
      let currentPhaseShiftReal = 1
      let currentPhaseShiftImag = 0
      
      for (let fftStep = 0; fftStep < halfSize; fftStep++) {
        for (let i = fftStep; i < n; i += halfSize * 2) {
          const off = i + halfSize
          const tr = currentPhaseShiftReal * real[off] - currentPhaseShiftImag * imag[off]
          const ti = currentPhaseShiftReal * imag[off] + currentPhaseShiftImag * real[off]
          
          real[off] = real[i] - tr
          imag[off] = imag[i] - ti
          real[i] += tr
          imag[i] += ti
        }
        
        const tmpReal = currentPhaseShiftReal
        currentPhaseShiftReal = (tmpReal * phaseShiftStepReal) - (currentPhaseShiftImag * phaseShiftStepImag)
        currentPhaseShiftImag = (tmpReal * phaseShiftStepImag) + (currentPhaseShiftImag * phaseShiftStepReal)
      }
      
      halfSize <<= 1
    }
  }
  
  inverseTransform(real, imag) {
    for (let i = 0; i < this.size; i++) {
      imag[i] *= -1
    }
    
    this.transform(real, imag)
    
    const size = this.size
    for (let i = 0; i < size; i++) {
      real[i] /= size
      imag[i] /= -size
    }
  }
}

export function computeSpectrum(data, samplingRate, windowSize = 2048) {
  const n = Math.min(windowSize, data.length)
  const real = new Float32Array(n)
  const imag = new Float32Array(n)
  
  for (let i = 0; i < n; i++) {
    const window = 0.54 - 0.46 * Math.cos(2 * Math.PI * i / (n - 1))
    real[i] = (data[i] || 0) * window
    imag[i] = 0
  }
  
  const fft = new FFT(n)
  fft.transform(real, imag)
  
  const spectrum = []
  const freqs = []
  const freqResolution = samplingRate / n
  
  for (let i = 0; i < n / 2; i++) {
    const magnitude = Math.sqrt(real[i] * real[i] + imag[i] * imag[i])
    spectrum.push(magnitude)
    freqs.push(i * freqResolution)
  }
  
  return {
    spectrum,
    freqs,
    freqResolution,
    nyquistFreq: samplingRate / 2
  }
}

export function getBandPower(spectrum, freqs, lowFreq, highFreq) {
  let power = 0
  let count = 0
  
  for (let i = 0; i < freqs.length; i++) {
    if (freqs[i] >= lowFreq && freqs[i] <= highFreq) {
      power += spectrum[i]
      count++
    }
  }
  
  return count > 0 ? power / count : 0
}
