# PC 2: stock (Arch Linux)

Runs **StockService**: the quantities, entries and exits. No Docker needed.

## Only once

1. Install Python and Git: `sudo pacman -S --needed python git`
2. Get the project, then open this folder in a terminal:

   ```bash
   git clone https://github.com/Guerd-Soumia/drivefix-wams.git
   cd drivefix-wams/deploy/pc2-stock
   ```

3. Run `bash 1-show-my-ip.sh` and send the address to the person on PC 1.
4. Put the `.env` file you get from PC 1 in the `deploy` folder.
5. Run `bash 2-open-ports.sh`. It only changes something if a firewall is running.

## Every time

1. Connect to the same Wi-Fi as the others.
2. Run `bash 3-start.sh`. **Keep the terminal open.** The first time needs internet.
3. In a second terminal, run `bash 4-check.sh`. Every line must say **OK**.

To stop: `Ctrl+C`, or `bash 5-stop.sh` in another terminal. Your data stays in `~/wams-data/stock.sqlite3`.

## Problem?

| You see | Do this |
| :-- | :-- |
| "deploy/.env is missing" | Put the `.env` from PC 1 in the `deploy` folder |
| "that is not its address" | Your address changed. Run `1-show-my-ip.sh` and fix `.env` on the 3 PCs |
| "cannot reach PC 1" | PC 1 must be started first, on the same Wi-Fi, with its ports open |
| "its own nftables or iptables rules" | Allow TCP port 8002 in those rules |
| The others see StockService DOWN | Run `bash 2-open-ports.sh` |

The scripts need no root, except `2-open-ports.sh`, which asks for `sudo` if it must change the firewall.

On Windows, use the same files in [windows](windows) (double-click, with [Python](https://www.python.org/downloads/) 3.10 or newer installed).
