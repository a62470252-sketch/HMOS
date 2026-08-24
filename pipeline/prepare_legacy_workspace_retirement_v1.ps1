param(
    [Parameter(Mandatory = $true)]
    [string]$OldRoot,

    [Parameter(Mandatory = $true)]
    [string]$ActiveRoot,

    [Parameter(Mandatory = $true)]
    [string]$RepositoryRoot,

    [Parameter(Mandatory = $true)]
    [string]$RetainedRawRoot,

    [Parameter(Mandatory = $true)]
    [string]$PreservationRoot
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$ExpectedSourceFiles = 17232
$ExpectedSourceBytes = [int64]4291689750
$ExpectedDuplicateFiles = 13015
$ExpectedDuplicateBytes = [int64]3272207633
$ExpectedUniqueFiles = 4217
$ExpectedUniqueBytes = [int64]1019482117

function Resolve-ExistingDirectory {
    param([string]$Path)

    $resolved = (Resolve-Path -LiteralPath $Path -ErrorAction Stop).Path
    if (-not (Test-Path -LiteralPath $resolved -PathType Container)) {
        throw "Expected directory: $Path"
    }
    return [System.IO.Path]::GetFullPath($resolved).TrimEnd("\")
}

function Get-RelativePathChecked {
    param(
        [string]$Root,
        [string]$Path
    )

    $rootPrefix = $Root.TrimEnd("\") + "\"
    $fullPath = [System.IO.Path]::GetFullPath($Path)
    if (-not $fullPath.StartsWith($rootPrefix, [System.StringComparison]::OrdinalIgnoreCase)) {
        throw "Path escaped root: $Path"
    }
    return $fullPath.Substring($rootPrefix.Length)
}

function Test-IsGitMetadataPath {
    param(
        [string]$Root,
        [string]$Path
    )

    $relative = Get-RelativePathChecked -Root $Root -Path $Path
    return $relative -match "(^|\\)\.git(\\|$)"
}

function Get-Sha256 {
    param([string]$Path)

    return (Get-FileHash -Algorithm SHA256 -LiteralPath $Path).Hash.ToLowerInvariant()
}

function Write-JsonLine {
    param(
        [System.IO.StreamWriter]$Writer,
        [object]$Value
    )

    $Writer.WriteLine(($Value | ConvertTo-Json -Compress -Depth 8))
}

$old = Resolve-ExistingDirectory -Path $OldRoot
$active = Resolve-ExistingDirectory -Path $ActiveRoot
$repository = Resolve-ExistingDirectory -Path $RepositoryRoot
$retainedRaw = Resolve-ExistingDirectory -Path $RetainedRawRoot
$preservation = [System.IO.Path]::GetFullPath($PreservationRoot).TrimEnd("\")

$roots = @($old, $active, $repository, $retainedRaw, $preservation)
if (($roots | Sort-Object -Unique).Count -ne $roots.Count) {
    throw "All roots must be distinct."
}

$retainedRawPrefix = $retainedRaw + "\"
if (-not $preservation.StartsWith($retainedRawPrefix, [System.StringComparison]::OrdinalIgnoreCase)) {
    throw "PreservationRoot must be contained in RetainedRawRoot."
}
if (Test-Path -LiteralPath $preservation) {
    throw "PreservationRoot already exists: $preservation"
}

$targetRootRecords = @(
    [pscustomobject]@{ Alias = "ACTIVE_STABILIZATION"; Root = $active },
    [pscustomobject]@{ Alias = "HMOS_REPOSITORY"; Root = $repository },
    [pscustomobject]@{ Alias = "RETAINED_RAW_WORKSPACE"; Root = $retainedRaw }
)

# The comparison index is frozen before the preservation directory is created,
# so copied files cannot classify later old files as pre-existing duplicates.
$targetFiles = New-Object System.Collections.Generic.List[object]
foreach ($record in $targetRootRecords) {
    $files = Get-ChildItem -LiteralPath $record.Root -Recurse -File -Force -ErrorAction Stop
    foreach ($file in $files) {
        if (Test-IsGitMetadataPath -Root $record.Root -Path $file.FullName) {
            continue
        }
        $targetFiles.Add(
            [pscustomobject]@{
                Alias = $record.Alias
                Root = $record.Root
                File = $file
            }
        )
    }
}

$targetFiles = @($targetFiles | Sort-Object { $_.File.FullName })
$targetBySize = @{}
foreach ($record in $targetFiles) {
    $key = [string]$record.File.Length
    if (-not $targetBySize.ContainsKey($key)) {
        $targetBySize[$key] = New-Object System.Collections.Generic.List[object]
    }
    $targetBySize[$key].Add($record)
}

$oldFiles = @(
    Get-ChildItem -LiteralPath $old -Recurse -File -Force -ErrorAction Stop |
        Where-Object { -not (Test-IsGitMetadataPath -Root $old -Path $_.FullName) } |
        Sort-Object FullName
)
$oldBytes = [int64](($oldFiles | Measure-Object -Property Length -Sum).Sum)
if ($oldFiles.Count -ne $ExpectedSourceFiles -or $oldBytes -ne $ExpectedSourceBytes) {
    throw "Old non-Git inventory changed before preservation."
}

New-Item -ItemType Directory -Path $preservation -ErrorAction Stop | Out-Null
$uniqueRoot = Join-Path $preservation "unique_non_git"
New-Item -ItemType Directory -Path $uniqueRoot -ErrorAction Stop | Out-Null

$uniqueManifestPath = Join-Path $preservation "unique_files_v1.jsonl"
$duplicateManifestPath = Join-Path $preservation "duplicate_files_v1.jsonl"
$bundlePath = Join-Path $preservation "legacy_workspace_local_branches_v1.bundle"
$bundleHeadsPath = Join-Path $preservation "legacy_workspace_bundle_heads_v1.txt"
$summaryPath = Join-Path $preservation "preservation_summary_v1.json"

$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
$uniqueWriter = New-Object System.IO.StreamWriter($uniqueManifestPath, $false, $utf8NoBom)
$duplicateWriter = New-Object System.IO.StreamWriter($duplicateManifestPath, $false, $utf8NoBom)
$hashCache = @{}

function Get-CachedSha256 {
    param([string]$Path)

    if ($hashCache.ContainsKey($Path)) {
        return $hashCache[$Path]
    }
    $hash = Get-Sha256 -Path $Path
    $hashCache[$Path] = $hash
    return $hash
}

$duplicateFiles = 0
$duplicateBytes = [int64]0
$uniqueFiles = 0
$uniqueBytes = [int64]0

try {
    foreach ($file in $oldFiles) {
        $relativePath = Get-RelativePathChecked -Root $old -Path $file.FullName
        $sourceHash = Get-CachedSha256 -Path $file.FullName
        $match = $null
        $matchCount = 0
        $sizeKey = [string]$file.Length

        if ($targetBySize.ContainsKey($sizeKey)) {
            foreach ($candidate in $targetBySize[$sizeKey]) {
                $candidateHash = Get-CachedSha256 -Path $candidate.File.FullName
                if ($candidateHash -eq $sourceHash) {
                    $matchCount += 1
                    if ($null -eq $match) {
                        $match = $candidate
                    }
                }
            }
        }

        if ($null -ne $match) {
            $duplicateFiles += 1
            $duplicateBytes += $file.Length
            Write-JsonLine -Writer $duplicateWriter -Value ([ordered]@{
                relative_path = $relativePath.Replace("\", "/")
                bytes = [int64]$file.Length
                sha256 = $sourceHash
                exact_copy_count = $matchCount
                retained_match_root = $match.Alias
                retained_match_relative_path = (
                    Get-RelativePathChecked -Root $match.Root -Path $match.File.FullName
                ).Replace("\", "/")
            })
            continue
        }

        $destination = Join-Path $uniqueRoot $relativePath
        $destinationParent = Split-Path -Parent $destination
        if (-not (Test-Path -LiteralPath $destinationParent)) {
            New-Item -ItemType Directory -Path $destinationParent -Force | Out-Null
        }
        if (Test-Path -LiteralPath $destination) {
            throw "Unexpected destination collision: $destination"
        }
        Copy-Item -LiteralPath $file.FullName -Destination $destination -ErrorAction Stop
        $copied = Get-Item -LiteralPath $destination -ErrorAction Stop
        $copiedHash = Get-Sha256 -Path $destination
        if ($copied.Length -ne $file.Length -or $copiedHash -ne $sourceHash) {
            throw "Copied file verification failed: $relativePath"
        }

        $uniqueFiles += 1
        $uniqueBytes += $file.Length
        Write-JsonLine -Writer $uniqueWriter -Value ([ordered]@{
            original_relative_path = $relativePath.Replace("\", "/")
            preserved_relative_path = ("unique_non_git/" + $relativePath.Replace("\", "/"))
            bytes = [int64]$file.Length
            sha256 = $sourceHash
        })
    }
}
finally {
    $uniqueWriter.Dispose()
    $duplicateWriter.Dispose()
}

if (
    $duplicateFiles -ne $ExpectedDuplicateFiles -or
    $duplicateBytes -ne $ExpectedDuplicateBytes -or
    $uniqueFiles -ne $ExpectedUniqueFiles -or
    $uniqueBytes -ne $ExpectedUniqueBytes
) {
    throw "Preservation classification does not match the approved read-only audit."
}

$oldSafe = $old.Replace("\", "/")
& git -c "safe.directory=$oldSafe" -C $old bundle create $bundlePath --branches
if ($LASTEXITCODE -ne 0) {
    throw "git bundle create failed."
}
& git -c "safe.directory=$oldSafe" -C $old bundle verify $bundlePath | Out-Null
if ($LASTEXITCODE -ne 0) {
    throw "git bundle verify failed."
}
$bundleHeads = @(& git bundle list-heads $bundlePath)
if ($LASTEXITCODE -ne 0 -or $bundleHeads.Count -lt 3) {
    throw "git bundle heads verification failed."
}
[System.IO.File]::WriteAllLines($bundleHeadsPath, $bundleHeads, $utf8NoBom)

$requiredHeads = @(
    "676868b0c3d23b1df78e91ca9f92c8ec26ac6c8b",
    "adb101876c0ad5ff6fb8908f3576c0bf43202537",
    "c46620a8a2e09c4e3092ce829f127e608eccf2c7"
)
foreach ($requiredHead in $requiredHeads) {
    if (-not ($bundleHeads | Where-Object { $_.StartsWith($requiredHead) })) {
        throw "Required branch head missing from bundle: $requiredHead"
    }
}

$summary = [ordered]@{
    schema = "hmos.legacy-workspace-preservation.v1"
    status = "PRESERVED_VERIFIED_NO_DELETION"
    recorded_on = "2026-08-25"
    source_root_alias = "OLD_UNDERSCORE_WORKSPACE"
    preservation_root_alias = "RETAINED_RAW_WORKSPACE/2026-08-25/legacy_workspace_retirement_preservation_v1"
    source = [ordered]@{
        non_git_files = $oldFiles.Count
        non_git_bytes = $oldBytes
    }
    unique_copy = [ordered]@{
        files = $uniqueFiles
        bytes = $uniqueBytes
        manifest = "unique_files_v1.jsonl"
        manifest_sha256 = Get-Sha256 -Path $uniqueManifestPath
    }
    duplicate_inventory = [ordered]@{
        files = $duplicateFiles
        bytes = $duplicateBytes
        manifest = "duplicate_files_v1.jsonl"
        manifest_sha256 = Get-Sha256 -Path $duplicateManifestPath
    }
    git_bundle = [ordered]@{
        file = "legacy_workspace_local_branches_v1.bundle"
        bytes = (Get-Item -LiteralPath $bundlePath).Length
        sha256 = Get-Sha256 -Path $bundlePath
        heads_file = "legacy_workspace_bundle_heads_v1.txt"
        heads_file_sha256 = Get-Sha256 -Path $bundleHeadsPath
        verified = $true
        required_heads = $requiredHeads
    }
    actions = [ordered]@{
        old_files_modified = $false
        old_files_moved = $false
        old_files_deleted = $false
        duplicate_files_deleted = $false
        onedrive_deletion_started = $false
        network_activity = $false
        git_push = $false
    }
}

[System.IO.File]::WriteAllText(
    $summaryPath,
    (($summary | ConvertTo-Json -Depth 8) + [Environment]::NewLine),
    $utf8NoBom
)

Write-Output "status=PRESERVED_VERIFIED_NO_DELETION"
Write-Output ("preservation_root=" + $preservation)
Write-Output ("unique_files=" + $uniqueFiles)
Write-Output ("unique_bytes=" + $uniqueBytes)
Write-Output ("duplicate_files_manifested=" + $duplicateFiles)
Write-Output ("duplicate_bytes_manifested=" + $duplicateBytes)
Write-Output ("bundle_bytes=" + (Get-Item -LiteralPath $bundlePath).Length)
Write-Output "old_files_deleted=0"
