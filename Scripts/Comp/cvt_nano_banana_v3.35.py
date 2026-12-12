#!/usr/bin/env python3
# ---------------------------------------------------------------------------
# cvt_nano_banana_v3.35
#
# From Creative Video Tips (CVT)
# Created by Chadwick  |  https://creativevideotips.com
#
# Copyright (c) 2026 Creative Video Tips. Released under the MIT License:
# you may use, copy, change and share it, also commercially, as long as
# this notice and the licence text (LICENSE) stay with it. It comes with
# no warranty.
#
# What it does:
#   1. Renders the output of the selected node at the current frame of the
#      Fusion page (DaVinci Resolve or Fusion Studio) as a still image. When a
#      mask node is selected too, it crops around the mask and sends the mask
#      with the frame, so the model changes only the masked area.
#   2. Sends that frame and your text prompt to a Nano Banana (Gemini image)
#      model to edit it. In the "New image from the prompt" mode it sends only
#      the prompt and gets a brand new image.
#   3. Saves the image into ProjectMedia:/VFX/Nano Banana/ (by default) with the
#      frame number in its name, and adds a Loader for it to the comp (with a
#      mask: Resize, Uncrop and a Merge over the plate through the mask).
#   4. Runs the Nano Banana node (macro cvt_NanoBanana_v3.35.setting) when its
#      Generate, Previous or Next button is clicked: the node's Image input
#      carries the mask in its alpha, up to three Reference inputs go with it,
#      and the result comes out of the node uncropped to the full frame, with
#      your mask in its alpha and no Merge, ready for tracking and relighting.
#   5. In Resolve, also puts every image in the media pool, in VFX > Nano Banana.
#   6. In the Layers mode, splits the frame into a filled-in background and one
#      layer with transparency for each item you describe or mask, and stacks them
#      in the comp with Merges (Nano Banana 3 only).
#
# v2.00: now runs on the Fusion page. It edits the selected node's output at the
#        current frame instead of the timeline frame, saves into a Resolve path
#        name such as ProjectMedia:/VFX/nano_banana/, puts the frame number in
#        the file name, and adds a Loader instead of importing into the media
#        pool.
# v2.01: new Variations choice (1, 2 or 3) in section 2: the same frame and
#        prompt are sent that many times, each result is saved as _v1, _v2 ...
#        and gets its own Loader.
# v2.02: saves like Saver Bake: the folder is now
#        ProjectMedia:/VFX/NanoBanana/<Timeline>_<Source>_<Index>/ (next to
#        VFX/Savers), and the Loader gets a ProjectMedia:/... path so it
#        follows the project. An old saved CVT_Nano_Banana folder is updated.
# v2.03: file names are nb_<source>_f<frame>_<letter>.png (A, B, C ... carry on
#        from the letters already in the folder, so nothing is overwritten and
#        Fusion never reads the names as an image sequence). The Loaders are
#        laid out left to right on a free row below the node and are not
#        connected (no auto Merge), and no file dialog opens. The window shows a
#        progress bar while Gemini works.
# v2.04: the folder is now ProjectMedia:/VFX/nano_banana/ (lowercase with an
#        underscore, like ltx_inpaint_stills) with no sub-folder for each shot.
#        A folder saved by an earlier version is switched to it.
# v2.05: one script for the Fusion page in DaVinci Resolve and for Fusion Studio.
#        In Fusion Studio the images go to comp:/nano_banana/ and are named after
#        the composition (without its _v### tag), as the pre-render scripts do; the
#        comp must have been saved once. The frame sent is always the node's output
#        at the current frame of the Fusion page (the timeline-frame fallback is
#        gone). The Loaders now start to the right of the source node, clear of its
#        wires. A big DONE / NOTHING ADDED status shows when the job ends, with Close.
#        New hotkey file: Shift+Alt+G (now cvt_nano_banana_hotkey_v3.01.fu).
# v2.06: the script clicks OK on Fusion's "Render completed!" box that the frame
#        render leaves on screen, so only this window is left. This needs the
#        app (DaVinci Resolve or Fusion Studio) to be allowed under System
#        Settings > Privacy & Security > Accessibility; without it the box stays
#        and the window says so. The hotkey file is renumbered to match.
# v2.07: each Loader gets two nodes after it (new "Add Resize and Uncrop nodes" tick
#        in section 3): a Resize back to the size of the frame that was sent to
#        Gemini, then, when the selected node was a Crop, a Crop with negative offsets
#        and the size of the original plate that puts the pixels back where they were.
# v2.08: the render range of the Fusion page is put back after the frame render
#        (it was left on the single frame). When the job is done the Close button
#        turns big and teal and Generate is greyed out until you change something,
#        so Generate is not hit again by accident. The search for Fusion's "Render
#        completed!" box is wider (it finds the app by name as well as by process
#        id, and any window with an OK button and that text), and when it still
#        cannot close the box the window lists the windows it saw.
# v2.09: the API key box says "Key saved" when a key is already kept in ~/.cvt, and a
#        key you type is saved when you click Generate (not only after a successful
#        run). Updating the script never asks for the key again.
# v2.10: when the job is done, Generate is drawn grey (it was still teal, as the
#        window's default button) and Close is the teal one. Installed for
#        Fusion Studio too (its own Fusion/Scripts/Comp and Fusion/Config folders).
# v2.11: Fusion Studio fixes. The temporary Saver is added and given its file name with
#        the comp locked, so Studio no longer opens its "Save File" browser for it. The
#        "Render completed!" box is found in Studio too (its window is named with
#        .comp on the end).
# v2.12: the DONE heading is bright orange (and a failure is red). When the job is done
#        Generate and Cancel are hidden and a separate teal Close button, the window's
#        default button, takes their place; Return now closes. Change the prompt or an
#        option and Generate comes back.
# v2.13: the v2.12 button swap did not show (hiding buttons does not work in these
#        windows), so the teal default button itself changes: it says Generate until a
#        run succeeds, then it says Close and closes the window; Cancel is greyed out.
#        Change the prompt or an option and it says Generate again.
# v2.14: new tick under the prompt, "Add the keep-everything-else wording" (on by default):
#        a fixed sentence block is added after your text, telling the model to fill what it
#        removes with what would naturally be behind it, keep everything else identical and
#        add nothing new. Untick it for edits that should change the whole look.
# v2.15: window layout: the new tick no longer covers the bottom of the prompt box (a
#        fixed gap above it), and the window is shorter, with no empty band above the
#        status area.
# v2.16: the Resize and Uncrop nodes sit 3 grid units apart (it was 2), so a Loader with
#        its thumbnail no longer overlaps the Resize below it; positions are also set
#        after the nodes are made, in case Fusion moved them.
# v2.17: the Resize and Uncrop are placed from where the Loader really ended up (Fusion put
#        the Loader about one grid unit off the spot asked for, so the Resize landed on it).
# v2.18: the Gemini key is kept in your macOS Keychain (encrypted, no password to type), not in
#        a file. A key from the old ~/.cvt/gemini_api_key.txt is moved into the Keychain the
#        first time the window opens and the file is deleted. If the Keychain cannot be used
#        the key goes back to the 0600 file, and the window says so.
# v2.19: outpainting. The keep-everything-else tick is now a Wording choice: remove things (as
#        before), fill the black area (for the new cvt_NanoBananaOutpaintCanvas macro; the prompt
#        may be empty), or none. The frame is sent with its alpha flattened onto black (Gemini
#        cannot use an alpha, so the black is what it fills). The nearest Gemini aspect ratio
#        (when the frame is within 3% of one) is sent with the request, and the status line says
#        if the result came back in a different shape and the Resize therefore stretches it.
# v2.20: the Wording choice is called Prompt assist in the window, and the hint under section 1
#        is shorter: for an outpaint, choose "Fill the black area" and leave the prompt empty.
# v2.21: the Loaders (with their Resize and Uncrop) go to the nearest free spot beside the
#        selected node: the first row below it, then further right along that row, before it goes
#        down a row. Before, a busy comp could push them far below everything else.
# v2.22: new tick "Close this window when done" (section 3, on by default): after a successful
#        run the window closes by itself and shows the Fusion page again. It stays open when
#        there is something to read (a problem, a stretched result, or the Render completed box
#        could not be closed), or if the tick is off. The result is always printed to the Console.
# v2.23: the images go to ProjectMedia:/VFX/Nano Banana/ (in Fusion Studio comp:/Nano Banana/),
#        named like the other VFX folders; the old nano_banana folder setting is switched to it,
#        and images already saved there stay where they are. New model choice: Nano Banana 3.
#        The hotkey file is renumbered to match.
# v2.24: masks. Select the plate node and a mask node (Polygon, B-Spline, Magic Mask ...): the
#        script crops around the mask, sends the crop and the mask, and the model changes only the
#        white area of the mask, so the prompt can stay empty for a removal. Each result gets a
#        Resize, an Uncrop and a Merge over the plate through your mask, so nothing outside the mask
#        changes. New Mode choice: "New image from the prompt" makes a brand new image from the
#        prompt alone (in the comp's shape) and adds it as a Loader. The hotkey file is renumbered
#        to match.
# v3.00: renamed Nano Banana (was Nano Banana Edit Frame), as it now makes new images as well as
#        editing frames: cvt_nano_banana_v3.00.py with the hotkey file
#        cvt_nano_banana_hotkey_v3.00.fu (still Shift+Alt+G). Your settings and Gemini key carry over.
#        v2.24 was not released on its own; its masks and New image mode are part of this version.
# v3.01: new file names: <model>_<clip>_f<frame>_<kind>_<letter>, for example
#        nb3_B002C008_f1045_inpaint_A.jpg (kind: edit, inpaint with a mask, outpaint; a new image is
#        <model>_<clip>_new_<letter>). The model tag (nb3, nbpro, nb21, nb2, nb2lite) also starts the
#        Loader names (NB3_f1045_inpaint_A). The clip is the timeline clip's name (so a renamed Fusion
#        composition clip names the files), without its file extension. The Size list shows only the
#        sizes the chosen model makes, with their pixel sizes: Nano Banana 3 adds 8K and "Exact", which
#        returns the image at exactly the size sent (or the comp size for a new image), so nothing is
#        stretched. The hotkey file is renumbered to match.
# v3.02: new Nano Banana node (Fusion macro cvt_NanoBanana_v3.02.setting, in Effects > Macros). Put
#        the mask in the alpha of the picture you connect to Image (straight, not premultiplied);
#        connect up to three Reference images; type the prompt in the node and click Generate. The
#        node shows the result uncropped to the full frame with your mask in its alpha, and does
#        not merge it, so you can track and relight it first. Previous and Next step through every
#        take the node has made. With nothing connected to Image it makes a new image from the
#        prompt. Temporary nodes are now added with nothing selected, so Fusion never wires or
#        merges them into the comp. The hotkey file is renumbered to match.
# v3.03: Generate on the node no longer cancels itself: closing Fusion's Render completed boxes
#        could press Return, which clicked the progress window's Cancel. The script now only clicks
#        a box's OK button, and Return no longer cancels. Before its first take the node passes its
#        Image input straight through (it showed a small black placeholder); add the node again from
#        Effects > Macros to get this. The hotkey file and the macro are renumbered to match.
# v3.04: Size "Exact" works for small images: Nano Banana 3 refuses an exact size below its minimum
#        (a 410 x 511 crop came back "resolution is outside the supported size range"), so a smaller
#        image is asked for at the same shape scaled up to at least 1024 pixels on its short side,
#        and the Resize brings it back to the size sent. The hotkey file and the macro are
#        renumbered to match.
# v3.05: the node also adds each new take to the comp as its own Loader (with a Resize back to the
#        size sent and, for a crop, an Uncrop to the full plate), beside the node and connected to
#        nothing, like the script window does. The hotkey file and the macro are renumbered to match.
# v3.06: the node has a "Room around mask" slider (default 35%): how much of the picture around the
#        mask is sent with it, as a share of the mask's size. Less if the result pulls in too much,
#        more if it needs more to match. The hotkey file and the macro are renumbered to match.
# v3.07: the node is easier to read and set up: Wording is now Mode (Object removal, Outpainting,
#        Prompt only), Size lists only the sizes (a size the model does not make is reported when
#        you click Generate), the slider is "Context around mask", and the node has an API Key field:
#        paste your Gemini key there once and Generate saves it in your Keychain, clears the field
#        and hides it. With nothing connected and no take yet, the viewer shows how to start
#        instead of a tiny black image. The hotkey file and the macro are renumbered to match.
# v3.08: the window uses the node's names: Prompt assist is now Mode (Object removal, Outpainting,
#        Prompt only), and the first list (edit a frame or make a new image) is "Start from". The
#        Size list no longer says what costs the most. The hotkey file and the macro are renumbered
#        to match.
# v3.09: the node's API Key field is in a closed section at the bottom, so a newly added node no longer
#        shows it; the section hides once the key is saved. The temporary nodes Generate uses to
#        render the Image input, mask and references are placed out of view, so they no longer flash
#        up beside your nodes. The hotkey file and the macro are renumbered to match.
# v3.10: a Forget Key button in the node's API Key section removes the Gemini key from this Mac (the
#        Keychain item and the old key file) when you are done with the computer. The section now
#        stays at the bottom, closed, once a key is saved (only the field is hidden), so the button
#        can be reached. The Keychain item is renamed "CVT Nano Banana (Gemini key)"; a key saved
#        under the old name is moved over by itself. The hotkey file and the macro are renumbered.
# v3.11: Size "Exact" works for big images: Nano Banana 3 makes an exact size only up to 2048 pixels
#        a side (a 3840 x 3870 outpaint was refused), so a bigger image is asked for at the same
#        shape at most 2048 a side and resized back up, and the status says so (choose 4K or 8K for
#        more detail). The hotkey file and the macro are renumbered to match.
# v3.12: Fusion's "Render completed!" box is closed right after each frame is rendered, instead of
#        once all of them are done, so it no longer sits over the progress window. The hotkey file
#        and the macro are renumbered to match.
# v3.13: Object removal and Outpainting are one Mode, "Fill mask" (Mode is now Fill mask or Prompt
#        only). The node tells an outpaint from a removal by itself: when the area under the mask is
#        black (as the Outpaint Canvas leaves it) it asks Gemini to continue the scene and names the
#        files _outpaint_, otherwise it asks for a removal (_inpaint_). Nodes saved with Object
#        removal or Outpainting chosen use Fill mask. In the window, Fill mask with no mask node and
#        no prompt (or with an Outpaint Canvas node selected) outpaints the black areas. The hotkey file and the macro are
#        renumbered to match.
# v3.14: Fusion Studio no longer stops with "Could not turn 'ProjectMedia:/...' into a folder": Resolve
#        and Fusion Studio share the settings file, and a folder only one of them knows (ProjectMedia:
#        is Resolve's) is replaced by this app's own default (comp:/Nano Banana/ in Fusion Studio,
#        ProjectMedia:/VFX/Nano Banana/ in Resolve). The hotkey file and the macro are renumbered.
# v3.15: new Mode "Layers" (Nano Banana 3): one request gives back the background with the items
#        removed and filled in, plus each item as its own PNG with transparency, all lined up with the
#        frame. List the items in the prompt, one per line, back to front, or give a mask for each
#        (the node has four Layer Mask inputs; in the window, select the mask nodes with the plate).
#        Every layer comes in as a Loader and a Resize, stacked with Merges and connected to nothing.
#        "Use plate pixels in layers" fills each layer with your own plate, frozen on that frame,
#        instead of Gemini's 8-bit picture. An image with transparency from "Prompt only" keeps it
#        (its Loader multiplies by the alpha). In the window, the crop around a mask made of pixels (a
#        Magic Mask, or a picture's alpha) is now found in the right place, and Reference 2
#        and 3 no longer stop with "The Saver did not write a frame". The hotkey file and the macro are
#        renumbered to match.
# v3.16: the script never freezes, holds or retimes anything: "Use plate pixels in layers" takes the
#        picture connected to Image as it is (no Time Stretcher), so freeze the plate yourself before
#        the node. Every image that comes back repeats on all of the comp's frames; the Loaders used
#        to be empty before the render range's first frame. The hotkey file and the macro are
#        renumbered to match.
# v3.17: one file less to install: the node no longer needs cvt_NanoBanana_placeholder.png beside it, and
#        the file can be deleted (nodes already in your comps do not need it either). The hotkey file and
#        the macro are renumbered to match.
# v3.18: layers are multiplied by their alpha once, not twice (the Loader did it on its Import tab and
#        again on its Format tab), so soft edges are no longer dark and steam or hair no longer thin.
#        The hotkey file and the macro are renumbered to match.
# v3.19: a new image comes in exactly as it was generated: only a Loader, no Resize or Uncrop, and the
#        node shows it at its own size instead of stretched to the comp. Every model now sends PNGs, not
#        JPEGs: full color detail and no compression, at the same price (the files are bigger). The
#        hotkey file and the macro are renumbered to match.
# v3.20: file names start with the project and the clip:
#        <project>_<clip>_<model>_f<frame>_<kind>_<letter>, for example
#        NYC_sh010_nb3_f1045_inpaint_A.png (the project is cut at 30 characters, the clip at 40; a clip
#        name that starts with the project keeps it once; Fusion Studio has no project name). In
#        Resolve every new image also goes into the media pool, in a Nano Banana bin inside the VFX bin, to browse on the Edit page. Layers mode has a box for
#        each layer instead of one prompt split by Returns (Add Layer and Remove Last Layer on the
#        node); box 1 goes with Layer Mask 1, and so on. "Use plate pixels in layers" is now "Use
#        original pixels in layers". New checkbox "Keep shadows in layers": each item brings a soft
#        contact shadow, and the background stays clean. Fix: when the comp already had a Loader of the
#        same name, the new image's Resize was connected to the old Loader. Fix: no more false note
#        that the Render completed box could not be closed, which also kept the window open.
#        Fix: after the window was used in Fusion Studio, the node in Resolve saved its images in
#        Resolve's Templates folder instead of the project's VFX folder.
# v3.21: Layers mode has a Background box. Empty, the background is filled in with what would be behind
#        the items, as before; with text it is a new background that matches the items' light and camera,
#        for example for a green screen shot. The Layer boxes are now Cutout 1, Cutout 2 ... (Cutout 1 is
#        the one furthest back), so they are not mistaken for the background, and the files end in
#        background, cutout1_<item> and so on instead of L1_background, L2_<item>. Nodes added with
#        v3.20 keep working, without the Background box.
# v3.22: renumbered to match the macro (the node's prompt boxes are taller, so a long prompt can be read
#        without scrolling).
# v3.23: the nodes it adds are named with Fusion's tool type first, then the take, as in LTX Inpaint
#        Video: Loader_NB3_f1035_inpaint_B, Resize_..., Crop_Uncrop_..., MatteControl_... and
#        Dissolve_Solid_... for layers. Merges keep Fusion's own names (Merge1 ...).
# v3.24: the nodes it adds go to the left of the selected node and lower, each take a row flowing right
#        toward it (Loader, Resize, Uncrop, Merge): the first row 1.5 below the node, ending 2 left of it,
#        more takes below. If that spot is taken they go further down. Layers are one row each, flowing
#        into a column of Merges.
# v3.25: safer key handling: a key with a space, quote or line break in it is refused before it is
#        sent, and the settings file can only be changed by you.
# v3.26: released under the MIT License. The node has no Gemini key field any more: its first Generate
#        asks for the key in a window with a password box, so a key never goes into a comp, an
#        autosave, a project backup or a copied node. A key left in an older node's field is moved
#        into the Keychain and the field cleared and hidden.
# v3.27: the Gemini key window shows its whole first line (it was squashed) and opens more compact.
# v3.28: the Gemini key window says the key is private: in your Keychain under your login, sent only
#        to Google, never stored in the comp, the project or a file.
# v3.29: a Get a Key button in the Gemini key window opens Google AI Studio's API key page.
# v3.30: fixed: after you saved the key from the node, the progress window never opened and the Status
#        stayed on Working. Saving the key now ends that click (Status: click Generate again); a key
#        Gemini refuses is removed, so the next Generate asks for a new one.
# v3.31: fixed: the node's progress window flashed and vanished and nothing was made (a window left
#        from an earlier click stopped it). Every window now shares one event loop that carries on.
# v3.32: the prompt goes in each new Loader's Comments (Settings tab); a layer's Loader gets its
#        Cutout description, the background's the Background text.
# v3.33: in a color-managed project the pictures added to the media pool are tagged sRGB (ACES: IDT
#        sRGB (Texture) - CSC; DaVinci color managed: Input Color Space sRGB).
# v3.34: in ACES projects the media pool tag is Inverse sRGB Piecewise (Inverse Display D65).
# v3.35: renumbered to match the node (its credit and Comments say MIT License).
#
# Install location: Fusion/Scripts/Comp  (DaVinci Resolve and Fusion Studio; run via
#                   Workspace > Scripts, or with Shift+Alt+G from the hotkey file
#                   of the same version)
# ---------------------------------------------------------------------------
"""
cvt_nano_banana_v3.35.py
===================================

Edit a frame of your Fusion comp with a Nano Banana (Gemini) image model (optionally only
inside a mask), or make a new image from a prompt, and bring the result into the comp as a
Loader. Called Nano Banana Edit Frame before v3.00.

You need a Gemini API key (https://aistudio.google.com/apikey). Paste it into
the window once: it is kept in your macOS Keychain (encrypted by your login), never
inside the script or in a file. The GEMINI_API_KEY environment variable works too.
Each request is billed to your Google account, so the script only sends
something when you click Generate.

Notes:
  * Run it from the Fusion page of DaVinci Resolve or from Fusion Studio. Click the
    node whose output you want to edit, put the playhead on the frame, then run the
    script (Workspace > Scripts, or Shift+Alt+G). A temporary Saver is
    added to render that frame and removed again; any other Savers in the comp
    are switched off for that one render and switched back on afterwards.
  * Masks: select the plate node and a mask node (click the plate last, or select any node
    whose type ends in Mask). The script crops around the mask (with room around it, in a shape
    Gemini makes), sends the crop and the mask as a second image, and adds a Resize, an Uncrop
    and a Merge over the plate through your mask after each Loader. Draw the mask on the plate
    (not on a Crop) and include the object's shadow.
  * The Nano Banana node (macro cvt_NanoBanana, Effects > Macros) runs this script from its
    Generate, Previous Take and Next Take buttons. Its Image input carries the mask in its alpha
    (straight, not premultiplied); Reference 1-3 are sent as reference images. The node's output is
    the result uncropped to the full frame with that mask in its alpha; it never merges. The key and
    the Save to folder are the ones this window saves.
  * Mode "Layers": each Cutout box is one layer, back to front, however long its text is. Cutout 1
    goes with mask 1, Cutout 2 with mask 2 and so on; a mask with an empty box is a layer too. The
    Background box may stay empty: the background is then filled in with what would be behind the
    items. With text it is a new background, matched to the items' light and camera. The files are named
    <project>_<clip>_<model>_f<frame>_layers_<letter>_background, ..._cutout1_<item> and so on.
  * In Resolve the images also go into the media pool, in VFX > Nano Banana (inside the FINISHING
    bin when the project has one), so an editor can browse them. The comp uses its own Loaders.
  * Mode "New image from the prompt" sends no frame: Gemini makes a new image from the prompt,
    in the comp's shape, and it comes back as a Loader, at the size it was generated.
  * If the Saver render does not write a frame, nothing is sent and the status
    line says why. The frame is always the node's output at the current frame of the
    Fusion page, never the timeline frame.
  * In Fusion Studio the folder is comp:/Nano Banana/ (next to the saved comp) and
    the files are named after the composition. Save the comp once first.
  * Files are named <project>_<clip>_<model>_f<frame>_<kind>_<letter>, for example
    NYC_sh010_nb3_f1045_inpaint_A (kind: edit, inpaint or outpaint; a new image is
    <project>_<clip>_<model>_new_<letter>). Fusion Studio has no project name. The letters A, B, C ... carry on from the letters already in
    the folder, so every frame and every try is kept, and a name never ends in digits (Fusion
    would read it as an image sequence). The folder can be a Resolve path name such as
    ProjectMedia:/VFX/Nano Banana/, which follows the open project.
  * A progress bar shows while Gemini works (usually 10 to 60
    seconds). The status line updates when the request finishes.
  * The image is sent with curl, which ships with macOS, so nothing extra has
    to be installed.
  * The edited image can come back at a different size from the timeline;
    the aspect ratio normally matches the frame you sent.
"""

