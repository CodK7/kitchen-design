#!/usr/bin/env bash
# Overnight chain (2026-11-21): wait for the render queue (PID 11892), then the
# 08b detail render, the materials board (uses renders 03/04/11), and the presentation.
cd "/c/Users/Almoayad/OneDrive/Desktop/Projects/Kitchen design/claude-design/tools" || exit 9
export PYTHONIOENCODING=utf-8
log=_build/finish_chain.log
echo "$(date +%H:%M) chain start: waiting for render queue" > "$log"
while tasklist 2>/dev/null | grep -q " 11892 "; do sleep 30; done
echo "$(date +%H:%M) queue finished: $(grep -a -c '^rendered ' _build/render_cabs.log) renders" >> "$log"
.venv-blender/Scripts/python.exe render_blender.py final 08b-detail >> _build/render_08b.log 2>&1
echo "$(date +%H:%M) 08b exit $?: $(grep -a '^rendered ' _build/render_08b.log | tail -1)" >> "$log"
py -3.14 drawings.py board >> "$log" 2>&1
echo "$(date +%H:%M) board exit $?" >> "$log"
py -3.14 build_presentation.py >> "$log" 2>&1
rc=$?
echo "$(date +%H:%M) presentation exit $rc" >> "$log"
echo "CHAIN DONE"
exit $rc
