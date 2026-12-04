# set_range_gate_env.ps1 -- GuvFX-TIM ADR-0149 Part 46 / Part 47 (DARK / review-only).
#
# Part-45 deployment state (reconciled): the reviewed #50 bridge CODE is already deployed on
# WIN-RD8VDS93DK7; the range-gate route is currently DISABLED (the tenant env was restored to its
# pristine backup, so the route answers 403 rates_range_pilot_disabled); the tenant watchdog
# GuvFX_TenantBridgeWatchdog_50 is re-enabled and active; :8788 is untouched. Enabling the pilot is
# therefore a GATE RE-ENABLE, NOT a redeploy: this script only flips the three gate env keys below and
# ships no code; the watchdog is left exactly as it is. Enable, do the single authorised read, disable.
#
# Safely ENABLE or DISABLE the #50 native range-gate pilot by editing ONLY the gate's three
# environment keys in the GuvFX_TenantBridge_50 tenant env file:
#     MT5_RATES_RANGE_PILOT_ENABLED
#     MT5_RATES_RANGE_PILOT_EXPECTED_SERVER
#     MT5_RATES_RANGE_PILOT_EXPECTED_LOGIN
# Every other line in the file (the bridge token, base URL, the pinned #50 identity configuration,
# and the watchdog's own variables) is preserved byte-for-byte. A timestamped backup is written
# first; the file is never edited in place without one.
#
# RULE 1 (security.md): this script DOES NOT start, stop, or restart any service. After it edits the
#   file, the operator restarts GuvFX_TenantBridge_50 via Task Scheduler, never Start-Process/nohup:
#       Stop-ScheduledTask  -TaskName 'GuvFX_TenantBridge_50'
#       Start-ScheduledTask -TaskName 'GuvFX_TenantBridge_50'
#
# RULE 9 (security.md): this file is ASCII-only, so it parses identically under any encoding. Before
#   its FIRST execution on the host, validate it WITHOUT executing (builds the AST only):
#       $errs = $null
#       [System.Management.Automation.Language.Parser]::ParseFile(
#           (Resolve-Path .\set_range_gate_env.ps1), [ref]$null, [ref]$errs) | Out-Null
#       if ($errs) { $errs; throw 'parse errors -- do NOT run' }
#
# The #50 login is NEVER written to the repository: -ExpectedLogin is supplied on the host only and
# is written solely into the host env file. The script does not echo it.
#
# Examples (run from the host, after the Part-45 drift gate + apply):
#   .\set_range_gate_env.ps1 -EnvFile C:\path\to\tenant_50.env -Action enable -ExpectedLogin 1234567
#   .\set_range_gate_env.ps1 -EnvFile C:\path\to\tenant_50.env -Action disable

[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [ValidateScript({ Test-Path -LiteralPath $_ -PathType Leaf })]
    [string]$EnvFile,

    [Parameter(Mandatory = $true)]
    [ValidateSet('enable', 'disable')]
    [string]$Action,

    [string]$ExpectedServer = 'IS6Technologies-Live',

    [string]$ExpectedLogin
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$EOL = "`r`n"
$KEY_ENABLED = 'MT5_RATES_RANGE_PILOT_ENABLED'
$KEY_SERVER  = 'MT5_RATES_RANGE_PILOT_EXPECTED_SERVER'
$KEY_LOGIN   = 'MT5_RATES_RANGE_PILOT_EXPECTED_LOGIN'
$gateKeys = @($KEY_ENABLED, $KEY_SERVER, $KEY_LOGIN)

# 1. Timestamped backup (never edit in place without one).
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$backup = '{0}.bak-{1}' -f $EnvFile, $stamp
Copy-Item -LiteralPath $EnvFile -Destination $backup -ErrorAction Stop

# 2. Keep every line EXCEPT the three gate keys (preserves token / base URL / identity / watchdog).
$kept = New-Object System.Collections.Generic.List[string]
foreach ($line in [System.IO.File]::ReadAllLines($EnvFile)) {
    $k = ($line -split '=', 2)[0].Trim()
    if ($gateKeys -notcontains $k) {
        $kept.Add($line)
    }
}

# 3. Build the new gate block.
$block = New-Object System.Collections.Generic.List[string]
if ($Action -eq 'enable') {
    if ([string]::IsNullOrWhiteSpace($ExpectedLogin)) {
        throw 'enable requires -ExpectedLogin (the #50 login; host only, never committed).'
    }
    $block.Add(('{0}=1' -f $KEY_ENABLED))
    $block.Add(('{0}={1}' -f $KEY_SERVER, $ExpectedServer))
    $block.Add(('{0}={1}' -f $KEY_LOGIN, $ExpectedLogin))
}
else {
    # disable: the gate is present but CLOSED; the identity-echo keys are removed so a later enable
    # must re-supply them deliberately. The deployed route returns to 403-disabled and touches no MT5.
    $block.Add(('{0}=0' -f $KEY_ENABLED))
}

# 4. Compose: preserved lines, a single clean blank separator, then the gate block. The leading EOL
#    guarantees the first appended key never glues onto a final line that lacked a trailing newline.
$body = ($kept -join $EOL).TrimEnd("`r", "`n")
$text = $body + $EOL + $EOL + ($block -join $EOL) + $EOL

# 5. Write ASCII, no BOM (matches the host env-file encoding; RULE 9 encoding discipline).
$enc = New-Object System.Text.ASCIIEncoding
[System.IO.File]::WriteAllText($EnvFile, $text, $enc)

Write-Output ('range-gate env {0}: updated {1}' -f $Action, $EnvFile)
Write-Output ('backup: {0}' -f $backup)
Write-Output 'next: restart GuvFX_TenantBridge_50 via Task Scheduler (Stop-ScheduledTask / Start-ScheduledTask).'
