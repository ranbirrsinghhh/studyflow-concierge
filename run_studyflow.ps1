$ErrorActionPreference = "Stop"

$candidates = @(
  "python",
  "py",
  "$env:USERPROFILE\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
)

$python = $null
foreach ($candidate in $candidates) {
  try {
    if ($candidate -eq "py") {
      & $candidate --version *> $null
    } else {
      & $candidate --version *> $null
    }
    $python = $candidate
    break
  } catch {
    continue
  }
}

if (-not $python) {
  Write-Error "Python was not found. Install Python 3.10+ or run with the Codex bundled Python."
  exit 1
}

& $python app.py
