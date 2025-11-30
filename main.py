from fastapi import FastAPI, HTTPException
from schemas import ExtractionRequest, ExtractionResponse
from extractor import extract_bill_data
import uvicorn
import os

app = FastAPI(title="Bill Extraction API")

@app.post("/extract-bill-data", response_model=ExtractionResponse)
async def extract_bill_data_endpoint(request: ExtractionRequest):
    try:
        response = extract_bill_data(request.document)
        if not response.is_success:
            # Depending on requirements, we might want to return 400 or 500, 
            # but the schema has is_success field, so 200 OK with is_success=False is also a pattern.
            # However, usually API failures should be 500 or 4xx. 
            # The prompt says "If Status code 200 and following valid schema, then true".
            # So let's return the response object even if is_success is False.
            pass
        return response
    except Exception as e:
        # If something crashes completely
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
