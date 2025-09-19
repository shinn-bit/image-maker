@echo off

REM キャラクター生成API（controlnet_env）
start "" cmd /k "conda activate controlnet_env && cd /d ""C:\Users\1107s\OneDrive\デスクトップ\python\image_maker"" && python character_api.py"

REM ポーズ変形API（ipadapter）
start "" cmd /k "conda activate ipadapter && cd /d ""C:\Users\1107s\OneDrive\デスクトップ\python\image_maker"" && python pose_variation_api.py"

REM 統合UI（どちらかの環境でOK。ここではcontrolnet_env）
start "" cmd /k "conda activate controlnet_env && cd /d ""C:\Users\1107s\OneDrive\デスクトップ\python\image_maker"" && python integrated_ui.py"