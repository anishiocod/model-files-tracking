#!/usr/bin/env python3
"""
AI Model Scanner for Mac M1
Scans all common locations where AI models might be stored
"""

import os
import json
from pathlib import Path
from collections import defaultdict
import subprocess

def get_size_str(size_bytes):
    """Convert bytes to human readable format"""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} PB"

def scan_directory(path, extensions):
    """Scan directory for files with specific extensions"""
    models = []
    try:
        for root, dirs, files in os.walk(path):
            # Skip certain directories
            skip_dirs = {'.git', 'node_modules', '__pycache__', '.venv', 'venv'}
            dirs[:] = [d for d in dirs if d not in skip_dirs]
            
            for file in files:
                if any(file.endswith(ext) for ext in extensions):
                    file_path = os.path.join(root, file)
                    try:
                        size = os.path.getsize(file_path)
                        models.append({
                            'path': file_path,
                            'name': file,
                            'size': size,
                            'size_str': get_size_str(size)
                        })
                    except (OSError, PermissionError):
                        pass
    except (OSError, PermissionError):
        pass
    return models

def main():
    print("=" * 80)
    print("AI MODEL SCANNER FOR MAC M1")
    print("=" * 80)
    print("\nScanning your system for AI models...\n")
    
    home = str(Path.home())
    
    # Common model file extensions
    model_extensions = [
        '.pth', '.pt',           # PyTorch
        '.ckpt', '.safetensors', # Stable Diffusion/Checkpoint
        '.bin', '.h5',           # TensorFlow/Keras/General
        '.onnx',                 # ONNX
        '.pb',                   # TensorFlow
        '.tflite',               # TensorFlow Lite
        '.mlmodel',              # Core ML
        '.gguf', '.ggml',        # Llama.cpp/GGML format
        '.msgpack',              # Some models
        '.pkl', '.pickle',       # Pickle format
    ]
    
    # All possible locations where models could be stored
    locations = {
        # Hugging Face Transformers
        'Hugging Face Cache': f'{home}/.cache/huggingface',
        'Hugging Face Hub': f'{home}/.cache/huggingface/hub',
        
        # PyTorch
        'PyTorch Hub': f'{home}/.cache/torch/hub',
        'PyTorch Checkpoints': f'{home}/.cache/torch/checkpoints',
        
        # ComfyUI
        'ComfyUI Models': f'{home}/ComfyUI/models',
        'ComfyUI Checkpoints': f'{home}/ComfyUI/models/checkpoints',
        'ComfyUI VAE': f'{home}/ComfyUI/models/vae',
        'ComfyUI LoRA': f'{home}/ComfyUI/models/loras',
        'ComfyUI Embeddings': f'{home}/ComfyUI/models/embeddings',
        'ComfyUI ControlNet': f'{home}/ComfyUI/models/controlnet',
        'ComfyUI Upscale': f'{home}/ComfyUI/models/upscale_models',
        
        # Automatic1111
        'A1111 Models': f'{home}/stable-diffusion-webui/models',
        'A1111 Stable Diffusion': f'{home}/stable-diffusion-webui/models/Stable-diffusion',
        'A1111 VAE': f'{home}/stable-diffusion-webui/models/VAE',
        'A1111 LoRA': f'{home}/stable-diffusion-webui/models/Lora',
        'A1111 Embeddings': f'{home}/stable-diffusion-webui/embeddings',
        'A1111 Hypernetworks': f'{home}/stable-diffusion-webui/models/hypernetworks',
        'A1111 ControlNet': f'{home}/stable-diffusion-webui/extensions/sd-webui-controlnet/models',
        
        # DiffusionBee
        'DiffusionBee Models': f'{home}/Library/Application Support/DiffusionBee/models',
        
        # LM Studio
        'LM Studio Models': f'{home}/.cache/lm-studio/models',
        'LM Studio Alt': f'{home}/.lmstudio/models',
        
        # Ollama
        'Ollama Models': f'{home}/.ollama/models',
        'Ollama Blobs': f'{home}/.ollama/models/blobs',
        
        # TensorFlow
        'TensorFlow Models': f'{home}/.keras/models',
        
        # Other common locations
        'User Models Dir': f'{home}/models',
        'User ML Models': f'{home}/ml-models',
        'User AI Models': f'{home}/ai-models',
        'Documents Models': f'{home}/Documents/models',
        'Downloads': f'{home}/Downloads',
        
        # Application Support
        'App Support': f'{home}/Library/Application Support',
        
        # Caches
        'General Cache': f'{home}/Library/Caches',
    }
    
    all_models = []
    location_stats = {}
    
    for location_name, location_path in locations.items():
        if os.path.exists(location_path):
            print(f"Scanning: {location_name}")
            models = scan_directory(location_path, model_extensions)
            if models:
                location_stats[location_name] = {
                    'path': location_path,
                    'count': len(models),
                    'total_size': sum(m['size'] for m in models),
                    'models': models
                }
                all_models.extend(models)
    
    # Summary
    print("\n" + "=" * 80)
    print("SCAN COMPLETE")
    print("=" * 80)
    
    total_size = sum(m['size'] for m in all_models)
    total_count = len(all_models)
    
    print(f"\nTotal Models Found: {total_count}")
    print(f"Total Space Used: {get_size_str(total_size)}")
    print("\n" + "-" * 80)
    print("BREAKDOWN BY LOCATION:")
    print("-" * 80)
    
    # Sort by size
    sorted_locations = sorted(location_stats.items(), 
                             key=lambda x: x[1]['total_size'], 
                             reverse=True)
    
    for location_name, stats in sorted_locations:
        print(f"\n{location_name}:")
        print(f"  Path: {stats['path']}")
        print(f"  Models: {stats['count']}")
        print(f"  Size: {get_size_str(stats['total_size'])}")
        
        # Show top 5 largest models in this location
        top_models = sorted(stats['models'], key=lambda x: x['size'], reverse=True)[:5]
        if top_models:
            print(f"  Largest models:")
            for model in top_models:
                print(f"    - {model['name']}: {model['size_str']}")
    
    # Group by file type
    print("\n" + "-" * 80)
    print("BREAKDOWN BY FILE TYPE:")
    print("-" * 80)
    
    by_type = defaultdict(lambda: {'count': 0, 'size': 0})
    for model in all_models:
        ext = os.path.splitext(model['name'])[1]
        by_type[ext]['count'] += 1
        by_type[ext]['size'] += model['size']
    
    for ext, stats in sorted(by_type.items(), key=lambda x: x[1]['size'], reverse=True):
        print(f"{ext}: {stats['count']} files, {get_size_str(stats['size'])}")
    
    # Save detailed report
    report_file = f'{home}/ai_models_report.json'
    with open(report_file, 'w') as f:
        json.dump({
            'total_models': total_count,
            'total_size': total_size,
            'total_size_str': get_size_str(total_size),
            'locations': {k: {
                'path': v['path'],
                'count': v['count'],
                'total_size': v['total_size'],
                'total_size_str': get_size_str(v['total_size']),
                'models': v['models']
            } for k, v in location_stats.items()},
            'by_type': {k: {
                'count': v['count'],
                'size': v['size'],
                'size_str': get_size_str(v['size'])
            } for k, v in by_type.items()}
        }, f, indent=2)
    
    print(f"\n" + "=" * 80)
    print(f"Detailed report saved to: {report_file}")
    print("=" * 80)

if __name__ == '__main__':
    main()