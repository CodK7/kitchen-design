$log = "C:\Users\Almoayad\OneDrive\Desktop\Projects\Kitchen design\claude-design\tools\_build\render_corner.log"
while ($true) {
  Get-Process python -ErrorAction SilentlyContinue | Where-Object { $_.Path -like "*cpython-3.13*" } | ForEach-Object {
    try { if ($_.PriorityClass -ne "Idle") { $_.PriorityClass = "Idle" } } catch {}
  }
  if ((Get-Content $log -Raw) -match "QUEUE DONE") { break }
  Start-Sleep -Seconds 15
}
