# Script para arrancar todos los microservicios en ventanas PowerShell separadas
# Ubicación: start_services.ps1 (ejecutar desde la raíz del proyecto)

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$venvActivate = Join-Path $root ".venv\Scripts\Activate.ps1"

$services = @(
    @{ name = 'api-gateway'; path = 'api-gateway'; port = 8000 },
    @{ name = 'servicio-productos'; path = 'servicio-productos'; port = 8001 },
    @{ name = 'servicio-usuarios'; path = 'servicio-usuarios'; port = 8002 },
    @{ name = 'servicio-pedidos'; path = 'servicio-pedidos'; port = 8003 },
    @{ name = 'servicio-inventario'; path = 'servicio-inventario'; port = 8004 },
    @{ name = 'servicio-promociones'; path = 'servicio-promociones'; port = 8005 }
)

foreach ($s in $services) {
    $servicePath = Join-Path $root $s.path
    $cmd = "Set-Location -LiteralPath '$servicePath'; if (Test-Path -Path '$venvActivate') { & '$venvActivate' } ; uvicorn main:app --port $($s.port) --reload"
    Start-Process -FilePath pwsh -ArgumentList "-NoExit", "-Command", $cmd -WindowStyle Normal
}

Write-Host "Se han lanzado ventanas para cada servicio. Comprueba las consolas para ver logs." -ForegroundColor Green
