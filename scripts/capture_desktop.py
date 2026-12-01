import paramiko
import time

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect('172.16.144.187', username='ChefeLab', password='pi9lam2')

ps_capture = r'''
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
$bounds = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
$bmp = New-Object System.Drawing.Bitmap $bounds.Width, $bounds.Height
$gfx = [System.Drawing.Graphics]::FromImage($bmp)
$gfx.CopyFromScreen($bounds.Location, [System.Drawing.Point]::Empty, $bounds.Size)
$bmp.Save("C:\screenshot.png", [System.Drawing.Imaging.ImageFormat]::Png)
$gfx.Dispose()
$bmp.Dispose()
'''

sftp = client.open_sftp()
with sftp.open('C:/capture.ps1', 'w') as f:
    f.write(ps_capture)

bat = '@echo off\npowershell -NoProfile -ExecutionPolicy Bypass -File "C:\\capture.ps1"\n'
with sftp.open('C:/run_auto.bat', 'w') as f:
    f.write(bat)
sftp.close()

# Trigger interactive task
client.exec_command('schtasks /run /tn RunAuto')
time.sleep(3)

# Download screenshot
sftp = client.open_sftp()
try:
    sftp.get('C:/screenshot.png', 'remote_screen.png')
    print("SCREENSHOT DOWNLOADED SUCCESSFULLY!")
except Exception as e:
    print("FAILED TO DOWNLOAD SCREENSHOT:", e)
finally:
    sftp.close()
    client.close()
