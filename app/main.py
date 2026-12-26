from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from .prediction import InvalidInput, estimate, parameters

app = FastAPI(title="House Price Prediction API")


@app.exception_handler(RequestValidationError)
async def invalid_body(request, exc):
    return JSONResponse({"detail": "Expected a JSON object"}, status_code=422)


@app.get("/")
async def root():
    try:
        parameters()
    except RuntimeError:
        raise HTTPException(503, "Model unavailable") from None
    return {"message": "House Price Prediction API running"}


@app.post("/predict")
async def predict(features: dict):
    try:
        return {"predicted_price": estimate(features)}
    except InvalidInput as exc:
        raise HTTPException(422, str(exc)) from None
    except RuntimeError:
        raise HTTPException(503, "Model unavailable") from None
    except Exception:
        raise HTTPException(500, "Prediction failed") from None
