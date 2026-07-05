from pathlib import Path
import pygame
import time
import threading
import queue
import os
import sys

# Clear the terminal screen for Windows or POSIX platforms.
def clean_screen():
    os.system("cls" if os.name == "nt" else "clear")


def display_table(files, status):
    # Build a text representation of the playlist and controls table.
    current = status["current"].stem

    # Fixed instructions displayed beside the song list.
    instructions = [
        "CONTROLS (type then Enter):",         # Index 0
        "- (empty line:   pause/unpause)",     # Index 1
        "- ('-':            previous track)",  # Index 2
        "- ('+':            next track)",      # Index 3
        "- ('q/quit/exit':  stop playback)"    # Index 4
    ]

    # Build a song name list with a title row.
    songs = []
    title = "SONGS:"
    if not songs:
        songs.append("SONGS:")
        for song in files:
            songs.append(song.stem)

    # Precompute column widths for consistent table layout.
    longest_song = max(len(song) for song in songs)
    longest_instruction = max(len(instruction) for instruction in instructions)
    numberOfMostElements = len(songs if len(songs) > len(instructions) else instructions)


    display = []

    # Build the table row by row.
    for i in range(numberOfMostElements):
        # Defines indentation and current song marker.
        songIndentation = f" {i}. "
        currentSongSignaler = "->"
        numberOfIndentationCharacters = len(songIndentation) + len(currentSongSignaler)

        # Top/bottom/separator border line for the table row.
        rowSeparationBar = (
            "+" +
            ("-" * (longest_song + numberOfIndentationCharacters)) +
            "+" +
            ("-" * longest_instruction) +
            "+"
        )

        # We want a separator after the title row.
        subtitles = 1
        separationIndexes = [subtitles]

        # Choose the song and instruction for this row.
        songs_spacePlaceholder = " " * longest_song
        instructions_spacePlaceholder = " " * longest_instruction
        current_row_song = songs[i] if i < len(songs) else songs_spacePlaceholder
        current_row_instruction = instructions[i] if i < len(instructions) else instructions_spacePlaceholder

        # Add the current-song arrow marker only for the selected track.
        songInedentationExeptions = [title, songs_spacePlaceholder]
        formatedSong = (
            (currentSongSignaler if current_row_song == current else " " * len(currentSongSignaler)) +
            (songIndentation if current_row_song not in songInedentationExeptions else " " * len(songIndentation)) +
            current_row_song
        )
        formatedInstruction = current_row_instruction

        # Add padding so columns remain aligned.
        songSeparation = " " * (longest_song - len(current_row_song))
        instructionSeparation = " " * (longest_instruction - len(current_row_instruction))

        # Add the row separator line at the top and after the title.
        if i == 0 or i in separationIndexes:
            display.append(rowSeparationBar)

        # Build the text row and append it.
        row = (
            "|" +
            formatedSong +
            songSeparation +
            "|" +
            formatedInstruction +
            instructionSeparation +
            "|"
        )
        display.append(row)

        # Close the table at the bottom.
        if i == numberOfMostElements - 1:
            display.append(rowSeparationBar)

    return display


def redraw(files, status):
    # Redraw the full display using the current status and song list.
    paused = status["paused"]

    clean_screen()

    display = display_table(files, status)
    for row in display:
        print(row)

    # Print the current playback state and input prompt.
    print("Status:", "paused" if paused else "playing")
    print("__ENTER HERE__")
    print("---> ", end="", flush=True)

        
def _control_listener(cmd_queue):
    """Background thread that reads commands from stdin and pushes them to a queue."""

    try:
        while True:
            # Read user input in the background thread and forward commands.
            cmd = input().strip()
            cmd_queue.put(cmd)
            if cmd in ("q", "quit", "exit"):
                break
    except Exception as e:
        print(f"Error: {e}")


def play_loop(files):
    """Play the given iterable of file paths in a loop with simple console controls."""

    if not files:
        print("No files provided to play.")
        return 1

    pygame.init()
    pygame.mixer.init()

    cmd_queue = queue.Queue()
    status = {
        "paused" : False,
        "current" : files[0]
    }

    # Start a background listener thread to collect user commands.
    listener = threading.Thread(target=_control_listener, args=(cmd_queue,), daemon=True)
    listener.start()
 
    try:
        current_index = 0
        paused = False

        while True:
            # Load and play the current file in the playlist.
            current_file = files[current_index]
            pygame.mixer.music.load(str(current_file))
            pygame.mixer.music.play()

            status["paused"] = paused
            status["current"] = current_file

            # If playback was already paused, immediately pause the new song.
            if paused:
                pygame.mixer.music.pause()

            redraw(files, status)

            # Wait for commands while the song is playing or paused.
            while pygame.mixer.music.get_busy() or paused:
                try:
                    cmd = cmd_queue.get_nowait()
                except queue.Empty:
                    time.sleep(0.3)
                    continue

                if cmd == "":
                    # Toggle pause/unpause on blank input.
                    if paused:
                        pygame.mixer.music.unpause()
                        paused = False
                    else:
                        pygame.mixer.music.pause()
                        paused = True
                    status["paused"] = paused
                    redraw(files, status)
                elif cmd == "-":
                    # Move backward one track and stop current playback.
                    current_index = (current_index - 2) % len(files)
                    pygame.mixer.music.stop()
                    break
                elif cmd == "+":
                    # Move forward one track and stop current playback.
                    pygame.mixer.music.stop()
                    break
                elif cmd in ("q", "quit", "exit"):
                    pygame.mixer.music.stop()
                    print("Playback stopped.")
                    return 0
                else:
                    # Redraw on any unrecognized command to keep display fresh.
                    redraw(files, status)

            current_index = (current_index + 1) % len(files)

    except KeyboardInterrupt:
        pygame.mixer.music.stop()
        print("Playback stopped.")
        return 0
    

mp3_folder = Path("mp3-files")
mp3_folder.mkdir(exist_ok=True)


if __name__ == "__main__":
    mp3_files = sorted(mp3_folder.glob("*.mp3"))
    if not mp3_files:
        print("No mp3 files found in mp3-files. Add mp3 files to the folder.")
        sys.exit(1)
    play_loop(mp3_files)
    sys.exit(0)