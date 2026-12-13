from threading import Timer
import webbrowser
import uvicorn

if __name__ == "__main__":
    print("Open http://127.0.0.1:8127   |   Press Ctrl+C to stop.")
    Timer(1.5, lambda: webbrowser.open("http://127.0.0.1:8127")).start()
    uvicorn.run("app:app", host="127.0.0.1", port=8127)
