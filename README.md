# Ames house price regression

Two independent interfaces share [one local predictor](app/prediction.py). Streamlit does not send HTTP requests. Docker packages the API alone. No hosted deployment is verified.

## Run locally

Use Python 3.12 from the repository root. Run each server in a separate terminal if you want both.

```sh
python -m pip install -r requirements.txt
python -m unittest test_api test_ui
python -m uvicorn app.main:app --port 8000
```

Use http://localhost:8000/docs to POST to /predict. For the UI run `python -m streamlit run streamlit_app.py`. For an API-only container run `docker build -t ames-api .` then `docker run --rm -p 127.0.0.1:8000:8000 ames-api`. CI exercises the Streamlit widgets and checks valid and invalid HTTP requests against the built API image.

## Example request

```json
{"LotArea":9500,"OverallQual":6,"YearBuilt":1972}
```

Expected predicted_price is 164588.15 USD. All three fields are required. Use whole numeric values within [training ranges](app/linear.json). Optional fields default to training medians. Id is fixed at 733. Invalid requests return 422 and unavailable parameters return 503. GET / checks parameter availability.

## Evidence and limits

Run `python export_model.py` to regenerate the JSON using the processed complete cases and an 80/20 split with seed 42. The refit matched the legacy estimator within $0.000001 on all 1,121 complete rows with the original Id supplied. The old pickle and notebook are historical and unnecessary at runtime.

Full-feature R² was 0.7982 on 225 held-out rows. This score includes Id and does not measure performance with median-filled inputs. Complete-case selection, linear treatment of category codes, independent field defaults and historical prices limit interpretation. A future retrain should exclude identifiers and evaluate partial inputs separately.
