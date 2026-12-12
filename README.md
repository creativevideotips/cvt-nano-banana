# Nano Banana for Fusion

Edit a frame, remove or replace things, extend a picture, split a shot into layers or make a new image with Google's
Nano Banana (Gemini image) models, without leaving the Fusion page of DaVinci Resolve or Fusion Studio. On a Mac.

From [Creative Video Tips](https://creativevideotips.com), created by Chadwick.

**[Download NanoBanana-3.35.pkg](https://github.com/creativevideotips/cvt-nano-banana/releases/latest)** ·
**[Read the guide (PDF)](Nano_Banana_Guide.pdf)**

## What it does

- **The Nano Banana node.** Add it in any comp, connect your plate with a mask in its alpha, type what should change
  and click **Generate**. Every result comes back as a take on the node (Previous / Next step through them) and as its
  own Loader, Resize and Uncrop on a row left of the node, so nothing in your comp is rewired.
- **Fill a mask.** Remove a sign, a person or a logo: only the masked area changes, everything else stays as it was.
- **Outpainting.** The Outpaint Canvas macro puts your picture on a bigger canvas, and Nano Banana fills the new area.
- **Layers.** One request splits a frame into a filled-in background and a separate layer, with transparency, for each
  item you describe or mask. It can also make a new background for a green screen shot.
- **New images.** With nothing connected, it makes a new image from your prompt.
- **Your prompt is kept.** Each Loader it adds has the prompt in its Comments (Settings tab).
- **In Resolve** every image also goes into the media pool (VFX > Nano Banana). In a color-managed project it is
  tagged as sRGB.
- A script window (Workspace > Scripts, or Shift+Alt+G in the Nodes panel) does the same for the selected node.

## What you need

- A Mac with DaVinci Resolve or Fusion Studio (tested with DaVinci Resolve Studio and Fusion Studio).
- **Python 3** from [python.org](https://www.python.org/downloads/), which Resolve and Fusion use for scripts.
- A **Gemini API key** from [Google AI Studio](https://aistudio.google.com/apikey). Every image is billed by Google to
  your own account; nothing is sent until you click Generate.

## Install

1. Quit DaVinci Resolve and Fusion Studio.
2. Download **NanoBanana-3.35.pkg** from the [latest release](https://github.com/creativevideotips/cvt-nano-banana/releases/latest)
   and double-click it. It is signed and notarized by Apple, needs no password, installs for both apps and removes older
   versions of Nano Banana.
3. Open Resolve or Fusion Studio. In a comp press Shift+Space, type *NanoBanana* and add the node.
4. Click **Generate**. The first time, a small window asks for your Gemini key.

To install by hand instead, copy the files in this repository into your Fusion folders (`~/Library/Application
Support/Blackmagic Design/DaVinci Resolve/Fusion` for Resolve, `~/Library/Application Support/Blackmagic Design/Fusion`
for Fusion Studio):

| File | Folder |
| --- | --- |
| `Scripts/Comp/cvt_nano_banana_v*.py` | `Scripts/Comp` |
| `Macros/*.setting` | `Macros` |
| `Config/cvt_nano_banana_hotkey_v*.fu` (optional, the Shift+Alt+G hotkey) | `Config` |

The script, the node and the hotkey must be the same version. Restart the app afterwards.

## Your API key stays private

- It is saved in your **macOS Keychain**, locked to your login. Other users on the Mac can't read it, and it is never
  written into the script, the settings file, a comp, an autosave or a project. (Only if the Keychain can't be used does
  it go in a file only you can read, and the window says so.)
- It is sent **only to Google**, over HTTPS (`generativelanguage.googleapis.com`), as a request header, never in a web
  address. It is handed to Apple's `curl` privately, so it never shows in the list of running programs.
- Nothing is sent to Creative Video Tips or anyone else.
- **Forget Key** on the node removes it from your Mac. If a Mac is handed on, also delete the key at Google AI Studio.

## Good to know

- Results are pictures Gemini makes: check them, and try more variations or a better prompt when one is off.
- Gemini picks the pixel size of what it returns; the Resize after each Loader puts it back to the size that was sent.
- The guide covers every setting, prompting tips, layers, outpainting, file names and how to remove the key.

## License

[MIT](LICENSE). Copyright (c) 2026 Creative Video Tips.

Nano Banana and Gemini are Google products, and DaVinci Resolve and Fusion are Blackmagic Design products. This is an
independent tool, not made or endorsed by Google or Blackmagic Design.