import base64
import glob
import json
import math
import os
import re
import struct
import subprocess
import sys
import tempfile
import threading
import time
import zlib

SCRIPT_TITLE = "Nano Banana"  # prefix for printed messages and window titles
VERSION = "3.35"                         # keep in sync with the filename, header and docstring
SCRIPT_NAME = "nano_banana"   # settings file name, no version in it
OLD_SCRIPT_NAME = "nano_banana_edit_frame"  # the name before v3.00: its settings are read once
BRAND = "Creative Video Tips"            # shown at the end of every window title

API_URL = "https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent"
# Google AI Studio's API key page, opened by the key window's Get a Key button (v3.29).
KEY_PAGE_URL = "https://aistudio.google.com/apikey"
TEMP_SAVER_NAME = "CVT_NB_TempSaver"
TEMP_FLATTEN_NAME = "CVT_NB_TempFlatten"
TEMP_MASK_NAME = "CVT_NB_TempMask"
TEMP_CROP_NAME = "CVT_NB_TempCrop"
MASK_PROBE_WIDTH = 384                   # the mask is rendered this wide to find where it is
MASK_PAD = 0.35                          # room left around the mask, as a share of its size
MIN_CROP = 512                           # the crop around a mask is at least this many pixels
MAX_INLINE_BYTES = 14 * 1024 * 1024      # Gemini inline images must stay under about 20 MB in all

# Label shown in the window -> model ID sent to the API.
MODELS = [
    ("Nano Banana 2 (balanced)", "gemini-3.1-flash-image"),
    ("Nano Banana Pro (best quality)", "gemini-3-pro-image"),
    ("Nano Banana 2 Lite (fastest)", "gemini-3.1-flash-lite-image"),
    ("Nano Banana 2.1", "gemini-nano-banana-2.1"),
    ("Nano Banana 3 (newest)", "gemini-nano-banana-3"),
]
# Model ID -> (tag at the start of file names, Loader tag). Names never get a dot or a dash.
MODEL_TAGS = {
    "gemini-3.1-flash-image": ("nb2", "NB2"),
    "gemini-3-pro-image": ("nbpro", "NBPro"),
    "gemini-3.1-flash-lite-image": ("nb2lite", "NB2Lite"),
    "gemini-nano-banana-2.1": ("nb21", "NB21"),
    "gemini-nano-banana-3": ("nb3", "NB3"),
}
# Sizes each model accepts (asked of the API on 2026-12-09; others are refused), smallest first.
# "Exact" sends <width>x<height>: the image comes back at exactly the size sent (Nano Banana 3 only).
MODEL_SIZES = {
    "gemini-3.1-flash-image": ["Default", "512", "1K", "2K", "4K"],
    "gemini-3-pro-image": ["Default", "1K", "2K", "4K"],
    "gemini-3.1-flash-lite-image": ["Default", "1K"],
    "gemini-nano-banana-2.1": ["Default", "512", "1K", "2K", "4K"],
    "gemini-nano-banana-3": ["Default", "Exact", "1K", "2K", "4K", "8K"],
}
SIZES = ["Default", "Exact", "512", "1K", "2K", "4K", "8K"]
# What each size gives for a 16:9 frame (measured; other shapes have about the same pixel count).
SIZE_PIXELS = {"512": "688 x 384", "1K": "1376 x 768", "2K": "2752 x 1536", "4K": "5504 x 3072"}
SIZE_PIXELS_NB3 = {"1K": "1344 x 756", "2K": "2720 x 1530", "4K": "5440 x 3060", "8K": "10880 x 6120"}


def model_tags(model):
    """(file tag, Loader tag) for a model ID."""
    return MODEL_TAGS.get(model, ("nb", "NB"))


def name_stem(project, clip):
    """"NYC" and "sh010" -> NYC_sh010, so a file can always be traced to its project. Long names are cut,
    to stay clear of the path length some Windows apps can open (a job number is at the start, so it
    stays). The project is not added when the clip's name starts with it already; Fusion Studio has none."""
    def short(text, most):
        return text[:most].rstrip("._-") or text[:most]

    clip = safe_name(clip)
    project = safe_name(project) if (project or "").strip() else ""
    if not project or re.match(re.escape(project) + r"($|[._-])", clip, re.IGNORECASE):
        return short(clip, PROJECT_CHARS + CLIP_CHARS)
    return "%s_%s" % (short(project, PROJECT_CHARS), short(clip, CLIP_CHARS))


def file_base(clip, file_tag, kind, frame=None):
    """The start of every file name, so a folder sorts by project and shot: NYC_sh010_nb3_f1045_inpaint,
    or NYC_sh010_nb3_new for a new image. A letter (and a layer's name) follows. `clip` is name_stem's."""
    return "_".join([clip, file_tag] + (["f%04d" % frame] if frame is not None else []) + [kind])


def model_sizes(model):
    return MODEL_SIZES.get(model, ["Default", "1K", "2K", "4K"])


def size_label(model, size):
    """The Size list's text for a size, with its pixel size."""
    if size == "Default":
        return "Default (the model chooses, about 1K)"
    if size == "Exact":
        return "Exact: the size sent (comp size for a new image)"
    table = SIZE_PIXELS_NB3 if model == "gemini-nano-banana-3" else SIZE_PIXELS
    return "%s (%s at 16:9)" % (size, table.get(size, "?"))


EXACT_MIN_SIDE = 1024  # Nano Banana 3 refuses an exact size much smaller (410 x 511 was refused,
                       # 1017 x 1271 made); a smaller image is asked for scaled up, then resized back
EXACT_MAX_SIDE = 2048  # and anything over 2048 a side (2049 x 2048 and 3840 x 3870 refused, 2048 x 1152
                       # made); a bigger image is asked for scaled down, then resized back up


def exact_size(sent):
    """(width, height) to ask for with Exact: the size sent, at the same shape scaled up so its short
    side is at least EXACT_MIN_SIDE, or down so its long side is at most EXACT_MAX_SIDE (the long
    side wins when both apply, for very wide or tall images)."""
    w, h = int(sent[0]), int(sent[1])
    if w <= 0 or h <= 0:
        return w, h
    scale = max(1.0, EXACT_MIN_SIDE / float(min(w, h)))
    scale = min(scale, EXACT_MAX_SIDE / float(max(w, h)))
    if scale == 1.0:
        return w, h
    return (max(1, min(EXACT_MAX_SIDE, int(round(w * scale)))),
            max(1, min(EXACT_MAX_SIDE, int(round(h * scale)))))


def exact_note(size, sent):
    """A note for the status when Exact had to ask for a smaller image than the one sent, or ""."""
    if size != "Exact" or not sent:
        return ""
    w, h = exact_size(sent)
    if max(w, h) >= max(int(sent[0]), int(sent[1])):
        return ""
    return ("Nano Banana 3 makes Exact sizes only up to %d pixels a side, so the %dx%d image was asked "
            "for at %dx%d and resized back up; choose 4K or 8K for more detail." % (
                EXACT_MAX_SIDE, int(sent[0]), int(sent[1]), w, h))


def new_image_note(size, comp_size, returned):
    """A note for the status on a new image's size when it is not the comp's, or ""."""
    if not returned or not comp_size or tuple(returned) == tuple(comp_size):
        return ""
    note = "It is %dx%d, as generated (the comp is %dx%d)." % (tuple(returned) + tuple(comp_size))
    if exact_note(size, comp_size):
        note += (" Nano Banana 3 makes Exact sizes only up to %d pixels a side; choose 4K or 8K for a "
                 "bigger image." % EXACT_MAX_SIDE)
    return note


def request_size(size, sent):
    """(imageSize to send or None, True when the aspect ratio must be left out). Exact sends the
    pixel size (scaled up when small, see exact_size), which the API refuses together with an
    aspect ratio."""
    if size == "Exact":
        if sent:
            return "%dx%d" % exact_size(sent), True
        return None, False
    if not size or size == "Default":
        return None, False
    return size, False
VARIATIONS = ["1", "2", "3"]
WINDOW_HEIGHT = 860  # measured in Resolve; the window opens at its real height
PARENT_BIN = "FINISHING"     # the media pool: FINISHING (if there is one) > VFX > Nano Banana
VFX_BIN = "VFX"
IMAGES_BIN = "Nano Banana"
PROJECT_CHARS, CLIP_CHARS = 30, 40  # the most of each kept in a file name
ROW_GAP = 3  # grid units between rows of added nodes (a Loader's tile with its thumbnail is about 1.6 tall)
# v3.24: added nodes go left of the node and lower, each take a row flowing right toward it (CVT layout, as in
# LTX Inpaint Video): the first row 1.5 below the node, the last node of a row 2 left of it.
COL_GAP = 1.5     # grid units between the nodes of a row
PATCH_DROP = 1.5  # the first row, below the node
PATCH_LEFT = 2    # the last node of a row, left of the node

# Wording added after the user's text. Each entry: (label in the window, key kept in the settings, text).
OUTPAINT_TEMPLATE = (
    "The image has black areas where the picture has been extended. Fill the black areas with a "
    "natural continuation of the scene, matching the perspective, lighting, colour, texture and "
    "grain of the existing picture. Keep the existing picture exactly the same. Do not add any "
    "new text or marks.")
# Added after the user's text for Mode "Fill mask" when there is a prompt and no mask.
PROMPT_TEMPLATE = (
    "Fill any area you change or remove with what would naturally be behind it, matching the "
    "surrounding texture, lighting, colour and grain. Keep everything else in the image exactly "
    "the same: framing, composition, colours, detail and grain. Do not add any new objects, "
    "text or marks.")
# Sent with a mask (the mask is the second image). The first is for "Fill mask" when the masked
# area has a picture in it (a removal), the second for "Prompt only", and for an outpaint (the
# masked area is black) after OUTPAINT_TEMPLATE.
MASK_TEMPLATE = (
    "Image 2 is a black-and-white mask for image 1. Remove whatever is inside the white area of the "
    "mask from image 1 and fill that area with what would naturally be behind it, matching the "
    "surrounding texture, lighting, color and grain. Keep everything outside the white area exactly "
    "the same. Do not add any new objects, text or marks. Return only the edited image 1.")
MASK_NOTE = (
    "Image 2 is a black-and-white mask for image 1. Make the change only inside the white area of the "
    "mask and keep everything outside it exactly the same. Return only the edited image 1.")
MODES = [
    ("Edit the selected node's frame", "edit"),
    ("New image from the prompt", "new"),
]
WORDINGS = [
    ("Fill mask", "fill", PROMPT_TEMPLATE),
    ("Prompt only", "none", ""),
    ("Layers", "layers", ""),  # one request, several images: see LAYERS_TEMPLATE
]
# The Layers mode: the model sends back several images when the prompt asks for layers, the filled-in
# background first and then each item as a PNG with transparency. The "exactly as it is" wording
# matters: without it the model redraws the items (it invented a reflection in a screen).
LAYERS_MODEL = "gemini-nano-banana-3"  # the others send flat pictures
LAYERS_TEMPLATE = (
    "Split image 1 into %d separate raster layers and return them as %d separate images, in back-to-front "
    "order, each one the full canvas with everything at its original position and scale. "
    "Layer 1: the opaque background, %s "
    "Each following layer: only that item, on a transparent background, cut out of image 1 exactly as it "
    "is: the same pixels, reflections, lighting, color and grain. Do not redraw, clean up or add any detail. "
    "%sItems: %s.")
LAYERS_BACKGROUND_FILL = (
    "with the items below removed and the area behind them, including their shadows and reflections, filled "
    "in with what would naturally be there.")
# The Background box has text, for example for a green screen shot. Nano Banana stands the items in the
# scene first, so the floor, scale and light fit (tested 2026-12-10: better than an empty scene on its own).
LAYERS_BACKGROUND_NEW = (
    "which replaces everything in image 1 that is not one of the items below, such as a green screen, with "
    "this new scene: %s. It fills the whole canvas and none of the items are in it, only the empty scene. "
    "Match the light on the items: the same direction, softness, color and contrast. Match the camera that "
    "filmed the items: the same height, angle, lens and scale. Put the ground where the items would stand "
    "on it.")
# "Keep shadows in layers": the background stays clean, each item brings its own soft shadow.
LAYERS_SHADOW_NOTE = (
    "Below each item also keep the contact shadow it casts on the ground, as soft, semi-transparent black "
    "that fades out to fully transparent: only the darkening, with none of the ground's texture, color or "
    "light in it. The background layer has no shadows of the items. ")
SOLID_LOW = 0.9  # with both checkboxes on, the original is used only where a layer is more solid than this
LAYERS_MASK_NOTE = "%s black-and-white mask%s for image 1, used only to point out items; do not return %s."
MAX_LAYERS = 8  # items in one request (the model is made for about 3 to 6 layers)
LAYER_MASKS = 4  # the node's Cutout Mask inputs (Layer Mask before v3.21)
OLD_WORDINGS = {"remove": "fill", "outpaint": "fill"}  # Object removal and Outpainting, before v3.13
CANVAS_SHARE = 0.95  # an outpaint when this share of the masked pixels is black (the Outpaint Canvas)
CANVAS_BLACK = 6     # "black": red and green at most this (0-255)

# Aspect ratios Gemini makes (label, width / height). A frame within 3% of one has it sent.
ASPECTS = [("1:1", 1.0), ("2:3", 2 / 3), ("3:2", 1.5), ("3:4", 0.75), ("4:3", 4 / 3), ("4:5", 0.8),
           ("5:4", 1.25), ("9:16", 9 / 16), ("16:9", 16 / 9), ("21:9", 21 / 9)]

# ---------------------------------------------------------------------------
# CVT window colours: charcoal with teal accents (see the template).
# ---------------------------------------------------------------------------

KEY_SAVED_TEXT = "Key saved in your Keychain. Nothing to enter. Paste a new key here only to replace it."
KEY_MISSING_TEXT = "Paste your Gemini key once. It is kept in your Keychain, not in the script."

WINDOW_STYLE = """
QWidget { background-color: rgb(46, 58, 66); color: rgb(233, 239, 242); }
QLineEdit, QTextEdit, QComboBox {
    background-color: rgb(31, 40, 46); border: 1px solid rgb(76, 95, 107);
    border-radius: 3px; padding: 2px 4px; }
QLineEdit:focus, QTextEdit:focus, QComboBox:focus { border: 1px solid rgb(34, 184, 174); }
QComboBox QAbstractItemView { background-color: rgb(31, 40, 46);
    selection-background-color: rgb(26, 140, 132); }
QPushButton { background-color: rgb(59, 73, 82); border: 1px solid rgb(76, 95, 107);
    border-radius: 4px; padding: 4px 14px; }
QPushButton:hover { background-color: rgb(70, 86, 96); }
QPushButton:pressed { background-color: rgb(50, 62, 70); }
QPushButton:default { background-color: rgb(34, 184, 174); border: 1px solid rgb(34, 184, 174);
    color: rgb(255, 255, 255); }
QPushButton:default:hover { background-color: rgb(46, 204, 193); }
"""
HEADING_STYLE = "color: rgb(95, 224, 212); font-size: 11px; font-weight: bold;"
DIVIDER_STYLE = "min-height: 1px; max-height: 1px; background-color: rgb(76, 95, 107);"
SECTION_LINE_STYLE = (" border-top: 1px solid rgb(76, 95, 107);"
                      " margin-top: 6px; padding-top: 8px;")
HINT_STYLE = "color: rgb(150, 165, 174);"
WARNING_STYLE = "color: rgb(230, 170, 60);"
BIG_DONE_STYLE = "color: rgb(255, 150, 40); font-size: 20px; font-weight: bold;"
BIG_WARNING_STYLE = "color: rgb(230, 170, 60); font-size: 16px; font-weight: bold;"
BIG_FAIL_STYLE = "color: rgb(255, 95, 90); font-size: 18px; font-weight: bold;"

# ---------------------------------------------------------------------------
# Remembered settings (unversioned file, so they carry over between versions).
# The API key is NOT kept here: it lives in the Keychain (see keychain_read), or, only if the
# Keychain cannot be used, in KEY_PATH.
# ---------------------------------------------------------------------------

CVT_DIR = os.path.join(os.path.expanduser("~"), ".cvt")
SETTINGS_PATH = os.path.join(CVT_DIR, SCRIPT_NAME + ".json")
OLD_SETTINGS_PATH = os.path.join(CVT_DIR, OLD_SCRIPT_NAME + ".json")
KEY_PATH = os.path.join(CVT_DIR, "gemini_api_key.txt")  # the old place; a fallback only
KEYCHAIN_SERVICE = "CVT Nano Banana (Gemini key)"
OLD_KEYCHAIN_SERVICE = "CVT Nano Banana Edit Frame (Gemini key)"  # before v3.10; moved over when found
KEYCHAIN_ACCOUNT = "gemini_api_key"
# The characters a Gemini key can have. Anything else (a space, a quote, a line break) is refused before the
# key is stored or sent, so it can never add an option to curl's settings (v3.25).
KEY_PATTERN = re.compile(r"^[A-Za-z0-9._~+/=-]+$")
SECURITY = "/usr/bin/security"


DEFAULT_OUT_DIR = "ProjectMedia:/VFX/Nano Banana/"
OLD_OUT_DIRS = ("ProjectMedia:/CVT_Nano_Banana/", "ProjectMedia:/CVT_Nano_Banana",
                "ProjectMedia:/VFX/nano_banana/", "ProjectMedia:/VFX/nano_banana",  # v2.04-v2.22
                "comp:/nano_banana/", "comp:/nano_banana",
                "ProjectMedia:/VFX/NanoBanana/"
                "%{resolve:Timeline Name}_%{resolve:Source Name}_%{resolve:Timeline Index}/")


def default_settings():
    return {
        "prompt": "",
        "mode": "edit",
        "model": MODELS[0][1],
        "size": SIZES[0],
        "variations": VARIATIONS[0],
        "add_resize": True,
        "auto_close": True,
        "wording": "fill",
        "plate_pixels": False,
        "shadows": False,
        "layers": [""] * MAX_LAYERS,  # the Cutout boxes
        "background": "",             # the Background box
        "output_dir": DEFAULT_OUT_DIR,
    }


def load_settings():
    settings = default_settings()
    path = SETTINGS_PATH if os.path.exists(SETTINGS_PATH) else OLD_SETTINGS_PATH
    try:
        with open(path) as f:
            saved = json.load(f)
    except (OSError, ValueError):
        return settings
    if isinstance(saved, dict):
        for key in settings:
            if key in saved:
                settings[key] = saved[key]
        if "wording" not in saved and saved.get("use_template") is False:
            settings["wording"] = "none"  # the old tick, unticked
        settings["wording"] = OLD_WORDINGS.get(settings["wording"], settings["wording"])
        if "layers" not in saved and settings["wording"] == "layers":  # before v3.20: one line for each layer
            lines = [LAYER_BULLET.sub("", line.strip()).strip() for line in settings["prompt"].splitlines()]
            settings["layers"], settings["prompt"] = [line for line in lines if line], ""
    texts = settings["layers"] if isinstance(settings["layers"], list) else []
    settings["layers"] = ([str(t) for t in texts] + [""] * MAX_LAYERS)[:MAX_LAYERS]
    if settings["output_dir"] in OLD_OUT_DIRS:  # an earlier default
        studio = settings["output_dir"].lower().startswith("comp:")
        settings["output_dir"] = OUT_DIR_STUDIO if studio else DEFAULT_OUT_DIR
    return settings


def save_settings(settings):
    try:
        os.makedirs(CVT_DIR, exist_ok=True)
        with open(SETTINGS_PATH, "w") as f:
            json.dump(settings, f, indent=2)
        os.chmod(SETTINGS_PATH, 0o600)  # Resolve runs scripts with umask 000; only you can change it (v3.25)
    except OSError as e:
        print("%s: could not save settings: %s" % (SCRIPT_TITLE, e))


# ---------------------------------------------------------------------------
# Pure helpers (no Resolve dependency)
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# Window event loops (v3.31)
# ---------------------------------------------------------------------------
# Resolve keeps a script's windows after the script ends. An event from a window made by another
# dispatcher (an earlier window of this run, or of an earlier run) makes RunLoop raise KeyError 'On'
# and the window vanishes. So every window of a run is built on one dispatcher, and the loop is
# started again when such an event stops it.
_DISPATCHER = []


def ui_dispatcher(fusion, bmd):
    """The one UIDispatcher every window of this run is built on."""
    if not _DISPATCHER:
        _DISPATCHER.append(bmd.UIDispatcher(fusion.UIManager))
    return _DISPATCHER[0]


class WindowLoop(object):
    """Runs a window's event loop until exit() is called. A stray event that stops the loop is
    printed and the loop goes on; it gives up only after a minute of nothing but interruptions."""

    def __init__(self, disp):
        self.disp = disp
        self.done = False

    def exit(self):
        self.done = True
        self.disp.ExitLoop()

    def run(self, win):
        give_up_at = time.time() + 60
        while not self.done and time.time() < give_up_at:
            started = time.time()
            try:
                self.disp.RunLoop()
            except Exception as e:  # an event for another window must not end this one
                print("%s: window event loop interrupted (%r); it carries on." % (SCRIPT_TITLE, e))
            if time.time() - started > 2:
                give_up_at = time.time() + 60  # it was working: start the minute again
            if not self.done:
                try:
                    win.Show()
                except Exception:
                    pass
                time.sleep(0.05)
        return self.done


def window_title(name=None):
    """Script name and version first, then the brand."""
    return "%s - v%s  |  %s" % (name or SCRIPT_TITLE, VERSION, BRAND)


