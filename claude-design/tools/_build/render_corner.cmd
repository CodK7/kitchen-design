@echo off
cd /d "C:\Users\Almoayad\OneDrive\Desktop\Projects\Kitchen design\claude-design\tools"
set PYTHONIOENCODING=utf-8
set KD_SAMPLES=192
echo %TIME% queue start > _build\render_corner.log
for %%V in (13-corner 05-far-end 02-door-h 03-island 06-cutaway 10-oblique 08-detail) do (
  .venv-blender\Scripts\python.exe render_blender.py final %%V >> _build\render_corner_full.log 2>&1
  echo %TIME% done %%V >> _build\render_corner.log
)
echo %TIME% QUEUE DONE >> _build\render_corner.log
