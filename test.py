import os
import base64
from flask import Flask, request, jsonify
from google import genai
from google.genai import types
from PIL import Image
from io import BytesIO
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Initialize Gemini client
client = genai.Client()

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint for Cloud Run"""
    return jsonify({"status": "healthy"}), 200

@app.route('/process-image', methods=['POST'])
def process_image():
    """Process image with Gemini AI"""
    try:
        # Check if image file is present
        if 'image' not in request.files:
            return jsonify({"error": "No image file provided"}), 400
        
        file = request.files['image']
        if file.filename == '':
            return jsonify({"error": "No image file selected"}), 400
        
        # Get custom prompt or use default
        prompt = request.form.get('prompt', "Change the expression to an angry one.")
        
        # Read and process the image
        image_data = file.read()
        image = Image.open(BytesIO(image_data))
        
        # Generate content with Gemini
        response = client.models.generate_content(
            model="gemini-2.5-flash-image",
            contents=[prompt, image],
        )
        
        result = {
            "success": True,
            "prompt": prompt,
            "text_response": None,
            "generated_image": None
        }
        
        # Process response parts
        for part in response.candidates[0].content.parts:
            if part.text is not None:
                result["text_response"] = part.text
                logger.info(f"Generated text: {part.text}")
            elif part.inline_data is not None:
                # Convert generated image to base64
                generated_image = Image.open(BytesIO(part.inline_data.data))
                buffer = BytesIO()
                generated_image.save(buffer, format='PNG')
                img_base64 = base64.b64encode(buffer.getvalue()).decode()
                result["generated_image"] = img_base64
                logger.info("Generated image processed")
        
        return jsonify(result), 200
        
    except Exception as e:
        logger.error(f"Error processing image: {str(e)}")
        return jsonify({"error": f"Failed to process image: {str(e)}"}), 500

@app.route('/', methods=['GET'])
def root():
    """Root endpoint with API documentation"""
    return jsonify({
        "service": "Gemini Image Processor",
        "endpoints": {
            "/health": "GET - Health check",
            "/process-image": "POST - Process image with Gemini AI (multipart/form-data with 'image' file and optional 'prompt' text)"
        }
    }), 200

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8080))
    app.run(host='0.0.0.0', port=port, debug=False)
