#!/system/bin/sh
# Runs INSIDE the emulated phone. One llama-bench test = 3,936 prompt tokens + 160 answer tokens
# = 4,096 tokens, the same context size the study gives Ollama (num_ctx 4096; longest prompt ~3,250 tokens).
# Peak memory = VmHWM (highest resident memory of the process), read every second.
cd /data/local/tmp/llm
rm -f bench.json bench.err peak.txt
./llama-bench -m model.gguf -p 0 -n 0 -pg 3936,160 -r 1 -t 4 -o json > bench.json 2> bench.err &
pid=$!
peak=0
while kill -0 $pid 2>/dev/null; do
  v=$(grep VmHWM /proc/$pid/status 2>/dev/null | awk '{print $2}')
  [ -n "$v" ] && [ "$v" -gt "$peak" ] && peak=$v
  sleep 1
done
wait $pid
echo "exit_code=$?" > peak.txt
echo "peak_kb=$peak" >> peak.txt
