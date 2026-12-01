$action = 'cmd.exe /c "C:\TIA Projects\TiaAutomation.exe" > "C:\TIA Projects\automation_out.log" 2>&1'
& schtasks /create /tn RunAutomation /tr $action /sc once /st 00:00 /it /f
& schtasks /run /tn RunAutomation
