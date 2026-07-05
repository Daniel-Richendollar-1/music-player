# Music Player

A simple music player built with Python and Pygame. It loads MP3 files from a local folder and provides basic playback controls.

## Features

- Play MP3 files.
- Pause and resume playback.
- Stop the current song.
- Move to the next or previous song.
- Automatically loads songs from the `mp3-files/` folder.

## Requirements

- Python 3.12.7
- Pygame 2.6.1

## Installation

1. Clone this repository.
2. Install the required package:

```bash
pip install -r requirements.txt
```

## Usage

1. Place your `.mp3` files inside the `mp3-files/` folder.
2. Run the program:

```bash
python main.py
```

If the `mp3-files/` folder is empty, the player will not have any songs to play.

## Notes

- The `mp3-files/` folder is intended for your own music files.
- Sample audio files are **not** included in this repository.

## Future Improvements

- Shuffle mode.
- Repeat mode.
- Volume control.
- Improved user interface.
- Playlist management.

## License

This project was created for educational purposes as part of my Python learning journey.