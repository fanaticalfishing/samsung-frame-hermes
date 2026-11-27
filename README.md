# samsung-frame-hermes

Scripts my AI agent ([Hermes](https://hermes-agent.nousresearch.com)) uses to run the art on a Samsung **The Frame** TV, fully local: no SmartThings, no Art Store.
They work fine on their own too; Hermes just calls them.

Built on [samsungtvws](https://github.com/xchwarze/samsung-tv-ws-api) (local Art Mode API, WebSocket port 8002).

## What's here

| Path | What it does |
|---|---|
| `bin/samsung-frame-power` | Day/evening/night schedule: brightness + colour temp, real power-off at night, Wake-on-LAN in the morning, re-arms the slideshow after wake. `enforce` picks the mode from the clock (safe to run repeatedly). |
| `bin/frame-slideshow-watchdog` | Every 15 min: restarts the slideshow if it's off or the picture hasn't changed in duration+20%. |
| `bin/frame-collection` | List / select / purge / restore collections, set slideshow interval. |
| `art/fit_no_crop.py` | Downloads public-domain paintings (Wikimedia) and fits them to 3840×2160 **without cropping**: blurred ambient fill instead of chopping heads off. |
| `art/apply_captions.py` | Burns a small museum-style placard (title / artist, year) into the corner. |
| `art/batch_upload.py` | Resumable batch upload: reconnects per file, retries, records `filename → content_id` in a JSON map. |
| `systemd/` | User timers for the schedule and the watchdog. |

These are my working scripts lightly cleaned up, not a polished package. Paths and collection names reflect my setup; adjust.

## Setup

```bash
python3 -m venv ~/.local/venvs/samsungtv
~/.local/venvs/samsungtv/bin/pip install -r requirements.txt
cp frame-hermes.env.example ~/.config/frame-hermes.env   # set your TV IP, MAC, timezone
```

Pair once (accept the "Allow" prompt on the TV):

```bash
~/.local/venvs/samsungtv/bin/python -c "from samsungtvws import SamsungTVWS; import os; \
  print(SamsungTVWS(os.environ.get('FRAME_HOST','XXX.XXX.X.X'), port=8002, \
  token_file=os.path.expanduser('~/.config/samsungtvws/token.txt')).art().supported())"
```

Install scripts and timers:

```bash
cp bin/* ~/bin/ && sed -i '1s|.*|#!'$HOME'/.local/venvs/samsungtv/bin/python3|' ~/bin/samsung-frame-power ~/bin/frame-slideshow-watchdog ~/bin/frame-collection
cp systemd/* ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now samsung-frame-power.timer frame-slideshow-watchdog.timer
```

Edit the `OnCalendar=` timezone in the `.timer` files to yours.

## Firmware gotchas (the real value here)

1. **Never use shuffle via the API.** `set_slideshow_status(type=True)` makes the TV boomerang back to an old image and hang 30–60 s. Use `type=False` (sequential).
2. **New uploads don't enter the rotation** until you call `set_slideshow_status()` again. Same after deletes.
3. **Waking from full standby silently turns the slideshow off.** Last image just sits there. Re-arm after every wake.
4. **In Art Mode, `PowerState` reports `standby`.** Don't use `PowerState == 'on'` as your "is it awake" test, or you'll loop forever. Check whether the Art API answers.
5. **One `KEY_POWER` only toggles Art ↔ TV.** For a real off, send `KEY_POWER` ~40× at 100 ms with `key_press_delay=0`, mimicking a held button.
6. **Slideshow duration must be 5, 15, 30, 60, 120 or 240** minutes. Anything else quietly sets it to `off`.
7. **Use `delete_list([...])`, not `delete()`,** and select a different image before deleting the one on screen.
8. **Web copies of paintings are often badly cropped.** It's invisible on a monitor, obvious on a 65" wall. Test a few on the TV before a batch.
9. Wikimedia returns 429 to generic user agents; put a contact URL/email in yours.

Tested on a 2024 65" Frame (QN65LS03), Tizen, Art API 5.x.

## License

MIT
