# video-frame-picker

Two small desktop tools (Tkinter + OpenCV + Pillow) for building image datasets by hand:

| Script | What it does |
|---|---|
| `video_frame_picker.py` | Opens a video, lets you jump through frames with the keyboard, mouse wheel or scrollbar, and saves the frames you choose as JPG. |
| `image_picker.py` | Opens a folder of images, lets you browse them and copies the ones you choose to an `output_<folder>` directory. |

![demo: frames picked from a street video, then photos curated from a folder](docs/assets/demo.gif)

## How it works

```mermaid
flowchart TD
    A[Video file] --> B[video_frame_picker.py]
    B --> C{Seek}
    C -->|arrow keys| D[Frame on screen]
    C -->|mouse wheel| D
    C -->|scrollbar| D
    D --> C
    D -->|Save: Space / Enter / S| E[JPG frames in --out folder]
    D -->|Q| Z([Quit])
    E --> F[image_picker.py]
    X[Any image folder] --> F
    F --> G{Browse images}
    G -->|Next / Back / Next 10 / Back 10| H[Image on screen]
    H --> G
    H -->|Save: Space / Enter| I[Copy to the output folder, then next image]
    I --> G
    I --> J[(Curated dataset)]
```

1. `video_frame_picker.py` opens a video; you seek with the keys, the mouse wheel or the scrollbar and save the frames you want as JPG.
2. `image_picker.py` opens the folder with those frames (or any image folder) so you can review them one by one.
3. The images you keep are copied to the output folder, which becomes the curated dataset.

## Installation

Requires Python 3.8+. Tkinter is included in the standard Python installers for Windows and macOS. On Debian/Ubuntu install it separately:

```bash
sudo apt install python3-tk
```

### Linux / macOS (bash)

```bash
git clone https://github.com/karemdm/video-frame-picker.git
cd video-frame-picker
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Windows (PowerShell)

```powershell
git clone https://github.com/karemdm/video-frame-picker.git
cd video-frame-picker
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

If PowerShell blocks the activation script, run `Set-ExecutionPolicy -Scope Process RemoteSigned` in that window first.

## Try it with the examples

The `examples/` folder has a short street video and a few photos (see [examples/README.md](examples/README.md)):

```bash
# pick frames from the video into dataset/frames
python video_frame_picker.py examples/abbey_road_15s.mp4 --out dataset/frames

# curate the photos into dataset/images
python image_picker.py examples/street_photos --out dataset/images
```

## video_frame_picker.py

```bash
python video_frame_picker.py [VIDEO] [--out DIR] [--steps A,B,C]
```

Without arguments a file dialog asks for a video (`.mp4`, `.mov`, `.avi`, `.3gp`). Pass a `VIDEO` path to skip the dialog and `--out DIR` to choose the folder for the saved frames (created if missing). `--steps A,B,C` sets the frame steps (three integers >= 2, default `40,200,800`): `A` for `→`/`←`, `B` for `↓`/`↑`, `C` for the mouse wheel. Moving back with the arrow keys uses half of `A` or `B`; the wheel uses `C` in both directions.

| Key / control | Action |
|---|---|
| `→` | forward 40 frames (`A`) |
| `←` | back 20 frames (`A/2`) |
| `↓` | forward 200 frames (`B`) |
| `↑` | back 100 frames (`B/2`) |
| Mouse wheel (over the video) | down: forward 800 frames, up: back 800 frames (`C`) |
| Scrollbar | drag to seek anywhere in the video; the arrow buttons move 1 frame, a click in the trough moves `B` frames |
| `Space`, `Enter`, `S` or **Save Frame** button | save the frame on screen |
| `Q` (or closing the window) | quit |
| **Open New Video** button | open another video |

Frames are saved in `--out DIR` (default: the **current working directory**) as
`<video name, accents removed>_frame_<n>.jpg` (`<n>` = 0-based frame index of the frame on screen, JPEG quality 95). Characters Windows does not allow in file names are replaced with `_`, and folders with accents or other non-ASCII characters work. A save never overwrites a different file: if the name is already taken (for example by a frame of another video with the same file name), `_2`, `_3`, ... is added before the extension (`clip_frame_120_2.jpg`) and the status line shows the name actually used. Saving the same frame again in the same session keeps its name and rewrites that file; in a new session the same frame gets a new suffix.
One key press saves once: the buttons are not focusable by keyboard, so `Space` never also triggers a button.
If the container reports more frames than it really has, the player finds the real last frame when you reach the end. If it reports fewer, moving past the reported end probes forward and keeps going while frames can still be read (the scrollbar range grows accordingly).
A status line under the buttons confirms each save, e.g. `Saved abbey_road_15s_frame_120.jpg (3 saved)`.

## image_picker.py

```bash
python image_picker.py [FOLDER] [--out DIR]
```

Without arguments a folder dialog asks for an image folder (`.png`, `.jpg`, `.jpeg`, `.bmp`, `.tif`, `.tiff`); pass `FOLDER` to skip it.
Images are listed in natural order (`frame_20` before `frame_100`, case ignored); sub-folders are skipped. Selected images are copied to `--out DIR`, or by default to `output_<folder name>` next to the input folder. The output folder is created on the first save, and each copy is named `output_<original file name>`; an existing file is never overwritten (a different image with the same name gets `_2`, `_3`, ... before the extension, e.g. `output_img0_2.jpg`). Saving the same image again in the same session keeps its name and rewrites that copy.
A status line shows each save, e.g. `Saved output_img0.jpg (1 saved)`.

| Key / button | Action |
|---|---|
| `→` / **Next** | next image |
| `←` / **Back** | previous image |
| `↓` / **Next 10** | forward 10 images |
| `↑` / **Back 10** | back 10 images |
| `Space`, `Enter` / **Save** | copy image to the output folder and go to the next one |
| **Open Image Folder** | choose another folder |

## Code structure

Both scripts are single-file Tkinter applications with pure helper functions (unit-testable without a display) and one window class.

- `video_frame_picker.py`: `VideoPlayer` owns the `cv2.VideoCapture`, the preview and the scrollbar. Seeking goes through `goto()` (clamped by `clamp_frame()`), the preview size comes from `fit_size()`, and saving uses `frame_filename()`, `unique_path()` and `save_frame_jpg()`. `find_real_end()` and `extend_total()` correct the frame count when the container reports it wrongly. `parse_steps()` / `parse_args()` / `main()` handle the command line.
- `image_picker.py`: `ImageViewer` shows one image at a time. `list_images()` + `natural_key()` build the sorted list, `load_preview()` letterboxes and applies the EXIF orientation, and `output_name()` / `unique_name()` choose the name of each copy. `SKIP = 10` is the jump of Next 10 / Back 10.

## Preview

The video preview is sized for each opened video (aspect ratio kept, fitted to the screen). `image_picker.py` shows images in a fixed 600x400 area, letterboxed to keep their aspect ratio, with the EXIF orientation applied (phone photos are not shown sideways); the copied file is never modified. A file that cannot be previewed is named on screen with the reason, and you can keep browsing.

## Tests

The pure helpers (`--steps` parsing, preview size, file names, seeking and sorting logic) and both windows (driven with Tk events, briefly shown) have standard-library tests; they need `numpy`, which OpenCV installs:

```bash
python -m unittest discover -s tests
```

## License

[MIT](LICENSE)
