@echo off
echo ========================================
echo MongoDB Auto Installer for Windows
echo ========================================
echo.

echo Downloading MongoDB Community Server...
echo Please wait, this may take a few minutes...

powershell -Command "& {
    $url = 'https://fastdl.mongodb.org/windows/mongodb-windows-x86_64-7.0.4-signed.msi'
    $output = 'mongodb-installer.msi'
    Write-Host 'Downloading MongoDB...'
    Invoke-WebRequest -Uri $url -OutFile $output
    Write-Host 'Download complete!'
    Write-Host 'Starting installation...'
    Start-Process msiexec.exe -Wait -ArgumentList '/i mongodb-installer.msi /quiet /qn /norestart'
    Write-Host 'MongoDB installation complete!'
    Remove-Item $output
}"

echo.
echo Creating MongoDB data directory...
if not exist "C:\data\db" mkdir "C:\data\db"

echo.
echo Starting MongoDB service...
net start MongoDB

echo.
echo MongoDB installation and setup complete!
echo You can now run the Medical Store Management System.
echo.
pause