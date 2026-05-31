# Start backend
$env:PYTHONIOENCODING='utf-8'
$backend = Start-Process -NoNewWindow -PassThru -FilePath "D:\MyStudy\crawl\crawler\venv\Scripts\python.exe" -ArgumentList "-m uvicorn main:app --host 0.0.0.0 --port 8000 --log-level warning" -WorkingDirectory "D:\MyStudy\crawl\backend"
Write-Host "Backend PID: $($backend.Id)"

Start-Sleep -Seconds 5

# Start frontend
$env:NEXT_PUBLIC_API_URL="http://localhost:8000"
$frontend = Start-Process -NoNewWindow -PassThru -FilePath "node" -ArgumentList "node_modules\next\dist\bin\next dev -p 3000" -WorkingDirectory "D:\MyStudy\crawl\frontend"
Write-Host "Frontend PID: $($frontend.Id)"

Start-Sleep -Seconds 8

# Verify
try {
    $r = Invoke-WebRequest -Uri "http://localhost:8000/health" -UseBasicParsing -TimeoutSec 5
    Write-Host "Backend: $($r.StatusCode) $($r.Content)"
} catch {
    Write-Host "Backend: FAILED - $_"
}

try {
    $r = Invoke-WebRequest -Uri "http://localhost:3000" -UseBasicParsing -TimeoutSec 10
    Write-Host "Frontend: $($r.StatusCode) ($($r.Content.Length) bytes)"
} catch {
    Write-Host "Frontend: FAILED - $_"
}

Write-Host "`nOpen http://localhost:3000 in your browser!"
Write-Host "Press Ctrl+C to stop"
Read-Host "Press Enter to exit and kill servers"
Stop-Process -Id $backend.Id -Force
Stop-Process -Id $frontend.Id -Force
