# ASCII Betta

A little ASCII betta fish that lives on your desktop.

![A pink ASCII betta fish swimming and eating food pellets](demo.gif)

There is no score and no way to lose. The fish drifts around your
desktop, behind your open apps, and when you feel like it, you drop it some food.

- The fish glides, rests and flutters its fins on its own.
- Click the food jar and it chases the falling pellets.
- It gets hungry in real time, over about 8 hours, even while the game is closed.
- A hungry fish turns pale and slow, but it never dies.
- It is one Python file with nothing extra to install, and it never goes online.

## Play on Windows

### 1. Install Python

Skip this step if you already have Python 3.9 or newer.

1. Go to [python.org/downloads](https://www.python.org/downloads/).
2. Click **Download Python install manager**, open the downloaded file and
   click **Install**.
3. Open the Start menu, type `cmd` and press Enter.
4. Type `py --version` and press Enter. You should see `Python 3.` followed by
   more numbers. If it says that no Python is installed, run `py install default`.

### 2. Download the game

1. On this GitHub page, click the green **Code** button, then **Download ZIP**.
2. Right-click the ZIP file, choose **Extract All** and open the extracted folder.

### 3. Start it

Double-click `betta.pyw`. If Windows asks which app to use, choose **Python**.

The fish lives behind your open apps, so press Win+M to minimize them and see it.

If nothing appears, click the address bar of the folder, type `cmd`, press Enter
and run `py betta.pyw`. That shows any error message.

## Controls

| Action | How |
| --- | --- |
| Feed the fish | Left-click the food jar |
| Move the jar | Drag it |
| Quit | Right-click the jar |

The bar on the jar shows how full the fish is. Above 95% it won't take more food.

## Start it with Windows (optional)

1. Right-click `betta.pyw` and create a shortcut.
2. Press Win+R, type `shell:startup` and press Enter.
3. Move the shortcut into the folder that opens.

## Mac and Linux

The game is made for Windows. It also runs on Linux, where the fish sits in a
small dark box. On Debian or Ubuntu, install the window toolkit first with
`sudo apt install python3-tk`, then run `python3 betta.pyw`. It has not been
tested on a Mac.

## Make it yours

Open `betta.pyw` in any text editor:

- `FRAMES` holds the fish art. Draw it facing right; the left-facing fish is
  mirrored for you.
- `ALWAYS_ON_TOP` is `False` so the fish stays behind your apps. Set it to
  `True` to let it swim over them.
- `HOURS_UNTIL_HUNGRY` sets how quickly it gets hungry.
- `FOOD_VALUE` sets how filling each pellet is.
- `#ff5c8a` is the fish's color.

## Good to know

- The fish stays on your main monitor.
- To see it, minimize your apps (Win+M does them all at once). The Show desktop
  shortcut, Win+D, may hide the fish too.
- Progress is saved in `.ascii_betta.json` in your user folder. Delete that file
  to start over, or when you remove the game.

## License

[MIT](LICENSE)