def _keychain_find(service):
    try:
        proc = subprocess.run([SECURITY, "find-generic-password", "-a", KEYCHAIN_ACCOUNT,
                               "-s", service, "-w"],
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return ""
    return proc.stdout.decode("utf-8", "replace").strip() if proc.returncode == 0 else ""


def keychain_delete(service=None):
    """Delete the key's Keychain item (KEYCHAIN_SERVICE by default). True if one was deleted."""
    try:
        proc = subprocess.run([SECURITY, "delete-generic-password", "-a", KEYCHAIN_ACCOUNT,
                               "-s", service or KEYCHAIN_SERVICE],
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return False
    return proc.returncode == 0


def keychain_read():
    """The key stored in the login Keychain, or "". A key under the name used before v3.10 is
    moved to the new name."""
    key = _keychain_find(KEYCHAIN_SERVICE)
    if key:
        return key
    old = _keychain_find(OLD_KEYCHAIN_SERVICE)
    if old and keychain_write(old):
        keychain_delete(OLD_KEYCHAIN_SERVICE)
    return old


def forget_key():
    """Remove the Gemini key from this Mac: both Keychain names and the old key file. Returns the
    list of what was removed."""
    removed = []
    for service in (KEYCHAIN_SERVICE, OLD_KEYCHAIN_SERVICE):
        while keychain_delete(service):  # in case it is in more than one keychain
            removed.append("the Keychain item \"%s\"" % service)
    if os.path.exists(KEY_PATH):
        try:
            os.remove(KEY_PATH)
            removed.append(KEY_PATH)
        except OSError:
            pass
    return removed


def keychain_write(key):
    """Store the key in the login Keychain. True only if it reads back the same.

    The key goes in on stdin to `security -i`, never on a command line, so it does not show in
    the process list."""
    key = (key or "").strip()
    if not key or not KEY_PATTERN.match(key):
        return False
    command = 'add-generic-password -a "%s" -s "%s" -w "%s" -U\n' % (
        KEYCHAIN_ACCOUNT, KEYCHAIN_SERVICE, key)
    try:
        proc = subprocess.run([SECURITY, "-i"], input=command.encode("utf-8"),
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=15)
    except (OSError, subprocess.SubprocessError):
        return False
    return proc.returncode == 0 and keychain_read() == key


def load_api_key(typed=""):
    """The key typed in the window, else GEMINI_API_KEY, else the Keychain, else the old key file
    (which is moved into the Keychain and deleted)."""
    typed = (typed or "").strip()
    if typed:
        return typed
    env = os.environ.get("GEMINI_API_KEY", "").strip()
    if env:
        return env
    stored = keychain_read()
    if stored:
        return stored
    try:
        with open(KEY_PATH) as f:
            old = f.read().strip()
    except OSError:
        return ""
    if old and keychain_write(old):  # moved: the file is not needed any more
        try:
            os.remove(KEY_PATH)
            print("%s: moved the Gemini key from %s into your Keychain and deleted the file."
                  % (SCRIPT_TITLE, KEY_PATH))
        except OSError:
            pass
    return old


def save_api_key(key):
    """Keep the key in the Keychain. Returns "keychain", or "file" if the Keychain could not be used
    and the key went into a file only the user can read."""
    key = (key or "").strip()
    if keychain_write(key):
        try:
            os.remove(KEY_PATH)  # an older copy in the file is no longer wanted
        except OSError:
            pass
        return "keychain"
    try:
        os.makedirs(CVT_DIR, exist_ok=True)
        fd = os.open(KEY_PATH, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w") as f:
            f.write(key)
        print("%s: the Keychain could not be used, so the key was saved in %s." % (SCRIPT_TITLE, KEY_PATH))
        return "file"
    except OSError as e:
        print("%s: could not save the API key: %s" % (SCRIPT_TITLE, e))
        return ""


def safe_name(text):
    """Letters, digits, dot, dash and underscore only, so the name is safe as a file name."""
    cleaned = "".join(c if (c.isalnum() or c in "._-") else "_" for c in (text or ""))
    return cleaned.strip("_") or "project"


def nearest_aspect(size, tolerance=0.03):
    """The Gemini aspect ratio label (such as "16:9") that (width, height) is within `tolerance` of, or None."""
    try:
        ratio = size[0] / float(size[1])
    except (TypeError, ZeroDivisionError, IndexError):
        return None
    label, value = min(ASPECTS, key=lambda a: abs(math.log(ratio / a[1])))
    return label if abs(ratio / value - 1) <= tolerance else None


def build_request_body(prompt, image_bytes, mime, size, aspect=None, extra_images=()):
    """The JSON for generateContent: the prompt plus the frame to edit (none for a new image) and
    any extra images, such as the mask, given as (bytes, mime)."""
    # PNG: the default, JPEG, keeps color at half resolution. Every model takes this (tested 2026-12-10).
    config = {"responseModalities": ["TEXT", "IMAGE"],
              "responseFormat": {"image": {"mimeType": "IMAGE_PNG"}}}
    image_config = {}
    if size and size != "Default":
        image_config["imageSize"] = size
    if aspect:
        image_config["aspectRatio"] = aspect
    if image_config:
        config["imageConfig"] = image_config
    parts = [{"text": prompt}]
    images = ([(image_bytes, mime)] if image_bytes else []) + list(extra_images)
    for data, kind in images:
        parts.append({"inline_data": {"mime_type": kind,
                                      "data": base64.b64encode(data).decode("ascii")}})
    return {"contents": [{"parts": parts}], "generationConfig": config}


def png_first_channel(data, channel=0):
    """(width, height, rows) for a PNG: rows is one bytearray per row (top first) holding the first
    channel (red, or grey) as 0-255, or the channel given (1 green, 2 blue). Only what Fusion's
    Saver writes (no interlace)."""
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG")
    pos, idat, header = 8, [], None
    while pos + 8 <= len(data):
        length, kind = struct.unpack(">I4s", data[pos:pos + 8])
        chunk = data[pos + 8:pos + 8 + length]
        if kind == b"IHDR":
            header = struct.unpack(">IIBBBBB", chunk)
        elif kind == b"IDAT":
            idat.append(chunk)
        elif kind == b"IEND":
            break
        pos += 12 + length
    if not header:
        raise ValueError("no PNG header")
    width, height, depth, colour, _, _, interlace = header
    channels = {0: 1, 2: 3, 4: 2, 6: 4}.get(colour)
    if channels is None or depth not in (8, 16) or interlace:
        raise ValueError("unsupported PNG (colour type %d, %d bit)" % (colour, depth))
    if channel >= channels:
        raise ValueError("the PNG has no channel %d" % channel)
    bpp = channels * depth // 8
    stride = width * bpp
    raw = zlib.decompress(b"".join(idat))
    rows, prev = [], bytearray(stride)
    for y in range(height):
        start = y * (stride + 1)
        kind = raw[start]
        line = bytearray(raw[start + 1:start + 1 + stride])
        if kind == 1:
            for i in range(bpp, stride):
                line[i] = (line[i] + line[i - bpp]) & 255
        elif kind == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 255
        elif kind == 3:
            for i in range(stride):
                left = line[i - bpp] if i >= bpp else 0
                line[i] = (line[i] + ((left + prev[i]) >> 1)) & 255
        elif kind == 4:
            for i in range(stride):
                a = line[i - bpp] if i >= bpp else 0
                b = prev[i]
                c = prev[i - bpp] if i >= bpp else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pred = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pred) & 255
        rows.append(line[channel * depth // 8::bpp])  # the channel's first byte (high byte at 16 bit)
        prev = line
    return width, height, rows


def mask_bounds(width, height, rows, threshold=8):
    """(x0, y0, x1, y1) of the pixels brighter than `threshold` (x1, y1 one past the end, y from the
    top), or None when the mask is empty."""
    x0, y0, x1, y1 = width, height, -1, -1
    for y, row in enumerate(rows):
        lit = [x for x, v in enumerate(row) if v > threshold]
        if lit:
            y0, y1 = min(y0, y), y
            x0, x1 = min(x0, lit[0]), max(x1, lit[-1])
    if x1 < 0:
        return None
    return x0, y0, x1 + 1, y1 + 1


def crop_box(frame_w, frame_h, bounds, pad=MASK_PAD, min_size=MIN_CROP):
    """The area to send around a mask: (x, y, w, h) with y from the top, plus the Gemini aspect
    ratio label it matches (or None when the frame edge got in the way).

    Leaves room around the mask, grows to at least `min_size`, then to the nearest Gemini shape,
    and stays inside the frame."""
    bx0, by0, bx1, by1 = bounds
    bw, bh = max(1, bx1 - bx0), max(1, by1 - by0)
    room = max(48, int(pad * max(bw, bh)))
    w, h = bw + 2 * room, bh + 2 * room
    if max(w, h) < min_size:
        grow = min_size / float(max(w, h))
        w, h = w * grow, h * grow
    label, value = min(ASPECTS, key=lambda a: abs(math.log((w / float(h)) / a[1])))
    if w / float(h) < value:
        w = h * value
    else:
        h = w / value
    w, h = int(round(min(w, frame_w))), int(round(min(h, frame_h)))
    cx, cy = (bx0 + bx1) / 2.0, (by0 + by1) / 2.0
    x = int(round(min(max(cx - w / 2.0, 0), frame_w - w)))
    y = int(round(min(max(cy - h / 2.0, 0), frame_h - h)))
    # The frame edge may have changed the shape: name the Gemini shape it is now, if any.
    exact = [a for a in ASPECTS if abs((w / float(h)) / a[1] - 1) <= 0.01]
    return (x, y, w, h), (exact[0][0] if exact else None)


def extract_result(response):
    """Pull the edited image out of a generateContent reply.

    Returns (image_bytes, mime, note, error). The note is any text the model
    sent back; error is a plain-language reason when there is no image."""
    if not isinstance(response, dict):
        return None, None, "", "unexpected reply from Gemini"
    if "error" in response:
        err = response["error"]
        msg = err.get("message") if isinstance(err, dict) else str(err)
        return None, None, "", "Gemini returned an error: %s" % msg
    candidates = response.get("candidates") or []
    if not candidates:
        block = (response.get("promptFeedback") or {}).get("blockReason")
        if block:
            return None, None, "", "the prompt or frame was blocked (%s)" % block
        return None, None, "", "Gemini sent no result"
    cand = candidates[0]
    parts = (cand.get("content") or {}).get("parts") or []
    note = " ".join(p["text"].strip() for p in parts if p.get("text")).strip()
    for part in parts:
        data = part.get("inlineData") or part.get("inline_data")
        if data and data.get("data"):
            mime = data.get("mimeType") or data.get("mime_type") or "image/png"
            return base64.b64decode(data["data"]), mime, note, ""
    reason = cand.get("finishReason") or "no image in the reply"
    if note:
        reason = "%s. Gemini said: %s" % (reason, note)
    return None, None, note, reason


def extract_images(response):
    """Every image of a generateContent reply, in order (the Layers mode gets several).

    Returns ([(bytes, mime)], note, error), as extract_result."""
    first, mime, note, error = extract_result(response)
    if error:
        return [], note, error
    images = []
    for part in (response["candidates"][0].get("content") or {}).get("parts") or []:
        data = part.get("inlineData") or part.get("inline_data")
        if data and data.get("data") and not part.get("thought"):
            images.append((base64.b64decode(data["data"]),
                           data.get("mimeType") or data.get("mime_type") or "image/png"))
    return images or [(first, mime)], note, ""


def more_images_note(response):
    """A note when a reply has more images than the one that is kept, or ""."""
    count = len(extract_images(response)[0])
    return "" if count < 2 else ("%d images came back and only the first is kept; use Mode Layers to get "
                                 "them all." % count)


def png_has_alpha(data):
    """True for a PNG with an alpha channel (colour type 4 or 6), given its first bytes."""
    return len(data) > 25 and data[:8] == b"\x89PNG\r\n\x1a\n" and data[25] in (4, 6)


LAYER_MASK_LINE = re.compile(r"^mask\s*(\d+)\b\s*[:.,)=-]*\s*(.*)$", re.IGNORECASE)
LAYER_BULLET = re.compile(r"^(?:[-*\u2022]+|\(?\d{1,2}[.):])\s+")


LAYER_NAME_STOPS = ("with", "in", "on", "at", "of", "by", "from", "and", "behind", "under", "near", "next",
                    "that", "which")


def check_layers(items):
    if not items:
        return [], ("Say what to cut out, in a Cutout box for each item (Cutout 1 is the one furthest back), or "
                    "connect a mask for each.")
    if len(items) > MAX_LAYERS:
        return [], "That is %d layers; ask for at most %d at a time." % (len(items), MAX_LAYERS)
    return items, ""


def plan_layer_boxes(texts, mask_numbers):
    """The items for the Layers mode, back to front: [{"text", "mask"}] (mask: a mask's number or None),
    and an error. One box is one layer, however long its text is and whatever Returns are in it; box 2
    goes with mask 2. Empty boxes without a mask are skipped; masks past the last box follow, in front."""
    items = []
    for n, text in enumerate(texts, 1):
        text = " ".join((text or "").split()).rstrip(".")
        mask = n if n in mask_numbers else None
        if text or mask:
            items.append({"text": text, "mask": mask})
    items += [{"text": "", "mask": n} for n in mask_numbers if n > len(texts)]
    return check_layers(items)


def plan_layers(prompt, mask_numbers):
    """The same from the one prompt box of a node added before v3.20. Each line is an item; "mask 2: the
    vase" is mask 2, named; masks no line mentions follow, in front of the rest."""
    items, used = [], set()
    for line in (prompt or "").splitlines():
        line = LAYER_BULLET.sub("", line.strip()).strip()
        if not line:
            continue
        match = LAYER_MASK_LINE.match(line)
        if match:
            number = int(match.group(1))
            if number not in mask_numbers:
                return [], "The prompt names mask %d, but there is no mask %d." % (number, number)
            if number in used:
                return [], "The prompt names mask %d twice: give each mask one line." % number
            used.add(number)
            items.append({"text": match.group(2).strip().rstrip("."), "mask": number})
        else:
            items.append({"text": line.rstrip("."), "mask": None})
    items += [{"text": "", "mask": n} for n in mask_numbers if n not in used]
    return check_layers(items)


def layers_prompt(items, mask_numbers, shadows=False, background=""):
    """The text to send. `background`: the new background's description, or "" to fill it in. Image 1 is the frame; the masks follow in the order of `mask_numbers`."""
    wanted = []
    for n, item in enumerate(items, 2):
        text = item["text"]
        if item["mask"] is not None:
            where = "inside the white area of the mask in image %d" % (mask_numbers.index(item["mask"]) + 2)
            text = "%s, which is %s" % (text, where) if text else "the object " + where
        wanted.append("(%d) %s" % (n, text))
    background = " ".join((background or "").split()).rstrip(".")
    prompt = LAYERS_TEMPLATE % (
        len(items) + 1, len(items) + 1,
        LAYERS_BACKGROUND_NEW % background if background else LAYERS_BACKGROUND_FILL,
        LAYERS_SHADOW_NOTE if shadows else "", "; ".join(wanted))
    if mask_numbers:
        last = len(mask_numbers) + 1
        many = last > 2
        prompt += " " + LAYERS_MASK_NOTE % (
            "Images 2 to %d are" % last if many else "Image 2 is a", "s" if many else "",
            "them" if many else "it")
    return prompt


def layer_names(items):
    """A short name for each layer's file and nodes: background, cutout1_desk_chair ... Never ends in a
    digit (Fusion would read the file as one frame of a sequence)."""
    names = ["background"]
    for n, item in enumerate(items, 1):
        words = re.sub(r"[^a-z0-9]+", " ", item["text"].lower()).split()
        while words and words[0] in ("the", "a", "an"):
            words = words[1:]
        slug = ""
        for word in words:
            if slug and word in LAYER_NAME_STOPS:  # "front iMac with its stand" -> front_imac
                break
            if slug and len(slug) + len(word) > 23:
                break
            slug = (slug + "_" + word).strip("_")[:24]
        slug = slug or ("mask" if item["mask"] is not None else "item")
        if slug[-1].isdigit():
            slug += "_layer"
        names.append("cutout%d_%s" % (n, slug))
    return names


def layer_comments(items, background=""):
    """The text for each layer's Loader Comments, in the order of layer_names: the Background box for the
    background layer, then each cutout's description ("" where nothing was typed). v3.32."""
    return [(background or "").strip()] + [(item.get("text") or "").strip() for item in items]


def extension_for(mime):
    return {"image/png": ".png", "image/jpeg": ".jpg", "image/webp": ".webp"}.get(mime, ".png")


# ---------------------------------------------------------------------------
# Gemini request (curl: ships with macOS and uses the system certificates)
# ---------------------------------------------------------------------------


def call_gemini(model, key, body, tick=None):
    """POST the request. Returns (response_dict, error_text).

    tick(), if given, is called about ten times a second while waiting, so the window can repaint."""
    body_path = out_path = None
    if not KEY_PATTERN.match(key or ""):
        return None, ("that API key has characters a Gemini key never has (a space, a quote or a line "
                      "break), so nothing was sent: paste it again")
    try:
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump(body, f)
            body_path = f.name
        # The key goes in on stdin as a curl config line, so it never shows in the process list.
        config = 'header = "x-goog-api-key: %s"\n' % key.replace("\\", "\\\\").replace('"', '\\"')
        cmd = ["/usr/bin/curl", "-sS", "--max-time", "360", "-X", "POST", API_URL % model,
               "-H", "Content-Type: application/json", "-K", "-", "--data-binary", "@" + body_path]
        out_f = tempfile.NamedTemporaryFile(delete=False, suffix=".out")
        out_path = out_f.name
        err_f = tempfile.TemporaryFile()
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=out_f, stderr=err_f)
        proc.stdin.write(config.encode("utf-8"))
        proc.stdin.close()
        started = time.time()
        while proc.poll() is None:
            if tick is not None:
                if tick() is False:
                    proc.kill()
                    return None, "cancelled"
            else:
                time.sleep(0.1)
            if time.time() - started > 400:
                proc.kill()
                return None, "the request took too long"
        out_f.close()
        err_f.seek(0)
        stderr_bytes = err_f.read()
        with open(out_path, "rb") as f:
            stdout_bytes = f.read()
        returncode = proc.returncode
    except (OSError, subprocess.SubprocessError) as e:
        return None, "could not run curl: %s" % e
    finally:
        for leftover in (body_path, out_path):
            if leftover:
                try:
                    os.remove(leftover)
                except OSError:
                    pass
    if returncode != 0:
        detail = stderr_bytes.decode("utf-8", "replace").strip() or "curl exit code %d" % returncode
        return None, "the request failed: %s" % detail
    try:
        return json.loads(stdout_bytes.decode("utf-8", "replace")), ""
    except ValueError:
        return None, "Gemini sent a reply that is not JSON"


# ---------------------------------------------------------------------------
# Window placement (centred on the screen Resolve is on)
# ---------------------------------------------------------------------------


def screen_area():
    """(left, top, width, height) of the screen, minus the menu bar, in points, or None."""
    script = ("ObjC.import('AppKit'); var p = $.NSScreen.screens.objectAtIndex(0).frame; "
              "var v = $.NSScreen.mainScreen.visibleFrame; "
              "[p.size.height, v.origin.x, v.origin.y, v.size.width, v.size.height].join(',')")
    try:
        proc = subprocess.run(["osascript", "-l", "JavaScript", "-e", script],
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=3)
        primary_h, vx, vy, vw, vh = (float(v) for v in proc.stdout.decode().strip().split(","))
    except (OSError, ValueError, subprocess.SubprocessError):
        return None
    return int(vx), int(primary_h - vy - vh), int(vw), int(vh)


def centered_geometry(width, height):
    """UI Manager Geometry [x, y, w, h] that centres a window on the screen."""
    area = screen_area()
    if not area:
        return [300, 200, width, height]
    left, top, screen_w, screen_h = area
    width, height = min(width, screen_w - 40), min(height, screen_h - 40)
    return [left + (screen_w - width) // 2, top + (screen_h - height) // 2, width, height]


def section_heading(ui, title, first=False):
    style = HEADING_STYLE if first else HEADING_STYLE + SECTION_LINE_STYLE
    return ui.Label({"Text": title.upper(), "Weight": 0, "StyleSheet": style})


def button_divider(ui, width):
    return [
        ui.VGap(4, 0),
        ui.Label({"Weight": 0, "Text": "", "StyleSheet": DIVIDER_STYLE,
                  "MinimumSize": [width, 1], "MaximumSize": [4000, 1]}),
        ui.VGap(4, 0),
    ]


def host_is_resolve(fusion):
    """True on the Fusion page in DaVinci Resolve, False in Fusion Studio."""
    if globals().get("resolve") is not None:
        return True
    try:
        return fusion.GetResolve() is not None
    except Exception:
        return False


OUT_DIR_RESOLVE = DEFAULT_OUT_DIR
OUT_DIR_STUDIO = "comp:/Nano Banana/"


def default_out_dir(is_resolve):
    return OUT_DIR_RESOLVE if is_resolve else OUT_DIR_STUDIO


def unmapped(path):
    """True when a path still has a path name this app does not know (ProjectMedia: in Fusion
    Studio) or a %{...} token, so it is not a real folder."""
    return (":" in path and not path.startswith("/")) or "%{" in path


def host_out_dir(fusion, comp, text, is_resolve):
    """The real output folder for `text`, or this app's own default when `text` only means something
    in the other app (the settings file is shared by Resolve and Fusion Studio). Returns
    (folder, text used)."""
    text = text or default_out_dir(is_resolve)
    if is_resolve and text.lower().startswith("comp:"):  # in Resolve that is its Templates folder
        text = default_out_dir(is_resolve)
    out_dir = real_path(fusion, text, comp)
    if unmapped(out_dir) and text != default_out_dir(is_resolve):
        text = default_out_dir(is_resolve)
        out_dir = real_path(fusion, text, comp)
    return out_dir, text


def real_path(fusion, text, comp=None):
    """Turn a typed path (a Resolve path name such as ProjectMedia:/Stills/, or ~) into a real one."""
    text = (text or "").strip()
    if ":" in text and not text.startswith(("/", "~")):
        try:
            mapped = (comp or fusion).MapPath(text)
        except Exception:
            mapped = None
        if mapped and mapped != text:
            text = str(mapped)
    return os.path.expanduser(text)


# ---------------------------------------------------------------------------
# Resolve
# ---------------------------------------------------------------------------


def get_resolve():
    """Return the Resolve application object, or None if it can't be reached."""
    injected = globals().get("resolve")
    if injected is not None:
        return injected

    api = os.environ.get(
        "RESOLVE_SCRIPT_API",
        "/Library/Application Support/Blackmagic Design/DaVinci Resolve/Developer/Scripting",
    )
    lib = os.environ.get(
        "RESOLVE_SCRIPT_LIB",
        "/Applications/DaVinci Resolve/DaVinci Resolve.app/Contents/Libraries/Fusion/fusionscript.so",
    )
    os.environ["RESOLVE_SCRIPT_API"] = api
    os.environ["RESOLVE_SCRIPT_LIB"] = lib
    modules = os.path.join(api, "Modules")
    if modules not in sys.path:
        sys.path.append(modules)

    try:
        import DaVinciResolveScript as dvr_script
    except ImportError:
        print("%s: could not import DaVinciResolveScript. Is DaVinci Resolve Studio installed?"
              % SCRIPT_TITLE)
        return None
    return dvr_script.scriptapp("Resolve")


def parent_bin_name(names):
    """The top-level bin to hold the VFX bin: the first whose name has the word FINISHING (05 FINISHING),
    or None. The same rule as Fusion Handles Timeline and Render Plus, so all share one VFX bin."""
    for name in names:
        if re.search(r"(^|[^A-Za-z])%s([^A-Za-z]|$)" % PARENT_BIN, name or "", re.IGNORECASE):
            return name
    return None


def pool_bin(media_pool):
    """(folder, path text) of the Nano Banana bin inside the VFX bin, each made if needed."""
    root = media_pool.GetRootFolder()
    parent_name = parent_bin_name([f.GetName() for f in root.GetSubFolderList() or []])
    folder, path = root, []
    for name in ([parent_name] if parent_name else []) + [VFX_BIN, IMAGES_BIN]:
        child = next((f for f in folder.GetSubFolderList() or [] if f.GetName() == name), None)
        child = child or media_pool.AddSubFolder(folder, name)
        if not child:
            raise RuntimeError("the %s bin could not be made" % name)
        folder = child
        path.append(name)
    return folder, " > ".join(path)


# How a Nano Banana picture (sRGB) is tagged in the media pool of a color-managed project (v3.33):
# choices tried in turn, each a list of (clip property, value), kept only when Resolve reads it back.
SRGB_TAGS = {
    # Inverse Display D65 > Inverse sRGB Piecewise in the menu: the picture looks as Gemini made it (v3.34,
    # Chadwick's choice; v3.33 used sRGB (Texture) - CSC).
    "aces": [[("IDT", "Inverse sRGB Piecewise")]],
    "rcm": [[("Input Color Space", "sRGB")],
            [("Input Color Space", "Rec.709"), ("Input Gamma", "sRGB")]],
}


def color_mode(text):
    """"aces", "rcm" (DaVinci color managed) or None, from the project's colorScienceMode."""
    mode = (text or "").lower()
    if mode.startswith("aces"):
        return "aces"
    if "colormanaged" in mode:
        return "rcm"
    return None


def tag_srgb(clip, mode):
    """Tag a media pool clip as sRGB for color management `mode`. Returns True when a choice stuck."""
    for choice in SRGB_TAGS.get(mode, []):
        try:
            if all(clip.SetClipProperty(key, value) and clip.GetClipProperty(key) == value
                   for key, value in choice):
                return True
        except Exception:
            pass
    return False


def add_to_media_pool(fusion, paths):
    """Resolve only: import the saved images into the Nano Banana bin, so an editor can browse them on
    the Edit page. Returns (what to add to the result text, problem). Never stops the job: the images
    are already saved and in the comp."""
    if not paths or not host_is_resolve(fusion):
        return "", ""
    media_pool = current = None
    try:
        project = get_resolve().GetProjectManager().GetCurrentProject()
        media_pool = project.GetMediaPool()
        mode = color_mode(project.GetSetting("colorScienceMode"))
        current = media_pool.GetCurrentFolder()
        folder, where = pool_bin(media_pool)
        there = {clip.GetClipProperty("File Path") for clip in folder.GetClipList() or []}
        wanted = [p for p in paths if p not in there]
        media_pool.SetCurrentFolder(folder)
        # One at a time, so Resolve never reads the names as an image sequence.
        failed, untagged = [], []
        for p in wanted:
            clips = media_pool.ImportMedia([p])
            if not clips:
                failed.append(os.path.basename(p))
            elif mode and not tag_srgb(clips[0], mode):  # color managed: the pictures are sRGB
                untagged.append(os.path.basename(p))
        if failed:
            return "", "not added to the media pool: %s" % ", ".join(failed)
        if untagged:
            return (" Also in the media pool bin %s." % where,
                    "could not tag as sRGB in the media pool (set it in Clip Attributes): %s" % ", ".join(untagged))
        return " Also in the media pool bin %s%s." % (where, " (tagged sRGB)" if mode and wanted else ""), ""
    except Exception as e:
        return "", "could not add the images to the media pool: %s" % e
    finally:
        try:
            if current:
                media_pool.SetCurrentFolder(current)
        except Exception:
            pass


def deselect_all(comp):
    """Nothing selected, so a tool added now is not wired (or merged) into the selected one."""
    try:
        comp.CurrentFrame.FlowView.Select()
    except Exception:
        pass


def render_node_frame(comp, frame, out_base, tool=None, formats=None):
    """Render `tool` (default: the active node) at `frame` with a temporary Saver. Returns
    (path or None, mime, error).

    The Saver adds its own frame number to the name, so the file is found again with a glob."""
    tool = tool or comp.ActiveTool
    if tool is None:
        return None, None, "Click the node whose output you want to edit first."
    if out_base[-1:].isdigit():  # the Saver would take "ref2" as frame 2 and write ref1007 instead
        out_base += "_"

    # The render below sets the render range to the one frame: remember it, put it back after.
    try:
        attrs = comp.GetAttrs()
        old_range = (attrs.get("COMPN_RenderStart"), attrs.get("COMPN_RenderEnd"))
    except Exception:
        old_range = (None, None)

    # Switch off the other Savers for this one render, then put them back.
    others = []
    try:
        for other in (comp.GetToolList(False, "Saver") or {}).values():
            try:
                others.append((other, other.GetAttrs("TOOLB_PassThrough")))
            except Exception:
                pass
    except Exception:
        pass

    deselect_all(comp)
    comp.Lock()  # stops Fusion Studio opening a Save File browser for the new Saver
    try:
        saver = comp.AddTool("Saver", *OUT_OF_VIEW)
    finally:
        comp.Unlock()
    if saver is None:
        return None, None, "Could not add a Saver to the comp."
    flat = None
    try:
        try:
            saver.SetAttrs({"TOOLS_Name": TEMP_SAVER_NAME})
        except Exception:
            pass
        # Gemini cannot use an alpha, so the frame is sent flattened onto black (the black is what an
        # outpaint fills). A temporary Channel Booleans sets the alpha to white.
        deselect_all(comp)
        comp.Lock()
        try:
            flat = comp.AddTool("ChannelBoolean", *OUT_OF_VIEW)
        finally:
            comp.Unlock()
        if flat is not None:
            try:
                flat.SetAttrs({"TOOLS_Name": TEMP_FLATTEN_NAME})
                flat.SetInput("ToRed", 5, 0)
                flat.SetInput("ToGreen", 6, 0)
                flat.SetInput("ToBlue", 7, 0)
                flat.SetInput("ToAlpha", 16, 0)
                flat.ConnectInput("Background", tool)
            except Exception:
                try:
                    flat.Delete()
                except Exception:
                    pass
                flat = None
        saver.ConnectInput("Input", flat if flat is not None else tool)
        for other, _ in others:
            if other is not saver:
                other.SetAttrs({"TOOLB_PassThrough": True})
        for ext, mime in (formats or ((".png", "image/png"), (".jpg", "image/jpeg"))):
            for stale in glob.glob(out_base + "*"):
                try:
                    os.remove(stale)
                except OSError:
                    pass
            comp.Lock()
            try:
                saver.SetInput("Clip", out_base + ext, 0)
            finally:
                comp.Unlock()
            comp.Render({"Start": frame, "End": frame, "Wait": True, "Quiet": True, "ShowProgress": False})
            dismiss_render_dialog(None, comp, tries=5)  # close its Render completed box at once
            found = sorted(glob.glob(out_base + "*" + ext))
            if not found:
                return None, None, "The Saver did not write a frame."
            if os.path.getsize(found[0]) <= MAX_INLINE_BYTES:
                return found[0], mime, ""
        return None, None, "The frame is too large to send. Lower the comp resolution (or use Proxy)."
    finally:
        if old_range[0] is not None and old_range[1] is not None:
            try:
                comp.SetAttrs({"COMPN_RenderStart": old_range[0], "COMPN_RenderEnd": old_range[1]})
            except Exception:
                pass
        for other, was in others:
            if other is not saver:
                try:
                    other.SetAttrs({"TOOLB_PassThrough": bool(was)})
                except Exception:
                    pass
        try:
            saver.Delete()
        except Exception:
            pass
        try:
            if flat is not None:
                flat.Delete()
        except Exception:
            pass


def is_mask_tool(tool):
    """True for Fusion's mask nodes (Polygon, B-Spline, Ellipse, Rectangle, Magic Mask ...)."""
    try:
        reg = tool.GetAttrs("TOOLS_RegID") or ""
    except Exception:
        return False
    return reg.endswith("Mask") or "magicmask" in reg.lower()


def pick_nodes(comp):
    """(plate, mask) from the selection: the mask is a selected mask node (or, with exactly two
    nodes selected and neither a mask node, the one that is not active); the plate is the active
    node, or the other selected node. mask is None when only one node is selected."""
    try:
        selected = list((comp.GetToolList(True) or {}).values())
    except Exception:
        selected = []
    active = comp.ActiveTool
    if active is not None and all(t.Name != active.Name for t in selected):
        selected.append(active)
    if len(selected) < 2:
        return (selected[0] if selected else active), None
    masks = [t for t in selected if is_mask_tool(t)]
    others = [t for t in selected if not is_mask_tool(t)]
    if masks and others:
        plate = active if (active is not None and not is_mask_tool(active)) else others[0]
        mask = next((m for m in masks if active is None or m.Name != active.Name), masks[0])
        return plate, mask
    if len(selected) == 2 and active is not None:
        mask = next(t for t in selected if t.Name != active.Name)
        return active, mask
    return active or selected[0], None


def pick_layer_nodes(comp):
    """(plate, [mask nodes]) from the selection for the Layers mode: every selected mask node counts."""
    plate, mask = pick_nodes(comp)
    try:
        selected = list((comp.GetToolList(True) or {}).values())
    except Exception:
        selected = []
    masks = [t for t in selected if is_mask_tool(t)]
    if plate is not None and is_mask_tool(plate):
        plate = next((t for t in selected if not is_mask_tool(t)), None)
    if mask is not None and all(t.Name != mask.Name for t in masks):
        masks.append(mask)
    return plate, sorted((t for t in masks if plate is None or t.Name != plate.Name), key=lambda t: t.Name)


def tool_image_size(comp, tool, frame):
    """(width, height) of a node's output at `frame`, else the comp's frame format, else None."""
    try:
        img = tool.FindMainOutput(1).GetValue(frame)
        if img and img.Width and img.Height:
            return int(img.Width), int(img.Height)
    except Exception:
        pass
    try:
        w = comp.GetPrefs("Comp.FrameFormat.Width")
        h = comp.GetPrefs("Comp.FrameFormat.Height")
        if w and h:
            return int(w), int(h)
    except Exception:
        pass
    return None


OUT_OF_VIEW = (-5000, -5000)  # where temporary nodes go: far outside the nodes, so they are not seen
                               # (-32768, -32768 lets Fusion place them beside the selection)


def _temp_tool(comp, reg_id, name):
    deselect_all(comp)
    comp.Lock()
    try:
        tool = comp.AddTool(reg_id, *OUT_OF_VIEW)
    finally:
        comp.Unlock()
    if tool is not None:
        try:
            tool.SetAttrs({"TOOLS_Name": name})
        except Exception:
            pass
    return tool


def _delete(*tools):
    for tool in tools:
        try:
            if tool is not None:
                tool.Delete()
        except Exception:
            pass


def render_masked_frame(comp, frame, plate, mask, work_dir, base):
    """Render the plate and the mask (white on black) cropped around the mask.

    Returns (plate_bytes, plate_mime, mask_bytes, geometry, aspect, error): geometry is
    (x_offset, y_offset, crop_w, crop_h, plate_w, plate_h) with Fusion's offsets (y from the bottom)."""
    size = tool_image_size(comp, plate, frame)
    if not size:
        return None, None, None, None, None, "Could not read the size of node '%s'." % plate.Name
    plate_w, plate_h = size
    paint = crop = None
    try:
        # The mask as a white Background seen through it: white where the mask is, black elsewhere.
        paint = _temp_tool(comp, "Background", TEMP_MASK_NAME)
        if paint is None:
            return None, None, None, None, None, "Could not add a Background node for the mask."
        paint.SetInput("UseFrameFormatSettings", 0, 0)
        for channel in ("TopLeftRed", "TopLeftGreen", "TopLeftBlue", "TopLeftAlpha"):
            paint.SetInput(channel, 1.0, 0)
        paint.ConnectInput("EffectMask", mask)

        # 1. A small render of the mask, to find where it is (made at full size, then shrunk: Fusion does
        # not scale a picture or Magic Mask used as a mask).
        probe_h = max(1, int(round(MASK_PROBE_WIDTH * plate_h / float(plate_w))))
        paint.SetInput("Width", plate_w, 0)
        paint.SetInput("Height", plate_h, 0)
        small = shrink_to(comp, paint, MASK_PROBE_WIDTH, probe_h)
        try:
            path, _, error = render_node_frame(comp, frame, os.path.join(work_dir, base + "_probe"), small)
        finally:
            _delete(small)
        if not path:
            return None, None, None, None, None, "Could not render the mask: %s" % error
        with open(path, "rb") as f:
            pw, ph, rows = png_first_channel(f.read())
        bounds = mask_bounds(pw, ph, rows)
        if not bounds:
            return None, None, None, None, None, ("The mask '%s' is empty on this frame." % mask.Name)
        sx, sy = plate_w / float(pw), plate_h / float(ph)
        bounds = (max(0, int(bounds[0] * sx) - 2), max(0, int(bounds[1] * sy) - 2),
                  min(plate_w, int(math.ceil(bounds[2] * sx)) + 2),
                  min(plate_h, int(math.ceil(bounds[3] * sy)) + 2))
        (cx, cy, cw, ch), aspect = crop_box(plate_w, plate_h, bounds)
        y_offset = plate_h - (cy + ch)  # Fusion counts from the bottom

        # 2. The plate and the full-size mask, both through the same temporary Crop.
        crop = _temp_tool(comp, "Crop", TEMP_CROP_NAME)
        if crop is None:
            return None, None, None, None, None, "Could not add a Crop node."
        crop.SetInput("KeepCentered", 0, 0)
        crop.SetInput("XOffset", cx, 0)
        crop.SetInput("YOffset", y_offset, 0)
        crop.SetInput("XSize", cw, 0)
        crop.SetInput("YSize", ch, 0)
        results = []
        for source, tag in ((plate, "_plate"), (paint, "_mask")):
            crop.ConnectInput("Input", source)
            path, mime, error = render_node_frame(comp, frame, os.path.join(work_dir, base + tag), crop)
            if not path:
                return None, None, None, None, None, "Could not render the %s: %s" % (tag[1:], error)
            with open(path, "rb") as f:
                results.append((f.read(), mime))
        (plate_bytes, plate_mime), (mask_bytes, _) = results
        return (plate_bytes, plate_mime, mask_bytes, (cx, y_offset, cw, ch, plate_w, plate_h),
                aspect, "")
    except ValueError as e:
        return None, None, None, None, None, "Could not read the mask render: %s" % e
    finally:
        _delete(crop, paint)


def dismiss_render_dialog(fusion, comp, tries=12):
    """Click OK on Fusion's "Render completed!" box (a window named after the comp) so it does not
    stay on screen. Returns (clicked, problem): problem is "" or why it could not be done.

    Uses System Events, which needs the app to be allowed under Privacy & Security > Accessibility."""
    try:
        name = re.sub(r"\.comp$", "", comp.GetAttrs()["COMPS_Name"] or "")
    except Exception:
        name = ""
    script = (
        'set wanted to "%s"\n'
        'set wantedComp to wanted & ".comp"\n'
        'set seen to ""\n'
        'tell application "System Events"\n'
        '  set procs to every process whose unix id is %d or name is "Resolve" or name is "DaVinci Resolve" '
        'or name is "Fusion Studio" or name is "Fusion"\n'
        '  repeat with theProc in procs\n'
        '    repeat with w in windows of theProc\n'
        '      set wn to name of w\n'
        '      set isBox to (wn is wanted or wn is wantedComp)\n'
        '      if not isBox then\n'
        '        try\n'
        '          repeat with t in (static texts of w)\n'
        '            if (value of t as text) contains "Render completed" then set isBox to true\n'
        '          end repeat\n'
        '        end try\n'
        '      end if\n'
        '      set hasOK to false\n'
        '      try\n'
        '        set hasOK to exists button "OK" of w\n'
        '      end try\n'
        '      if isBox and hasOK then\n'
        '        click button "OK" of w\n'
        '        return "CLICKED"\n'
        '      end if\n'
        '      set tag to ""\n'
        '      if hasOK then set tag to " [OK]"\n'
        '      set seen to seen & wn & tag & " | "\n'
        '    end repeat\n'
        '  end repeat\n'
        'end tell\n'
        'return "NONE:" & seen') % (name.replace("\\", "\\\\").replace('"', '\\"'), os.getpid())
    seen = ""
    for _ in range(tries):
        try:
            proc = subprocess.run(["osascript", "-e", script], stdout=subprocess.PIPE,
                                  stderr=subprocess.PIPE, timeout=8)
        except (OSError, subprocess.SubprocessError):
            return False, "osascript did not run"
        out = proc.stdout.decode("utf-8", "replace").strip()
        err = proc.stderr.decode("utf-8", "replace")
        if proc.returncode != 0:
            if "not allowed" in err or "assistive" in err or "1002" in err or "-25211" in err:
                return False, "allow this app under System Settings > Privacy & Security > Accessibility"
            return False, "could not reach the app's windows (%s)" % err.strip()[:120]
        if out in ("CLICKED", "RETURNED"):
            return True, ""
        seen = out[5:] if out.startswith("NONE:") else out
        try:
            fusion.Wait(0.2)
        except Exception:
            time.sleep(0.2)
    # No such box: it was closed right after the render, which is no problem. Only an OK box that could
    # not be recognized is worth telling.
    return False, "windows seen: %s" % seen.strip(" |") if " [OK]" in seen else ""


def dismiss_render_dialogs(fusion, comp, tries=12):
    """Close every "Render completed!" box: each render can leave one. Returns (closed any, problem)."""
    clicked, problem = dismiss_render_dialog(fusion, comp, tries)
    closed = clicked
    for _ in range(8):
        if not clicked:
            break
        clicked, _ = dismiss_render_dialog(fusion, comp, tries=3)
    return closed, ("" if closed else problem)


def next_letters(out_dir, prefix, count):
    """The next `count` letters (A, B, ... Z, AA ...) not yet used by files named <prefix>_<letters>.*"""
    used = set()
    for path in glob.glob(os.path.join(glob.escape(out_dir), glob.escape(prefix) + "_*")):
        stem = os.path.splitext(os.path.basename(path))[0]
        tail = stem[len(prefix) + 1:].split("_")[0]  # a layer is <prefix>_<letters>_cutout1_<item>
        if tail.isalpha() and tail.isupper():
            used.add(tail)
    result, n = [], 0
    while len(result) < count:
        letters, m = "", n
        while True:
            letters = chr(ord("A") + m % 26) + letters
            m = m // 26 - 1
            if m < 0:
                break
        if letters not in used:
            result.append(letters)
        n += 1
    return result


MEDIA_EXTENSION = re.compile(r"\.(mp4|mov|mxf|m4v|avi|braw|r3d|ari|arx|crm|dng|exr|dpx|tif|tiff|"
                             r"png|jpg|jpeg|wav|comp|setting|drp)$", re.IGNORECASE)


def timeline_clip_name(fusion):
    """The name of the timeline clip whose comp is open on the Fusion page (a renamed Fusion
    composition clip gives its new name), without a file extension; "" if Resolve cannot say."""
    try:
        res = globals().get("resolve") or fusion.GetResolve()
        timeline = res.GetProjectManager().GetCurrentProject().GetCurrentTimeline()
        item = timeline.GetCurrentVideoItem() if timeline else None
        name = item.GetName() if item else ""
    except Exception:
        name = ""
    return MEDIA_EXTENSION.sub("", (name or "").strip())


def project_name():
    """The open Resolve project's name, or ""."""
    try:
        return get_resolve().GetProjectManager().GetCurrentProject().GetName() or ""
    except Exception:
        return ""


def source_name(comp, tool, is_resolve=True, fusion=None):
    """The start of the file names: the project and the clip (see name_stem)."""
    return name_stem(project_name() if is_resolve else "", clip_name(comp, tool, is_resolve, fusion))


def clip_name(comp, tool, is_resolve=True, fusion=None):
    """The shot's name for the files. Resolve: the timeline clip's name (else %{resolve:Source Name}). Fusion
    Studio: the composition's name without .comp and without a _v### tag, as the pre-render scripts
    do. Falls back to the node's name."""
    if is_resolve:
        clip = timeline_clip_name(fusion) if fusion is not None else ""
        if clip:
            return safe_name(clip)
        try:
            mapped = comp.MapPath("%{resolve:Source Name}")
        except Exception:
            mapped = ""
        if mapped and "%{" not in mapped and ":" not in mapped:
            return safe_name(mapped)
    else:
        try:
            name = comp.GetAttrs()["COMPS_Name"] or ""
        except Exception:
            name = ""
        name = re.sub(r"\.comp$", "", name)
        name = re.sub(r"_v\d+$", "", name)
        if name:
            return safe_name(name)
    return safe_name(tool.Name) if tool is not None else "frame"


def patch_spot(comp, tool, rows, cols):
    """(x, y) of the first node of the first row for `rows` rows of up to `cols` nodes each, rows ROW_GAP
    apart, left of `tool` and lower: the rows end PATCH_LEFT left of it, the first PATCH_DROP below it. If
    anything is in that space (the main chain, an earlier take), the rows go further down until it is free.
    Nothing already in the comp is moved."""
    flow = comp.CurrentFrame.FlowView
    x, y = list(flow.GetPosTable(tool).values())[:2]
    taken = []
    for other in (comp.GetToolList(False) or {}).values():
        try:
            taken.append(list(flow.GetPosTable(other).values())[:2])
        except Exception:
            pass
    right = x - PATCH_LEFT
    first = right - COL_GAP * (max(1, cols) - 1)
    span = ROW_GAP * (max(1, rows) - 1)

    def busy(row):
        # A tile is about 1 wide and, with a thumbnail, about 1.6 tall (more when a long name wraps).
        # Keep a whole row gap clear above and below, so later takes sit as far apart as the rows of one.
        gap = ROW_GAP - 0.05
        return any(first - 1.05 < tx < right + 1.05 and row - gap < ty < row + span + gap for tx, ty in taken)

    row = y + PATCH_DROP
    while busy(row):
        row += 1
    return first, row


def repeat_still(comp, loader):
    """Make a Loader's one picture repeat on every frame of the comp. This is all the script ever does with
    time: freezing or retiming the plate is the artist's, before the node."""
    first, last = comp.GetAttrs("COMPN_GlobalStart"), comp.GetAttrs("COMPN_GlobalEnd")
    for name, value in (("Loop", 1), ("HoldFirstFrame", 0), ("HoldLastFrame", 0),
                        ("GlobalOut", last), ("GlobalIn", first), ("GlobalOut", last)):
        try:
            loader.SetInput(name, value, 0)
        except Exception:
            pass


def file_has_alpha(path):
    try:
        with open(path, "rb") as f:
            return png_has_alpha(f.read(32))
    except OSError:
        return False


def multiply_by_alpha(loader, on):
    """Multiply a PNG's color by its alpha once (`on`) or not at all. A Loader has two boxes for it and
    with both on it multiplies twice: "Multiply by Alpha" on the Format tab, which Fusion ticks by
    itself for a PNG, and "Post-Multiply by Alpha" on the Import tab. This uses the Format tab, and the
    Import tab only if the Format tab's box is not there. Call it after setting the Clip."""
    box = "Clip1.PNGFormat.PostMultiply"
    done = False
    try:
        loader.SetInput(box, 1 if on else 0, 0)
        done = bool(loader.GetInput(box, 0))
    except Exception:
        pass
    loader.SetInput("PostMultiplyByAlpha", 1 if on and not done else 0, 0)


def tool_name(kind, take):
    """A node's name: Fusion's tool type first (with its job, like Crop_Uncrop), then the take, as in
    LTX Inpaint Video: Loader_NB3_f1035_inpaint_B, Resize_NB3_f1035_inpaint_B. Merges keep Fusion's names."""
    return "%s_%s" % (kind, take)


def take_of(loader_name):
    """The take in a Loader's name: Loader_NB3_f1035_inpaint_B -> NB3_f1035_inpaint_B."""
    return loader_name[len("Loader_"):] if loader_name.startswith("Loader_") else loader_name


def add_loader(comp, path, name, x, y, comment=""):
    """Add an unconnected Loader at (x, y), named Loader_<name>. Returns the Loader's name or "". A picture with an alpha is
    multiplied by it: Gemini's PNGs are straight, with leftover colour in their empty areas. `comment` (the
    prompt) goes in the Loader's Comments, on its Settings tab (v3.32)."""
    try:
        comp.CurrentFrame.FlowView.Select()  # nothing selected, or Fusion wires the new tool in
    except Exception:
        pass
    comp.Lock()  # stops Fusion opening a file browser for the new Loader
    try:
        loader = comp.AddTool("Loader", x, y)
        if loader is None:
            return ""
        if x != -32768:  # AddTool cuts half units toward zero (LTX Inpaint Video cvt1.13): put it in place
            comp.CurrentFrame.FlowView.SetPos(loader, x, y)
        # ProjectMedia:/... instead of the real /Volumes/... path, so the Loader follows the
        # project (a path outside the project media folder comes back unchanged).
        clip = path
        try:
            clip = comp.ReverseMapPath(path) or path
            if clip[:13].lower() == "projectmedia:":
                clip = "ProjectMedia:" + clip[13:]
        except Exception:
            clip = path
        loader.SetInput("Clip", clip, 0)
        if file_has_alpha(path):
            multiply_by_alpha(loader, True)
        repeat_still(comp, loader)
        if comment:
            try:
                loader.SetInput("Comments", comment, 0)
            except Exception:
                pass
        try:
            loader.SetAttrs({"TOOLS_Name": tool_name("Loader", name)})
        except Exception:
            pass
        name = loader.Name  # Fusion adds a number when the comp already has a node of that name
    finally:
        comp.Unlock()
    return name


def image_size(data):
    """(width, height) of a PNG or JPEG held in `data`, or None."""
    try:
        if data[:8] == b"\x89PNG\r\n\x1a\n":
            return struct.unpack(">II", data[16:24])
        if data[:2] == b"\xff\xd8":
            pos = 2
            while pos + 9 < len(data):
                if data[pos] != 0xFF:
                    pos += 1
                    continue
                marker = data[pos + 1]
                if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
                    pos += 2
                    continue
                length = struct.unpack(">H", data[pos + 2:pos + 4])[0]
                if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                    h, w = struct.unpack(">HH", data[pos + 5:pos + 9])
                    return w, h
                pos += 2 + length
    except Exception:
        pass
    return None


def plate_size(comp, crop_tool, frame):
    """((width, height), where it came from) for the image that goes into a Crop node."""
    try:
        out = crop_tool.Input.GetConnectedOutput()
        img = out.GetValue(frame)
        for wname, hname in (("OriginalWidth", "OriginalHeight"), ("Width", "Height")):
            w, h = getattr(img, wname, None), getattr(img, hname, None)
            if w and h:
                return (int(w), int(h)), "the Crop node's input"
    except Exception:
        pass
    try:
        w = comp.GetPrefs("Comp.FrameFormat.Width")
        h = comp.GetPrefs("Comp.FrameFormat.Height")
        if w and h:
            return (int(w), int(h)), "the comp's frame format"
    except Exception:
        pass
    return None, ""


def uncrop_geometry(comp, tool, frame, sent):
    """For a Crop node that made the frame we sent: ((xoff, yoff, plate_w, plate_h, note), "") so a Crop
    with the negative offsets and the plate's size puts the pixels back, or (None, why not)."""
    try:
        is_crop = tool is not None and tool.GetAttrs("TOOLS_RegID") == "Crop"
    except Exception:
        is_crop = False
    if not is_crop:
        return None, "the selected node is not a Crop node, so no Uncrop was added"
    plate, source = plate_size(comp, tool, frame)
    if not plate:
        return None, "could not read the plate size, so no Uncrop was added"
    try:
        xo = float(tool.GetInput("XOffset", frame))
        yo = float(tool.GetInput("YOffset", frame))
        if tool.GetInput("KeepCentered", frame):
            xo = (plate[0] - sent[0]) / 2.0
            yo = (plate[1] - sent[1]) / 2.0
    except Exception:
        return None, "could not read the Crop node's offsets, so no Uncrop was added"
    return (-int(round(xo)), -int(round(yo)), plate[0], plate[1],
            "plate size %dx%d from %s" % (plate[0], plate[1], source)), ""


def _set_pos(comp, tool, x, y):
    try:
        comp.CurrentFrame.FlowView.SetPos(tool, x, y)
    except Exception:
        pass


def add_resize_uncrop(comp, loader_name, sent, uncrop, x, row, merge=None):
    """Resize (to the size that was sent) and, if `uncrop` is given, Crop (negative offsets, plate size)
    after a Loader, and, if `merge` is (plate, mask), a Merge of the result over the plate through the
    mask, left to right on the Loader's row (v3.24). Returns the names of the nodes added."""
    added = []
    take = take_of(loader_name)
    try:
        comp.CurrentFrame.FlowView.Select()
    except Exception:
        pass
    comp.Lock()
    try:
        loader = comp.FindTool(loader_name)
        previous = loader
        try:  # where the Loader really is, not where it was asked to go
            real = list(comp.CurrentFrame.FlowView.GetPosTable(loader).values())[:2]
            x, row = real[0], real[1]
        except Exception:
            pass
        resize = comp.AddTool("BetterResize", x + COL_GAP, row)
        if resize is not None:
            resize.SetAttrs({"TOOLS_Name": tool_name("Resize", take)})
            _set_pos(comp, resize, x + COL_GAP, row)
            resize.SetInput("UseFrameFormatSettings", 0, 0)
            resize.SetInput("Width", sent[0], 0)
            resize.SetInput("Height", sent[1], 0)
            resize.ConnectInput("Input", previous)
            added.append(resize.Name)
            previous = resize
        if uncrop and previous is not loader:
            crop = comp.AddTool("Crop", x + 2 * COL_GAP, row)
            if crop is not None:
                crop.SetAttrs({"TOOLS_Name": tool_name("Crop_Uncrop", take)})
                _set_pos(comp, crop, x + 2 * COL_GAP, row)
                crop.SetInput("KeepCentered", 0, 0)
                crop.SetInput("XSize", uncrop[2], 0)
                crop.SetInput("YSize", uncrop[3], 0)
                crop.SetInput("XOffset", uncrop[0], 0)
                crop.SetInput("YOffset", uncrop[1], 0)
                crop.ConnectInput("Input", previous)
                added.append(crop.Name)
                previous = crop
        if merge and uncrop and previous is not loader:
            plate, mask = merge
            node = comp.AddTool("Merge", x + 3 * COL_GAP, row)
            if node is not None:
                _set_pos(comp, node, x + 3 * COL_GAP, row)
                node.ConnectInput("Background", plate)
                node.ConnectInput("Foreground", previous)
                node.ConnectInput("EffectMask", mask)
                added.append(node.Name)
    except Exception as e:
        print("%s: could not add the Resize / Uncrop nodes: %s" % (SCRIPT_TITLE, e))
    finally:
        comp.Unlock()
    return added


def paint_mask(comp, output, size):
    """A temporary white Background of `size` seen through `output`: the mask (or the picture's alpha) as
    white on black. Channel Booleans cannot read a mask node: it has no alpha channel. Use the mask's own
    size unless it is a mask node, as Fusion does not scale a picture used as a mask."""
    paint = _temp_tool(comp, "Background", TEMP_MASK_NAME + "Paint")
    paint.SetInput("UseFrameFormatSettings", 0, 0)
    paint.SetInput("Width", size[0], 0)
    paint.SetInput("Height", size[1], 0)
    for channel in ("TopLeftRed", "TopLeftGreen", "TopLeftBlue", "TopLeftAlpha"):
        paint.SetInput(channel, 1.0, 0)
    paint.ConnectInput("EffectMask", output)
    return paint


def paint_red(comp, output):
    """A temporary Channel Booleans showing the red channel of a black-and-white picture."""
    tool = _temp_tool(comp, "ChannelBoolean", TEMP_MASK_NAME + "Layer")
    for channel in ("ToRed", "ToGreen", "ToBlue"):
        tool.SetInput(channel, RED_BG, 0)
    tool.SetInput("ToAlpha", WHITE, 0)
    tool.ConnectInput("Background", output)
    return tool


def shrink_to(comp, tool, width, height):
    shrink = _temp_tool(comp, "BetterResize", TEMP_MASK_NAME + "Probe")
    shrink.SetInput("UseFrameFormatSettings", 0, 0)
    shrink.SetInput("Width", width, 0)
    shrink.SetInput("Height", height, 0)
    shrink.ConnectInput("Input", tool)
    return shrink


def layer_mask_kind(comp, frame, output, work_dir, base):
    """Where the mask is in a Layer Mask: ("alpha" or "red", "") or (None, error). Mask nodes and cutouts
    carry it in the alpha; a plain black-and-white picture (white alpha) carries it in red."""
    size = output_size(comp, output, frame)
    if not size:
        return None, "its size could not be read"
    for name in ("alpha", "red"):
        paint = shrink = None
        try:
            paint = paint_mask(comp, output, size) if name == "alpha" else paint_red(comp, output)
            shrink = shrink_to(comp, paint, MASK_PROBE_WIDTH,
                               max(1, int(round(MASK_PROBE_WIDTH * size[1] / float(size[0])))))
            path, _, error = render_node_frame(comp, frame, os.path.join(work_dir, base + "_" + name), shrink)
            if not path:
                return None, error
            with open(path, "rb") as f:
                kind = alpha_rows_kind(*png_first_channel(f.read()))
        except ValueError as e:
            return None, str(e)
        finally:
            _delete(shrink, paint)
        if kind == "mask":
            return name, ""
        if kind == "empty":
            return None, "it is empty (black) on this frame"
    return None, "it is white everywhere"


def render_layer_inputs(comp, frame, source, masks, work_dir, check=lambda n: None):
    """Render the whole frame and each mask for the Layers mode. `source` is a node or an output,
    `masks` [(number, label, output, kind)] (kind "alpha", "red" or None: find out). Returns
    (frame_bytes, mime, (width, height), [mask_png], error)."""
    size = output_size(comp, source, frame)
    if not size:
        return None, None, None, [], "Could not read the frame's size."
    path, mime, error = render_node_frame(comp, frame, os.path.join(work_dir, "frame"), source)
    if not path:
        return None, None, None, [], "Could not render the frame: %s" % error
    with open(path, "rb") as f:
        frame_bytes = f.read()
    pictures = []
    for number, label, output, kind in masks:
        check(number)
        if kind is None:
            kind, error = layer_mask_kind(comp, frame, output, work_dir, "mask%d" % number)
            if not kind:
                return None, None, None, [], "%s cannot be used: %s." % (label, error)
        matte = fit = None
        try:
            own = size if is_mask_tool(output.GetTool()) else (output_size(comp, output, frame) or size)
            matte = paint_mask(comp, output, own) if kind == "alpha" else paint_red(comp, output)
            target = matte
            if own != size:  # a mask must be the frame's size
                target = fit = shrink_to(comp, matte, size[0], size[1])
            path, _, error = render_node_frame(comp, frame, os.path.join(work_dir, "mask%d" % number), target,
                                               formats=((".png", "image/png"),))
            if not path:
                return None, None, None, [], "Could not render %s: %s" % (label, error)
            with open(path, "rb") as f:
                pictures.append(f.read())
        finally:
            _delete(fit, matte)
    return frame_bytes, mime, size, pictures, ""


def save_layers(response, items, out_dir, base, letter):
    """Save every image of a Layers reply. Returns ([(path, layer name, is cutout)], problems, note)."""
    images, note, error = extract_images(response)
    if error:
        return [], ["no layers came back: %s" % error], note
    names, saved, problems = layer_names(items), [], []
    if len(images) != len(names):
        problems.append("%d layers were asked for and %d came back, so check which is which" % (
            len(names), len(images)))
    for n, (data, mime) in enumerate(images):
        name = names[n] if n < len(names) else "cutout%d_extra" % n
        cutout = png_has_alpha(data)
        if n and not cutout:
            problems.append("%s came back without transparency" % name)
        path = os.path.join(out_dir, "%s_%s_%s%s" % (base, letter, name, extension_for(mime)))
        try:
            with open(path, "wb") as f:
                f.write(data)
        except OSError as e:
            problems.append("could not save %s: %s" % (name, e))
            continue
        saved.append((path, name, cutout))
    return saved, problems, note


def add_layer_stack(comp, anchor, saved, prefix, size, plate=None, shadows=False, comments=None):
    """Loader and Resize for each layer, one row per layer left of `anchor` and lower, flowing right into a
    column of Merges that stacks them (connected to nothing else; v3.24).
    With `plate` each cutout's picture comes from the plate, as it is, through the layer's alpha; with
    `shadows` too, only where the layer is solid, or the plate's ground would show in the soft shadow.
    Returns the names of the nodes added, the last Merge last."""
    made = []
    chain = 2 + ((2 if shadows else 1) if plate is not None else 0)  # Loader, Resize [, MatteControl, Dissolve]
    try:
        first, top = patch_spot(comp, anchor, len(saved), chain + 1)
    except Exception:
        first, top = 0, 0
    merge_x = first + COL_GAP * chain  # the Merges, one per row, in a column on the right
    comp.StartUndo("Nano Banana layers")
    try:
        below = None
        for n, (path, name, cutout) in enumerate(saved):
            row = top + ROW_GAP * n
            steps = 2 + ((2 if shadows else 1) if plate is not None and cutout else 0)
            # The first layer ends in the Merge column (it is the first Merge's background), the rest just
            # left of it, with their Merge in the column.
            lx = merge_x - COL_GAP * (steps - (1 if below is None else 0))
            text = comments[n] if comments and n < len(comments) else ""
            loader = add_loader(comp, path, "%s_%s" % (prefix, name), lx, row, text)
            if not loader:
                continue
            made.append(loader)
            made.extend(add_resize_uncrop(comp, loader, size, None, lx, row))
            layer = comp.FindTool(made[-1])
            if plate is not None and cutout:
                deselect_all(comp)
                matte = comp.AddTool("MatteControl", lx + 2 * COL_GAP, row)
                if matte is not None:
                    matte.SetAttrs({"TOOLS_Name": tool_name("MatteControl", "%s_%s" % (prefix, name))})
                    _set_pos(comp, matte, lx + 2 * COL_GAP, row)
                    matte.SetInput("MatteCombine", 4, 0)       # Combine Alpha
                    matte.SetInput("CombineOp", 0, 0)          # Copy
                    matte.SetInput("PostMultiplyImage", 1, 0)
                    matte.ConnectInput("Background", plate)
                    matte.ConnectInput("Foreground", layer)
                    made.append(matte.Name)
                    deselect_all(comp)
                    solid = comp.AddTool("Dissolve", lx + 3 * COL_GAP, row) if shadows else None
                    if solid is not None:
                        solid.SetAttrs({"TOOLS_Name": tool_name("Dissolve_Solid", "%s_%s" % (prefix, name))})
                        _set_pos(comp, solid, lx + 3 * COL_GAP, row)
                        solid.ConnectInput("Background", layer)
                        solid.ConnectInput("Foreground", matte)
                        solid.SetInput("Mix", 1.0, 0)
                        solid.ConnectInput("EffectMask", layer)
                        solid.SetInput("MaskLow", SOLID_LOW, 0)
                        made.append(solid.Name)
                        matte = solid
                    layer = matte
            if below is None:
                below = layer
                continue
            deselect_all(comp)
            merge = comp.AddTool("Merge", merge_x, row)
            if merge is not None:
                _set_pos(comp, merge, merge_x, row)
                merge.ConnectInput("Background", below)
                merge.ConnectInput("Foreground", layer)
                made.append(merge.Name)
                below = merge
    except Exception as e:
        print("%s: could not add all the layer nodes: %s" % (SCRIPT_TITLE, e))
    finally:
        comp.EndUndo(True)
        deselect_all(comp)
    return made


def layers_message(sets, out_dir, frame, problems, notes, pool=""):
    """The result text: `sets` is [[(path, name, cutout)]], one list for each variation."""
    count = sum(len(s) for s in sets)
    message = "%d layers of frame %d in %s%s: %s. They are stacked with Merges, connected to nothing else." % (
        count, frame, out_dir, " (%d sets)" % len(sets) if len(sets) > 1 else "",
        ", ".join(name for _, name, _ in sets[0])) + pool
    if problems:
        message += " Problems: " + "; ".join(problems) + "."
    if notes:
        message += " Gemini said: " + notes[0]
    return message


def clear_folder(work_dir):
    for leftover in glob.glob(os.path.join(work_dir, "*")):
        try:
            os.remove(leftover)
        except OSError:
            pass
    try:
        os.rmdir(work_dir)
    except OSError:
        pass


def progress_squares(fraction, count=20):
    """The progress bar as a row of squares that fill up, with the percent."""
    percent = max(0, min(100, int(fraction * 100)))
    filled = count * percent // 100
    return "%s%s   %d%%" % ("\u25a0" * filled, "\u25a1" * (count - filled), percent)


def split_current_frame(fusion, comp, values, key, out_dir, is_resolve, progress):
    """The window's Layers mode: split the selected node's frame. Returns (ok, message)."""
    if values["model"] != LAYERS_MODEL:
        return False, "Only Nano Banana 3 makes layers: choose it under Model."
    plate, mask_tools = pick_layer_nodes(comp)
    if plate is None:
        return False, "Click the node whose frame you want to split first."
    numbers = list(range(1, len(mask_tools) + 1))
    items, error = plan_layer_boxes(values["layers"], numbers)
    if error:
        return False, error
    frame = int(round(comp.CurrentTime))
    file_tag, loader_tag = model_tags(values["model"])
    base = file_base(source_name(comp, plate, is_resolve, fusion), file_tag, "layers", frame)
    progress(0.02, "Rendering the frame ...")
    work_dir = tempfile.mkdtemp(prefix="nb_layers_")
    try:
        frame_bytes, mime, size, masks, error = render_layer_inputs(
            comp, frame, plate.FindMainOutput(1),
            [(n, "Mask '%s'" % t.Name, t.FindMainOutput(1), None) for n, t in zip(numbers, mask_tools)], work_dir)
    finally:
        clear_folder(work_dir)
    _, dialog_problem = dismiss_render_dialogs(fusion, comp, tries=2)
    if error:
        return False, error
    ask, no_aspect = request_size(values["size"], size)
    text = layers_prompt(items, numbers, bool(values.get("shadows")), values.get("background"))
    print("%s: layers prompt sent: %s" % (SCRIPT_TITLE, text))
    images = [(m, "image/png") for m in masks]
    if len(frame_bytes) + sum(len(m) for m in masks) > MAX_INLINE_BYTES:
        return False, "The frame and masks are too big to send together. Use fewer masks."
    body = build_request_body(text, frame_bytes, mime, ask, None if no_aspect else nearest_aspect(size), images)
    count = max(1, min(3, int(values.get("variations", 1))))
    letters = next_letters(out_dir, base, count)
    sets, problems, notes = [], [], []
    for n in range(1, count + 1):
        started = time.time()

        def tick(n=n, started=started):
            waited = time.time() - started
            progress(0.05 + 0.9 * ((n - 1) + 1 - 1 / (1 + waited / 90.0)) / count,
                     "Set %d of %d: waiting for Gemini (%d s) ..." % (n, count, waited))
            try:
                fusion.Wait(0.1)
            except Exception:
                time.sleep(0.1)

        response, error = call_gemini(values["model"], key, body, tick)
        if error:
            problems.append("set %d: %s" % (n, error))
            continue
        saved, trouble, note = save_layers(response, items, out_dir, base, letters[n - 1])
        problems += ["set %s: %s" % (letters[n - 1], t) for t in trouble]
        if note:
            notes.append(note)
        if saved:
            sets.append(saved)
            add_layer_stack(comp, plate, saved, "%s_f%04d_%s" % (loader_tag, frame, letters[n - 1]), size,
                            plate.FindMainOutput(1) if values.get("plate_pixels") else None,
                            bool(values.get("shadows")), layer_comments(items, values.get("background")))
    _, late = dismiss_render_dialogs(fusion, comp, tries=3)
    progress(1.0, "Done.")
    if not sets:
        return False, "; ".join(problems) or "No layers came back."
    pool, trouble = add_to_media_pool(fusion, [path for one in sets for path, _, _ in one])
    problems += [trouble] if trouble else []
    values["_attention"] = bool(problems)
    message = layers_message(sets, out_dir, frame, problems, notes, pool)
    if exact_note(values["size"], size):
        message += " Note: " + exact_note(values["size"], size)
    if dialog_problem and late:
        message += " Fusion's Render completed box could not be closed: %s." % late
        values["_attention"] = True
    return True, message


def edit_current_frame(fusion, comp, values, progress=None):
    """Run the job the window asks for. Edit: render the selected node's current frame (cropped around
    the mask when a mask node is selected too), send it to Gemini with the prompt, save each result
    and add a Loader (with Resize, Uncrop and Merge). New: send only the prompt. Returns (ok, message)."""
    new_image = values.get("mode") == "new"
    prompt = (values["prompt"] or "").strip()
    wording = OLD_WORDINGS.get(values.get("wording", "fill"), values.get("wording", "fill"))
    key = load_api_key(values["key"])
    if not key:
        return False, "No Gemini API key. Paste one into the API key box."
    if comp is None:
        return False, "Open the Fusion page and a comp first."
    plate, mask = pick_nodes(comp)
    if new_image:
        mask = None
        if not prompt:
            return False, "Describe the image you want first."
    elif not prompt and wording == "none":
        return False, ("Type what you want changed first (Mode is \"Prompt only\"; with Mode "
                       "\"Fill mask\" a mask node, or an outpaint's black areas, need no prompt).")
    is_resolve = host_is_resolve(fusion)
    if not is_resolve:
        try:
            saved_file = comp.GetAttrs()["COMPS_FileName"] or ""
        except Exception:
            saved_file = ""
        if not saved_file:
            return False, "Save the comp first (comp:/ is the folder the comp is saved in)."

    out_dir, used = host_out_dir(fusion, comp, values["output_dir"], is_resolve)
    if unmapped(out_dir):
        return False, "Could not turn '%s' into a folder. Check the path name." % used
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError as e:
        return False, "Could not make the output folder: %s" % e

    if not new_image and wording == "layers":
        return split_current_frame(fusion, comp, values, key, out_dir, is_resolve,
                                   progress or (lambda fraction, text: None))

    frame = int(round(comp.CurrentTime))
    tool = plate
    node = source_name(comp, tool, is_resolve, fusion)
    file_tag, loader_model = model_tags(values["model"])
    if progress is None:
        progress = lambda fraction, text: None
    uncrop, uncrop_note, merge, extra, dialog_problem = None, "", None, [], ""

    if new_image:
        # 1. Nothing to render: the new image takes the comp's shape and stays at its own size.
        base = file_base(node, file_tag, "new")
        loader_tag = "%s_new" % loader_model
        source_note = "a new image from the prompt"
        try:
            fw = comp.GetPrefs("Comp.FrameFormat.Width")
            fh = comp.GetPrefs("Comp.FrameFormat.Height")
            sent_size = (int(fw), int(fh)) if fw and fh else None
        except Exception:
            sent_size = None
        aspect = nearest_aspect(sent_size, tolerance=1.0) if sent_size else None
        full_prompt = prompt
        frame_bytes, mime = None, None
    else:
        if tool is None:
            return False, "Click the node whose output you want to edit first."
        try:
            canvas_node = "outpaintcanvas" in (tool.Name or "").lower()
        except Exception:
            canvas_node = False
        # Fill mask with no mask node: an Outpaint Canvas node, or no prompt, fills the black areas.
        outpaint = wording == "fill" and mask is None and (canvas_node or not prompt)
        kind = ("outpaint" if outpaint else "inpaint" if mask is not None else "edit")
        base = file_base(node, file_tag, kind, frame)
        loader_tag = "%s_f%04d_%s" % (loader_model, frame, kind)
        progress(0.02, "Rendering the frame ...")
        work_dir = tempfile.mkdtemp(prefix="nb_")
        try:
            if mask is not None:
                # 1. The plate and the mask, cropped around the mask.
                source_note = "from node '%s' through mask '%s'" % (tool.Name, mask.Name)
                frame_bytes, mime, mask_bytes, geo, aspect, error = render_masked_frame(
                    comp, frame, tool, mask, work_dir, base)
                if error:
                    return False, error
                extra = [(mask_bytes, "image/png")]
                sent_size = (geo[2], geo[3])
                uncrop = (-geo[0], -geo[1], geo[4], geo[5],
                          "crop %dx%d at %d, %d of the %dx%d plate" % (geo[2], geo[3], geo[0], geo[1],
                                                                     geo[4], geo[5]))
                merge = (tool, mask)
                template = MASK_TEMPLATE if wording == "fill" else MASK_NOTE
            else:
                # 1. Render the frame to send.
                source_note = "from node '%s'" % tool.Name
                src_path, mime, error = render_node_frame(comp, frame, os.path.join(work_dir, base + "_source"))
                if not src_path:
                    return False, error or "Could not get the frame."
                with open(src_path, "rb") as f:
                    frame_bytes = f.read()
                sent_size = image_size(frame_bytes)
                if values.get("add_resize") and sent_size:
                    uncrop, uncrop_note = uncrop_geometry(comp, tool, frame, sent_size)
                aspect = nearest_aspect(sent_size) if sent_size else None
                template = (OUTPAINT_TEMPLATE if outpaint else
                            next((t for _, k, t in WORDINGS if k == wording), ""))
        finally:
            for leftover in glob.glob(os.path.join(work_dir, "*")):
                try:
                    os.remove(leftover)
                except OSError:
                    pass
            try:
                os.rmdir(work_dir)
            except OSError:
                pass
        progress(0.04, "Closing Fusion's Render completed box ...")
        _, dialog_problem = dismiss_render_dialog(fusion, comp, tries=2)
        full_prompt = (prompt.rstrip() + "\n\n" + template).strip() if template else prompt

    # 2 and 3. Ask Gemini once per variation, save each result and add a Loader for it.
    try:
        count = max(1, min(3, int(values.get("variations", 1))))
    except (TypeError, ValueError):
        count = 1
    print("%s: prompt sent (aspect ratio %s%s): %s" % (SCRIPT_TITLE, aspect or "left to Gemini",
                                                       ", with the mask" if extra else "",
                                                       full_prompt.replace("\n", " ")))
    size, no_aspect = request_size(values["size"], sent_size)
    if no_aspect:
        aspect = None
    if size:
        print("%s: size asked for: %s" % (SCRIPT_TITLE, size))
    body = build_request_body(full_prompt, frame_bytes, mime, size, aspect, extra)
    stretch_note = size_note = ""
    saved, loaders, notes, problems, chain = [], [], [], [], []
    letters = next_letters(out_dir, base, count)
    resizing = bool(values.get("add_resize") and sent_size and not new_image)
    cols = 1 + (resizing + bool(uncrop) + bool(merge and uncrop) if resizing else 0)  # Loader [Resize Uncrop Merge]
    try:
        lx, lrow = patch_spot(comp, tool, count, cols) if tool is not None else (None, None)
    except Exception:
        lx, lrow = None, None
    for n in range(1, count + 1):
        started = time.time()

        def tick(n=n, started=started):
            waited = time.time() - started
            # Gemini does not report progress, so the bar creeps towards the end of each request.
            share = 1 - 1 / (1 + waited / 45.0)
            progress(0.05 + 0.9 * ((n - 1) + share) / count,
                     "Image %d of %d: waiting for Gemini (%d s) ..." % (n, count, waited))
            try:
                fusion.Wait(0.1)
            except Exception:
                time.sleep(0.1)

        print("%s: sending %s to %s (variation %d of %d) ..."
              % (SCRIPT_TITLE, "the prompt" if new_image else "frame %d %s" % (frame, source_note),
                 values["model"], n, count))
        response, error = call_gemini(values["model"], key, body, tick)
        if error:
            problems.append("variation %d: Gemini: %s" % (n, error))
            continue
        image, out_mime, note, error = extract_result(response)
        if error:
            problems.append("variation %d: no image came back: %s" % (n, error))
            continue
        returned = image_size(image)
        if new_image:
            size_note = size_note or new_image_note(values["size"], sent_size, returned)
        elif returned and sent_size and not stretch_note:
            change = (returned[0] / float(returned[1])) / (sent_size[0] / float(sent_size[1])) - 1
            if abs(change) > 0.02:
                stretch_note = ("Gemini returned %dx%d, a different shape from the %dx%d %s, so the "
                                "Resize stretches it by about %d%%." % (
                                    returned[0], returned[1], sent_size[0], sent_size[1],
                                    "sent", round(abs(change) * 100)))
        suffix = "_" + letters[n - 1]
        out_path = os.path.join(out_dir, base + suffix + extension_for(out_mime))
        try:
            with open(out_path, "wb") as f:
                f.write(image)
        except OSError as e:
            problems.append("variation %d: could not save the result: %s" % (n, e))
            continue
        saved.append(out_path)
        if note:
            notes.append(note)
        if more_images_note(response):
            problems.append(more_images_note(response))
        comp.StartUndo("Nano Banana edit")
        try:
            if lx is not None:
                loader_name = add_loader(comp, out_path, loader_tag + suffix, lx, lrow + ROW_GAP * (n - 1), prompt)
            else:
                loader_name = add_loader(comp, out_path, loader_tag + suffix, -32768, -32768, prompt)
        finally:
            comp.EndUndo(True)
        if loader_name:
            loaders.append(loader_name)
            if values.get("add_resize") and sent_size and not new_image:
                if lx is None:  # no node to sit beside: build the chain to the right of the Loader
                    try:
                        found = comp.FindTool(loader_name)
                        lpos = list(comp.CurrentFrame.FlowView.GetPosTable(found).values())[:2]
                        cx, crow = lpos[0], lpos[1]
                    except Exception:
                        cx, crow = 0, 0
                else:
                    cx, crow = lx, lrow + ROW_GAP * (n - 1)
                comp.StartUndo("Nano Banana resize")
                try:
                    chain.extend(add_resize_uncrop(comp, loader_name, sent_size, uncrop, cx, crow, merge))
                finally:
                    comp.EndUndo(True)

    try:
        comp.SetActiveTool()
    except Exception:
        pass
    if not new_image:
        progress(0.99, "Checking for Fusion's Render completed box ...")
        clicked, late_problem = dismiss_render_dialog(fusion, comp, tries=3)
        if clicked:
            dialog_problem = ""
        elif dialog_problem:
            dialog_problem = late_problem or dialog_problem
    progress(1.0, "Done.")
    if not saved:
        return False, "; ".join(problems) or "No image came back."
    if new_image:
        message = "Saved %d new image%s in %s" % (len(saved), "" if len(saved) == 1 else "s", out_dir)
    else:
        message = "Saved %d image%s in %s (frame %d, %s)" % (
            len(saved), "" if len(saved) == 1 else "s", out_dir, frame, source_note)
    pool, trouble = add_to_media_pool(fusion, saved)
    problems += [trouble] if trouble else []
    if loaders:
        message += " and added the Loader%s %s." % ("" if len(loaders) == 1 else "s", ", ".join(loaders))
    else:
        message += ". Add them with a Loader by hand (adding the Loader failed)."
    if chain:
        message += " Each one has a Resize to %dx%d" % sent_size
        if uncrop and merge:
            message += ", an Uncrop and a Merge over '%s' through the mask '%s' (%s)." % (
                merge[0].Name, merge[1].Name, uncrop[4])
        elif uncrop:
            message += " and an Uncrop to %dx%d (%s)." % (uncrop[2], uncrop[3], uncrop[4])
        else:
            message += " (%s)." % uncrop_note if uncrop_note else "."
    message += pool
    if stretch_note:
        message += " Note: " + stretch_note
    if size_note:
        message += " " + size_note
    if not new_image and exact_note(values["size"], sent_size):
        message += " Note: " + exact_note(values["size"], sent_size)
    if problems:
        message += " Problems: " + "; ".join(problems) + "."
    if dialog_problem:
        message += " Fusion's Render completed box could not be closed: %s." % dialog_problem
    if notes:
        message += " Gemini said: " + notes[0]
    # Something worth reading keeps the window open even when it is set to close itself.
    values["_attention"] = bool(problems or dialog_problem or stretch_note)
    return True, message


# ---------------------------------------------------------------------------
# Window
# ---------------------------------------------------------------------------


def show_window(fusion, comp, bmd, settings):
    ui = fusion.UIManager
    is_resolve = host_is_resolve(fusion)
    app_name = "Resolve" if is_resolve else "Fusion Studio"
    # A folder typed in the other app (ProjectMedia: or comp:) does not work here.
    wrong_app = "projectmedia:" if not is_resolve else "comp:"
    if settings["output_dir"].lower().startswith(wrong_app):
        settings["output_dir"] = default_out_dir(is_resolve)
    disp = ui_dispatcher(fusion, bmd)
    loop = WindowLoop(disp)

    width = 640
    model_labels = [label for label, _ in MODELS]
    model_ids = [mid for _, mid in MODELS]
    try:
        model_index = model_ids.index(settings["model"])
    except ValueError:
        model_index = 0

    win = disp.AddWindow(
        {"ID": "Main", "WindowTitle": window_title(),
         "Geometry": centered_geometry(width, WINDOW_HEIGHT), "StyleSheet": WINDOW_STYLE},
        ui.VGroup({"Spacing": 4}, [
            section_heading(ui, "1. What should change?", first=True),
            ui.HGroup({"Weight": 0, "Spacing": 8}, [
                ui.Label({"Text": "Start from", "Weight": 0, "MinimumSize": [90, 0]}),
                ui.ComboBox({"ID": "Mode", "Weight": 0}),
                ui.HGap(16, 0),
                ui.Label({"Text": "Mode", "Weight": 0}),
                ui.ComboBox({"ID": "Wording", "Weight": 0}),
                ui.HGap(0, 1),
            ]),
            ui.Label({"ID": "Hint", "Text": "", "Weight": 0, "StyleSheet": HINT_STYLE, "WordWrap": True,
                      "MinimumSize": [0, 46]}),
            # The prompt, or in Mode Layers a box for each layer.
            ui.Stack({"ID": "Boxes", "Weight": 1}, [
                ui.VGroup({"Weight": 1}, [
                    ui.TextEdit({"ID": "Prompt", "PlainText": settings["prompt"],
                                 "MinimumSize": [0, 110], "Weight": 1}),
                ]),
                ui.VGroup({"Weight": 1, "Spacing": 3}, [
                    ui.HGroup({"Weight": 0, "Spacing": 8}, [
                        ui.Label({"Text": "Background (optional)", "Weight": 0, "MinimumSize": [150, 0]}),
                        ui.LineEdit({"ID": "Background", "Text": settings["background"]}),
                    ]),
                ] + [
                    ui.HGroup({"Weight": 0, "Spacing": 8}, [
                        ui.Label({"Text": "Cutout %d%s" % (n, " (furthest back)" if n == 1 else ""), "Weight": 0,
                                  "MinimumSize": [150, 0]}),
                        ui.LineEdit({"ID": "Layer%d" % n, "Text": settings["layers"][n - 1]}),
                    ]) for n in range(1, MAX_LAYERS + 1)
                ] + [
                    ui.HGroup({"Weight": 0, "Spacing": 16}, [
                        ui.CheckBox({"ID": "PlatePixels", "Text": "Use original pixels in layers",
                                     "Checked": bool(settings.get("plate_pixels", False)), "Weight": 0}),
                        ui.CheckBox({"ID": "Shadows", "Text": "Keep shadows in layers",
                                     "Checked": bool(settings.get("shadows", False)), "Weight": 0}),
                        ui.HGap(0, 1),
                    ]),
                    ui.VGap(0, 1),
                ]),
            ]),
            ui.VGap(4, 0),
            ui.HGroup({"Weight": 0, "Spacing": 8}, [
                ui.Label({"Text": "Nodes", "Weight": 0, "MinimumSize": [90, 0]}),
                ui.Label({"ID": "Nodes", "Text": "", "Weight": 1, "StyleSheet": HINT_STYLE}),
            ]),

            section_heading(ui, "2. Model"),
            ui.HGroup({"Weight": 0, "Spacing": 8}, [
                ui.Label({"Text": "Model", "Weight": 0, "MinimumSize": [90, 0]}),
                ui.ComboBox({"ID": "Model", "Weight": 0}),
                ui.HGap(0, 1),
            ]),
            ui.HGroup({"Weight": 0, "Spacing": 8}, [
                ui.Label({"Text": "Size", "Weight": 0, "MinimumSize": [90, 0]}),
                ui.ComboBox({"ID": "Size", "Weight": 0}),
                ui.HGap(0, 1),
            ]),
            ui.HGroup({"Weight": 0, "Spacing": 8}, [
                ui.Label({"Text": "Variations", "Weight": 0, "MinimumSize": [90, 0]}),
                ui.ComboBox({"ID": "Variations", "Weight": 0}),
                ui.HGap(0, 1),
            ]),

            section_heading(ui, "3. Output"),
            ui.HGroup({"Weight": 0, "Spacing": 8}, [
                ui.Label({"Text": "Save to", "Weight": 0, "MinimumSize": [90, 0]}),
                ui.LineEdit({"ID": "OutDir", "Text": settings["output_dir"]}),
                ui.Button({"ID": "Browse", "Text": "Browse...", "Weight": 0}),
            ]),
            ui.HGroup({"Weight": 0, "Spacing": 16}, [
                ui.CheckBox({"ID": "AddResize", "Text": "Add Resize and Uncrop nodes after each Loader",
                             "Checked": bool(settings.get("add_resize", True)), "Weight": 0}),
                ui.CheckBox({"ID": "AutoClose", "Text": "Close this window when done",
                             "Checked": bool(settings.get("auto_close", True)), "Weight": 0}),
                ui.HGap(0, 1),
            ]),

            section_heading(ui, "4. API key"),
            ui.HGroup({"Weight": 0, "Spacing": 8}, [
                ui.Label({"Text": "Gemini key", "Weight": 0, "MinimumSize": [90, 0]}),
                ui.LineEdit({"ID": "Key", "EchoMode": "Password",
                             "PlaceholderText": KEY_SAVED_TEXT if load_api_key("") else KEY_MISSING_TEXT}),
            ]),

            ui.VGap(6, 0),
            ui.Label({"ID": "Status", "Text": "READY", "Weight": 0, "StyleSheet": HEADING_STYLE,
                      "MinimumSize": [0, 24]}),
            ui.Label({"ID": "Detail", "Text": "Click the node you want to edit (and a mask node), put "
                      "the playhead on the frame, then click Generate.", "Weight": 0, "WordWrap": True,
                      "StyleSheet": HINT_STYLE, "MinimumSize": [0, 66]}),
            *button_divider(ui, width - 24),
            ui.HGroup({"Weight": 0}, [
                ui.HGap(0, 1),
                ui.Button({"ID": "Cancel", "Text": "Cancel", "Weight": 0}),
                ui.Button({"ID": "Generate", "Text": "Generate", "Weight": 0, "Default": True}),
            ]),
        ]),
    )
    itm = win.GetItems()
    itm["Model"].AddItems(model_labels)
    itm["Model"].CurrentIndex = model_index
    size_keys = []

    def fill_sizes(wanted):
        """Put the chosen model's sizes in the Size list, keeping `wanted` if the model makes it."""
        model = model_ids[max(0, itm["Model"].CurrentIndex)]
        size_keys[:] = model_sizes(model)
        itm["Size"].Clear()
        itm["Size"].AddItems([size_label(model, k) for k in size_keys])
        itm["Size"].CurrentIndex = size_keys.index(wanted) if wanted in size_keys else 0

    fill_sizes(settings.get("size"))
    itm["Wording"].AddItems([label for label, _, _ in WORDINGS])
    wording_keys = [k for _, k, _ in WORDINGS]
    itm["Wording"].CurrentIndex = (wording_keys.index(settings["wording"])
                                   if settings.get("wording") in wording_keys else 0)
    itm["Mode"].AddItems([label for label, _ in MODES])
    mode_keys = [k for _, k in MODES]
    itm["Mode"].CurrentIndex = mode_keys.index(settings["mode"]) if settings.get("mode") in mode_keys else 0
    itm["Variations"].AddItems(VARIATIONS)
    itm["Variations"].CurrentIndex = (VARIATIONS.index(str(settings["variations"]))
                                      if str(settings["variations"]) in VARIATIONS else 0)

    def live_comp():
        return fusion.GetCurrentComp() or comp

    def show_nodes(ev=None):
        """The hint, and which nodes will be used, for the current mode and selection."""
        new_image = mode_keys[max(0, itm["Mode"].CurrentIndex)] == "new"
        itm["Wording"].Enabled = not new_image
        layers = not new_image and wording_keys[max(0, itm["Wording"].CurrentIndex)] == "layers"
        itm["Boxes"].CurrentIndex = 1 if layers else 0
        itm["AddResize"].Enabled = not new_image  # a new image comes in as it was generated
        if itm["Status"].Text == "READY":
            itm["Detail"].Text = ("Type the prompt, then click Generate." if new_image else
                                  "Click the node you want to edit (and a mask node), put the playhead "
                                  "on the frame, then click Generate.")
        if new_image:
            itm["Hint"].Text = ("Describe the image you want. Gemini makes a new image in the comp's "
                                "shape and it comes in as a Loader, at the size it was generated.")
            itm["Nodes"].Text = "None needed: only the prompt is sent."
            return
        if layers:
            itm["Hint"].Text = ("Say what to cut out, back to front. Background: empty fills in what is behind the "
                                "items; text makes a new one that matches them (green screen). Selected mask "
                                "nodes go with the cutouts by number. Nano Banana 3 only.")
            try:
                plate, masks = pick_layer_nodes(live_comp())
            except Exception:
                plate, masks = None, []
            itm["Nodes"].Text = ("No node selected. Click the plate (and any mask nodes) first." if plate is None else
                                 "Frame: %s   Masks: %s" % (plate.Name, ", ".join(
                                     "%d %s" % (n, t.Name) for n, t in enumerate(masks, 1)) or "none"))
            return
        itm["Hint"].Text = ("Describe the change to the selected node's frame. Select a mask node too to change "
                            "only the masked area (with Mode \"Fill mask\" no prompt is needed). To outpaint: "
                            "Mode \"Fill mask\", empty prompt.")
        try:
            plate, mask = pick_nodes(live_comp())
        except Exception:
            plate, mask = None, None
        if plate is None:
            itm["Nodes"].Text = "No node selected. Click the plate (and a mask node) first."
        elif mask is None:
            itm["Nodes"].Text = "Frame: %s   Mask: none" % plate.Name
        else:
            itm["Nodes"].Text = "Frame: %s   Mask: %s (crop around it, Merge back through it)" % (
                plate.Name, mask.Name)

    def current_values():
        return {
            "prompt": itm["Prompt"].PlainText,
            "mode": mode_keys[max(0, itm["Mode"].CurrentIndex)],
            "model": model_ids[max(0, itm["Model"].CurrentIndex)],
            "size": size_keys[max(0, itm["Size"].CurrentIndex)] if size_keys else "Default",
            "variations": VARIATIONS[max(0, itm["Variations"].CurrentIndex)],
            "add_resize": bool(itm["AddResize"].Checked),
            "auto_close": bool(itm["AutoClose"].Checked),
            "wording": wording_keys[max(0, itm["Wording"].CurrentIndex)],
            "plate_pixels": bool(itm["PlatePixels"].Checked),
            "shadows": bool(itm["Shadows"].Checked),
            "layers": [itm["Layer%d" % n].Text for n in range(1, MAX_LAYERS + 1)],
            "background": itm["Background"].Text,
            "output_dir": itm["OutDir"].Text.strip() or default_settings()["output_dir"],
            "key": itm["Key"].Text,
        }

    def on_close(ev):
        loop.exit()

    def on_browse(ev):
        start = real_path(fusion, itm["OutDir"].Text)
        chosen = fusion.RequestDir(start if os.path.isdir(start) else os.path.expanduser("~"))
        if chosen:
            itm["OutDir"].Text = str(chosen)

    state = {"done": False}

    def on_generate(ev):
        if state["done"]:  # the teal button says Close after a finished run
            on_close(ev)
            return
        values = current_values()
        show_nodes()  # the selection may have changed since the window opened
        if values["key"].strip():  # remember a typed key now, even if this run then fails
            where = save_api_key(values["key"])
            itm["Key"].Text = ""
            itm["Key"].PlaceholderText = (KEY_SAVED_TEXT if where == "keychain" else
                                          "Key saved in ~/.cvt (the Keychain could not be used). Paste a new key only to replace it."
                                          if where == "file" else KEY_MISSING_TEXT)
        itm["Status"].StyleSheet = BIG_WARNING_STYLE
        itm["Status"].Text = "WORKING - DO NOT TOUCH %s" % app_name.upper()
        itm["Detail"].StyleSheet = HINT_STYLE
        itm["Generate"].Enabled = False

        def progress(fraction, text):
            itm["Detail"].Text = ("%s\n%s\nPlease wait until this window says DONE."
                                  % (progress_squares(fraction), text))

        progress(0, "Starting ...")
        try:
            fusion.Wait(0.05)
        except Exception:
            pass
        try:
            ok, message = edit_current_frame(fusion, live_comp(), values, progress)
        finally:
            itm["Generate"].Enabled = True
        itm["Status"].StyleSheet = BIG_DONE_STYLE if ok else BIG_FAIL_STYLE
        itm["Status"].Text = "DONE - you can close this window" if ok else "NOTHING WAS ADDED"
        itm["Detail"].StyleSheet = HINT_STYLE if ok else WARNING_STYLE
        itm["Detail"].Text = message
        print("%s: %s" % (SCRIPT_TITLE, message))
        # Remember the options (never the key in the settings file).
        settings.update({k: values[k] for k in ("prompt", "mode", "model", "size", "variations", "add_resize", "auto_close", "wording",
                                             "plate_pixels", "shadows", "layers", "background", "output_dir")})
        save_settings(settings)
        if ok and values["auto_close"] and not values.get("_attention"):
            print("%s: closing the window (Close this window when done is ticked)." % SCRIPT_TITLE)
            on_close(ev)
            return
        if ok:
            # Something has changed, so Cancel would promise too much: the teal button is now Close.
            itm["Generate"].Text = "Close"
            itm["Cancel"].Enabled = False
            state["done"] = True

    def on_edit(ev):
        """The prompt or an option changed after a finished run: Generate may be used again."""
        if state["done"]:
            state["done"] = False
            itm["Generate"].Enabled = True
            itm["Generate"].Text = "Generate"
            itm["Cancel"].Enabled = True

    for box in ["Prompt", "Background"] + ["Layer%d" % n for n in range(1, MAX_LAYERS + 1)]:
        setattr(getattr(win.On, box), "TextChanged", on_edit)
    for combo in ("Size", "Variations"):
        setattr(getattr(win.On, combo), "CurrentIndexChanged", on_edit)

    def on_model(ev):
        on_edit(ev)
        current = size_keys[max(0, itm["Size"].CurrentIndex)] if size_keys else "Default"
        fill_sizes(current)

    win.On.Model.CurrentIndexChanged = on_model

    def on_mode(ev):
        on_edit(ev)
        show_nodes()

    win.On.Mode.CurrentIndexChanged = on_mode
    win.On.Wording.CurrentIndexChanged = on_mode
    show_nodes()
    win.On.Main.Close = on_close
    win.On.Cancel.Clicked = on_close
    win.On.Browse.Clicked = on_browse
    win.On.Generate.Clicked = on_generate

    win.Show()
    loop.run(win)
    win.Hide()


# ---------------------------------------------------------------------------
# The Nano Banana node (macro cvt_NanoBanana): its buttons run this script
# ---------------------------------------------------------------------------

NODE_DATA_KEY = "cvt_nano_banana.node"   # the node's buttons set "<action>|<node name>" here
TAKES_KEY = "cvt_nano_banana.takes"      # kept on the node: every image it has made (JSON)
TAKE_KEY = "cvt_nano_banana.take"        # the one it shows (0 = the first)
NODE_WORDINGS = ["fill", "none", "layers"]  # the node's Mode list, in its order (read by label first)


def wording_from_label(label):
    """The Mode key for a label of the node's Mode list, of this or an older macro, or None."""
    label = (label or "").strip().lower()
    if not label:
        return None
    if label.startswith("layer"):
        return "layers"
    if "prompt" in label or label.startswith("none") or "don't" in label or "do not" in label:
        return "none"
    return "fill"  # Fill mask, Object removal, Outpainting, Remove things, Fill the black area


def masked_area_is_black(alpha_rows, red_rows, green_rows):
    """True when nearly all the pixels inside the mask are black, as the Outpaint Canvas leaves the
    area to fill: then the fill is an outpaint, not a removal."""
    inside = black = 0
    for arow, rrow, grow in zip(alpha_rows, red_rows, green_rows):
        for a, r, g in zip(arow, rrow, grow):
            if a >= 128:
                inside += 1
                if r <= CANVAS_BLACK and g <= CANVAS_BLACK:
                    black += 1
    return inside > 0 and black >= CANVAS_SHARE * inside
REF_MAX = 2048                           # a reference is sent at most this many pixels wide or tall
ALPHA_FG, ALPHA_BG, WHITE = 3, 8, 16     # Channel Booleans choices (counted from 0)
RED_BG, GREEN_BG = 5, 6
SOLID_LEVEL = 247                        # an alpha this bright everywhere means "no mask"
REFERENCE_NOTE_ONE = ("Image %d is a reference image. Use it only as the prompt describes; do not copy "
                      "its framing.")
REFERENCE_NOTE_MANY = ("Images %s and %d are reference images. Use them only as the prompt describes; do "
                       "not copy their framing.")


class Cancelled(Exception):
    pass


def node_part(children, prefix):
    """The node's own tool `prefix` (a second copy of the node names its tools prefix_1 ...)."""
    pattern = re.compile(r"^%s(_\d+)?$" % re.escape(prefix))
    for tool in children:
        if pattern.match(tool.Name or ""):
            return tool
    return None


def node_parts(node):
    try:
        children = list((node.GetChildrenList() or {}).values())
    except Exception:
        children = []
    optional = ["NB_Out"] + ["NB_Mask%d" % n for n in range(1, LAYER_MASKS + 1)]  # new in v3.03 and v3.15
    parts = {p: node_part(children, p) for p in optional + ["NB_In", "NB_Ref1", "NB_Ref2", "NB_Ref3", "NB_Loader", "NB_Resize", "NB_Uncrop", "NB_Alpha"]}
    missing = [p for p, t in parts.items() if t is None and p not in optional]
    return parts, missing


def upstream(router):
    """The output wired into one of the node's inputs (a PipeRouter), or None."""
    try:
        return router.Input.GetConnectedOutput()
    except Exception:
        return None


def output_size(comp, output, frame):
    try:
        img = output.GetValue(frame)
        if img and img.Width and img.Height:
            return int(img.Width), int(img.Height)
    except Exception:
        pass
    try:
        return tool_image_size(comp, output.GetTool(), frame)
    except Exception:
        return None


def alpha_rows_kind(width, height, rows):
    """"solid" (no mask: the alpha is white everywhere), "empty" (black everywhere) or "mask"."""
    low, high = 255, 0
    for row in rows:
        if row:
            low, high = min(low, min(row)), max(high, max(row))
    if low >= SOLID_LEVEL:
        return "solid"
    if high <= 8:
        return "empty"
    return "mask"


def render_alpha_masked(comp, frame, source, work_dir, base, pad=MASK_PAD):
    """Render the node's Image input around the mask in its alpha.

    Returns (plate_bytes, mime, mask_bytes or None, geometry, aspect, error). geometry is
    (x_offset, y_offset, crop_w, crop_h, plate_w, plate_h) with Fusion's offsets (y from the bottom);
    with no mask in the alpha (white everywhere) it is the whole frame and mask_bytes is None."""
    size = output_size(comp, source, frame)
    if not size:
        return None, None, None, None, None, "Could not read the size of the Image input."
    plate_w, plate_h = size
    matte = probe = shrink = crop = None
    try:
        # The alpha as a black-and-white picture (alpha in red, green and blue, white alpha).
        matte = _temp_tool(comp, "ChannelBoolean", TEMP_MASK_NAME)
        if matte is None:
            return None, None, None, None, None, "Could not add a Channel Booleans node for the alpha."
        for channel in ("ToRed", "ToGreen", "ToBlue"):
            matte.SetInput(channel, ALPHA_BG, 0)
        matte.SetInput("ToAlpha", WHITE, 0)
        matte.ConnectInput("Background", source)

        # 1. A small render of the alpha (in red), with the picture's red and green (in green and
        # blue), to find the mask (or see there is none) and whether the masked area is black.
        probe = _temp_tool(comp, "ChannelBoolean", TEMP_MASK_NAME + "Colors")
        if probe is None:
            return None, None, None, None, None, "Could not add a Channel Booleans node for the alpha."
        probe.SetInput("ToRed", ALPHA_BG, 0)
        probe.SetInput("ToGreen", RED_BG, 0)
        probe.SetInput("ToBlue", GREEN_BG, 0)
        probe.SetInput("ToAlpha", WHITE, 0)
        probe.ConnectInput("Background", source)
        shrink = _temp_tool(comp, "BetterResize", TEMP_MASK_NAME + "Probe")
        probe_h = max(1, int(round(MASK_PROBE_WIDTH * plate_h / float(plate_w))))
        shrink.SetInput("UseFrameFormatSettings", 0, 0)
        shrink.SetInput("Width", MASK_PROBE_WIDTH, 0)
        shrink.SetInput("Height", probe_h, 0)
        shrink.ConnectInput("Input", probe)
        path, _, error = render_node_frame(comp, frame, os.path.join(work_dir, base + "_probe"), shrink)
        if not path:
            return None, None, None, None, None, "Could not render the alpha: %s" % error
        with open(path, "rb") as f:
            probe_png = f.read()
        pw, ph, rows = png_first_channel(probe_png)
        kind = alpha_rows_kind(pw, ph, rows)
        if kind == "empty":
            return None, None, None, None, None, (
                "The Image input's alpha is black everywhere on this frame. Put your mask in its "
                "alpha (white where Nano Banana may change things), or give it a white alpha to "
                "edit the whole frame.")
        if kind == "solid":
            path, mime, error = render_node_frame(comp, frame, os.path.join(work_dir, base + "_frame"),
                                                  source)
            if not path:
                return None, None, None, None, None, "Could not render the frame: %s" % error
            with open(path, "rb") as f:
                return f.read(), mime, None, (0, 0, plate_w, plate_h, plate_w, plate_h), \
                    nearest_aspect((plate_w, plate_h)), ""

        bounds = mask_bounds(pw, ph, rows)
        sx, sy = plate_w / float(pw), plate_h / float(ph)
        bounds = (max(0, int(bounds[0] * sx) - 2), max(0, int(bounds[1] * sy) - 2),
                  min(plate_w, int(math.ceil(bounds[2] * sx)) + 2),
                  min(plate_h, int(math.ceil(bounds[3] * sy)) + 2))
        (cx, cy, cw, ch), aspect = crop_box(plate_w, plate_h, bounds, pad=pad)
        y_offset = plate_h - (cy + ch)  # Fusion counts from the bottom

        # 2. The picture and the mask, both through the same temporary Crop.
        crop = _temp_tool(comp, "Crop", TEMP_CROP_NAME)
        if crop is None:
            return None, None, None, None, None, "Could not add a Crop node."
        crop.SetInput("KeepCentered", 0, 0)
        crop.SetInput("XOffset", cx, 0)
        crop.SetInput("YOffset", y_offset, 0)
        crop.SetInput("XSize", cw, 0)
        crop.SetInput("YSize", ch, 0)
        results = []
        for src, tag in ((source, "_plate"), (matte, "_mask")):
            crop.ConnectInput("Input", src)
            path, mime, error = render_node_frame(comp, frame, os.path.join(work_dir, base + tag), crop)
            if not path:
                return None, None, None, None, None, "Could not render the %s: %s" % (tag[1:], error)
            with open(path, "rb") as f:
                results.append((f.read(), mime))
        (plate_bytes, plate_mime), (mask_bytes, _) = results
        try:
            _, _, reds = png_first_channel(probe_png, 1)
            _, _, greens = png_first_channel(probe_png, 2)
            canvas = masked_area_is_black(rows, reds, greens)
        except ValueError:
            canvas = False
        return (plate_bytes, plate_mime, mask_bytes, (cx, y_offset, cw, ch, plate_w, plate_h),
                aspect, "", canvas)
    except ValueError as e:
        return None, None, None, None, None, "Could not read the alpha render: %s" % e
    finally:
        _delete(crop, shrink, probe, matte)


def render_reference(comp, frame, source, work_dir, base):
    """A reference input's picture (at most REF_MAX on its longer side, as a JPEG when it can be).
    Returns (bytes, mime, error)."""
    size = output_size(comp, source, frame)
    shrink = None
    try:
        target = source
        if size and max(size) > REF_MAX:
            scale = REF_MAX / float(max(size))
            shrink = _temp_tool(comp, "BetterResize", TEMP_MASK_NAME + "Ref")
            shrink.SetInput("UseFrameFormatSettings", 0, 0)
            shrink.SetInput("Width", max(1, int(round(size[0] * scale))), 0)
            shrink.SetInput("Height", max(1, int(round(size[1] * scale))), 0)
            shrink.ConnectInput("Input", source)
            target = shrink
        path, mime, error = render_node_frame(comp, frame, os.path.join(work_dir, base), target,
                                              formats=((".jpg", "image/jpeg"),))
        if not path:
            return None, None, error
        with open(path, "rb") as f:
            return f.read(), mime, ""
    finally:
        _delete(shrink)


def loader_clip_path(comp, path):
    """ProjectMedia:/... instead of the real path, so the Loader follows the project."""
    try:
        clip = comp.ReverseMapPath(path) or path
        if clip[:13].lower() == "projectmedia:":
            clip = "ProjectMedia:" + clip[13:]
        return clip
    except Exception:
        return path


def read_takes(node):
    try:
        takes = json.loads(node.GetData(TAKES_KEY) or "[]")
    except (TypeError, ValueError):
        takes = []
    try:
        index = int(node.GetData(TAKE_KEY) or 0)
    except (TypeError, ValueError):
        index = 0
    return [t for t in takes if isinstance(t, dict)], index


def show_take(comp, node, parts, takes, index):
    """Point the node's Loader at take `index` and set its Resize and Uncrop to match."""
    take = takes[index]
    loader, resize, uncrop, alpha = parts["NB_Loader"], parts["NB_Resize"], parts["NB_Uncrop"], parts["NB_Alpha"]
    comp.Lock()  # stops Fusion opening a file browser for the Loader's new file
    try:
        loader.SetInput("Clip", take["clip"], 0)
        loader.SetInput("MissingFrames", 0, 0)  # Fail: a take whose file is gone must show as an error
        multiply_by_alpha(loader, bool(take.get("cutout")))
        repeat_still(comp, loader)
        resize.SetInput("UseFrameFormatSettings", 0, 0)
        resize.SetInput("Width", take["sent"][0], 0)
        resize.SetInput("Height", take["sent"][1], 0)
        uncrop.SetInput("KeepCentered", 0, 0)
        uncrop.SetInput("XSize", take["plate"][0], 0)
        uncrop.SetInput("YSize", take["plate"][1], 0)
        uncrop.SetInput("XOffset", -take["offset"][0], 0)
        uncrop.SetInput("YOffset", -take["offset"][1], 0)
        alpha.SetInput("ToAlpha", ALPHA_FG if take.get("alpha_from_input") else ALPHA_BG, 0)
        if parts.get("NB_Out") is not None:
            parts["NB_Out"].SetInput("Mix", 1.0, 0)  # the take, no longer the Image input passed through
    finally:
        comp.Unlock()
    node.SetData(TAKE_KEY, index)


def take_status(takes, index):
    take = takes[index]
    where = ("frame %d" % take["frame"]) if take.get("frame") is not None else "new image"
    return "Take %d of %d (%s): %s" % (index + 1, len(takes), where, take["file"])


def set_status(parts, text):
    try:
        parts["NB_Alpha"].SetInput("NBStatus", text, 0)
    except Exception:
        pass


def node_values(parts, settings):
    """The node's own controls, with the settings file for what the node does not have."""
    ctl = parts["NB_Alpha"]

    def number(name, default=0):
        try:
            return int(round(float(ctl.GetInput(name))))
        except (TypeError, ValueError):
            return default

    model_ids = [mid for _, mid in MODELS]
    values = dict(settings)
    values["prompt"] = ctl.GetInput("NBPrompt") or ""
    index = number("NBWording")
    label = None
    try:  # the list's own labels: a node made before v3.13 has three choices
        labels = ctl.NBWording.GetAttrs()["INPST_ComboControl_String"] or {}
        label = labels.get(index + 1, labels.get(str(index + 1), labels.get(float(index + 1))))
    except Exception:
        pass
    values["wording"] = (wording_from_label(label) or
                         NODE_WORDINGS[max(0, min(len(NODE_WORDINGS) - 1, index))])
    values["model"] = model_ids[max(0, min(len(model_ids) - 1, number("NBModel", len(model_ids) - 1)))]
    values["size"] = SIZES[max(0, min(len(SIZES) - 1, number("NBSize")))]
    values["variations"] = max(1, min(3, number("NBVariations") + 1))
    values["plate_pixels"] = bool(number("NBPlate"))  # nodes added before v3.15 do not have it
    values["shadows"] = bool(number("NBShadows"))     # nor before v3.20
    values["background"] = ctl.GetInput("NBBackground") or ""  # nor before v3.21
    count = number("NBLayerCount", 0)
    # The Cutout boxes shown; None: a node added before v3.20, with one line of the prompt for each layer.
    values["layers"] = [ctl.GetInput("NBLayer%d" % n) or "" for n in range(1, count + 1)] if count else None
    room = ctl.GetInput("NBRoom")  # percent; nodes added before v3.06 do not have it
    try:
        values["room"] = max(0.0, min(2.0, float(room) / 100.0)) if room is not None else MASK_PAD
    except (TypeError, ValueError):
        values["room"] = MASK_PAD
    return values


def node_layers(fusion, comp, node, parts, values, progress, cancelled, key, out_dir, base, loader_tag, frame,
                source, has_refs):
    """Generate in the Layers mode, for node_generate (a generator like it). The masks are the Cutout Mask
    inputs; with none, and no prompt, the mask in the Image input's alpha."""
    model = values["model"]
    if model != LAYERS_MODEL:
        return False, "Only Nano Banana 3 makes layers: choose it under Model."
    masks = []
    for n in range(1, LAYER_MASKS + 1):
        output = upstream(parts["NB_Mask%d" % n]) if parts.get("NB_Mask%d" % n) is not None else None
        if output is not None:
            masks.append((n, "Cutout Mask %d" % n, output, None))
    boxes, numbers = values.get("layers"), [m[0] for m in masks]
    items, error = (plan_layers(values["prompt"], numbers) if boxes is None else
                    plan_layer_boxes(boxes, numbers))  # before anything is rendered
    typed = (values["prompt"] or "").strip() if boxes is None else "".join(boxes).strip()
    work_dir = tempfile.mkdtemp(prefix="nb_node_")

    def check(number):
        if cancelled():
            raise Cancelled()
        progress(0.04, "Rendering the masks ...")

    try:
        if error:
            # No line and no Cutout Mask: the mask in the Image input's alpha is enough for one layer.
            progress(0.02, "Looking for a mask in the Image input ...")
            if masks or typed or \
                    layer_mask_kind(comp, frame, source, work_dir, "image")[0] != "alpha":
                if values["background"].strip() and not typed:
                    error = ("Say in Cutout 1 who or what stays in front of the new background, for example "
                             "\"the woman\".")
                return False, error
            masks = [(1, "The Image input's alpha", source, "alpha")]
            items, error = plan_layer_boxes([""], [1])
        progress(0.03, "Rendering the Image input ...")
        frame_bytes, mime, size, pictures, error = render_layer_inputs(comp, frame, source, masks, work_dir, check)
    finally:
        clear_folder(work_dir)
        dismiss_render_dialogs(fusion, comp, tries=2)
    if error:
        return False, error
    if len(frame_bytes) + sum(len(p) for p in pictures) > MAX_INLINE_BYTES:
        return False, "The picture and masks are too big to send together. Use fewer masks."
    ask, no_aspect = request_size(values["size"], size)
    text = layers_prompt(items, [m[0] for m in masks], values.get("shadows"), values.get("background"))
    print("%s node %s: layers prompt sent: %s" % (SCRIPT_TITLE, node.Name, text))
    body = build_request_body(text, frame_bytes, mime, ask, None if no_aspect else nearest_aspect(size),
                              [(p, "image/png") for p in pictures])
    count = values["variations"]
    replies = yield (model, key, body, count)
    letters = next_letters(out_dir, base, count)
    takes, _ = read_takes(node)
    first, sets, problems, notes = len(takes), [], [], []
    for letter, (response, error) in zip(letters, replies):
        if error:
            problems.append("set %s: %s" % (letter, error))
            continue
        saved, trouble, note = save_layers(response, items, out_dir, base, letter)
        problems += ["set %s: %s" % (letter, t) for t in trouble]
        if note:
            notes.append(note)
        if not saved:
            continue
        sets.append(saved)
        for path, _, cutout in saved:  # Previous and Next step through the layers too
            takes.append({"clip": loader_clip_path(comp, path), "file": os.path.basename(path), "frame": frame,
                          "sent": list(size), "plate": list(size), "offset": [0, 0],
                          "alpha_from_input": False, "cutout": cutout, "model": model})
        add_layer_stack(comp, node, saved, "%s_f%04d_%s" % (loader_tag, frame, letter), size,
                        source if values.get("plate_pixels") else None, bool(values.get("shadows")),
                        layer_comments(items, values.get("background")))
    if not sets:
        if problems and all("cancel" in p for p in problems):
            return False, "Cancelled: nothing was changed."
        return False, "; ".join(problems) or "No layers came back."
    node.SetData(TAKES_KEY, json.dumps(takes))
    comp.StartUndo("Nano Banana node")
    try:
        show_take(comp, node, parts, takes, first)
    finally:
        comp.EndUndo(True)
    pool, trouble = add_to_media_pool(fusion, [path for one in sets for path, _, _ in one])
    problems += [trouble] if trouble else []
    message = "%s. %s Previous and Next show each layer." % (
        take_status(takes, first), layers_message(sets, out_dir, frame, problems, notes, pool))
    if exact_note(values["size"], size):
        message += " " + exact_note(values["size"], size)
    if has_refs:
        message += " The Reference images are not used in Mode Layers."
    return True, message


def node_generate(fusion, comp, node, parts, values, progress, cancelled):
    """Generate for the node. A generator: it yields (model, key, body, count) once, when the
    requests are to be sent, and is sent back the list of (reply, error) that came back, so the
    window can send them on a thread and keep its Cancel button working. Returns (ok, message)."""
    model = values["model"]
    model_label = next(label for label, mid in MODELS if mid == model)
    if values["size"] not in model_sizes(model):
        allowed = ", ".join(s for s in model_sizes(model) if s != "Default")
        return False, "%s does not make %s images: Size %s is only for %s. Choose Default or %s." % (
            model_label.split(" (")[0], values["size"], values["size"],
            " and ".join(label.split(" (")[0] for label, mid in MODELS if values["size"] in model_sizes(mid)),
            allowed)
    key = load_api_key("")
    if not key:
        return False, "No Gemini API key yet: click Generate and paste it in the window that opens."
    is_resolve = host_is_resolve(fusion)
    if not is_resolve and not (comp.GetAttrs("COMPS_FileName") or ""):
        return False, "Save the comp first (comp:/ is the folder the comp is saved in)."
    out_dir, used = host_out_dir(fusion, comp, values.get("output_dir"), is_resolve)
    if unmapped(out_dir):
        return False, "Could not turn '%s' into a folder." % used
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError as e:
        return False, "Could not make the output folder: %s" % e

    prompt = (values["prompt"] or "").strip()
    wording = values["wording"]
    frame = int(round(comp.CurrentTime))
    source = upstream(parts["NB_In"])
    refs = [(n, upstream(parts["NB_Ref%d" % n])) for n in (1, 2, 3)]
    refs = [(n, out) for n, out in refs if out is not None]
    new_image = source is None
    if wording == "layers" and new_image:
        return False, "Connect the picture to split to Image first (Mode is Layers)."
    file_tag, loader_tag = model_tags(model)
    clip = source_name(comp, node, is_resolve, fusion)
    if new_image and not prompt:
        return False, "Nothing is connected to Image, so this makes a new image: type a prompt first."

    if wording == "layers":
        result = yield from node_layers(fusion, comp, node, parts, values, progress, cancelled, key, out_dir,
                                        file_base(clip, file_tag, "layers", frame), loader_tag, frame, source,
                                        bool(refs))
        return result

    work_dir = tempfile.mkdtemp(prefix="nb_node_")
    mask_bytes = None
    outpaint = False
    try:
        if new_image:
            base = file_base(clip, file_tag, "new")
            try:
                plate = (int(comp.GetPrefs("Comp.FrameFormat.Width")),
                         int(comp.GetPrefs("Comp.FrameFormat.Height")))
            except (TypeError, ValueError):
                plate = None
            if not plate:
                return False, "Could not read the comp's frame size."
            geo = (0, 0, plate[0], plate[1], plate[0], plate[1])
            aspect = nearest_aspect(plate, tolerance=1.0)
            frame_bytes = mime = None
        else:
            progress(0.02, "Rendering the Image input ...")
            rendered = render_alpha_masked(comp, frame, source, work_dir, "image",
                                           pad=values.get("room", MASK_PAD))
            frame_bytes, mime, mask_bytes, geo, aspect, error = rendered[:6]
            if error:
                return False, error
            # Fill mask: black under the mask (the Outpaint Canvas) is an outpaint, else a removal.
            outpaint = wording == "fill" and bool(mask_bytes) and len(rendered) > 6 and rendered[6]
            kind = "outpaint" if outpaint else "inpaint" if mask_bytes else "edit"
            base = file_base(clip, file_tag, kind, frame)
            if not prompt and wording == "none":
                return False, "Type what you want changed first (Mode is \"Prompt only\")."
            if not prompt and not mask_bytes and wording == "fill":
                return False, ("The Image input's alpha is white everywhere, so there is no mask: type "
                               "what you want changed, or put a mask in the alpha.")
            if refs and not prompt:
                return False, "Say in the prompt what to take from the reference image%s." % (
                    "s" if len(refs) > 1 else "")
        ref_images = []
        for i, (n, out) in enumerate(refs):
            if cancelled():
                raise Cancelled()
            progress(0.03 + 0.01 * i, "Rendering Reference %d ..." % n)
            data, ref_mime, error = render_reference(comp, frame, out, work_dir, "ref%d" % n)
            if error:
                return False, "Could not render Reference %d: %s" % (n, error)
            ref_images.append((data, ref_mime))
    finally:
        for leftover in glob.glob(os.path.join(work_dir, "*")):
            try:
                os.remove(leftover)
            except OSError:
                pass
        try:
            os.rmdir(work_dir)
        except OSError:
            pass
    dialog_problem = ""
    if not new_image or ref_images:
        progress(0.05, "Closing Fusion's Render completed box ...")
        _, dialog_problem = dismiss_render_dialogs(fusion, comp, tries=2)

    # The wording added after the prompt, and the note naming each image.
    if new_image:
        template = ""
    elif mask_bytes:
        template = (OUTPAINT_TEMPLATE + "\n\n" + MASK_NOTE if outpaint else
                    MASK_TEMPLATE if wording == "fill" and not ref_images else MASK_NOTE)
    else:
        template = next((t for _, k, t in WORDINGS if k == wording), "")
    images = ([] if new_image else [(frame_bytes, mime)]) + ([(mask_bytes, "image/png")] if mask_bytes else [])
    if ref_images:
        first = len(images) + 1
        numbers = list(range(first, first + len(ref_images)))
        many = len(numbers) > 1
        if many:
            note = REFERENCE_NOTE_MANY % (", ".join(str(n) for n in numbers[:-1]), numbers[-1])
        else:
            note = REFERENCE_NOTE_ONE % numbers[0]
        template = (template + "\n\n" + note).strip() if template else note
    full_prompt = (prompt + "\n\n" + template).strip() if template else prompt
    size, no_aspect = request_size(values["size"], (geo[2], geo[3]))
    if no_aspect:
        aspect = None
    body = build_request_body(full_prompt, images[0][0] if images else None,
                              images[0][1] if images else None, size, aspect, images[1:] + ref_images)
    total = sum(len(d) for d, _ in images + ref_images)
    if total > MAX_INLINE_BYTES:
        return False, ("The images add up to %.1f MB, more than Gemini takes (%d MB): use fewer or "
                       "smaller references." % (total / 1048576.0, MAX_INLINE_BYTES // 1048576))
    print("%s node %s: prompt sent (size %s, aspect %s, %d image%s): %s" % (
        SCRIPT_TITLE, node.Name, size or "default", aspect or "none", len(images) + len(ref_images),
        "" if len(images) + len(ref_images) == 1 else "s", full_prompt.replace("\n", " ")))

    count = values["variations"]
    replies = yield (model, key, body, count)
    letters = next_letters(out_dir, base, count)
    takes, _ = read_takes(node)
    added, problems, notes, stretch, size_note, saved = [], [], [], "", "", []
    if len(replies) < count:
        problems.append("cancelled after %d of %d" % (len(replies), count))
    for n, (response, error) in enumerate(replies, 1):
        if error == "cancelled":
            problems.append("image %d: cancelled" % n)
            continue
        if error:
            problems.append("image %d: %s" % (n, error))
            continue
        image, out_mime, note, error = extract_result(response)
        if error:
            problems.append("image %d: no image came back: %s" % (n, error))
            continue
        returned = image_size(image)
        if new_image:
            size_note = size_note or new_image_note(values["size"], (geo[2], geo[3]), returned)
        elif returned and not stretch:
            change = (returned[0] / float(returned[1])) / (geo[2] / float(geo[3])) - 1
            if abs(change) > 0.02:
                stretch = ("Gemini returned %dx%d, a different shape from the %dx%d sent, so it is "
                           "stretched by about %d%%." % (returned[0], returned[1], geo[2], geo[3],
                                                         round(abs(change) * 100)))
        path = os.path.join(out_dir, "%s_%s%s" % (base, letters[n - 1], extension_for(out_mime)))
        try:
            with open(path, "wb") as f:
                f.write(image)
        except OSError as e:
            problems.append("image %d: could not save it: %s" % (n, e))
            continue
        if note:
            notes.append(note)
        if more_images_note(response):
            problems.append(more_images_note(response))
        saved.append((path, letters[n - 1]))
        cutout = png_has_alpha(image) and not mask_bytes  # its own transparency is kept (no mask to show)
        # A new image is shown at its own size, so the node's Resize and Uncrop do nothing to it.
        own = list(returned) if new_image and returned else None
        takes.append({"clip": loader_clip_path(comp, path), "file": os.path.basename(path),
                      "frame": None if new_image else frame, "sent": own or [geo[2], geo[3]],
                      "plate": own or [geo[4], geo[5]], "offset": [geo[0], geo[1]],
                      "alpha_from_input": not new_image and not cutout, "cutout": cutout, "model": model})
        added.append(len(takes) - 1)

    if added:
        node.SetData(TAKES_KEY, json.dumps(takes))
        comp.StartUndo("Nano Banana node")
        try:
            show_take(comp, node, parts, takes, added[0])
        finally:
            comp.EndUndo(True)
        add_take_loaders(comp, node, saved, loader_tag, new_image, frame, geo, prompt)
    if not new_image or ref_images:
        clicked, late = dismiss_render_dialogs(fusion, comp, tries=3)
        dialog_problem = "" if clicked else (late if dialog_problem else "")
    if not added:
        if problems and all("cancel" in p for p in problems):
            return False, "Cancelled: nothing was changed."
        return False, "; ".join(problems) or "No image came back."
    message = "%s. %d new take%s in %s." % (take_status(takes, added[0]), len(added),
                                             "" if len(added) == 1 else "s", out_dir)
    pool, trouble = add_to_media_pool(fusion, [path for path, _ in saved])
    problems += [trouble] if trouble else []
    message += pool
    if len(takes) > 1:
        message += " Previous and Next switch takes."
    size_text = size_note if new_image else exact_note(values["size"], (geo[2], geo[3]))
    for extra in ([stretch] if stretch else []) + ([size_text] if size_text else []) + \
            (["Problems: " + "; ".join(problems)] if problems else []) + \
            (["Fusion's Render completed box could not be closed: " + dialog_problem] if dialog_problem else []) + \
            (["Gemini said: " + notes[0]] if notes else []):
        message += " " + extra
    return True, message


def add_take_loaders(comp, node, saved, loader_model, new_image, frame, geo, prompt=""):
    """Each new take as its own row left of the node and lower (connected to nothing), a Loader with a Resize back to the
    size sent and, when a crop was sent, an Uncrop to the full plate: the same chain the script window
    adds. A new image is only the Loader, at the size it was generated. `saved` is [(path, letter)]. Returns the names of the nodes added."""
    if not saved:
        return []
    kind = "new" if new_image else None
    sent = (geo[2], geo[3])
    cropped = not new_image and (geo[0], geo[1], geo[2], geo[3]) != (0, 0, geo[4], geo[5])
    uncrop = (-geo[0], -geo[1], geo[4], geo[5], "") if cropped else None
    names = []
    try:
        x, row = patch_spot(comp, node, len(saved), 1 if new_image else 2 + bool(uncrop))
    except Exception:
        x, row = None, None
    for n, (path, letter) in enumerate(saved, 1):
        stem = os.path.splitext(os.path.basename(path))[0]
        if kind is None:  # <clip>_nb3_f1035_inpaint_B -> NB3_f1035_inpaint_B, as in the window
            parts = stem.split("_")
            tag = "%s_%s_%s" % (loader_model, parts[-3], parts[-2]) if len(parts) >= 4 else stem
        else:
            tag = "%s_new" % loader_model
        lx, lrow = (x, row + ROW_GAP * (n - 1)) if x is not None else (-32768, -32768)
        comp.StartUndo("Nano Banana take Loader")
        try:
            name = add_loader(comp, path, "%s_%s" % (tag, letter), lx, lrow, prompt)
            if name:
                names.append(name)
                try:
                    pos = list(comp.CurrentFrame.FlowView.GetPosTable(comp.FindTool(name)).values())[:2]
                    lx, lrow = pos[0], pos[1]
                except Exception:
                    pass
                if not new_image:
                    names.extend(add_resize_uncrop(comp, name, sent, uncrop, lx, lrow))
        finally:
            comp.EndUndo(True)
    return names


def ask_in_thread(shared, model, key, body, count):
    """Send the requests one after another on a thread (curl only: no Fusion calls), so the window
    stays live. Progress, replies and "finished" go into `shared`; shared["cancel"] stops them."""
    def work():
        try:
            for n in range(1, count + 1):
                started = time.time()

                def tick(n=n, started=started):
                    waited = time.time() - started
                    share = 1 - 1 / (1 + waited / 45.0)
                    shared["fraction"] = 0.06 + 0.9 * ((n - 1) + share) / count
                    shared["text"] = "Image %d of %d: waiting for Gemini (%d s) ..." % (n, count, waited)
                    time.sleep(0.1)
                    return not shared["cancel"]

                shared["replies"].append(call_gemini(model, key, body, tick))
                if shared["cancel"]:
                    break
        except Exception as e:  # reported like a failed request
            shared["replies"].append((None, "the request failed: %s" % e))
        finally:
            shared["finished"] = True

    thread = threading.Thread(target=work)
    thread.daemon = True
    thread.start()


def node_progress_window(fusion, bmd, job):
    """A small window with a progress bar and Cancel while `job(progress, cancelled)` runs (a
    generator, see node_generate). It closes itself when the job went well; otherwise it shows why,
    with a Close button."""
    ui = fusion.UIManager
    disp = ui_dispatcher(fusion, bmd)
    loop = WindowLoop(disp)
    width, height = 520, 190
    win = disp.AddWindow({
        "ID": "NBNode", "WindowTitle": window_title(), "Geometry": centered_geometry(width, height),
        "StyleSheet": WINDOW_STYLE,
    }, ui.VGroup({"Spacing": 6}, [
        ui.Label({"ID": "Status", "Text": "WORKING - DO NOT TOUCH THE COMP", "StyleSheet": BIG_WARNING_STYLE,
                  "Weight": 0}),
        ui.Label({"ID": "Detail", "Text": progress_squares(0) + "\nStarting ...", "WordWrap": True,
                  "StyleSheet": HINT_STYLE, "Weight": 1}),
        ui.VGap(4, 0),
        *button_divider(ui, width - 24),
        ui.HGroup({"Weight": 0}, [
            ui.HGap(0, 1),
            ui.Button({"ID": "Cancel", "Text": "Cancel", "Weight": 0}),  # not Default: Return must not cancel
        ]),
    ]))
    itm = win.GetItems()
    shared = {"cancel": False, "finished": False, "replies": [], "fraction": 0.06, "text": ""}
    state = {"started": False, "done": False, "gen": None,
             "result": (False, "Cancelled: nothing was changed.")}
    poll = ui.Timer({"ID": "NBPoll", "Interval": 200, "SingleShot": False})

    def progress(fraction, text):
        itm["Detail"].Text = "%s\n%s" % (progress_squares(fraction), text)

    def finish(result):
        state["result"], state["done"] = result, True
        if result[0]:
            loop.exit()
            return
        itm["Status"].Text = "CANCELLED" if result[1].startswith("Cancelled") else "NOTHING WAS CHANGED"
        itm["Status"].StyleSheet = BIG_FAIL_STYLE
        itm["Detail"].StyleSheet = WARNING_STYLE
        itm["Detail"].Text = result[1]
        itm["Cancel"].Text = "Close"
        try:
            itm["Cancel"].Default = True  # the window now only shows the result: Close is the teal button
        except Exception:
            pass

    def advance(value):
        """Run the job up to its requests (or to its end)."""
        try:
            if state["gen"] is None:
                state["gen"] = job(progress, lambda: shared["cancel"])
                request = next(state["gen"])
            else:
                request = state["gen"].send(value)
        except StopIteration as stop:
            finish(stop.value or (False, "Nothing came back."))
            return
        except Cancelled:
            finish((False, "Cancelled: nothing was changed."))
            return
        except Exception as e:  # shown in the window, never lost
            finish((False, "Something went wrong: %s" % e))
            return
        if shared["cancel"]:
            finish((False, "Cancelled: nothing was changed."))
            return
        progress(0.06, "Sending to Gemini ...")
        ask_in_thread(shared, *request)
        poll.Start()

    def on_timeout(ev):
        who = ev["who"] if ev else ""
        if who == "NBStart" and not state["started"]:
            state["started"] = True
            advance(None)
        elif who == "NBPoll" and not state["done"]:
            if shared["text"]:
                progress(shared["fraction"], shared["text"] if not shared["cancel"] else "Cancelling ...")
            if shared["finished"]:
                poll.Stop()
                advance(list(shared["replies"]))

    def on_close(ev):
        if state["done"] or not state["started"]:
            shared["cancel"] = True
            loop.exit()
        else:
            shared["cancel"] = True
            itm["Detail"].Text = "Cancelling ..."

    start = ui.Timer({"ID": "NBStart", "Interval": 150, "SingleShot": True})
    disp.On.Timeout = on_timeout  # timers report to the dispatcher, not to the window
    win.On.NBNode.Close = on_close
    win.On.Cancel.Clicked = on_close
    win.Show()
    start.Start()
    if not loop.run(win):
        shared["cancel"] = True  # the window was lost: stop the request
    try:
        poll.Stop()
    except Exception:
        pass
    win.Hide()
    return state["result"]


def node_key_field(parts):
    """The node's API Key input, or None (nodes added before v3.07 do not have it)."""
    try:
        for inp in (parts["NB_Alpha"].GetInputList() or {}).values():
            if inp.GetAttrs().get("INPS_ID") == "NBKey":
                return inp
    except Exception:
        pass
    return None


def show_key_field(parts, visible=False):
    """The node's API Key section holds only Forget Key (v3.26). A node added before v3.26 still has a
    Gemini key field: it is kept hidden, so a key is never typed into the comp, where autosaves, project
    backups and copies of the node would keep it. `visible` is kept for older callers and ignored."""
    try:
        inputs = {i.GetAttrs().get("INPS_ID"): i for i in (parts["NB_Alpha"].GetInputList() or {}).values()}
    except Exception:
        return

    def show(input_id, on):
        if input_id in inputs:
            try:
                inputs[input_id].SetAttrs({"INPB_IC_Visible": bool(on)})
            except Exception:
                pass

    show("NBKey", False)
    show("NBForget", True)
    show("NBKeySection", "NBForget" in inputs)


def key_window(fusion, bmd, refused=False):
    """Ask for the Gemini key in a small window with a password box, and save it in the Keychain.
    The key never goes into the comp. Returns True when a key was saved."""
    ui = fusion.UIManager
    disp = ui_dispatcher(fusion, bmd)
    loop = WindowLoop(disp)
    width, height = 520, 300
    intro = ("Gemini refused the saved key. Paste a new one." if refused else
             "Paste your Gemini API key once.")
    private = ("Your key is private:\n"
               "\u2022  Saved in your macOS Keychain, locked to your login\n"
               "\u2022  Sent only to Google, never to Creative Video Tips\n"
               "\u2022  Not stored in the comp, the project or any file")
    win = disp.AddWindow({
        "ID": "NBKeyWin", "WindowTitle": window_title(), "Geometry": centered_geometry(width, height),
        "StyleSheet": WINDOW_STYLE,
    }, ui.VGroup({"Spacing": 6}, [
        section_heading(ui, "Gemini key", first=True),
        ui.Label({"Text": intro, "WordWrap": True, "StyleSheet": HINT_STYLE, "Weight": 0,
                  "MinimumSize": [0, 22]}),  # without a height a label is squashed
        ui.Label({"Text": private, "WordWrap": True, "StyleSheet": HINT_STYLE, "Weight": 0,
                  "MinimumSize": [0, 86]}),
        ui.LineEdit({"ID": "Key", "EchoMode": "Password", "PlaceholderText": "Paste your key here",
                     "Weight": 0}),
        ui.Label({"ID": "Note", "Text": "No key yet? Click Get a Key to open Google AI Studio "
                  "(aistudio.google.com/apikey). Google bills each image to your own account.",
                  "WordWrap": True, "StyleSheet": HINT_STYLE, "Weight": 0, "MinimumSize": [0, 46]}),
        *button_divider(ui, width - 24),
        ui.HGroup({"Weight": 0}, [
            ui.Button({"ID": "GetKey", "Text": "Get a Key", "Weight": 0}),
            ui.HGap(0, 1),
            ui.Button({"ID": "Cancel", "Text": "Cancel", "Weight": 0}),
            ui.Button({"ID": "Save", "Text": "Save Key", "Default": True, "Weight": 0}),
        ]),
    ]))
    itm = win.GetItems()
    state = {"saved": False}

    def on_save(ev):
        typed = (itm["Key"].Text or "").strip()
        if typed and save_api_key(typed) == "keychain":
            state["saved"] = True
            loop.exit()
            return
        itm["Key"].Text = ""
        itm["Note"].StyleSheet = WARNING_STYLE
        itm["Note"].Text = ("That key could not be saved in your Keychain. Check it was pasted whole, "
                            "with no spaces, and try again.")

    def on_close(ev):
        loop.exit()

    def on_get_key(ev):
        try:
            subprocess.Popen(["/usr/bin/open", KEY_PAGE_URL])  # the default browser; the window stays open
        except OSError as e:
            itm["Note"].Text = "Could not open the browser (%s): go to %s" % (e, KEY_PAGE_URL)

    win.On.GetKey.Clicked = on_get_key
    win.On.NBKeyWin.Close = on_close
    win.On.Cancel.Clicked = on_close
    win.On.Save.Clicked = on_save
    win.Show()
    loop.run(win)
    try:
        itm["Key"].Text = ""
    except Exception:
        pass
    win.Hide()
    return state["saved"]


def take_node_key(parts):
    """Save a key pasted in the node's API Key field in the Keychain, clear the field (so the key is
    not kept in the comp) and hide it once a key is saved. Returns an error message or ""."""
    ctl = parts["NB_Alpha"]
    try:
        typed = (ctl.GetInput("NBKey") or "").strip()
    except Exception:
        typed = ""
    if typed:
        try:
            ctl.SetInput("NBKey", "", 0)
        except Exception:
            pass
        if not keychain_write(typed):
            show_key_field(parts)
            return ("The key in this node's old API Key field could not be saved in your Keychain, so "
                    "the field was cleared and nothing was sent. Click Generate and paste it in the window.")
        print("%s: moved the Gemini key from the node's old field into your Keychain." % SCRIPT_TITLE)
    show_key_field(parts)
    return ""


def run_node(fusion, comp, bmd, request):
    """A button on a Nano Banana node was clicked: request is "<action>|<node name>"."""
    action, _, name = request.partition("|")
    node = comp.FindTool(name) if name else None
    if node is None:
        print("%s: could not find the node '%s'." % (SCRIPT_TITLE, name))
        return 1
    parts, missing = node_parts(node)
    if missing:
        print("%s: '%s' is not a Nano Banana node (missing %s)." % (SCRIPT_TITLE, name, ", ".join(missing)))
        return 1
    try:
        comp.CurrentFrame.FlowView.Select()  # nothing selected, so new temporary nodes stay unwired
    except Exception:
        pass
    try:
        if action == "forget":
            removed = forget_key()
            show_key_field(parts)
            still = keychain_read() or os.environ.get("GEMINI_API_KEY", "").strip()
            if removed and not still:
                message = ("The Gemini key is removed from this Mac. To stop it working anywhere, also "
                           "delete it at aistudio.google.com/apikey.")
            elif still:
                message = ("A Gemini key is still found (the GEMINI_API_KEY setting, or a keychain this "
                           "script cannot change): remove it there.")
            else:
                message = "No Gemini key was saved on this Mac."
            set_status(parts, message)
            print("%s: Forget Key: removed %s." % (SCRIPT_TITLE, ", ".join(removed) or "nothing"))
            return 0
        problem = take_node_key(parts)
        if problem:
            set_status(parts, problem)
            return 1
        if action in ("previous", "next"):
            takes, index = read_takes(node)
            if not takes:
                set_status(parts, "No takes yet: click Generate.")
                return 0
            index = (index + (1 if action == "next" else -1)) % len(takes)
            comp.StartUndo("Nano Banana take")
            try:
                show_take(comp, node, parts, takes, index)
            finally:
                comp.EndUndo(True)
            set_status(parts, take_status(takes, index))
            print("%s: %s shows %s" % (SCRIPT_TITLE, node.Name, take_status(takes, index)))
            return 0
        if not load_api_key(""):
            # One window per click: a second window opened after the key window in the same run never
            # showed (v3.26-3.29), so the key window ends this click and Generate is clicked again.
            if key_window(fusion, bmd):
                set_status(parts, "Key saved in your Keychain. Click Generate again.")
                return 0
            set_status(parts, "No Gemini key, so nothing was sent. Click Generate and paste your key in "
                              "the window that opens.")
            return 1
        settings = load_settings()
        values = node_values(parts, settings)
        set_status(parts, "Working ...")
        ok, message = node_progress_window(
            fusion, bmd, lambda progress, cancelled: node_generate(fusion, comp, node, parts, values,
                                                                   progress, cancelled))
        set_status(parts, message if ok or message.startswith("Cancelled") else "Nothing changed: " + message)
        if not ok and "api key" in message.lower() and ("not valid" in message.lower() or "invalid" in message.lower()):
            forget_key()  # Gemini refused it: remove it, so the next Generate asks for a new one
            set_status(parts, "Gemini refused the API key, so it was removed from your Keychain. Click "
                              "Generate to paste a new one.")
        print("%s: %s: %s" % (SCRIPT_TITLE, node.Name, message))
        return 0 if ok else 1
    finally:
        try:
            comp.SetActiveTool(node)  # the Inspector shows the node again
        except Exception:
            pass


def main():
    resolve_app = globals().get("resolve")
    fusion = globals().get("fusion")
    if fusion is None:
        resolve_app = resolve_app or get_resolve()
        fusion = resolve_app.Fusion() if resolve_app is not None else None
    if fusion is None:
        print("%s: could not connect to Fusion. Run this script from Workspace > Scripts on the "
              "Fusion page." % SCRIPT_TITLE)
        return 1

    comp = globals().get("comp") or fusion.GetCurrentComp()
    if comp is None:
        print("%s: no Fusion comp is open. Go to the Fusion page and run the script again."
              % SCRIPT_TITLE)
        return 1

    bmd = globals().get("bmd")
    if bmd is None:
        try:
            import BlackmagicFusion as bmd
        except ImportError:
            print("%s: could not open the window (BlackmagicFusion module not found)." % SCRIPT_TITLE)
            return 1

    # A button on a Nano Banana node sets this before it runs the script.
    try:
        request = comp.GetData(NODE_DATA_KEY) or ""
    except Exception:
        request = ""
    if request:
        comp.SetData(NODE_DATA_KEY, "")
        return run_node(fusion, comp, bmd, request)

    show_window(fusion, comp, bmd, load_settings())
    return 0


if __name__ == "__main__" or "resolve" in globals():
    main()
