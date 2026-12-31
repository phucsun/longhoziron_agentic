#!/bin/bash
cd "$(dirname "$0")"
while kill -0 41635 2>/dev/null || kill -0 33671 2>/dev/null; do sleep 30; done
python3 jr1.py qwen3.5:4b 16 > jr1_qwen.txt 2>&1 && python3 jr1b.py qwen3.5:4b 16 > jr1b_qwen.txt 2>&1; tail -8 jr1b_qwen.txt
