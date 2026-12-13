cd 'D:\New folder (2)\Nsct test\frontend'
& 'C:\Program Files\nodejs\npx' tsc -b 2>&1 | Out-File -FilePath 'ts_output.txt' -Encoding UTF8
Write-Output "TypeScript check complete"