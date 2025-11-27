# Script PowerShell per pubblicare l'immagine Docker su Docker Hub
# Uso: .\docker-publish.ps1 [-Version "v1.2.0"] [-SkipTest]

param(
    [string]$Version = "latest",
    [switch]$SkipTest = $false
)

$ImageName = "nmilella/mynewsletterapp"
$ErrorActionPreference = "Stop"

Write-Host "🐳 Docker Hub Publish Script" -ForegroundColor Cyan
Write-Host "=============================" -ForegroundColor Cyan
Write-Host ""

# Verifica che Docker sia in esecuzione
Write-Host "📋 Verifica Docker..." -ForegroundColor Yellow
try {
    docker version | Out-Null
    Write-Host "✅ Docker è in esecuzione" -ForegroundColor Green
} catch {
    Write-Host "❌ Docker non è in esecuzione. Avvia Docker Desktop." -ForegroundColor Red
    exit 1
}

# Verifica login Docker Hub
Write-Host ""
Write-Host "📋 Verifica login Docker Hub..." -ForegroundColor Yellow
$loginCheck = docker info 2>&1 | Select-String "Username"
if (-not $loginCheck) {
    Write-Host "⚠️  Non sei loggato a Docker Hub" -ForegroundColor Yellow
    Write-Host "Eseguo docker login..." -ForegroundColor Yellow
    docker login
    if ($LASTEXITCODE -ne 0) {
        Write-Host "❌ Login fallito" -ForegroundColor Red
        exit 1
    }
}
Write-Host "✅ Login verificato" -ForegroundColor Green

# Build dell'immagine
Write-Host ""
Write-Host "🔨 Build dell'immagine..." -ForegroundColor Yellow
Write-Host "Tag: $ImageName`:$Version" -ForegroundColor Cyan

docker build -t "$ImageName`:$Version" .
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Build fallita" -ForegroundColor Red
    exit 1
}
Write-Host "✅ Build completata" -ForegroundColor Green

# Tag latest se non è già latest
if ($Version -ne "latest") {
    Write-Host ""
    Write-Host "🏷️  Tag latest..." -ForegroundColor Yellow
    docker tag "$ImageName`:$Version" "$ImageName`:latest"
    Write-Host "✅ Tag latest creato" -ForegroundColor Green
}

# Test locale (opzionale)
if (-not $SkipTest) {
    Write-Host ""
    Write-Host "🧪 Test locale dell'immagine..." -ForegroundColor Yellow
    Write-Host "Avvio container di test..." -ForegroundColor Cyan
    
    # Genera una chiave temporanea per il test
    $testKey = [System.Convert]::ToBase64String([System.Text.Encoding]::UTF8.GetBytes("test-key-12345678901234567890123456789012"))
    
    $containerId = docker run -d `
        -p 8502:8501 `
        -e ENCRYPTION_KEY=$testKey `
        "$ImageName`:$Version"
    
    if ($LASTEXITCODE -ne 0) {
        Write-Host "❌ Avvio container fallito" -ForegroundColor Red
        exit 1
    }
    
    Write-Host "Container ID: $containerId" -ForegroundColor Cyan
    Write-Host "Attendo 10 secondi per l'avvio..." -ForegroundColor Cyan
    Start-Sleep -Seconds 10
    
    # Test health check
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:8502/_stcore/health" -TimeoutSec 5 -UseBasicParsing
        if ($response.StatusCode -eq 200) {
            Write-Host "✅ Test superato - Container funzionante" -ForegroundColor Green
        } else {
            Write-Host "⚠️  Test parziale - Status code: $($response.StatusCode)" -ForegroundColor Yellow
        }
    } catch {
        Write-Host "⚠️  Test health check fallito, ma continuo..." -ForegroundColor Yellow
    }
    
    # Cleanup
    Write-Host "Pulizia container di test..." -ForegroundColor Cyan
    docker stop $containerId | Out-Null
    docker rm $containerId | Out-Null
    Write-Host "✅ Cleanup completato" -ForegroundColor Green
}

# Push su Docker Hub
Write-Host ""
Write-Host "📤 Push su Docker Hub..." -ForegroundColor Yellow

Write-Host "Push $ImageName`:$Version..." -ForegroundColor Cyan
docker push "$ImageName`:$Version"
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Push fallito" -ForegroundColor Red
    exit 1
}

if ($Version -ne "latest") {
    Write-Host "Push $ImageName`:latest..." -ForegroundColor Cyan
    docker push "$ImageName`:latest"
    if ($LASTEXITCODE -ne 0) {
        Write-Host "❌ Push latest fallito" -ForegroundColor Red
        exit 1
    }
}

Write-Host "✅ Push completato" -ForegroundColor Green

# Riepilogo
Write-Host ""
Write-Host "🎉 Pubblicazione completata con successo!" -ForegroundColor Green
Write-Host ""
Write-Host "📦 Immagine pubblicata:" -ForegroundColor Cyan
Write-Host "   - $ImageName`:$Version" -ForegroundColor White
if ($Version -ne "latest") {
    Write-Host "   - $ImageName`:latest" -ForegroundColor White
}
Write-Host ""
Write-Host "🔗 Link Docker Hub:" -ForegroundColor Cyan
Write-Host "   https://hub.docker.com/r/$ImageName" -ForegroundColor White
Write-Host ""
Write-Host "📋 Per usare l'immagine:" -ForegroundColor Cyan
Write-Host "   docker pull $ImageName`:$Version" -ForegroundColor White
Write-Host "   docker-compose pull && docker-compose up -d" -ForegroundColor White
Write-Host ""

# Mostra dimensione immagine
Write-Host "📊 Informazioni immagine:" -ForegroundColor Cyan
docker images $ImageName --format "table {{.Repository}}\t{{.Tag}}\t{{.Size}}\t{{.CreatedAt}}"
