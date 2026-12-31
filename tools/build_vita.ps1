param(
    [string]$QtRoot = (Join-Path $PSScriptRoot '../work/emulator/qt'),
    [int]$Jobs = 10
)
$ErrorActionPreference = 'Stop'
$emulator = Join-Path $PSScriptRoot '../work/emulator'
$source = Join-Path $emulator 'src'
$build = Join-Path $emulator 'build'
$runtime = Join-Path $emulator 'vita3k-headless'
$revision = 'baf876a3ce3996eafa95e539369928e3dc0ca731'
if (!(Test-Path "$QtRoot/lib/cmake/Qt6Multimedia/Qt6MultimediaConfig.cmake")) {
    python -B "$PSScriptRoot/qt_vita.py"
    if ($LASTEXITCODE) { throw 'Qt setup failed' }
}
$QtRoot = (Resolve-Path $QtRoot).Path
$vs = 'C:\Program Files\Microsoft Visual Studio\2022\Community'
& "$vs\Common7\Tools\Launch-VsDevShell.ps1" -Arch amd64 -HostArch amd64 -SkipAutomaticLocation
$env:Path = "$(Join-Path $QtRoot 'bin');$env:Path"
if (!(Test-Path "$source/.git")) {
    git -c core.longpaths=true clone --branch headless https://github.com/headless-emu/vita3k.git $source
    if ($LASTEXITCODE) { throw 'Clone failed' }
    git -C $source checkout --detach $revision
    if ($LASTEXITCODE) { throw 'Checkout failed' }
}
if ((git -C $source rev-parse HEAD) -ne $revision) { throw 'Unexpected Vita3K revision' }
git -C $source -c core.longpaths=true submodule update --init --recursive --jobs 8 --depth 1 *> "$emulator/dependencies.log"
if ($LASTEXITCODE) { throw 'See dependencies.log' }
cmake -S $source -B $build -G Ninja -DCMAKE_BUILD_TYPE=Release "-DCMAKE_PREFIX_PATH=$QtRoot" -DUSE_DISCORD_RICH_PRESENCE=OFF *> "$emulator/configure.log"
if ($LASTEXITCODE) { throw 'See configure.log' }
cmake --build $build --target vita3k --parallel $Jobs *> "$emulator/build.log"
if ($LASTEXITCODE) { throw 'See build.log' }
New-Item -Path "$runtime/portable" -ItemType Directory -Force | Out-Null
Copy-Item -Path "$build/bin/*" -Destination $runtime -Recurse -Force
Copy-Item -Path "$source/tools/vita3k_headless.py","$source/tools/vita3k_states.py" -Destination $runtime
Get-FileHash "$runtime/Vita3K.exe"
