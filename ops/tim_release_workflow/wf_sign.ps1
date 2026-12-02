# Workflow stage 2 helper (WINDOWS): stage one candidate + request + receipt, trigger GuvFX_TimBatchSigner,
# retrieve the signature + audit. Value-blind. Rejects stale output by clearing the single-slot out first.
param([string]$ReleaseId, [string]$ExpectedManifestDigest)
$ErrorActionPreference='Stop'
function Emit($k,$v){ Write-Output ("WFSIGN|{0}={1}" -f $k,$v) }
$batch='C:\ProgramData\GuvFX\TIM\batch'; $stage='C:\Users\administrator\activation_stage\wf'
$tn='GuvFX_TimBatchSigner'; $outPath="$batch\out\release.signature.json"; $auditPath="$batch\audit\audit.log.jsonl"
# serialize: clear single-slot inputs + output so no stale output is ever mistaken for this run
Get-ChildItem -LiteralPath "$batch\staging" -Force -ErrorAction SilentlyContinue | Remove-Item -Recurse -Force
Remove-Item -LiteralPath "$batch\request.fields.json","$batch\validation.receipt.json",$outPath -Force -ErrorAction SilentlyContinue
Expand-Archive -LiteralPath "$stage\candidate.zip" -DestinationPath "$batch\staging" -Force
Copy-Item -LiteralPath "$stage\request.fields.json" -Destination "$batch\request.fields.json" -Force
Copy-Item -LiteralPath "$stage\validation.receipt.json" -Destination "$batch\validation.receipt.json" -Force
Emit 'candidate_present' (Test-Path "$batch\staging\$ReleaseId\manifest.json")
Start-ScheduledTask -TaskName $tn
$deadline=(Get-Date).AddSeconds(90); $state=''
do { Start-Sleep -Seconds 2; $state=(Get-ScheduledTask -TaskName $tn).State } while ($state -eq 'Running' -and (Get-Date) -lt $deadline)
Start-Sleep -Seconds 2
$info=Get-ScheduledTaskInfo -TaskName $tn
Emit 'last_task_result' $info.LastTaskResult
Emit 'out_present' (Test-Path -LiteralPath $outPath)
if (Test-Path -LiteralPath $auditPath) { Emit 'audit_last' ((Get-Content -LiteralPath $auditPath | Where-Object { $_.Trim() } | Select-Object -Last 1)) }
if (Test-Path -LiteralPath $outPath) {
  $sig=Get-Content -Raw -LiteralPath $outPath | ConvertFrom-Json
  Emit 'sig_release_id' $sig.release_id
  Emit 'sig_manifest_digest' $sig.manifest_digest
  Emit 'sig_matches_expected' ($sig.manifest_digest -eq $ExpectedManifestDigest -and $sig.release_id -eq $ReleaseId)
  Emit 'out_sha256' ((Get-FileHash -Algorithm SHA256 -LiteralPath $outPath).Hash.ToLower())
}
Write-Output 'WFSIGN_DONE'
