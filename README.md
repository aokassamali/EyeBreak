# EyeBreak

EyeBreak reminds you to look away from the screen every 20 minutes. I built it so I could stop setting a new timer after each break.

## Start the timer

Use Python with Tkinter. Run these commands from the project folder.

```sh
python -m pip install pystray pillow
python eye_break_window.py
```

## Use the timer

When the timer reaches zero, the reminder window opens. Select **I'm back!** after your break to start the next 20 minutes.

- Select **Pause** to stop the countdown. Select **Resume** to continue.
- Close the window to minimize it. The timer keeps running.
- To exit EyeBreak, select **Quit** from the system tray menu.
