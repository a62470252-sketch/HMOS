[CmdletBinding()]
param()

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$RootSpecs = @(
    [ordered]@{ path = 'C:\Users\anna-\AppData\Local\Temp'; alias = '<USERPROFILE>/AppData/Local/Temp' },
    [ordered]@{ path = 'C:\Users\anna-\.codex\.tmp'; alias = '<USERPROFILE>/.codex/.tmp' },
    [ordered]@{ path = 'C:\Users\anna-\.codex\.sandbox-bin'; alias = '<USERPROFILE>/.codex/.sandbox-bin' }
)
$ManifestPath = Join-Path $PSScriptRoot 'temporary_storage_cleanup_20260824_v1.json'

function Resolve-ExactDirectory {
    param([string]$Path, [string]$Expected)
    $resolved = (Resolve-Path -LiteralPath $Path -ErrorAction Stop).ProviderPath.TrimEnd('\')
    $expectedFull = [System.IO.Path]::GetFullPath($Expected).TrimEnd('\')
    if (-not [string]::Equals($resolved, $expectedFull, [System.StringComparison]::OrdinalIgnoreCase)) {
        throw 'ROOT_PATH_MISMATCH'
    }
    if (-not (Get-Item -LiteralPath $resolved -Force -ErrorAction Stop).PSIsContainer) {
        throw 'ROOT_NOT_DIRECTORY'
    }
    return $resolved
}

function Assert-ChildPath {
    param([string]$Path, [string]$Root)
    $full = [System.IO.Path]::GetFullPath($Path)
    $prefix = $Root.TrimEnd('\') + '\'
    if (-not $full.StartsWith($prefix, [System.StringComparison]::OrdinalIgnoreCase)) {
        throw 'TARGET_OUTSIDE_APPROVED_ROOT'
    }
    return $full
}

function Get-FileBytes {
    param([object[]]$Files)
    $total = [int64]0
    foreach ($file in $Files) {
        $total += [int64]$file.Length
    }
    return $total
}

$results = [System.Collections.Generic.List[object]]::new()
foreach ($spec in $RootSpecs) {
    $root = Resolve-ExactDirectory -Path $spec.path -Expected $spec.path
    $filesBefore = @(Get-ChildItem -LiteralPath $root -Recurse -File -Force -ErrorAction SilentlyContinue)
    $bytesBefore = Get-FileBytes -Files $filesBefore
    $deletedFiles = 0
    $deletedBytes = [int64]0
    $failedFiles = 0
    $skippedReparseFiles = 0

    foreach ($file in $filesBefore) {
        $target = Assert-ChildPath -Path $file.FullName -Root $root
        if (($file.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0) {
            $skippedReparseFiles += 1
            continue
        }
        try {
            $current = Get-Item -LiteralPath $target -Force -ErrorAction Stop
            $length = [int64]$current.Length
            Remove-Item -LiteralPath $target -Force -ErrorAction Stop
            $deletedFiles += 1
            $deletedBytes += $length
        } catch {
            $failedFiles += 1
        }
    }

    $removedDirectories = 0
    $skippedReparseDirectories = 0
    $directories = @(Get-ChildItem -LiteralPath $root -Recurse -Directory -Force -ErrorAction SilentlyContinue |
        Sort-Object { $_.FullName.Length } -Descending)
    foreach ($directory in $directories) {
        $target = Assert-ChildPath -Path $directory.FullName -Root $root
        if (($directory.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0) {
            $skippedReparseDirectories += 1
            continue
        }
        try {
            if (@(Get-ChildItem -LiteralPath $target -Force -ErrorAction Stop).Count -eq 0) {
                Remove-Item -LiteralPath $target -Force -ErrorAction Stop
                $removedDirectories += 1
            }
        } catch {
            # Locked, racing, and non-empty directories remain in place.
        }
    }

    $filesAfter = @(Get-ChildItem -LiteralPath $root -Recurse -File -Force -ErrorAction SilentlyContinue)
    $bytesAfter = Get-FileBytes -Files $filesAfter
    $results.Add([ordered]@{
        root = $spec.alias
        files_before = $filesBefore.Count
        bytes_before = $bytesBefore
        deleted_files = $deletedFiles
        deleted_bytes = $deletedBytes
        failed_or_locked_files = $failedFiles
        skipped_reparse_files = $skippedReparseFiles
        removed_empty_directories = $removedDirectories
        skipped_reparse_directories = $skippedReparseDirectories
        files_after = $filesAfter.Count
        bytes_after = $bytesAfter
    })
}

$deletedFilesTotal = 0
$deletedBytesTotal = [int64]0
$failedFilesTotal = 0
foreach ($result in $results) {
    $deletedFilesTotal += [int]$result.deleted_files
    $deletedBytesTotal += [int64]$result.deleted_bytes
    $failedFilesTotal += [int]$result.failed_or_locked_files
}

$manifest = [ordered]@{
    schema = 'hmos.temporary-storage-cleanup.20260824.v1'
    completed_at_utc = [DateTime]::UtcNow.ToString('o')
    status = 'COMPLETED_WITH_LOCKED_OR_REPARSE_ITEMS_SKIPPED'
    authority = 'DIRECT_USER_AUTHORIZATION_2026_08_24'
    continuation_after_interrupted_reporting_attempt = $true
    safety = [ordered]@{
        exact_roots_only = $true
        root_directories_preserved = $true
        reparse_points_skipped = $true
        failed_or_locked_files_preserved = $true
        project_files_untouched = $true
        codex_sessions_and_archived_sessions_untouched = $true
    }
    result = [ordered]@{
        deleted_files = $deletedFilesTotal
        deleted_bytes = $deletedBytesTotal
        failed_or_locked_files = $failedFilesTotal
        roots = $results
    }
}
$manifest | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $ManifestPath -Encoding utf8

$summary = [ordered]@{
    status = $manifest.status
    deleted_files = $deletedFilesTotal
    deleted_bytes = $deletedBytesTotal
    failed_or_locked_files = $failedFilesTotal
}
Write-Output ($summary | ConvertTo-Json -Compress)
