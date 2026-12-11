#!/bin/sh
# Download Kokoro-82M ONNX files (Apache-2.0 weights; kokoro-onnx wrapper is MIT) into ../third_party/kokoro-onnx/
cd "$(dirname "$0")/../third_party/kokoro-onnx" || exit 1
B=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
[ -f kokoro-v1.0.onnx ] || curl -L -o kokoro-v1.0.onnx $B/kokoro-v1.0.onnx
[ -f voices-v1.0.bin ] || curl -L -o voices-v1.0.bin $B/voices-v1.0.bin
# python3 -m venv /workspace/voice-venv && /workspace/voice-venv/bin/pip install kokoro-onnx soundfile scipy numpy pyloudnorm
