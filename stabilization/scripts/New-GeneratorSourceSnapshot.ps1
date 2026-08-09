[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$Source,

    [Parameter(Mandatory = $true)]
    [string]$Destination
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$expectedVersion = '9.2.9-deterministic-srgb-fast-bulk'
$expectedFileCount = 250
$sourceRoot = (Resolve-Path -LiteralPath $Source).Path

if (-not (Test-Path -LiteralPath $sourceRoot -PathType Container)) {
    throw 'Generator source directory does not exist.'
}

if ([System.IO.Path]::IsPathRooted($Destination)) {
    $destinationRoot = [System.IO.Path]::GetFullPath($Destination)
}
else {
    $destinationRoot = [System.IO.Path]::GetFullPath((Join-Path (Get-Location).Path $Destination))
}

$destinationExists = Test-Path -LiteralPath $destinationRoot
if ($destinationExists -and (Test-Path -LiteralPath (Join-Path $destinationRoot 'SOURCE_SNAPSHOT_MANIFEST.json'))) {
    throw 'Completed destination already exists. Refusing to overwrite a previous snapshot.'
}

$version = (Get-Content -LiteralPath (Join-Path $sourceRoot 'VERSION.txt') -Raw).Trim()
if ($version -ne $expectedVersion) {
    throw "Unexpected generator version. Expected $expectedVersion; found $version."
}

$allowedRootExtensions = @('.py', '.bat', '.ps1', '.spec', '.md', '.txt')
$allowedRootNames = @('VERSION.json')
$excludedRootNames = @(
    'config.json',
    'project.json',
    'product_data.json',
    'card_approvals.json',
    'hero_selections.json',
    'fast_bulk_cache.json',
    'size_variant_source_cache.json',
    'run_log.txt'
)
$staticDirectories = @(
    'template',
    'format_templates',
    'format_templates_clean',
    'layered_templates',
    'tools'
)

$candidateFiles = New-Object System.Collections.Generic.List[System.IO.FileInfo]

Get-ChildItem -LiteralPath $sourceRoot -File | Where-Object {
    ($allowedRootExtensions -contains $_.Extension.ToLowerInvariant() -or $allowedRootNames -contains $_.Name) -and
    $excludedRootNames -notcontains $_.Name
} | ForEach-Object { $candidateFiles.Add($_) }

foreach ($directoryName in $staticDirectories) {
    $directoryPath = Join-Path $sourceRoot $directoryName
    if (-not (Test-Path -LiteralPath $directoryPath -PathType Container)) {
        throw "Required static directory is missing: $directoryName"
    }

    Get-ChildItem -LiteralPath $directoryPath -Recurse -File | Where-Object {
        $_.FullName -notmatch '[\\/]__pycache__[\\/]' -and $_.Extension -ne '.pyc'
    } | ForEach-Object { $candidateFiles.Add($_) }
}

$candidateFiles = @($candidateFiles | Sort-Object FullName -Unique)
if ($candidateFiles.Count -ne $expectedFileCount) {
    throw "Audited source set changed. Expected $expectedFileCount files; found $($candidateFiles.Count). Re-audit before copying."
}

$textExtensions = @('.py', '.bat', '.ps1', '.spec', '.md', '.txt', '.json')
$credentialFieldPattern = '(?:api[_-]?key|access[_-]?token|auth[_-]?token|client[_-]?secret|pass' + 'word)'
$secretPatterns = [ordered]@{
    private_key = '(?i)-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----'
    aws_access_key = '\bAKIA[0-9A-Z]{16}\b'
    github_token = '\bgh[pousr]_[A-Za-z0-9_]{20,}\b'
    openai_key = '\bsk-[A-Za-z0-9_-]{20,}\b'
    google_key_signature = '\bAIza[0-9A-Za-z_-]{30,}\b'
    credential_url = 'https?://[^\s/:]+:[^\s/@]+@'
    literal_secret_assignment = '(?i)' + $credentialFieldPattern + '\s*[:=]\s*["''][^"'']{8,}["'']'
}

$potentialSecretFiles = New-Object System.Collections.Generic.HashSet[string]
foreach ($file in $candidateFiles) {
    if ($textExtensions -notcontains $file.Extension.ToLowerInvariant()) {
        continue
    }

    $content = [System.IO.File]::ReadAllText($file.FullName)
    foreach ($pattern in $secretPatterns.Values) {
        if ([System.Text.RegularExpressions.Regex]::IsMatch($content, $pattern)) {
            $relative = $file.FullName.Substring($sourceRoot.Length + 1).Replace('\', '/')
            [void]$potentialSecretFiles.Add($relative)
            break
        }
    }
}

if ($potentialSecretFiles.Count -gt 0) {
    $safeFileList = @($potentialSecretFiles | Sort-Object) -join ', '
    throw "Potential secret material found. Values were not printed. Review these files: $safeFileList"
}

[void](New-Item -ItemType Directory -Path $destinationRoot -Force)
$manifestFiles = New-Object System.Collections.Generic.List[object]

foreach ($file in $candidateFiles) {
    $relativeWindows = $file.FullName.Substring($sourceRoot.Length + 1)
    $relativePortable = $relativeWindows.Replace('\', '/')
    $targetPath = Join-Path $destinationRoot $relativeWindows
    $targetDirectory = Split-Path -Parent $targetPath
    [void](New-Item -ItemType Directory -Path $targetDirectory -Force)
    $sourceHash = (Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
    if (Test-Path -LiteralPath $targetPath) {
        $targetHash = (Get-FileHash -LiteralPath $targetPath -Algorithm SHA256).Hash.ToLowerInvariant()
        if ($sourceHash -ne $targetHash) {
            throw "Existing partial-snapshot file differs from source: $relativePortable"
        }
    }
    else {
        Copy-Item -LiteralPath $file.FullName -Destination $targetPath
        $targetHash = (Get-FileHash -LiteralPath $targetPath -Algorithm SHA256).Hash.ToLowerInvariant()
    }

    if ($sourceHash -ne $targetHash) {
        throw "Hash mismatch after copy: $relativePortable"
    }

    $manifestFiles.Add([ordered]@{
        relative_path = $relativePortable
        bytes = $file.Length
        sha256 = $sourceHash
    })
}

$manifestFiles = @($manifestFiles | Sort-Object relative_path)
$aggregateLines = @($manifestFiles | ForEach-Object { "$($_.relative_path)`t$($_.sha256)" })
$aggregateBytes = [System.Text.Encoding]::UTF8.GetBytes(($aggregateLines -join "`n"))
$sha256 = [System.Security.Cryptography.SHA256]::Create()
try {
    $aggregateHashBytes = $sha256.ComputeHash($aggregateBytes)
}
finally {
    $sha256.Dispose()
}
$aggregateHash = ([System.BitConverter]::ToString($aggregateHashBytes)).Replace('-', '').ToLowerInvariant()
[long]$totalBytes = 0
foreach ($manifestEntry in $manifestFiles) {
    $totalBytes += [long]$manifestEntry['bytes']
}

$manifest = [ordered]@{
    schema_version = '1.0'
    snapshot_id = 'herogenerator-9.2.9-source-2026-08-09'
    created_at_utc = [DateTime]::UtcNow.ToString('o')
    generator_version = $version
    source_label = 'external local HeroGenerator candidate; absolute path intentionally omitted'
    classification = 'SOURCE_ONLY_CANDIDATE_WITH_RUNTIME_TEMPLATES'
    publication_status = 'NOT_APPROVED_FOR_PUBLICATION'
    file_count = $manifestFiles.Count
    total_bytes = $totalBytes
    aggregate_sha256 = $aggregateHash
    aggregate_algorithm = 'sha256(relative_path + TAB + file_sha256, entries in manifest files-array order, LF joined, no trailing LF)'
    secret_scan = [ordered]@{
        result = 'NO_HIGH_CONFIDENCE_FINDINGS'
        values_printed = $false
        text_files_scanned = @($candidateFiles | Where-Object { $textExtensions -contains $_.Extension.ToLowerInvariant() }).Count
    }
    exclusions = @(
        'runtime dependencies and Python caches',
        'input artwork and private source data',
        'live config, project config, and product data',
        'approval state and snapshots',
        'debug, smoke, preview, release, and generated outputs',
        'render caches and run logs'
    )
    files = $manifestFiles
}

$manifestPath = Join-Path $destinationRoot 'SOURCE_SNAPSHOT_MANIFEST.json'
$manifestJson = $manifest | ConvertTo-Json -Depth 8
$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
[System.IO.File]::WriteAllText($manifestPath, $manifestJson + "`n", $utf8NoBom)

[pscustomobject]@{
    Destination = $destinationRoot
    Version = $version
    Files = $manifestFiles.Count
    Bytes = $totalBytes
    AggregateSHA256 = $aggregateHash
    SecretScan = 'NO_HIGH_CONFIDENCE_FINDINGS'
} | Format-List
