this is the python backend( fastAPI ) with swager docs.

First install the neccessary dependencies 
1. Python version 3.13.3
2. Install python virtual Environment using [ `python -m venv venvname` ]
3. Then install dependencies - `pip install -r requirements.txt`
4. After installing dependencies run the project - `uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload`

If you want to test the backend use the swagger UI 

` http://localhost:8000/docs `

modify the .env files to connect with the backend (if you want to connect mongodb cluster change the url or use as it is in the local)

