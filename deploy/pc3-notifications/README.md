# PC 3: notifications

Runs **NotificationService** (the alerts) and the **consumer** that receives them.

## Only once

1. Install [Docker Desktop](https://www.docker.com/products/docker-desktop/).
2. Double-click `1-show-my-ip.bat` and send the address to the person on PC 1.
3. Get the project, then put the `.env` file from PC 1 in the `deploy` folder.
4. Double-click `2-open-ports.bat` and click **Yes**.

## Every time

1. Open Docker Desktop. Connect to the same Wi-Fi as the others.
2. Double-click `3-start.bat`. The first time is slow and needs internet.
3. Double-click `4-check.bat`. Every line must say **OK**.

## Problem?

| You see | Do this |
| :-- | :-- |
| "Docker is not running" | Open Docker Desktop, wait, then try again |
| "that is not its address" | Your address changed. Run `1-show-my-ip.bat` and fix `.env` on the 3 PCs |
| "cannot reach PC 1" | PC 1 must be started first, on the same Wi-Fi, with its ports open |

To stop: `5-stop.bat`.
