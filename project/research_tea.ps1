$ErrorActionPreference = 'Stop'
$secret = $env:ZHIHU_ACCESS_SECRET
if ([string]::IsNullOrWhiteSpace($secret)) { throw 'Missing ZHIHU_ACCESS_SECRET' }
$outputDirectory = Join-Path $PSScriptRoot 'data/tea_research'
New-Item -ItemType Directory -Path $outputDirectory -Force | Out-Null
$queries = @(
    '广州 早茶', '香港 饮茶', '香港 早茶', '澳门 饮茶',
    '广州 香港 早茶 区别', '广式早茶 规矩', '饮茶 叩手礼',
    '早茶 预制菜', '早茶 手工 点心', '早茶 变味',
    '早茶 年轻人', '早茶 老人', '早茶 家庭', '早茶 茶位费',
    '早茶 为什么 早上', '早茶 为什么 全国', '虾饺 起源',
    '凤爪 早茶', '点心 推车', '香港 茶楼 传统', '广州 老茶楼',
    '佛山 早茶', '顺德 早茶', '广府 饮茶 习俗',
    '早茶 记忆', '早茶 涨价', '早茶 衰落', '广州 香港 点心'
)
$index = @()
for ($i = 0; $i -lt $queries.Count; $i++) {
    $query = $queries[$i]
    $headers = @{
        Authorization = 'Bearer ' + $secret
        'X-Request-Timestamp' = [DateTimeOffset]::UtcNow.ToUnixTimeSeconds().ToString()
    }
    $fileName = '{0:D2}.json' -f ($i + 1)
    try {
        $uri = 'https://developer.zhihu.com/api/v1/content/zhihu_search?Count=10&Query=' + [uri]::EscapeDataString($query)
        $response = Invoke-RestMethod -Uri $uri -Headers $headers -TimeoutSec 25
        $response | ConvertTo-Json -Depth 60 | Set-Content -Encoding utf8 -LiteralPath (Join-Path $outputDirectory $fileName)
        $items = @($response.Data.Items)
        $index += [pscustomobject]@{ Query=$query; File=$fileName; Code=$response.Code; Count=$items.Count; HasMore=$response.Data.HasMore }
        Write-Output ('{0}/{1} {2} code={3} items={4}' -f ($i+1), $queries.Count, $query, $response.Code, $items.Count)
    } catch {
        $index += [pscustomobject]@{ Query=$query; File=$fileName; Code='request_failed'; Count=0; HasMore=$null }
        Write-Output ('{0}/{1} {2} request_failed' -f ($i+1), $queries.Count, $query)
    } finally { $headers.Clear() }
    $index | ConvertTo-Json -Depth 5 | Set-Content -Encoding utf8 -LiteralPath (Join-Path $outputDirectory 'index.json')
}
