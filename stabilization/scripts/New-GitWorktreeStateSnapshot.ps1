[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$Worktree,

    [Parameter(Mandatory = $true)]
    [string]$MainRepository,

    [Parameter(Mandatory = $true)]
    [string]$Destination
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$expectedBranch = 'codex/holstory-production-pipeline-20260809'
$expectedHead = '11f3ef880acc17b7384bc145e240f3d1e8423bab'
$expectedModified = 9
$expectedUntracked = 75

$worktreeRoot = (Resolve-Path -LiteralPath $Worktree).Path
$mainRepositoryRoot = (Resolve-Path -LiteralPath $MainRepository).Path

if ([System.IO.Path]::IsPathRooted($Destination)) {
    $destinationRoot = [System.IO.Path]::GetFullPath($Destination)
}
else {
    $destinationRoot = [System.IO.Path]::GetFullPath((Join-Path (Get-Location).Path $Destination))
}

if (Test-Path -LiteralPath $destinationRoot) {
    throw 'Destination already exists. Refusing to overwrite a previous worktree snapshot.'
}

$gitArguments = @(
    '-c', "safe.directory=$mainRepositoryRoot",
    '-c', "safe.directory=$worktreeRoot",
    '-C', $worktreeRoot
)

$head = (& git @gitArguments 'rev-parse' 'HEAD').Trim()
if ($LASTEXITCODE -ne 0 -or $head -ne $expectedHead) {
    throw "Unexpected worktree HEAD. Expected $expectedHead; found $head."
}

$branch = (& git @gitArguments 'branch' '--show-current').Trim()
if ($LASTEXITCODE -ne 0 -or $branch -ne $expectedBranch) {
    throw "Unexpected worktree branch. Expected $expectedBranch; found $branch."
}

$statusLines = @(& git @gitArguments 'status' '--porcelain=v1' '--untracked-files=all')
if ($LASTEXITCODE -ne 0) {
    throw 'Unable to read worktree status.'
}

$stateEntries = New-Object System.Collections.Generic.List[object]
foreach ($line in $statusLines) {
    if ($line.Length -lt 4) {
        throw 'Unexpected short status record.'
    }

    $status = $line.Substring(0, 2)
    $relativePath = $line.Substring(3)
    if ($relativePath.StartsWith('"') -or $relativePath.Contains(' -> ')) {
        throw "Quoted or renamed path requires manual review: $relativePath"
    }
    if ($status -notin @(' M', '??')) {
        throw "Unsafe status found ($status) for $relativePath. Snapshot procedure only accepts unstaged modifications and untracked files."
    }

    $sourcePath = Join-Path $worktreeRoot $relativePath
    if (-not (Test-Path -LiteralPath $sourcePath -PathType Leaf)) {
        throw "Changed path is not a regular file: $relativePath"
    }

    $stateEntries.Add([ordered]@{
        git_status = $status
        relative_path = $relativePath.Replace('\', '/')
        source_path = $sourcePath
    })
}

$modifiedCount = @($stateEntries | Where-Object { $_['git_status'] -eq ' M' }).Count
$untrackedCount = @($stateEntries | Where-Object { $_['git_status'] -eq '??' }).Count
if ($modifiedCount -ne $expectedModified -or $untrackedCount -ne $expectedUntracked) {
    throw "Audited worktree state changed. Expected $expectedModified modified and $expectedUntracked untracked; found $modifiedCount and $untrackedCount."
}

$textExtensions = @('.md', '.json', '.py', '.mjs', '.svg', '.txt', '.ps1', '.bat')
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
foreach ($entry in $stateEntries) {
    $extension = [System.IO.Path]::GetExtension([string]$entry['relative_path']).ToLowerInvariant()
    if ($textExtensions -notcontains $extension) {
        continue
    }

    $content = [System.IO.File]::ReadAllText([string]$entry['source_path'])
    foreach ($pattern in $secretPatterns.Values) {
        if ([System.Text.RegularExpressions.Regex]::IsMatch($content, $pattern)) {
            [void]$potentialSecretFiles.Add([string]$entry['relative_path'])
            break
        }
    }
}

if ($potentialSecretFiles.Count -gt 0) {
    $safeFileList = @($potentialSecretFiles | Sort-Object) -join ', '
    throw "Potential secret material found. Values were not printed. Review these files: $safeFileList"
}

[void](New-Item -ItemType Directory -Path $destinationRoot -Force)
$filesRoot = Join-Path $destinationRoot 'files'
[void](New-Item -ItemType Directory -Path $filesRoot -Force)
$manifestFiles = New-Object System.Collections.Generic.List[object]

foreach ($entry in @($stateEntries | Sort-Object { $_['relative_path'] })) {
    $relativePortable = [string]$entry['relative_path']
    $componentPrefix = 'development/engineering/holstory-production-pipeline/'
    if ($relativePortable.StartsWith($componentPrefix, [System.StringComparison]::Ordinal)) {
        $storagePortable = 'component/' + $relativePortable.Substring($componentPrefix.Length)
    }
    else {
        $storagePortable = 'repository-root/' + $relativePortable
    }
    $storageWindows = $storagePortable.Replace('/', '\')
    $sourcePath = [string]$entry['source_path']
    $targetPath = Join-Path $filesRoot $storageWindows
    $targetDirectory = Split-Path -Parent $targetPath
    [void](New-Item -ItemType Directory -Path $targetDirectory -Force)
    Copy-Item -LiteralPath $sourcePath -Destination $targetPath

    $sourceHash = (Get-FileHash -LiteralPath $sourcePath -Algorithm SHA256).Hash.ToLowerInvariant()
    $targetHash = (Get-FileHash -LiteralPath $targetPath -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($sourceHash -ne $targetHash) {
        throw "Hash mismatch after copy: $relativePortable"
    }

    $baseBlob = $null
    if ($entry['git_status'] -eq ' M') {
        $baseBlob = (& git @gitArguments 'rev-parse' "HEAD:$relativePortable").Trim()
        if ($LASTEXITCODE -ne 0) {
            throw "Unable to resolve base blob for $relativePortable"
        }
    }

    $fileInfo = Get-Item -LiteralPath $sourcePath
    $manifestFiles.Add([ordered]@{
        git_status = [string]$entry['git_status']
        relative_path = $relativePortable
        storage_path = 'files/' + $storagePortable
        bytes = $fileInfo.Length
        sha256 = $sourceHash
        base_blob_oid = $baseBlob
    })
}

$manifestFiles = @($manifestFiles | Sort-Object { $_['relative_path'] })
$aggregateLines = @($manifestFiles | ForEach-Object { "$($_['git_status'])`t$($_['relative_path'])`t$($_['sha256'])" })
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
    snapshot_id = 'archived-chat-profile-pipeline-worktree-2026-08-09'
    created_at_utc = [DateTime]::UtcNow.ToString('o')
    source_label = 'archived Codex task worktree; absolute path intentionally omitted'
    repository = 'a62470252-sketch/HMOS'
    branch = $branch
    head = $head
    classification = 'UNCOMMITTED_WORKTREE_STATE_RESCUE'
    publication_status = 'NOT_APPROVED_FOR_PUBLICATION'
    modified_count = $modifiedCount
    untracked_count = $untrackedCount
    file_count = $manifestFiles.Count
    total_bytes = $totalBytes
    aggregate_sha256 = $aggregateHash
    aggregate_algorithm = 'sha256(git_status + TAB + relative_path + TAB + file_sha256, entries in manifest files-array order, LF joined, no trailing LF)'
    secret_scan = [ordered]@{
        result = 'NO_HIGH_CONFIDENCE_FINDINGS'
        values_printed = $false
        text_files_scanned = @($stateEntries | Where-Object { $textExtensions -contains [System.IO.Path]::GetExtension([string]$_['relative_path']).ToLowerInvariant() }).Count
    }
    files = $manifestFiles
}

$manifestPath = Join-Path $destinationRoot 'WORKTREE_STATE_MANIFEST.json'
$manifestJson = $manifest | ConvertTo-Json -Depth 8
$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
[System.IO.File]::WriteAllText($manifestPath, $manifestJson + "`n", $utf8NoBom)

[pscustomobject]@{
    Destination = $destinationRoot
    Branch = $branch
    Head = $head
    Modified = $modifiedCount
    Untracked = $untrackedCount
    Files = $manifestFiles.Count
    Bytes = $totalBytes
    AggregateSHA256 = $aggregateHash
    SecretScan = 'NO_HIGH_CONFIDENCE_FINDINGS'
} | Format-List
