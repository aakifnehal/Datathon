# Bill Extraction API

This project implements an API for extracting line item details from bills/invoices using Generative AI (Google Gemini).

## Features
- Accepts a document URL (PDF/Image).
- Downloads and processes the file.
- Uses Gemini 3.0 Pro (via File API) to extract structured data.
- Returns JSON response with page-wise line items and totals.
- Validates output using Pydantic schemas.

## Setup

1.  **Clone the repository** (or use the provided files).
2.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
3.  **Set Environment Variables**:
    Create a `.env` file or set the variable in your shell:
    ```bash
    GOOGLE_API_KEY=your_gemini_api_key_here
    ```
    *Note: The API key is required for the application to function.*

## Running the API

Start the FastAPI server:
```bash
python -m uvicorn main:app --host 0.0.0.0 --port 8000
```
Or with reload for development:
```bash
uvicorn main:app --reload
```

## API Usage

**Endpoint**: `POST /extract-bill-data`

**Request Body**:
```json
{
  "document": "https://example.com/path/to/bill.pdf"
}
```

**Response**:
```json
{
  "is_success": true,
  "token_usage": {
    "total_tokens": 100,
    "input_tokens": 80,
    "output_tokens": 20
  },
  "data": {
    "pagewise_line_items": [
      {
        "page_no": "1",
        "page_type": "Bill Detail",
        "bill_items": [
          {
            "item_name": "Item A",
            "item_amount": 50.0,
            "item_rate": 10.0,
            "item_quantity": 5.0
          }
        ]
      }
    ],
    "total_item_count": 1
  }
}
```

## Testing
A test script `test_api.py` is included to verify the API using a local file server to serve sample documents.
```bash
python test_api.py
```
