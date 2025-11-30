import os
import json
import google.generativeai as genai
from schemas import ExtractionResponse, TokenUsage, ExtractionData, PageLineItems, BillItem
from utils import download_file, cleanup_file
from dotenv import load_dotenv

load_dotenv()

# Configure Gemini
# Assuming the user will provide GOOGLE_API_KEY in environment
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

def extract_bill_data(document_url: str) -> ExtractionResponse:
    file_path = download_file(document_url)
    
    try:
        # Upload file to Gemini
        # The File API is robust for PDFs
        uploaded_file = genai.upload_file(file_path, mime_type="application/pdf")
        
        # Wait for processing if necessary (usually fast for small files)
        # For production, we might want to check state, but for this hackathon task, direct usage is likely fine
        # or we can do a simple loop check if needed.
        
        # Use the latest requested model
        # If gemini-3.0-pro is not available, it might fallback or error, but we follow user request.
        model = genai.GenerativeModel("gemini-3.0-pro") 
        
        prompt = """
        You are an expert data extraction assistant. Your task is to extract line item details from the provided bill/invoice.
        
        Please extract the following information for EACH page:
        1. Page Number
        2. Page Type (Classify as "Bill Detail", "Final Bill", or "Pharmacy")
        3. Bill Items: For each line item, extract:
           - Item Name (Exactly as mentioned)
           - Item Amount (Net amount post discounts)
           - Item Rate (Exactly as mentioned)
           - Item Quantity (Exactly as mentioned)
           
        Also count the total number of items across all pages.
        
        Output the result strictly in the following JSON format:
        {
            "pagewise_line_items": [
                {
                    "page_no": "string",
                    "page_type": "Bill Detail | Final Bill | Pharmacy",
                    "bill_items": [
                        {
                            "item_name": "string",
                            "item_amount": float,
                            "item_rate": float,
                            "item_quantity": float
                        }
                    ]
                }
            ],
            "total_item_count": integer
        }
        
        Ensure you do not double count entries. If a sub-total or total line exists, do NOT include it as a line item unless it's a specific charge.
        The goal is to have the sum of item_amount equal the actual bill total.
        """
        
        response = model.generate_content(
            [uploaded_file, prompt],
            generation_config={"response_mime_type": "application/json"}
        )
        
        # Parse response
        try:
            data_dict = json.loads(response.text)
            # Validate with Pydantic to ensure schema compliance
            extraction_data = ExtractionData(**data_dict)
        except json.JSONDecodeError:
            # Fallback or retry logic could go here
            raise ValueError("Failed to parse LLM response as JSON")
        except Exception as e:
             raise ValueError(f"Schema validation failed: {e}")

        usage = response.usage_metadata
        token_usage = TokenUsage(
            total_tokens=usage.total_token_count,
            input_tokens=usage.prompt_token_count,
            output_tokens=usage.candidates_token_count
        )
        
        return ExtractionResponse(
            is_success=True,
            token_usage=token_usage,
            data=extraction_data
        )

    except Exception as e:
        # In case of failure, we might want to return is_success=False
        # But for now, let's just return a failure response structure or raise
        # The requirements say "If Status code 200 and following valid schema, then true"
        # So we should probably handle errors gracefully in the main API wrapper
        print(f"Error during extraction: {e}")
        return ExtractionResponse(
            is_success=False,
            token_usage=TokenUsage(total_tokens=0, input_tokens=0, output_tokens=0),
            data=ExtractionData(pagewise_line_items=[], total_item_count=0)
        )
    finally:
        cleanup_file(file_path)
        # Optional: Delete file from Gemini to save storage/privacy
        try:
            if 'uploaded_file' in locals():
                uploaded_file.delete()
        except:
            pass
