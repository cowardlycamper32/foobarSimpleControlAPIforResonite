import fastapi
import uvicorn
import pynput
from pynput.keyboard import Key
import winrt._winrt_windows_media_playback as Playback


app = fastapi.FastAPI()
API_VER = "0.1.0"
keyboard = pynput.keyboard.Controller()




@app.get("/api")
async def root():
    return {
        "APIVersion": API_VER,
        "fastAPIVersion": fastapi.__version__
    }


@app.post("/api/action/{actionID}")
async def action(actionID: int):
    match actionID:
        case 0:
            keyboard.press(key=Key.media_play_pause)
            keyboard.release(key=Key.media_play_pause)
        case 1:
            keyboard.press(key=Key.media_next)
            keyboard.release(key=Key.media_next)
        case 2:
            keyboard.press(key=Key.media_previous)
            keyboard.release(key=Key.media_previous)
        case _:
            return {
                "status": 404,
                "message": "Action not found"
            }

@app.get("/api/action")
async def action():
    return {}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)