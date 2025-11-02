# LM Studio Setup Guide

## Quick Setup for DeepSeek Model

### 1. Update `.env` file

Add or update these lines in `backend/.env`:

```env
LM_STUDIO_BASE_URL=http://localhost:1234/v1
LM_STUDIO_MODEL=deepseek/deepseek-r1-0528-qwen3-8b
```

### 2. Start LM Studio

1. Open LM Studio application
2. Navigate to the "Chat" tab or "Local Server" tab
3. Make sure the **deepseek-r1-0528-qwen3-8b** model is loaded
4. Start the local server (usually a toggle button or "Start Server" button)
5. Verify it's running on port 1234

### 3. Verify Connection

Test the connection:
```bash
curl http://localhost:1234/v1/models
```

Or open in browser: `http://localhost:1234/v1/models`

You should see your model listed.

### 4. Model Name Format

LM Studio might use different formats for the model name:
- Full path: `deepseek/deepseek-r1-0528-qwen3-8b`
- Just filename: `deepseek-r1-0528-qwen3-8b`
- Or check LM Studio's API response for exact name

To find the exact model name:
1. In LM Studio, go to "Local Server" tab
2. Check the "Model" dropdown or API response
3. Use the exact name shown there

### 5. Troubleshooting

**Connection Error:**
- Ensure LM Studio is running
- Check port 1234 is correct (default)
- Try: `http://127.0.0.1:1234/v1` instead of `localhost`

**Model Not Found:**
- Verify the model is loaded in LM Studio
- Check the exact model name in LM Studio UI
- Update `LM_STUDIO_MODEL` in `.env` with the exact name

**Model Name Examples:**
```env
# Option 1: With namespace
LM_STUDIO_MODEL=deepseek/deepseek-r1-0528-qwen3-8b

# Option 2: Just the model name
LM_STUDIO_MODEL=deepseek-r1-0528-qwen3-8b

# Option 3: Check LM Studio API for exact format
```

### 6. Restart Backend

After updating `.env`, restart the FastAPI server:
```bash
# Stop the server (Ctrl+C)
# Then restart:
uvicorn app.main:app --reload
```

