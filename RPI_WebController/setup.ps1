# RPI Bot Web Controller Setup Script for Windows
# Run this in PowerShell

Write-Host "🤖 Setting up RPI Bot Web Controller..." -ForegroundColor Green

# Create virtual environment
python -m venv venv
Write-Host "✅ Virtual environment created" -ForegroundColor Green

# Activate virtual environment
& ".\venv\Scripts\Activate.ps1"
Write-Host "✅ Virtual environment activated" -ForegroundColor Green

# Install requirements
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
Write-Host "✅ Requirements installed" -ForegroundColor Green

Write-Host "🚀 Setup complete!" -ForegroundColor Green
Write-Host ""
Write-Host "To run the controller:" -ForegroundColor Yellow
Write-Host "1. Activate the virtual environment: .\venv\Scripts\Activate.ps1" -ForegroundColor Yellow
Write-Host "2. Run the app: python app.py" -ForegroundColor Yellow
Write-Host "3. Access the UI at: http://<RPI_IP>:3030" -ForegroundColor Yellow
Write-Host ""
Write-Host "Make sure your RPI and mobile device are on the same network!" -ForegroundColor Cyan
