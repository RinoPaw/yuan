$ErrorActionPreference='Stop'
$root='D:\yuan-experiments\batch29'
$out=Join-Path $PSScriptRoot 'samples.ndjson'
$until=[DateTimeOffset]::Parse('2026-12-09T06:35:00+08:00')
for($i=0; $i -lt 390 -and [DateTimeOffset]::Now -lt $until; $i++){
 try {
  $files=@(Get-ChildItem -LiteralPath $root -File)
  $outputs=@($files | Where-Object {$_.Extension -in '.bin','.json','.jsonl','.csv','.log','.ndjson'})
  $latest=@($outputs | Sort-Object LastWriteTimeUtc -Descending | Select-Object -First 3 Name,Length,@{n='modified_utc';e={$_.LastWriteTimeUtc.ToString('o')}})
  $p=@(Get-CimInstance Win32_Process -Filter "Name='evolve.exe' OR Name='python.exe' OR Name='python3.exe' OR Name='py.exe'" | Where-Object {$_.ExecutablePath -like "$root\*" -or $_.CommandLine -like "*$root*"} | Select-Object Name,ProcessId)
  $row=@{at=[DateTimeOffset]::Now.ToString('o'); processes=$p; output_count=$outputs.Count; latest=$latest}
 } catch { $row=@{at=[DateTimeOffset]::Now.ToString('o'); error=$_.Exception.Message} }
 Add-Content -LiteralPath $out -Value ($row | ConvertTo-Json -Compress -Depth 5) -Encoding UTF8
 Start-Sleep -Seconds 60
}
