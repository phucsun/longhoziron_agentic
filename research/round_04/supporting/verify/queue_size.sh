#!/bin/bash
cd "$(dirname "$0")" || exit 1
until [ -s dev2_an.txt ] && [ ! -d .dev2_lock ]; do sleep 300; done
python3 -W ignore size_test.py qwen3.5:4b gemma3:4b gemma3:12b > size.txt 2>&1; rc=$?; cat size.txt; exit $rc
