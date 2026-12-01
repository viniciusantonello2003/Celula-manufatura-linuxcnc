import subprocess

script = r'''
Add-Type @"
  using System;
  using System.Runtime.InteropServices;
  using System.Text;
  public class WindowEnum {
    [DllImport("user32.dll")]
    public static extern bool EnumWindows(EnumWindowsProc lpEnumFunc, IntPtr lParam);
    public delegate bool EnumWindowsProc(IntPtr hWnd, IntPtr lParam);
    [DllImport("user32.dll")]
    public static extern int GetWindowText(IntPtr hWnd, StringBuilder lpString, int nMaxCount);
    [DllImport("user32.dll")]
    public static extern bool IsWindowVisible(IntPtr hWnd);
  }
"@

[WindowEnum]::EnumWindows({
  param($hWnd, $lParam)
  if ([WindowEnum]::IsWindowVisible($hWnd)) {
    $sb = New-Object System.Text.StringBuilder 256
    $len = [WindowEnum]::GetWindowText($hWnd, $sb, 256)
    if ($len -gt 0) {
      Write-Host "$hWnd : $($sb.ToString())"
    }
  }
  return $true
}, [IntPtr]::Zero)
'''

p = subprocess.run(['ssh', 'ChefeLab@172.16.144.187', f'powershell -Command "{script}"'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
print(p.stdout.decode('cp1252', errors='ignore'))
