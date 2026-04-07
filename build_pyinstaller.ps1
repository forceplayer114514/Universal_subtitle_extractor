$outdir = "$env:USERPROFILE\Desktop"
$name = "bilibili_ocr"

# Clear previous if exists to prevent weird caching issues
if (Test-Path "$outdir\$name") {
    Write-Host "Cleaning old build in $outdir..."
    Remove-Item "$outdir\$name" -Recurse -Force
}

# Run PyInstaller using the .spec file
Write-Host "Running PyInstaller with optimized .spec file..."
C:\Users\Administrator\AppData\Local\Programs\Python\Python313\Scripts\pyinstaller.exe --noconfirm --distpath $outdir d:\test\bilibili_ocr.spec

# Copy main.exe and whisper dependencies from d:\test\_internal to the new dist _internal
# Note: PyInstaller creates a new _internal in the dist folder. 
# We need to add our custom main.exe and whisper.dll to it.
Write-Host "Merging native Whisper Engine dependencies..."
Copy-Item "d:\test\_internal\*" -Destination "$outdir\$name\_internal" -Recurse -Force

Write-Host "Copying model files..."
if (!(Test-Path "$outdir\$name\whisper\models")) {
    New-Item -ItemType Directory -Force -Path "$outdir\$name\whisper\models"
}
Copy-Item "d:\test\whisper\models\*" -Destination "$outdir\$name\whisper\models" -Recurse -Force

Write-Host "Running aggressive diet on _internal to slim down bundle..."
$internal = "$outdir\$name\_internal"
$dietList = @(
    "*.pdb", "scipy", "matplotlib", "PyQt*", "pyside*", "tornado", "IPython", "jedi"
)
foreach ($item in $dietList) {
    Remove-Item "$internal\$item" -Recurse -Force -ErrorAction SilentlyContinue
}
# Slim down onnxruntime if it contains CUDA/OpenVINO (we rely on DirectML/CPU)
Remove-Item "$internal\onnxruntime\capi\*cuda*.dll" -Force -ErrorAction SilentlyContinue
Remove-Item "$internal\onnxruntime\capi\*openvino*.dll" -Force -ErrorAction SilentlyContinue
Remove-Item "$internal\onnxruntime\capi\*tensorrt*.dll" -Force -ErrorAction SilentlyContinue

Write-Host "Build Complete! Package located at: $outdir\$name"
