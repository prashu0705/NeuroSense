install:
	pip install -e ".[dev,dashboard]"
test:
	pytest
api:
	uvicorn backend.app:app --reload
dashboard:
	streamlit run dashboard/app.py
