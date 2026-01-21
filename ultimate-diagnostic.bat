@echo off
echo ============================================
echo  brokeme - Ultimate Network Diagnostic
echo ============================================
echo.

echo [TEST 1] Checking ALL network adapters:
echo ----------------------------------------
ipconfig | findstr /i "IPv4"
echo.

echo [TEST 2] Your WiFi connection:
echo ----------------------------------------
netsh wlan show interfaces
echo.

echo [TEST 3] Are you connected via Ethernet too?
echo ----------------------------------------
ipconfig | findstr /i "Ethernet adapter"
echo.

echo [TEST 4] Testing if port 8000 is listening:
echo ----------------------------------------
netstat -an | findstr ":8000.*LISTENING"
echo.

echo ============================================
echo  IMPORTANT: Check These Things
echo ============================================
echo.
echo 1. Is your PC connected to WiFi or Ethernet cable?
echo    - If BOTH, your phone might be on WiFi but PC on Ethernet
echo    - This can cause different network segments
echo.
echo 2. Are you on a Work/School/Public network?
echo    - These often have strict security that blocks this
echo.
echo 3. Is your WiFi a "Guest Network"?
echo    - Guest networks always have device isolation
echo.
echo ============================================
echo  SOLUTIONS TO TRY:
echo ============================================
echo.
echo SOLUTION 1: Use USB Tethering (Always Works)
echo   - Connect phone to PC via USB
echo   - Enable USB tethering on phone
echo   - PC will get internet from phone
echo   - They'll be on same network
echo.
echo SOLUTION 2: Create WiFi Hotspot from PC
echo   - Windows Settings ^> Network ^& Internet ^> Mobile Hotspot
echo   - Turn on "Share my Internet connection"
echo   - Connect phone to this hotspot
echo   - Use the hotspot IP address
echo.
echo SOLUTION 3: Try Different Port
echo   - Some routers block certain ports
echo   - We'll create a version that uses port 80 or 5000
echo.
echo SOLUTION 4: Router Settings
echo   - Access router admin (usually 192.168.0.1 or 192.168.1.1)
echo   - Login (usually admin/admin or check router sticker)
echo   - Find "AP Isolation" or "Client Isolation"
echo   - Disable it
echo   - Restart router
echo.

pause
