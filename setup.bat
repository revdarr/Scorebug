@echo off
echo Installing CFB ScoreBug dependencies...
pip install -r requirements.txt

echo.
echo Dependencies installed! You can now run the application with:
echo python main.py
echo.
echo Or build an executable with:
echo pyinstaller --onefile --windowed --name "CFB_ScoreBug" main.py
echo.
pause