# super_status.ps1 - Dashboard Executivo de Superpoderes do Workspace OpenClaw
Write-Host "=================================================================" -ForegroundColor Cyan
Write-Host "       [+] OPENCLAW ECOSYSTEM - PAINEL DE SUPERPODERES [+]       " -ForegroundColor Yellow
Write-Host "=================================================================" -ForegroundColor Cyan
$nowStr = (Get-Date).ToString("dd/MM/yyyy HH:mm:ss")
Write-Host "Data/Hora: $nowStr" -ForegroundColor Gray
Write-Host ""

# 1. Armazenamento
Write-Host "[1] ESPACO EM DISCO:" -ForegroundColor Yellow
$drives = Get-PSDrive -PSProvider FileSystem | Where-Object { $_.Free -ne $null }
foreach ($d in $drives) {
    $freeGB = [math]::Round($d.Free / 1GB, 2)
    Write-Host "   - Disco $($d.Name): $freeGB GB livres" -ForegroundColor White
}
Write-Host ""

# 2. Central de Fotos & Midias
Write-Host "[2] CENTRAL DE FOTOS (C:\Users\SC\Fotos):" -ForegroundColor Yellow
if (Test-Path "C:\Users\SC\Fotos") {
    $photos = Get-ChildItem -Path "C:\Users\SC\Fotos" -File
    $measure = $photos | Measure-Object -Property Length -Sum
    $totalMB = [math]::Round(($measure.Sum / 1MB), 2)
    $count = $photos.Count
    Write-Host "   - Status: [OK] Ativa e Operacional" -ForegroundColor Green
    Write-Host "   - Total de Arquivos: $count itens ($totalMB MB)" -ForegroundColor White
} else {
    Write-Host "   - Status: [ALERTA] Nao encontrada" -ForegroundColor Red
}
Write-Host ""

# 3. Status dos Agentes OpenClaw
Write-Host "[3] AGENTES CONFIGURADOS (d:\OpenClaw\agents):" -ForegroundColor Yellow
$agentDirs = Get-ChildItem -Path "D:\OpenClaw\agents" -Directory -ErrorAction SilentlyContinue
foreach ($ag in $agentDirs) {
    $memFile = Join-Path $ag.FullName "MEMORY.md"
    if (Test-Path $memFile) {
        $lastUpdate = (Get-Item $memFile).LastWriteTime.ToString("dd/MM/yyyy HH:mm")
        Write-Host "   - [$($ag.Name)] Memoria Ativa (Atualizado em: $lastUpdate)" -ForegroundColor Green
    } else {
        Write-Host "   - [$($ag.Name)] Sem MEMORY.md" -ForegroundColor Yellow
    }
}
Write-Host ""

# 4. Gateway OpenClaw (Porta 18789)
Write-Host "[4] OPENCLAW GATEWAY (Loopback 127.0.0.1:18789):" -ForegroundColor Yellow
$portCheck = Test-NetConnection -ComputerName 127.0.0.1 -Port 18789 -WarningAction SilentlyContinue
if ($portCheck.TcpTestSucceeded) {
    Write-Host "   - Status: [ONLINE] Gateway detectado na porta 18789!" -ForegroundColor Green
} else {
    Write-Host "   - Status: [OFFLINE] Gateway inativo na porta 18789" -ForegroundColor DarkGray
}

Write-Host ""
Write-Host "=================================================================" -ForegroundColor Cyan
Write-Host "  Dica: Pressione Ctrl+Shift+B para executar este painel a qualquer momento!" -ForegroundColor Gray
Write-Host "=================================================================" -ForegroundColor Cyan
