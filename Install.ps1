param([string]$OmniPython,[string]$OmniModel,[switch]$CheckOnly)
$ErrorActionPreference = "Stop"
$arguments = @("-B","-X","utf8",(Join-Path $PSScriptRoot "install.py"))
if ($OmniPython) { $arguments += @("--python",$OmniPython) }
if ($OmniModel) { $arguments += @("--model",$OmniModel) }
if ($CheckOnly) { $arguments += "--check" }
function Find-WorkshopPython {
    $paths = @()
    if (Get-Command py -ErrorAction SilentlyContinue) {
        foreach ($v in @("-3.12","-3.11")) {
            $p = & py $v -c "import sys; print(sys.executable)" 2>$null
            if ($LASTEXITCODE -eq 0 -and $p) { $paths += $p }
        }
    }
    foreach ($ver in @("312","311")) {
        $paths += (Join-Path $env:LOCALAPPDATA "Programs\Python\Python$ver\python.exe")
        $paths += (Join-Path $env:ProgramFiles "Python$ver\python.exe")
    }
    $paths += (Get-Command python,python3 -CommandType Application -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Source)
    foreach ($p in $paths) {
        if ($p -and $p -notlike "*\Microsoft\WindowsApps\*" -and (Test-Path -LiteralPath $p -PathType Leaf)) {
            & $p -I -c "import sys; sys.exit(sys.version_info[:2] not in [(3,11),(3,12)])"
            if ($LASTEXITCODE -eq 0) { return $p }
        }
    }
}
$exe = Find-WorkshopPython
if (-not $exe -and -not $CheckOnly) {
    if (Get-Command uv -ErrorAction SilentlyContinue) {
        & uv python install 3.12
        if ($LASTEXITCODE -eq 0) { $exe = & uv python find 3.12 }
    } elseif (Get-Command winget -ErrorAction SilentlyContinue) {
        & winget install --id Python.Python.3.12 --exact --scope user --silent --source winget
        $exe = Find-WorkshopPython
    }
}
if (-not $exe) { throw "Python 3.11 or 3.12 is required. Install Python for this user and retry." }
& $exe @arguments
exit $LASTEXITCODE
