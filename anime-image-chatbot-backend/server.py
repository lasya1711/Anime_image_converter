from fastapi import FastAPI, WebSocket, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi_socketio import SocketManager
import httpx  # Async HTTP client
import io
import base64
from PIL import Image

app = FastAPI()
from starlette.middleware.trustedhost import TrustedHostMiddleware

app.add_middleware(TrustedHostMiddleware, allowed_hosts=["*"])
# CORS settings (Allow requests from React frontend)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Allow only your frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ✅ FIX: Explicitly set cors_allowed_origins in SocketManager
socket_manager = SocketManager(app, mount_location="/socket.io/", cors_allowed_origins="*")


# Stable Diffusion API URL
STABLE_DIFFUSION_API = "http://127.0.0.1:7860/sdapi/v1/txt2img"

@app.get("/")
async def root():
    return {"message": "Server is running"}

# WebSocket for real-time chat
@socket_manager.on("connect")
async def connect(sid, environ):
    print(f"Client {sid} connected")

@socket_manager.on("disconnect")
async def disconnect(sid):
    print(f"Client {sid} disconnected")

@socket_manager.on("message")
async def handle_message(sid, data):
    print(f"Received message from {sid}: {data}")
    await socket_manager.emit("message", {"message": f"Bot Response to: {data}"}, room=sid)

# Image modification endpoint (Non-blocking with async HTTP call)
@app.post("/modify-image")
async def modify_image(file: UploadFile = File(...), prompt: str = ""):
    try:
        image = Image.open(io.BytesIO(await file.read()))
        buffered = io.BytesIO()
        image.save(buffered, format="PNG")
        img_str = base64.b64encode(buffered.getvalue()).decode("utf-8")

        payload = {
            "prompt": prompt,
            "init_images": [img_str],
            "steps": 20
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(STABLE_DIFFUSION_API, json=payload)

        if response.status_code != 200:
            print("🔥 API Error:", response.text)
            raise HTTPException(status_code=500, detail="Error processing image")

        result = response.json()
        if "images" not in result or not result["images"]:
            print("🚨 Invalid API Response:", result)
            raise HTTPException(status_code=500, detail="Invalid response from AI API")

        modified_img = base64.b64decode(result["images"][0])
        return JSONResponse(content={"modified_image": base64.b64encode(modified_img).decode("utf-8")})

    except Exception as e:
        print("❌ Exception:", str(e))  # Logs error
        raise HTTPException(status_code=500, detail=str(e))

# @app.post("/modify-image")
# async def modify_image(file: UploadFile = File(...), prompt: str = ""):
#     try:
#         image = Image.open(io.BytesIO(await file.read()))
#         buffered = io.BytesIO()
#         image.save(buffered, format="PNG")
#         img_str = base64.b64encode(buffered.getvalue()).decode("utf-8")

#         payload = {
#             "prompt": prompt,
#             "init_images": [img_str],
#             "steps": 20
#         }

#         async with httpx.AsyncClient() as client:
#             response = await client.post(STABLE_DIFFUSION_API, json=payload)

#         if response.status_code != 200:
#             raise HTTPException(status_code=500, detail="Error processing image")

#         result = response.json()
#         if "images" not in result or not result["images"]:
#             raise HTTPException(status_code=500, detail="Invalid response from AI API")

#         modified_img = base64.b64decode(result["images"][0])
#         return JSONResponse(content={"modified_image": base64.b64encode(modified_img).decode("utf-8")})

#     except Exception as e:
#         # raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
