[CmdletBinding()]
param(
    [switch]$DeleteVerifiedDuplicates
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$ActiveRootExpected = 'C:\Users\anna-\Desktop\Все картины\фото банк'
$OldRootExpected = 'C:\Users\anna-\Downloads\Картины интерьерные (2)'
$RepositoryRoot = Split-Path -Parent $PSScriptRoot
$PredeleteManifest = Join-Path $PSScriptRoot 'old_photobank_duplicate_cleanup_manifest_v1_predelete.json'
$FinalManifest = Join-Path $PSScriptRoot 'old_photobank_duplicate_cleanup_manifest_v1.json'

function Resolve-ExactDirectory {
    param(
        [Parameter(Mandatory = $true)][string]$Path,
        [Parameter(Mandatory = $true)][string]$Expected
    )

    $resolved = (Resolve-Path -LiteralPath $Path -ErrorAction Stop).ProviderPath.TrimEnd('\')
    $expectedFull = [System.IO.Path]::GetFullPath($Expected).TrimEnd('\')
    if (-not [string]::Equals($resolved, $expectedFull, [System.StringComparison]::OrdinalIgnoreCase)) {
        throw "ROOT_PATH_MISMATCH"
    }
    $item = Get-Item -LiteralPath $resolved -Force -ErrorAction Stop
    if (-not $item.PSIsContainer) {
        throw "ROOT_NOT_DIRECTORY"
    }
    return $resolved
}

function Assert-ChildPath {
    param(
        [Parameter(Mandatory = $true)][string]$Path,
        [Parameter(Mandatory = $true)][string]$Root
    )

    $full = [System.IO.Path]::GetFullPath($Path)
    $prefix = $Root.TrimEnd('\') + '\'
    if (-not $full.StartsWith($prefix, [System.StringComparison]::OrdinalIgnoreCase)) {
        throw "TARGET_OUTSIDE_OLD_ROOT"
    }
    return $full
}

function Get-Sha256 {
    param([Parameter(Mandatory = $true)][string]$Path)
    return (Get-FileHash -LiteralPath $Path -Algorithm SHA256 -ErrorAction Stop).Hash.ToLowerInvariant()
}

function Write-JsonManifest {
    param(
        [Parameter(Mandatory = $true)][object]$Value,
        [Parameter(Mandatory = $true)][string]$Path
    )
    $Value | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $Path -Encoding utf8
}

$activeRoot = Resolve-ExactDirectory -Path $ActiveRootExpected -Expected $ActiveRootExpected
$oldRoot = Resolve-ExactDirectory -Path $OldRootExpected -Expected $OldRootExpected
if ($oldRoot.StartsWith($activeRoot + '\', [System.StringComparison]::OrdinalIgnoreCase) -or
    $activeRoot.StartsWith($oldRoot + '\', [System.StringComparison]::OrdinalIgnoreCase)) {
    throw "ROOTS_MUST_NOT_BE_NESTED"
}

$activeFiles = @(Get-ChildItem -LiteralPath $activeRoot -Recurse -File -Force -ErrorAction Stop)
$oldFiles = @(Get-ChildItem -LiteralPath $oldRoot -Recurse -File -Force -ErrorAction Stop)
$activeByRelativePath = @{}
foreach ($file in $activeFiles) {
    $relative = [System.IO.Path]::GetRelativePath($activeRoot, $file.FullName)
    if ($activeByRelativePath.ContainsKey($relative)) {
        throw "ACTIVE_RELATIVE_PATH_COLLISION"
    }
    $activeByRelativePath[$relative] = $file
}

$activeHashCache = @{}
$verified = [System.Collections.Generic.List[object]]::new()
$samePathDifferentLength = 0
$oldOnly = 0
$hashMismatch = 0
$hashErrors = [System.Collections.Generic.List[object]]::new()
$candidateIndex = 0

foreach ($oldFile in $oldFiles) {
    $relative = [System.IO.Path]::GetRelativePath($oldRoot, $oldFile.FullName)
    if (-not $activeByRelativePath.ContainsKey($relative)) {
        $oldOnly += 1
        continue
    }
    $activeFile = $activeByRelativePath[$relative]
    if ($activeFile.Length -ne $oldFile.Length) {
        $samePathDifferentLength += 1
        continue
    }

    $candidateIndex += 1
    if (($candidateIndex % 250) -eq 0) {
        Write-Progress -Activity 'SHA-256 duplicate verification' -Status "$candidateIndex same-path candidates checked"
    }
    if (($candidateIndex % 1000) -eq 0) {
        Write-Output "HASH_PROGRESS:$candidateIndex"
    }
    try {
        if ($activeHashCache.ContainsKey($relative)) {
            $activeHash = $activeHashCache[$relative]
        } else {
            $activeHash = Get-Sha256 -Path $activeFile.FullName
            $activeHashCache[$relative] = $activeHash
        }
        $oldHash = Get-Sha256 -Path $oldFile.FullName
    } catch {
        $hashErrors.Add([ordered]@{
            relative_path = $relative.Replace('\', '/')
            error = 'SHA256_READ_FAILED'
        })
        continue
    }

    if ($activeHash -ne $oldHash) {
        $hashMismatch += 1
        continue
    }

    $verified.Add([ordered]@{
        relative_path = $relative.Replace('\', '/')
        bytes = [int64]$oldFile.Length
        sha256 = $oldHash
    })
}
Write-Progress -Activity 'SHA-256 duplicate verification' -Completed

$verifiedBytes = [int64]0
foreach ($record in $verified) {
    $verifiedBytes += [int64]$record['bytes']
}
$baseManifest = [ordered]@{
    schema = 'hmos.old-photobank-duplicate-cleanup.v1'
    created_at_utc = [DateTime]::UtcNow.ToString('o')
    active_root = '<USERPROFILE>/Desktop/Все картины/фото банк'
    old_root = '<USERPROFILE>/Downloads/Картины интерьерные (2)'
    comparison = 'SAME_RELATIVE_PATH_PLUS_LENGTH_PLUS_SHA256'
    safety = [ordered]@{
        active_root_never_deleted = $true
        different_length_never_deleted = $true
        different_hash_never_deleted = $true
        old_only_never_deleted = $true
        failed_hash_never_deleted = $true
    }
    audit = [ordered]@{
        active_file_count = $activeFiles.Count
        old_file_count_before = $oldFiles.Count
        verified_duplicate_count = $verified.Count
        verified_duplicate_bytes = $verifiedBytes
        same_path_different_length_count = $samePathDifferentLength
        same_size_hash_mismatch_count = $hashMismatch
        old_only_count = $oldOnly
        hash_error_count = $hashErrors.Count
    }
    verified_duplicates = $verified
    hash_errors = $hashErrors
}

$predelete = [ordered]@{}
foreach ($entry in $baseManifest.GetEnumerator()) {
    $predelete[$entry.Key] = $entry.Value
}
$predelete.status = if ($DeleteVerifiedDuplicates) { 'VERIFIED_READY_TO_DELETE' } else { 'AUDIT_ONLY' }
Write-JsonManifest -Value $predelete -Path $PredeleteManifest

if (-not $DeleteVerifiedDuplicates) {
    Write-Output ($predelete | ConvertTo-Json -Depth 4 -Compress)
    exit 0
}

$deletedCount = 0
$deletedBytes = [int64]0
$deleteFailures = [System.Collections.Generic.List[object]]::new()
foreach ($record in $verified) {
    $relativeNative = $record.relative_path.Replace('/', '\')
    $activePath = Assert-ChildPath -Path (Join-Path $activeRoot $relativeNative) -Root $activeRoot
    $targetPath = Assert-ChildPath -Path (Join-Path $oldRoot $relativeNative) -Root $oldRoot
    try {
        $activeNow = Get-Item -LiteralPath $activePath -Force -ErrorAction Stop
        $targetNow = Get-Item -LiteralPath $targetPath -Force -ErrorAction Stop
        if ($activeNow.PSIsContainer -or $targetNow.PSIsContainer -or
            $activeNow.Length -ne $record.bytes -or $targetNow.Length -ne $record.bytes -or
            (Get-Sha256 -Path $activePath) -ne $record.sha256 -or
            (Get-Sha256 -Path $targetPath) -ne $record.sha256) {
            throw "REVERIFICATION_FAILED"
        }
        Remove-Item -LiteralPath $targetPath -Force -ErrorAction Stop
        $deletedCount += 1
        $deletedBytes += [int64]$record.bytes
    } catch {
        $deleteFailures.Add([ordered]@{
            relative_path = $record.relative_path
            error = 'DELETE_OR_REVERIFICATION_FAILED'
        })
    }
}

$emptyDirectoriesRemoved = 0
$oldDirectories = @(Get-ChildItem -LiteralPath $oldRoot -Recurse -Directory -Force -ErrorAction Stop |
    Sort-Object { $_.FullName.Length } -Descending)
foreach ($directory in $oldDirectories) {
    $directoryPath = Assert-ChildPath -Path $directory.FullName -Root $oldRoot
    if (@(Get-ChildItem -LiteralPath $directoryPath -Force -ErrorAction Stop).Count -eq 0) {
        Remove-Item -LiteralPath $directoryPath -Force -ErrorAction Stop
        $emptyDirectoriesRemoved += 1
    }
}

$remainingFiles = @(Get-ChildItem -LiteralPath $oldRoot -Recurse -File -Force -ErrorAction Stop)
$remainingBytes = [int64](($remainingFiles | Measure-Object -Property Length -Sum).Sum)
$final = [ordered]@{}
foreach ($entry in $baseManifest.GetEnumerator()) {
    $final[$entry.Key] = $entry.Value
}
$final.status = if ($deleteFailures.Count -eq 0) { 'COMPLETED' } else { 'COMPLETED_WITH_SKIPPED_FAILURES' }
$final.completed_at_utc = [DateTime]::UtcNow.ToString('o')
$final.result = [ordered]@{
    deleted_duplicate_count = $deletedCount
    deleted_duplicate_bytes = $deletedBytes
    delete_failure_count = $deleteFailures.Count
    empty_directories_removed = $emptyDirectoriesRemoved
    old_file_count_after = $remainingFiles.Count
    old_bytes_after = $remainingBytes
}
$final.delete_failures = $deleteFailures
Write-JsonManifest -Value $final -Path $FinalManifest
$summaryOutput = [ordered]@{
    schema = $final.schema
    status = $final.status
    audit = $final.audit
    result = $final.result
}
Write-Output ($summaryOutput | ConvertTo-Json -Depth 4 -Compress)
