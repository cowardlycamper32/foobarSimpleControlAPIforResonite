import fastapi
import uvicorn
import pynput
from pynput.keyboard import Key
import requests
import winrt._winrt_windows_media_playback as Playback


app = fastapi.FastAPI()
API_VER = "0.1.0"
keyboard = pynput.keyboard.Controller()
foobarURL = "http://127.0.0.1:8880/api/"

def getCurrentlyPlayingPlaylist():
    url = f"{foobarURL}playlists"
    response = requests.get(url)
    for playlist in response.json()["playlists"]:
        if playlist["isCurrent"]:
            return playlist

    return None
def getSongsInPlaylist(playlistID = getCurrentlyPlayingPlaylist()["id"]):
    numberOfSongsInPlaylist = requests.get(f"{foobarURL}playlists/{playlistID}").json()["itemCount"]
    PlaylistDataurl = f"{foobarURL}playlists/{playlistID}/items/0:{numberOfSongsInPlaylist}?columns=%title%,%artist%,%length%"
    playlistData = requests.get(PlaylistDataurl)
    return playlistData.json()

def getCurrentPlayingSong(playlistData = getSongsInPlaylist()):
    url = f"{foobarURL}player"
    response = requests.get(url)
    playingSong = response.json()["player"]["activeItem"]["index"]
    songData = playlistData["playlistItems"]["items"][playingSong]
    acData = {
        "title": songData["columns"][0],
        "artist": "Unknown" if songData["columns"][1] == "?" else songData["columns"][1],
    }
    return acData


def playerNextSong():
    url = f"{foobarURL}player/next"
    response = requests.post(url)
    if response.status_code != 200:
        return 0
    return None

def playerPreviousSong():
    url = f"{foobarURL}player/previous"
    response = requests.post(url)
    if response.status_code != 200:
        return 0
    return None

def playerPausePlay():
    url = f"{foobarURL}player/pause/toggle"
    response = requests.post(url)
    if response.status_code != 200:
        return 0
    return None

def getPlayerStatus():
    url = f"{foobarURL}player"
    response = requests.get(url)
    return response.json()["player"]


@app.get("/api")
async def root():
    return f"v{API_VER} running fastapi v{fastapi.__version__} using foobar200 v{getPlayerStatus()["info"]["version"]} and Beefweb API v{getPlayerStatus()['info']["pluginVersion"]}"

@app.post("/api/action/{actionID}")
async def action(actionID: int):
    match actionID:
        case 0:
            playerPausePlay()
        case 1:
            playerNextSong()
        case 2:
            playerPreviousSong()
        case _:
            return 404
    return 200


@app.get("/api/player")
async def get_player():
    return getPlayerStatus()

@app.get("/api/playingSong")
async def playingSong():
    return f"{getCurrentPlayingSong()[f"title"]} - {getCurrentPlayingSong()["artist"]}"

@app.get("/api/songDuration")
async def songDuration():
    return getSongsInPlaylist()["duration"]

@app.get("/api/playerStatus")
async def playerStatus():
    print(getPlayerStatus())
    return getPlayerStatus()["playbackState"]

@app.get("/api/player/position")
async def getPlayerPos():
    return getPlayerStatus()["activeItem"]["position"]

@app.get("/api/player/playMode")
async def playerMode():
    val = getPlayerStatus()["options"]
    playlistMode = val[0]["enumNames"][val[0]["value"]]
    return playlistMode

@app.post("/api/player/playMode/{mode}")
async def playerMode(mode: str):
    match mode:
        case "unshuffle":
            body = {
                "by": "%title%",
                "desc": True,
                "random": False
            }
        case "shuffle":
            body = {
                "by": "%title%",
                "desc": True,
                "random": True
            }

if __name__ == "__main__":
    #getPlayerStatus()
    uvicorn.run(app, host="0.0.0.0", port=8000)