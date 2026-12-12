#!/usr/bin/env bash
# Runs on the GitHub server, talks to the emulated phone through adb.
set -u
MODEL="$1"; RAM="$2"
OUT=results; mkdir -p "$OUT"; TAG="${MODEL}_${RAM}MB"
adb wait-for-device
adb shell mkdir -p /data/local/tmp/llm
adb push bin/llama-bench /data/local/tmp/llm/llama-bench
adb shell chmod 755 /data/local/tmp/llm/llama-bench
adb push model.gguf /data/local/tmp/llm/model.gguf
adb push phone/ci/on_device.sh /data/local/tmp/llm/on_device.sh
adb shell cat /proc/meminfo > "$OUT/meminfo_before_$TAG.txt"
adb logcat -c || true
adb shell sh /data/local/tmp/llm/on_device.sh
adb pull /data/local/tmp/llm/peak.txt "$OUT/peak_$TAG.txt" || echo "exit_code=missing" > "$OUT/peak_$TAG.txt"
adb pull /data/local/tmp/llm/bench.json "$OUT/bench_$TAG.json" || true
adb pull /data/local/tmp/llm/bench.err "$OUT/bench_err_$TAG.txt" || true
adb logcat -d | grep -iE 'lowmemorykiller|lmkd|llama-bench|Out of memory' > "$OUT/lmk_$TAG.txt" || true
adb shell getprop ro.build.version.release > "$OUT/android_$TAG.txt"
cp model_digest.txt "$OUT/digest_$MODEL.txt" 2>/dev/null || true
cat "$OUT/peak_$TAG.txt"
exit 0
