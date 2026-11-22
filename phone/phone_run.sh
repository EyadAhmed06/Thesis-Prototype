#!/data/data/com.termux/files/usr/bin/bash
# RQ5 on a real Android phone, with real test situations: the same program as on the laptop (pilot/run_pilot_v2.py),
# the same 40 pilot situations, role R2, template wording, the same three 4-bit Qwen2.5 models served by Ollama.
# 40 situations x 3 models = 120 answers. Result: ~/evbench_phone/phone_answers.jsonl (send it back for grading).
# Runs inside Termux (install Termux from F-Droid or its GitHub releases, not the Play Store).
# Start it in Termux with:   curl -sL <raw URL of this file> | bash
# Only some models (e.g. if a rented session is short):   curl -sL <raw URL> | bash -s qwen2.5:0.5b
# If it stops in the same session, run the same line again: answers already stored are not asked again.
# At the end it prints one short line per answer; screenshot those lines, because files on a rented phone are lost when the session ends.
set -e
pkg update -y >/dev/null 2>&1 || true
pkg install -y python git ollama >/dev/null
termux-wake-lock 2>/dev/null || true          # keep the phone from sleeping while it runs
cd ~ && [ -d evbench_phone ] || git clone -q --depth 1 https://github.com/EyadAhmed06/Thesis-Prototype evbench_phone
cd ~/evbench_phone
grep -q "Work out the numbers" pilot/run_pilot_v2.py || { echo "This copy of the code is OLD (prompt before 19 Nov). Upload the newest zip to GitHub first."; exit 1; }
echo "device: $(getprop ro.product.manufacturer) $(getprop ro.product.model), Android $(getprop ro.build.version.release), chip $(getprop ro.soc.model) $(getprop ro.board.platform)" | tee device.txt
echo "memory: $(grep MemTotal /proc/meminfo)  cores: $(nproc)" | tee -a device.txt
pgrep -x ollama >/dev/null || (ollama serve >ollama.log 2>&1 &) ; sleep 5
MODELS="${*:-qwen2.5:0.5b qwen2.5:1.5b qwen2.5:3b}"
for M in $MODELS; do ollama pull $M; done
cd pilot
python run_pilot_v2.py --models $MODELS --role R2 --wording template --cases ../referee/cases_v2/test_cases.jsonl --ids pilot_v2_ids.json \
  --profile phone --out ~/evbench_phone/phone_answers.jsonl
cat ~/evbench_phone/device.txt
python - <<'PY'
import json, os
for l in open(os.path.expanduser('~/evbench_phone/phone_answers.jsonl')):
    r = json.loads(l); d = r['decision']
    print(r['model'].split(':')[1], r['id'], 'C' if d['charge'] else '-', d['charger'] or '-', round(100 * d['target']) if d['target'] else '-',
          f"{r['wall_s']:.0f}s", r.get('memory_gb'), 'retry' if r.get('problems') else '')
PY
echo "Done: $(wc -l < ~/evbench_phone/phone_answers.jsonl) answers. Screenshot every line above (from 'device:' down)."
