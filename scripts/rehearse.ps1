param([double]$TargetSeconds = 330)

$ErrorActionPreference = "Stop"
$root = Split-Path $PSScriptRoot -Parent
$submission = Join-Path $root "submission"
$private = Join-Path $root "private"
New-Item -ItemType Directory -Force -Path $private | Out-Null
Add-Type -AssemblyName System.Speech
$synth = [System.Speech.Synthesis.SpeechSynthesizer]::new()
$synth.SelectVoice("Microsoft Huihui Desktop")
$rows = Get-Content -Raw -Encoding UTF8 (Join-Path $submission "rehearsal-script.json") | ConvertFrom-Json

function Measure-Delivery([int]$Rate) {
    $synth.Rate = $Rate
    $results = for ($i = 0; $i -lt $rows.Count; $i++) {
        $wav = Join-Path $private "rehearsal-$($i + 1).wav"
        $synth.SetOutputToWaveFile($wav)
        $synth.Speak($rows[$i].speech)
        $synth.SetOutputToNull()
        $file = [System.IO.File]::OpenRead($wav)
        $reader = [System.IO.BinaryReader]::new($file)
        try {
            $file.Position = 12
            $byteRate = 0
            $length = 0
            while ($file.Position + 8 -le $file.Length) {
                $kind = [Text.Encoding]::ASCII.GetString($reader.ReadBytes(4))
                $size = $reader.ReadUInt32()
                $next = $file.Position + $size + ($size % 2)
                if ($kind -eq "fmt ") {
                    $file.Position += 8
                    $byteRate = $reader.ReadUInt32()
                }
                if ($kind -eq "data") { $length = $size; break }
                $file.Position = $next
            }
            if (-not $byteRate -or -not $length) { throw "Cannot measure slide audio $i" }
            [pscustomobject]@{Slide=$i+1; Title=$rows[$i].title; Seconds=[Math]::Round($length / $byteRate, 2)}
        }
        finally {
            $reader.Dispose()
            $file.Dispose()
        }
    }
    $speechSeconds = [double]($results | Measure-Object -Property Seconds -Sum).Sum
    $transitions = 3 * ($rows.Count-1)
    return [pscustomobject]@{Rate=$Rate; SpeechSeconds=$speechSeconds; TransitionSeconds=$transitions;
                             TotalSeconds=[Math]::Round($speechSeconds+$transitions,1); Slides=$results}
}

$trial = $null
try {
    foreach ($rate in @(0, -1, -2, -3, 1, 2, 3)) {
        $trial = Measure-Delivery $rate
        if ($trial.TotalSeconds -ge $TargetSeconds - 30 -and $trial.TotalSeconds -le $TargetSeconds + 30) { break }
    }
}
finally {
    $synth.Dispose()
}
$trial | Add-Member -NotePropertyName Method -NotePropertyValue "Independent Windows SAPI Mandarin speech rehearsal; adds three seconds between slides."
$trial | Add-Member -NotePropertyName Timestamp -NotePropertyValue (Get-Date -Format "yyyy-MM-ddTHH:mm:sszzz")
$trial | ConvertTo-Json -Depth 5 | Set-Content -Encoding utf8 -LiteralPath (Join-Path $submission "rehearsal-timing.json")
$trial | Format-List
if ($trial.TotalSeconds -lt $TargetSeconds - 30 -or $trial.TotalSeconds -gt $TargetSeconds + 30) {
    throw "Measured rehearsal did not fit the target interval."
}
