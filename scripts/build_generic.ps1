param($src, $out)
$csc = "C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
$dll = "C:\Program Files\Siemens\Automation\Portal V15\PublicAPI\V15\Siemens.Engineering.dll"
& $csc /target:exe /out:$out "/reference:$dll" $src
