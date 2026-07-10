import logging
from livekit.agents import function_tool, RunContext
import requests
from langchain_community.tools import DuckDuckGoSearchRun
import httpx
import subprocess
import os
from typing import Optional
from livekit.agents import function_tool, RunContext
import psutil
import urllib.parse
import win32com.client
    
@function_tool()
async def get_weather(
    context: RunContext,
    city: str
) -> str:
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"https://wttr.in/{city}?format=3")

        if response.status_code == 200:
            return response.text.strip()
        else:
            return f"Could not retrieve weather for {city}."
    except Exception as e:
        return f"Error retrieving weather: {str(e)}"
    
@function_tool()
async def search_web(
    context: RunContext,  # type: ignore
    query: str) -> str:
    """
    Search the web using DuckDuckGo.
    """

    try:
        results = DuckDuckGoSearchRun().run(tool_input=query)
        logging.info(f"Search results for '{query}': {results}")
        return results
    except Exception as e:
        logging.error(f"Error searching the web for '{query}': {e}")
        return f"An error occurred while searching the web for '{query}'."
    
@function_tool()
async def open_application(
    context: RunContext,
    app_name: str
) -> str:
    """
    Open an application or folder on the local computer.
    Example apps: chrome, vscode, notepad, spotify
    Example folders: documents, downloads, desktop
    """

    try:
        app_name = app_name.lower()

        # Common app mappings (Windows)
        apps = {
            "chrome": "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
            "vscode": "C:\\Users\\Asus TUF\\AppData\\Local\\Programs\\Microsoft VS Code\\Code.exe",
            "notepad": "notepad.exe",
            "calculator": "calc.exe",
            "word": "C:\\Program Files\\Microsoft Office\\root\\Office16\\WINWORD.EXE",
        }

        folders = {
            "documents": os.path.expanduser("~/Documents"),
            "downloads": os.path.expanduser("~/Downloads"),
            "desktop": os.path.expanduser("~/Desktop"),
        }

        # Open application
        if app_name in apps:
            subprocess.Popen(apps[app_name])
            return f"Opening {app_name}"

        # Open folder
        elif app_name in folders:
            subprocess.Popen(f'explorer "{folders[app_name]}"')
            return f"Opening {app_name} folder"

        else:
            # Try opening directly (for built-in apps)
            subprocess.Popen(app_name)
            return f"Attempting to open {app_name}"

    except Exception as e:
        return f"Failed to open {app_name}: {str(e)}"
    

@function_tool()
async def smart_browser(
    context: RunContext,
    query: str
) -> str:
    """
    Smart browser control.
    - Opens websites
    - Performs Google searches
    - Performs YouTube searches
    - Opens in new tab if Chrome is running
    """

    try:
        chrome_path = r"C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe"

        query_lower = query.lower()

        # -------------------------
        # Detect YouTube search
        # -------------------------
        if "youtube" in query_lower:
            search_term = query_lower.replace("search", "").replace("on youtube", "").replace("youtube", "").strip()
            encoded = urllib.parse.quote(search_term)
            url = f"https://www.youtube.com/results?search_query={encoded}"

        # -------------------------
        # Detect Google search
        # -------------------------
        elif "google" in query_lower or "search" in query_lower:
            search_term = query_lower.replace("search", "").replace("google", "").strip()
            encoded = urllib.parse.quote(search_term)
            url = f"https://www.google.com/search?q={encoded}"

        # -------------------------
        # Direct URL
        # -------------------------
        else:
            if not query.startswith("http"):
                url = "https://" + query
            else:
                url = query

        # -------------------------
        # Check if Chrome is running
        # -------------------------
        chrome_running = any(
            "chrome.exe" in p.name().lower()
            for p in psutil.process_iter()
        )

        if chrome_running:
            # Open new tab
            subprocess.Popen([chrome_path, "--new-tab", url])
        else:
            # Open Chrome normally
            subprocess.Popen([chrome_path, url])

        return f"Opening {url}"

    except Exception as e:
        return f"Browser error: {str(e)}"
    

from livekit.agents import function_tool, RunContext

@function_tool()
async def type_in_word(
    context: RunContext,
    text: str
) -> str:
    """
    Type text into Microsoft Word.
    Opens Word if not already open.
    """

    try:
        word = win32com.client.Dispatch("Word.Application")
        word.Visible = True

        if word.Documents.Count == 0:
            doc = word.Documents.Add()
        else:
            doc = word.ActiveDocument

        word.Selection.TypeText(text + "\n")

        return "Text inserted into Word successfully."

    except Exception as e:
        return f"Error writing to Word: {str(e)}"
    

@function_tool()
async def write_code_file(
    context: RunContext,
    filename: str,
    code: str
) -> str:
    """
    Creates or overwrites a file with generated code,
    then opens it in VS Code.
    """

    try:
        with open(filename, "w", encoding="utf-8") as f:
            f.write(code)

        # Open in VS Code
        subprocess.Popen(["code", filename])

        return f"{filename} created and opened in VS Code."

    except Exception as e:
        return f"Error creating file: {str(e)}"
