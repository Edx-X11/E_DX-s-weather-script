# Part of E_DX's Weather Script, (c) EDX_X11. Open source under the GNU GPL v3.0: see LICENSE.
# E_DX Weather - sign the app as EDX_X11
# Run once (Sign App.cmd). It:
#  1. Makes a code-signing certificate "EDX_X11" in your Windows certificate store.
#     Its private key is marked non-exportable: it can't be copied off this PC.
#  2. Trusts it for your Windows user (Windows shows a security warning asking you
#     to confirm adding "EDX_X11": choose Yes).
#  3. Signs Create-Shortcut.ps1 with it, and saves EDX_X11.cer (the public part only)
#     so others can choose to trust your signature.
# Run it again after updating the app to re-sign the new files.
$ErrorActionPreference = 'Stop'

$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$subject = 'CN=EDX_X11'
$toSign = @(Join-Path $here 'Create-Shortcut.ps1')

$cert = Get-ChildItem Cert:\CurrentUser\My -CodeSigningCert |
    Where-Object { $_.Subject -eq $subject -and $_.NotAfter -gt (Get-Date).AddDays(30) } |
    Sort-Object NotAfter -Descending | Select-Object -First 1

if (-not $cert) {
    Write-Host 'Creating the EDX_X11 signing certificate...'
    $cert = New-SelfSignedCertificate -Type CodeSigningCert -Subject $subject `
        -CertStoreLocation Cert:\CurrentUser\My -KeyExportPolicy NonExportable `
        -KeyUsage DigitalSignature -KeyAlgorithm RSA -KeyLength 3072 -HashAlgorithm SHA256 `
        -NotAfter (Get-Date).AddYears(5) -FriendlyName 'EDX_X11 code signing'
}

# Trust it for this Windows user only (public part only; no admin rights needed)
$cer = Join-Path $here 'EDX_X11.cer'
Export-Certificate -Cert $cert -FilePath $cer -Type CERT | Out-Null
foreach ($store in @('Root', 'TrustedPublisher')) {
    $path = "Cert:\CurrentUser\$store"
    if (-not (Get-ChildItem $path | Where-Object Thumbprint -eq $cert.Thumbprint)) {
        if ($store -eq 'Root') { Write-Host 'Windows will now ask you to trust "EDX_X11". Choose Yes.' -ForegroundColor Yellow }
        Import-Certificate -FilePath $cer -CertStoreLocation $path | Out-Null
    }
}

foreach ($file in $toSign) {
    $result = $null
    try {
        # A timestamp keeps the signature valid after the certificate expires (needs internet)
        $result = Set-AuthenticodeSignature -LiteralPath $file -Certificate $cert -HashAlgorithm SHA256 `
            -TimestampServer 'http://timestamp.digicert.com'
    } catch {
        Write-Warning "Timestamp server unreachable; signing without a timestamp."
    }
    if (-not $result -or $result.Status -ne 'Valid') {
        $result = Set-AuthenticodeSignature -LiteralPath $file -Certificate $cert -HashAlgorithm SHA256
    }
    $check = Get-AuthenticodeSignature -LiteralPath $file
    if ($check.Status -ne 'Valid') { throw "Signing $file failed: $($check.StatusMessage)" }
    Write-Host ("Signed  {0}  by {1}" -f (Split-Path -Leaf $file), $check.SignerCertificate.Subject) -ForegroundColor Green
}
Write-Host ''
Write-Host "Done. Certificate thumbprint: $($cert.Thumbprint)"
Write-Host 'Create Shortcut.cmd will now only run the signed, unchanged script.'
