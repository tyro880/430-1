import numpy as np
import csv
import os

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
    
    return all_channel_data, time

def main():
    duration = 30
    num_channels = 8
    sampling_rate = 256
    
    print(f"Generating {duration}s {num_channels}-channel EEG data at {sampling_rate}Hz...")
    
    channel_data, time = generate_eeg_data(duration, num_channels, sampling_rate)
    
    filename = f"eeg_sample_{duration}s_{num_channels}ch_{sampling_rate}hz.csv"
    filepath = os.path.join(os.path.dirname(__file__), filename)
    
    with open(filepath, 'w', newline='') as f:
        writer = csv.writer(f)
        
        header = ["Time"] + [f"EEG_{i+1}" for i in range(num_channels)]
        writer.writerow(header)
        
        for i in range(len(time)):
            row = [f"{time[i]:.6f}"] + [f"{channel_data[j][i]:.6f}" for j in range(num_channels)]
            writer.writerow(row)
    
    print(f"Data saved to: {filepath}")
    print(f"Total samples: {len(time)}")
    print(f"Channels: {num_channels}")
    print(f"Duration: {duration} seconds")
    print(f"Sampling rate: {sampling_rate} Hz")
    
    return filepath

if __name__ == "__main__":
    main()
