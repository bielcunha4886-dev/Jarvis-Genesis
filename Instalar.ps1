$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
$root=Join-Path $env:LOCALAPPDATA 'Nexorium\Genesis'
$form=New-Object Windows.Forms.Form
$form.Text='J.A.R.V.I.S. | Genesis - Preparacao';$form.Size=New-Object Drawing.Size(650,330);$form.BackColor=[Drawing.Color]::FromArgb(8,24,32);$form.ForeColor=[Drawing.Color]::Cyan
$label=New-Object Windows.Forms.Label;$label.SetBounds(25,25,580,130);$label.Text='Preparar ambiente local. Python e bibliotecas serao baixados se necessario. Reserve pelo menos 2 GB para o ambiente, alem do modelo de IA.';$form.Controls.Add($label)
$bar=New-Object Windows.Forms.ProgressBar;$bar.SetBounds(25,165,580,20);$form.Controls.Add($bar)
$go=New-Object Windows.Forms.Button;$go.Text='Autorizar e preparar';$go.SetBounds(25,205,250,40);$form.Controls.Add($go)
$cancel=New-Object Windows.Forms.Button;$cancel.Text='Cancelar';$cancel.SetBounds(300,205,150,40);$form.Controls.Add($cancel)
$script:cancelled=$false;$script:process=$null
$cancel.Add_Click({$script:cancelled=$true;if($script:process -and !$script:process.HasExited){$script:process.Kill()};$form.Close()})
function Run-Step($exe,$args,$title){
 if($script:cancelled){throw 'Cancelado'}
 $label.Text=$title;$bar.Style='Marquee';$form.Refresh()
 $script:process=Start-Process -FilePath $exe -ArgumentList $args -PassThru -WindowStyle Hidden
 while(!$script:process.HasExited){[Windows.Forms.Application]::DoEvents();Start-Sleep -Milliseconds 100}
 if($script:process.ExitCode -ne 0){throw "Falha: $title (codigo $($script:process.ExitCode))"}
}
$go.Add_Click({
 $go.Enabled=$false
 try{
  New-Item -ItemType Directory -Force $root | Out-Null
  $py=Join-Path $root 'Python\python.exe';$venv=Join-Path $root 'venv\Scripts\python.exe'
  if(!(Test-Path $py)){
   $installer=Join-Path $root 'python-installer.exe';$label.Text='Baixando Python oficial (3.12.10)...';$form.Refresh()
   $client=New-Object Net.WebClient;$client.DownloadFileTaskAsync('https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe',$installer) | ForEach-Object {$task=$_}
   while(!$task.IsCompleted){[Windows.Forms.Application]::DoEvents();if($script:cancelled){$client.CancelAsync();throw 'Cancelado'};Start-Sleep -Milliseconds 100};$task.GetAwaiter().GetResult();$client.Dispose()
   $sig=Get-AuthenticodeSignature $installer
   if($sig.Status -ne 'Valid' -or $sig.SignerCertificate.Subject -notmatch 'Python Software Foundation'){throw 'Assinatura do instalador invalida.'}
   Run-Step $installer "/quiet InstallAllUsers=0 PrependPath=0 Include_launcher=0 Include_test=0 TargetDir=`"$root\Python`"" 'Instalando Python para este usuario...'
  }
  if(!(Test-Path $venv)){Run-Step $py "-m venv `"$root\venv`"" 'Preparando ambiente isolado...'}
  Run-Step $venv "-m pip install -r `"$PSScriptRoot\requirements-runtime.txt`"" 'Instalando bibliotecas do PyPI...'
  $bar.Style='Continuous';$bar.Value=100;$label.Text='Ambiente preparado. Abrindo J.A.R.V.I.S.'
  Start-Process (Join-Path $root 'venv\Scripts\pythonw.exe') -ArgumentList "`"$PSScriptRoot\app.py`""; $form.Close()
 }catch{$bar.Style='Continuous';$label.Text=$_.Exception.Message;$go.Enabled=$true}
})
[void]$form.ShowDialog()
