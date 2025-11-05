# Gemini Image Processor for Google Cloud Run

This application processes images using Google's Gemini AI and is designed to run on Google Cloud Run.

## Features

- **Image Upload**: Accept image uploads via HTTP POST
- **AI Processing**: Use Gemini 2.5 Flash Image model for image manipulation
- **Custom Prompts**: Support custom prompts for image processing
- **Base64 Response**: Return processed images as base64-encoded data
- **Health Checks**: Built-in health check endpoint for Cloud Run

## API Endpoints

### `GET /`
Returns API documentation and available endpoints.

### `GET /health`
Health check endpoint for Cloud Run monitoring.

### `POST /process-image`
Process an image with Gemini AI.

**Request Format**: `multipart/form-data`
- `image` (file): Image file to process
- `prompt` (text, optional): Custom prompt for image processing (default: "Change the expression to an angry one.")

**Response Format**: JSON
```json
{
  "success": true,
  "prompt": "Your prompt here",
  "text_response": "AI generated text response",
  "generated_image": "base64_encoded_image_data"
}
```

## Local Development

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up environment variables:
```bash
# Create .env file with your Google API credentials
GOOGLE_API_KEY=your_api_key_here
```

3. Run locally:
```bash
python test.py
```

## Google Cloud Run Deployment

### Prerequisites
- Google Cloud Project with billing enabled
- Google Cloud SDK installed and configured
- Container Registry API enabled
- Cloud Run API enabled
- Gemini API access configured

### Deployment Steps

1. **Set up authentication**:
```bash
gcloud auth login
gcloud config set project YOUR_PROJECT_ID
```

2. **Build and deploy using Cloud Build**:
```bash
gcloud builds submit --config cloudbuild.yaml
```

3. **Or deploy manually**:
```bash
# Build container
docker build -t gcr.io/YOUR_PROJECT_ID/gemini-image-processor .

# Push to Container Registry
docker push gcr.io/YOUR_PROJECT_ID/gemini-image-processor

# Deploy to Cloud Run
gcloud run deploy gemini-image-processor \
  --image gcr.io/YOUR_PROJECT_ID/gemini-image-processor \
  --region us-central1 \
  --platform managed \
  --allow-unauthenticated \
  --memory 2Gi \
  --cpu 2 \
  --max-instances 10
```

### Environment Variables

Set the following environment variables in Cloud Run:
- `GOOGLE_API_KEY`: Your Google Gemini API key

### Testing the Deployed Service

```bash
# Test with curl
curl -X POST YOUR_CLOUD_RUN_URL/process-image \
  -F "image=@your_image.jpg" \
  -F "prompt=Make this image look futuristic"
```

## Security Notes

- The service runs as a non-root user
- API keys should be set as environment variables, not hardcoded
- Consider adding authentication for production use
- The service allows unauthenticated access by default

## Resource Requirements

- **Memory**: 2GB (recommended for image processing)
- **CPU**: 2 vCPU (for faster processing)
- **Max Instances**: 10 (adjust based on expected load)

## Troubleshooting

1. **Authentication Issues**: Ensure GOOGLE_API_KEY is properly set
2. **Memory Issues**: Increase memory allocation in Cloud Run
3. **Timeout Issues**: Large images may require longer processing time
4. **Rate Limits**: Monitor Gemini API usage and quotas
