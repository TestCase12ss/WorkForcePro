@echo off
setlocal
cd /d "%~dp0"
where python >nul 2>&1 || (echo Python is required.& exit /b 1)
python -m venv venv
call venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
python -c "from Database.db_initializer import initialize_database; initialize_database()"
echo Setup completed. Run run.bat to start WorkForce Pro.
