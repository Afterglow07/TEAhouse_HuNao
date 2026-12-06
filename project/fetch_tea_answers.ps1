$ErrorActionPreference = 'Stop'
if (-not $env:ZHIHU_ACCESS_SECRET) { throw 'Missing ZHIHU_ACCESS_SECRET' }
$directory = Join-Path $PSScriptRoot 'data/tea_research'
$states = @(
    [pscustomobject]@{ Question='54779319'; Offset=50; Complete=$false; Error=$null },
    [pscustomobject]@{ Question='274578101'; Offset=50; Complete=$false; Error=$null },
    [pscustomobject]@{ Question='25362257'; Offset=50; Complete=$false; Error=$null }
)
foreach ($state in $states) {
    $pages = Get-ChildItem -LiteralPath $directory -Filter ('question-' + $state.Question + '-offset-*.json') |
        Sort-Object { [int](($_.BaseName -split '-')[3]) } -Descending
    foreach ($page in $pages) {
        $saved = Get-Content -Raw -Encoding utf8 -LiteralPath $page.FullName | ConvertFrom-Json
        if ($saved.Code -eq 0) {
            $state.Complete = $saved.Data.Paging.IsEnd -eq $true
            $state.Offset = $saved.Data.Paging.NextOffset
            break
        }
    }
}
$calls = 0
while ($calls -lt 80 -and @($states | Where-Object { -not $_.Complete -and -not $_.Error }).Count -gt 0) {
    foreach ($state in $states) {
        if ($state.Complete -or $state.Error -or $calls -ge 80) { continue }
        Start-Sleep -Seconds 3
        $headers = @{
            Authorization = 'Bearer ' + $env:ZHIHU_ACCESS_SECRET
            'X-Request-Timestamp' = [DateTimeOffset]::UtcNow.ToUnixTimeSeconds().ToString()
        }
        $url = 'https://developer.zhihu.com/api/v1/content/question_answers?QuestionUrl=' +
            [uri]::EscapeDataString('https://www.zhihu.com/question/' + $state.Question) +
            '&Limit=50&Offset=' + $state.Offset
        try {
            $response = Invoke-RestMethod -Uri $url -Headers $headers -TimeoutSec 30
            $calls++
            $file = 'question-{0}-offset-{1}.json' -f $state.Question, $state.Offset
            $response | ConvertTo-Json -Depth 40 | Set-Content -Encoding utf8 -LiteralPath (Join-Path $directory $file)
            if ($response.Code -ne 0) {
                $state.Error = 'API code ' + $response.Code
                Write-Output ($state.Question + ' ' + $state.Error)
                continue
            }
            Write-Output ('question={0} offset={1} items={2} end={3}' -f $state.Question, $state.Offset, @($response.Data.Items).Count, $response.Data.Paging.IsEnd)
            if ($response.Data.Paging.IsEnd -eq $true) {
                $state.Complete = $true
            } elseif ($null -eq $response.Data.Paging.NextOffset -or [string]$response.Data.Paging.NextOffset -eq [string]$state.Offset) {
                $state.Error = 'Missing or unchanged NextOffset'
            } else {
                $state.Offset = $response.Data.Paging.NextOffset
            }
        } catch {
            $state.Error = $_.Exception.GetType().Name
            Write-Output ($state.Question + ' request failed')
        } finally { $headers.Clear() }
        $states | ConvertTo-Json -Depth 5 | Set-Content -Encoding utf8 -LiteralPath (Join-Path $directory 'question-pagination-status.json')
    }
}
