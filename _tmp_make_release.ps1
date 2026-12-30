$ErrorActionPreference = 'Stop'

$src = 'D:\ai_erp_itac'
$staging = Join-Path $src '_release_stage_sidebar_20261118'
$zip = Join-Path $src 'release.zip'

if (Test-Path $staging) {
  Remove-Item -LiteralPath $staging -Recurse -Force
}
New-Item -ItemType Directory -Path $staging | Out-Null

$dist = Join-Path $src 'frontend\dist'
$nginxAi = Join-Path $src 'nginx\html\ai'
if (Test-Path $dist) {
  New-Item -ItemType Directory -Path $nginxAi -Force | Out-Null
  robocopy $dist $nginxAi /MIR /R:1 /W:1 /NFL /NDL /NJH /NJS | Out-Null
}

# nginx and its certificates belong to the customer host. Never deploy them
# with an application release, especially not local SSL credentials.
$dirs = @('backend', 'SQL', 'uploads')
foreach ($d in $dirs) {
  $from = Join-Path $src $d
  $to = Join-Path $staging $d
  if (Test-Path $from) {
    New-Item -ItemType Directory -Path $to -Force | Out-Null
    robocopy $from $to /MIR /XD __pycache__ exports instances lab_attachments /XF *.bak /R:1 /W:1 /NFL /NDL /NJH /NJS | Out-Null
  }
}

# Runtime releases include only customer-safe templates and SQL scripts.
# Never package generated reports, uploaded attachments, or database backups.
foreach ($relative in @(
  'uploads\exports',
  'uploads\instances',
  'uploads\lab_attachments',
  'uploads\uploads'
)) {
  $path = Join-Path $staging $relative
  if (Test-Path -LiteralPath $path) { Remove-Item -LiteralPath $path -Recurse -Force }
}
Get-ChildItem -LiteralPath (Join-Path $staging 'SQL') -Filter '*.bak' -File -ErrorAction SilentlyContinue |
  Remove-Item -Force

# The compiled mechanical route contains the old export implementation and
# takes precedence over backend/routes/lab_mech.py. Ship the restored Python
# route instead of the stale binary module.
$staleMechPyd = Join-Path $staging 'backend\routes\lab_mech.cp310-win_amd64.pyd'
if (Test-Path -LiteralPath $staleMechPyd) {
  Remove-Item -LiteralPath $staleMechPyd -Force
}
$staleMechDocxPyd = Join-Path $staging 'backend\services\lab_mech_docx.cp310-win_amd64.pyd'
if (Test-Path -LiteralPath $staleMechDocxPyd) {
  Remove-Item -LiteralPath $staleMechDocxPyd -Force
}

$files = @(
  'requirements.txt',
  'run_backend.bat',
  'startup.bat',
  'install_python_env.bat',
  'update.bat',
  '.env.example',
  '客戶端安裝說明.txt'
)
foreach ($f in $files) {
  $from = Join-Path $src $f
  if (Test-Path $from) {
    Copy-Item -LiteralPath $from -Destination $staging -Force
  }
}

if (Test-Path $zip) {
  Remove-Item -LiteralPath $zip -Force
}

Compress-Archive -Path (Join-Path $staging '*') -DestinationPath $zip -Force

$z = [System.IO.Compression.ZipFile]::OpenRead($zip)
try {
  [pscustomobject]@{
    Entries = $z.Entries.Count
    Size    = (Get-Item $zip).Length
    Sha256  = (Get-FileHash $zip -Algorithm SHA256).Hash
  }
} finally {
  $z.Dispose()
}
