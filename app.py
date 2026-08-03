from processing.processor import get_guide

from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import Request
from typing import Optional

import cv2
import numpy as np
import base64


app = FastAPI()

templates = Jinja2Templates(directory="templates")

app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse(
        "index.html",
        {"request": request}
    )

@app.post("/process")
async def process(

    image: UploadFile = File(...),

    num_drills: int = Form(...),
    num_colors: int = Form(...),
    rm_background: Optional[bool] = Form(False),
    pixelated_background: Optional[bool] = Form(False),
    add_gridlines: Optional[bool] = Form(False)
):

    print(f"Received image: {image.filename}, num_drills: {num_drills}, num_colors: {num_colors}, rm_background: {rm_background}, pixelated_background: {pixelated_background}, add_gridlines: {add_gridlines}")
    contents = await image.read()

    image_np = np.frombuffer(contents, np.uint8)

    image = cv2.imdecode(image_np, cv2.IMREAD_COLOR)
    if image is None:
        return JSONResponse(
            {"error": "Invalid image."},
            status_code=400
        )
    try:
        output_image, instructions = get_guide(
            image,
            num_drills,
            num_colors,
            rm_background,
            pixelated_background,
            add_gridlines,
        )
    except Exception as e:
        import traceback
        traceback.print_exc()
        return JSONResponse(
            {"error": str(e)},
            status_code=500
        )

    _, buffer = cv2.imencode(".png", output_image)


    return JSONResponse({
        "image": base64.b64encode(buffer).decode("utf-8"),
        "instructions": instructions['instructions'],
        "table": instructions['table']
    })