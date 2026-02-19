# iTerm2 Discord Rich Presence

An iTerm2 script that displays a gaming-themed Discord Rich Presence while you're using the terminal. Shows randomized RPG-style activity messages that rotate periodically.

![Demo](.github/demo.png)

## What It Does

- Sets a Discord Rich Presence when iTerm2 is in the foreground
- Clears the presence after 10 minutes of iTerm2 being in the background
- Rotates activity messages every 5 minutes from a pool of coding/gaming puns
- Automatically starts when iTerm2 launches (when placed in `AutoLaunch/`)

## Requirements

- macOS
- [iTerm2](https://iterm2.com/) (with Python API runtime installed)
- [Discord](https://discord.com/download) desktop app (running)
- A Discord Application for the Rich Presence client ID

## Setup

### 1. Create a Discord Application

1. Go to the [Discord Developer Portal](https://discord.com/developers/applications)
2. Click **New Application**
3. Name it whatever you want to appear as the activity title (e.g. "Terminal Quest")
4. Copy the **Application ID** from the General Information page

![Application ID](.github/application-id.png)

### 2. Install the iTerm2 Python Runtime

If you haven't already, enable the Python API:

1. Open iTerm2
2. Go to **Scripts > Manage > Install Python Runtime**
3. Wait for the installation to complete

### 3. Install the Script

Clone or copy the `discord_presence/` folder into iTerm2's AutoLaunch directory:

```sh
cp -r discord_presence ~/Library/Application\ Support/iTerm2/Scripts/AutoLaunch/
```

The expected directory structure:

```
~/Library/Application Support/iTerm2/Scripts/AutoLaunch/
  discord_presence/
    discord_presence/
      config.py
      discord_presence.py
    iterm2env/
    setup.cfg
```

### 4. Install Dependencies

Open iTerm2 and go to **Scripts > Manage > discord_presence > Dependencies** to install `pypresence`. Alternatively, install it directly into the script's environment:

```sh
~/Library/Application\ Support/iTerm2/Scripts/AutoLaunch/discord_presence/iterm2env/versions/*/bin/pip3 install pypresence
```

### 5. Set Your Client ID

> [!INFO]
> This step is optional. The script ships with a default `CLIENT_ID` that works out of the box using the author's Discord Application. You can skip this step if you don't need your own.

Edit `config.py` and replace the `CLIENT_ID` value with your Application ID from step 1:

```python
CLIENT_ID = "your_application_id_here"
```

### 6. Run It

Either:
- Restart iTerm2 (it will auto-launch from `AutoLaunch/`)
- Or go to **Scripts > discord_presence** to start it manually

## Configuration

All configuration lives in `config.py`:

| Variable | Default | Description |
|---|---|---|
| `CLIENT_ID` | - | Your Discord Application ID |
| `BACKGROUND_TIMEOUT_SECS` | `600` | Seconds before clearing presence when iTerm2 is backgrounded |
| `STATUS_ROTATE_SECS` | `300` | Seconds between random status rotations |
| `STATUS_MESSAGES` | (list) | Pool of status messages to randomly display |

## Customizing Status Messages

Edit the `STATUS_MESSAGES` list in `config.py` to add your own messages. Each entry shows as the subtitle under your Discord activity. Keep them under 128 characters.

## Troubleshooting

**Script doesn't start / no checkmark in Scripts menu:**
- Check the Script Console: **Scripts > Manage > Console**
- Verify `pypresence` is installed in the script's own `iterm2env`, not your system Python

**Discord doesn't show the activity:**
- Make sure Discord is running (not just in browser)
- Check **Discord Settings > Activity Privacy** and enable "Display current activity as a status message"
- Make sure you're not in Invisible mode
- Verify your Application ID is correct

**Presence lingers after quitting iTerm2:**
- This is a known Discord behavior. The cached presence clears on its own after several minutes, or immediately if you restart Discord.

## How It Works

The script uses iTerm2's Python scripting API to monitor application focus changes. When iTerm2 is the active app, it connects to Discord's local IPC socket via `pypresence` and sets a Rich Presence. When iTerm2 loses focus, a countdown starts. If you don't return within the timeout, the presence is cleared.

Signal handlers (SIGTERM, SIGHUP, SIGINT) and a `finally` block attempt to close the IPC socket on exit so Discord drops the session.
