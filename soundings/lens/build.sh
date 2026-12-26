#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
mkdir -p build
g++ -std=c++20 -O3 -march=native -ffast-math -fno-finite-math-only lens/main.cpp -o build/lens -lembree4 -ljpeg -lpthread
