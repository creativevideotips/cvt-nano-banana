cvt_NanoBananaOutpaintCanvas v1.08 (README v1.03)
From Creative Video Tips (CVT) - Created by Chadwick | https://creativevideotips.com
Copyright (c) 2026 Creative Video Tips. Released under the MIT License (see LICENSE).

What it is
  A Fusion macro that puts your picture on a larger black canvas, so Nano Banana can
  extend it (outpaint). It is a copy of cvt_LTXOutpaintCanvas, which stays as it is for LTX
  Inpaint Still. Its canvas starts at 1920 x 1080.

How to use it
  1. Image -> this macro. Set Canvas Width and Height to a shape Nano Banana makes (1:1, 3:2, 2:3,
     4:3, 3:4, 5:4, 4:5, 16:9, 9:16, 21:9), then the picture's Size, Filter and Position.
  2. Select the macro node, run Nano Banana (Shift+Alt+G), set Prompt assist to
     "Fill the black area (outpaint)".
  3. Merge your original over the result yourself if you want your pixels untouched: the macro's
     alpha is the mask (1 is the area to fill).

Install
  Copy cvt_NanoBananaOutpaintCanvas_v1.08.setting into the Fusion/Macros folder (Resolve:
  ~/Library/Application Support/Blackmagic Design/DaVinci Resolve/Fusion/Macros, Fusion Studio:
  ~/Library/Application Support/Blackmagic Design/Fusion/Macros). Restart the app. Other Macs get it
  through the NAS (cvt_resolve_script_sync).
