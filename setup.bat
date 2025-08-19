@echo off
py -m venv venv
call venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
echo Environment ready. Run the app with: venv\Scripts\activate && flask --app app run -p 5000
