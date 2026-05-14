param(
    [Parameter(Mandatory = $true)]
    [string]$BasePath,

    [string]$OutputPath
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

function Get-PartNumber {
    param(
        [string]$FilePath,
        [string]$BaseName
    )

    $escaped = [Regex]::Escape($BaseName)

    if ($FilePath -match "^$escaped\.(\d+)$") {
        return [int]$Matches[1]
    }

    return $null
}

$baseFullPath = [System.IO.Path]::GetFullPath($BasePath)

if (-not $OutputPath) {
    $OutputPath = if ($baseFullPath -match "\.[^.]+$") {
        $baseFullPath
    }
    else {
        "$baseFullPath.merged"
    }
}

$parentDir = Split-Path -Path $baseFullPath -Parent
$baseName = Split-Path -Path $baseFullPath -Leaf

$parts = Get-ChildItem -Path $parentDir -File |
    Where-Object { $_.Name -like "$baseName.*" } |
    ForEach-Object {
        $partNumber = Get-PartNumber -FilePath $_.Name -BaseName $baseName
        if ($null -ne $partNumber) {
            [PSCustomObject]@{
                FileInfo   = $_
                PartNumber = $partNumber
            }
        }
    } |
    Sort-Object PartNumber

if (-not $parts) {
    throw "No split parts found for $baseFullPath. Expected files like .1, .2, .3"
}

$expected = 1
foreach ($part in $parts) {
    if ($part.PartNumber -ne $expected) {
        throw "Missing or out-of-order part numbers. Expected .$expected but found .$($part.PartNumber)"
    }
    $expected++
}

$outputDir = Split-Path -Path $OutputPath -Parent
if ($outputDir -and -not (Test-Path -Path $outputDir)) {
    New-Item -ItemType Directory -Path $outputDir | Out-Null
}

$destination = [System.IO.File]::Open($OutputPath, [System.IO.FileMode]::Create)
try {
    foreach ($part in $parts) {
        Write-Host "Merging $($part.FileInfo.Name)"
        $source = [System.IO.File]::OpenRead($part.FileInfo.FullName)
        try {
            $source.CopyTo($destination)
        }
        finally {
            $source.Dispose()
        }
    }
}
finally {
    $destination.Dispose()
}

Write-Host ""
Write-Host "Done: $OutputPath"
Write-Host "Merged parts: $($parts.Count)"
