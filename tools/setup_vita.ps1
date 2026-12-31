$ErrorActionPreference = 'Stop'
$emulator = (Resolve-Path "$PSScriptRoot/../work/emulator").Path
$runtime = Join-Path $emulator 'vita3k-headless'
$exe = Join-Path $runtime 'Vita3K.exe'
$profile = Join-Path $runtime 'portable'
if (!(Test-Path "$profile" -PathType Container)) { throw 'Missing portable profile' }
if (Test-Path "$profile/fs/vs0") { throw 'Firmware already installed' }
$packages = [ordered]@{
    'PSVUPDAT.PUP' = '6EF6DC8DA6DB026F28647713E473486D770087A605C52A8D751BFCA7478386CF'
    'systemdata.PUP' = 'C3C03FC7363DD573D90E5157629BF11551F434B283CC898D9FFC71DD716B791C'
}
foreach ($name in $packages.Keys) {
    $path = Join-Path $emulator $name
    if ((Get-FileHash -LiteralPath $path).Hash -ne $packages[$name]) { throw "Invalid $name" }
}
foreach ($name in $packages.Keys) {
    $path = Join-Path $emulator $name
    $process = Start-Process -FilePath $exe -WorkingDirectory $runtime -ArgumentList "--firmware `"$path`"" -WindowStyle Hidden -Wait -PassThru
    if ($process.ExitCode -ne 0) { throw "Firmware installer exited with $($process.ExitCode)" }
    $log = Get-Content "$profile/vita3k.log"
    if (!($log -match 'Firmware installation progress: 100%')) { throw "Check the Vita3K log for $name" }
    Copy-Item "$profile/vita3k.log" "$emulator/$name.log"
    Write-Output "Installed $name"
}
Get-ChildItem "$profile/fs" -Directory | Select-Object -ExpandProperty Name
