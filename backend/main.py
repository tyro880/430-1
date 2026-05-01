from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List, Optional
import numpy as np
import csv
import io
import os
from datetime import datetime

app = FastAPI(title="EEG Viewer API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
os.makedirs(DATA_DIR, exist_ok=True)


class Annotation(BaseModel):
    id: int
    stage: str
    startTime: float
    endTime: float


class EEGDataRequest(BaseModel):
    channels: List[str]
    sampling_rate: int = 256
    duration: int = 30


@app.get("/")
async def root():
    return {"message": "EEG Viewer API", "version": "1.0.0"}


@app.get("/api/sample-data")
async def get_sample_data(duration: int = 30, channels: int = 8, sampling_rate: int = 256):
    data = generate_eeg_data(duration, channels, sampling_rate)
    
    output = io.StringIO()
    writer = csv.writer(output)
    
    header = ["Time"] + [f"EEG_{i+1}" for i in range(channels)]
    writer.writerow(header)
    
    time_points = np.linspace(0, duration, len(data[0]))
    for i in range(len(data[0])):
        row = [time_points[i]] + [data[j][i] for j in range(channels)]
        writer.writerow(row)
    
    output.seek(0)
    return {"data": output.getvalue(), "channels": [f"EEG_{i+1}" for i in range(channels)]}


@app.get("/api/sample-csv")
async def download_sample_csv(duration: int = 30, channels: int = 8, sampling_rate: int = 256):
    filename = f"eeg_sample_{duration}s_{channels}ch_{sampling_rate}hz.csv"
    filepath = os.path.join(DATA_DIR, filename)
    
    if not os.path.exists(filepath):
        data = generate_eeg_data(duration, channels, sampling_rate)
        
        with open(filepath, 'w', newline='') as f:
            writer = csv.writer(f)
            header = ["Time"] + [f"EEG_{i+1}" for i in range(channels)]
            writer.writerow(header)
            
            time_points = np.linspace(0, duration, len(data[0]))
            for i in range(len(data[0])):
                row = [f"{time_points[i]:.6f}"] + [f"{data[j][i]:.6f}" for j in range(channels)]
                writer.writerow(row)
    
    return FileResponse(
        path=filepath,
        media_type="text/csv",
        filename=filename
    )


@app.post("/api/upload")
async def upload_eeg_file(file: UploadFile = File(...)):
    content = await file.read()
    text_content = content.decode('utf-8')
    
    lines = text_content.strip().split('\n')
    if len(lines) < 2:
        return {"error": "Invalid CSV file: must have at least header and one data row"}
    
    header = lines[0].split(',')
    header = [h.strip() for h in header]
    
    num_channels = len(header) - 1 if 'Time' in header or 'time' in header else len(header)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    saved_filename = f"upload_{timestamp}_{file.filename}"
    saved_filepath = os.path.join(DATA_DIR, saved_filename)
    
    with open(saved_filepath, 'w', encoding='utf-8') as f:
        f.write(text_content)
    
    return {
        "message": "File uploaded successfully",
        "filename": file.filename,
        "saved_as": saved_filename,
        "headers": header,
        "num_data_rows": len(lines) - 1
    }


@app.get("/api/files")
async def list_files():
    files = []
    if os.path.exists(DATA_DIR):
        for filename in os.listdir(DATA_DIR):
            filepath = os.path.join(DATA_DIR, filename)
            if os.path.isfile(filepath):
                stat = os.stat(filepath)
                files.append({
                    "name": filename,
                    "size": stat.st_size,
                    "modified": datetime.fromtimestamp(stat.st_mtime).isoformat()
                })
    
    return {"files": files}


def generate_eeg_data(duration: int, num_channels: int, sampling_rate: int):
    num_samples = duration * sampling_rate
    time = np.linspace(0, duration, num_samples)
    
    all_channel_data = []
    
    sleep_stages = ['Wake', 'N1', 'N2', 'N3', 'REM']
    stage_duration = duration // len(sleep_stages)
    
    for channel_idx in range(num_channels):
        channel_data = np.zeros(num_samples)
        
        for stage_idx, stage in enumerate(sleep_stages):
            start_sample = stage_idx * stage_duration * sampling_rate
            end_sample = min((stage_idx + 1) * stage_duration * sampling_rate, num_samples)
            stage_time = time[start_sample:end_sample]
            
            if stage == 'Wake':
                alpha = 0.5 * np.sin(2 * np.pi * 10 * stage_time + channel_idx)
                beta = 0.3 * np.sin(2 * np.pi * 20 * stage_time + channel_idx * 0.5)
                noise = 0.1 * np.random.randn(len(stage_time))
                stage_data = alpha + beta + noise
                
            elif stage == 'N1':
                theta = 0.6 * np.sin(2 * np.pi * 5 * stage_time + channel_idx)
                vertex = 0.4 * np.sin(2 * np.pi * 3 * stage_time + channel_idx * 0.3)
                noise = 0.15 * np.random.randn(len(stage_time))
                stage_data = theta + vertex + noise
                
            elif stage == 'N2':
                sleep_spindle = np.zeros(len(stage_time))
                spindle_freq = 14
                for i in range(0, len(stage_time), int(sampling_rate * 0.5)):
                    if np.random.random() > 0.3:
                        spindle_duration = int(sampling_rate * 0.5)
                        t_spindle = np.linspace(0, 0.5, spindle_duration)
                        envelope = np.exp(-((t_spindle - 0.25) / 0.1)**2)
                        spindle = 0.4 * envelope * np.sin(2 * np.pi * spindle_freq * t_spindle)
                        start_idx = i
                        end_idx = min(i + spindle_duration, len(stage_time))
                        sleep_spindle[start_idx:end_idx] += spindle[:end_idx - start_idx]
                
                k_complex = np.zeros(len(stage_time))
                for i in range(0, len(stage_time), int(sampling_rate * 2)):
                    if np.random.random() > 0.5:
                        k_duration = int(sampling_rate * 0.3)
                        t_k = np.linspace(0, 0.3, k_duration)
                        k_wave = -0.5 * np.sin(2 * np.pi * 3 * t_k) * np.exp(-((t_k - 0.15) / 0.05)**2)
                        start_idx = i
                        end_idx = min(i + k_duration, len(stage_time))
                        k_complex[start_idx:end_idx] += k_wave[:end_idx - start_idx]
                
                background = 0.2 * np.sin(2 * np.pi * 6 * stage_time)
                noise = 0.1 * np.random.randn(len(stage_time))
                stage_data = sleep_spindle + k_complex + background + noise
                
            elif stage == 'N3':
                delta = 0.8 * np.sin(2 * np.pi * 1.5 * stage_time + channel_idx)
                slow_wave = 0.3 * np.sin(2 * np.pi * 0.5 * stage_time)
                noise = 0.1 * np.random.randn(len(stage_time))
                stage_data = delta + slow_wave + noise
                
            else:
                theta = 0.5 * np.sin(2 * np.pi * 5 * stage_time + channel_idx)
                rem_burst = np.zeros(len(stage_time))
                for i in range(0, len(stage_time), int(sampling_rate * 0.3)):
                    if np.random.random() > 0.6:
                        burst_duration = int(sampling_rate * 0.2)
                        t_burst = np.linspace(0, 0.2, burst_duration)
                        burst = 0.3 * np.sin(2 * np.pi * 30 * t_burst)
                        start_idx = i
                        end_idx = min(i + burst_duration, len(stage_time))
                        rem_burst[start_idx:end_idx] += burst[:end_idx - start_idx]
                
                noise = 0.15 * np.random.randn(len(stage_time))
                stage_data = theta + rem_burst + noise
            
            channel_data[start_sample:end_sample] = stage_data
        
        channel_data *= 100
        all_channel_data.append(channel_data)
    
    return all_channel_data


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
