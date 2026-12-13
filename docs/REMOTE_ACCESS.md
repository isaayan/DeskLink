# Access from anywhere, files and waking your computer

**English** | [Türkçe](REMOTE_ACCESS.tr.md)

DeskLink lets you reach your computer when your phone is on mobile data or another Wi-Fi, from another computer, or just to move files. You don't need to be on the same network first, and you don't install anything extra: the web app works in any browser, and there are apps for Android, Windows, macOS and Linux.

## Turn it on

1. On the computer, open DeskLink and click **Anywhere** in the side bar.
2. Switch it on. After a moment the status says **Ready for phones**.
3. On the **Connect** page, pick **Anywhere** and scan the QR code with your phone, or send yourself the link. Both look like
   `https://isaayan.github.io/DeskLink/app/#r=123456789.ABCD…`.
4. The phone pairs once and remembers the computer. After that, open
   `isaayan.github.io/DeskLink/app/` (or the Android app), go to **Anywhere** and tap **Connect**.

Each link pairs **one** phone. As soon as a phone pairs, the computer makes a new link, so an old screenshot or message is useless. Until it is used, keep the link private, the way you would a house key. If it leaks, click **New key**: the old link stops working, and phones you already paired keep working. Up to 20 phones can be paired.

Before a phone pairs with a computer it has not seen, it shows that computer's **Computer id** and the server it goes through, and asks first. Check that the id matches the one on the **Anywhere** page on your own computer. If someone else sent you the link, cancel: what you type and the files you send would go to their computer. A link that uses a server other than DeskLink's own gets an extra warning.

Under **Paired phones** you can see every phone and remove one. A removed phone is disconnected at once and cannot come back without a new link.

## Saying yes on the computer

From 3.1, **every** connection from anywhere is approved on the computer, not just the first pairing. When a phone connects, the computer shows who it is and whether it wants the screen or only files, with **Allow** and **Deny**. Nobody answering within a minute counts as no. The phone shows "Waiting for approval on the computer" in the meantime.

If the connection drops and the same phone comes back within two minutes, it is let in without a second question.

### Connecting while nobody is at the computer

Sometimes the computer is at home and you are not. For that, each paired phone has a **Connect without asking** setting under **Paired phones**:

- **No, ask every time** (the default)
- **For files only**: the phone can open a files-only connection with nobody at the computer. The screen still needs a yes.
- **Yes, screen and files**

You can only turn this on **while that phone is connected**, so both the phone and the computer are in your hands at that moment. The computer warns you before it saves the setting. If the phone is lost, remove it under **Paired phones**: it is cut off at once.

Each phone also has an **Access** setting:

- **Screen and files**: everything.
- **Watch the screen and files**: it sees the screen and can use shared files, but the mouse, keyboard, clipboard and power buttons do nothing. This takes effect at once, even mid-connection.
- **Files only**: see below.

A files-only phone can never open the screen, whatever the other settings say, and it is disconnected from the screen at once if you change this while it is connected. A phone that pairs for files only starts this way.

### Same network

Same-network connections are protected by the PIN. If you want a yes on the computer for those too, tick **Also ask when a device on the same Wi-Fi connects** (shown even when Access from anywhere is off). A device that drops off the Wi-Fi and comes back within two minutes is not asked again.

You can switch off **Ask on this computer before a phone pairs or connects** altogether, but then every paired phone, and anyone who gets hold of an unused link, can connect with nobody there. The computer asks you to confirm.

## How it works

```
phone ──── relay (meeting point) ──── computer
  └──────── direct encrypted link ────────┘
```

1. The computer keeps a small connection open to a **relay**, a meeting point on the internet. It is registered under its 9-digit id.
2. The phone asks the relay for that id. The two sides exchange a short description of how to reach each other.
3. They then open a **direct, encrypted WebRTC link**. The screen, keyboard, mouse and files travel over this link. In most homes and on most mobile networks it does not pass through the relay at all.
4. Once the link is open, the phone closes its relay connection.

### What the relay can and cannot see

The relay sees:

- the computer's id
- that a phone wants to connect, and when
- the IP addresses of both sides

It never sees the screen, keystrokes, clipboard or files. Everything after the handshake is encrypted with DTLS between your phone and your computer.

The relay is not trusted, even to deliver the handshake honestly. Each side signs its part of the handshake with a secret that never goes to the relay:

- the connection key from the link, the first time
- a per-phone secret that the computer hands over the encrypted link once pairing works

If the relay swapped in its own keys, the signatures would not match and the phone would refuse to connect. The key in the link sits after `#`, so browsers never send it to any server, including GitHub Pages.

Only the first computer to register an id may use it, so nobody else can claim your id while your computer is offline.

### When a direct link is not possible

Some networks (strict company Wi-Fi, some mobile carriers using "symmetric NAT") block direct links. The link then needs a **TURN** server, which forwards the encrypted data without being able to read it.

The free Cloudflare relay can offer TURN if its owner adds a Cloudflare Realtime TURN key (see [relay/README.md](../relay/README.md)). Without one, connecting from those few networks fails with "Could not connect".

## Running your own relay

The app uses the project's relay by default. You can run your own and type its address in **Access from anywhere → Relay server**. Phones paired with that computer use the same address automatically.

| Option | Cost | Effort |
| --- | --- | --- |
| **Cloudflare Workers (recommended)** | Free plan: 100,000 requests a day. Each connection is a handful. | One command, see [relay/README.md](../relay/README.md) |
| **Your own server** (`relay/selfhost.py`) | Any small VPS or home server | Needs HTTPS in front of it, for example Caddy |

## Files only, without the screen

If you only want to move files, connect with **Files** (next to **Connect** in **Anywhere**) or **Files only** (under **Connect** in **Same network**). No screen is sent and the mouse, keyboard and power buttons are off; the file browser fills the whole page and closing it disconnects. File transfer during a normal screen connection keeps working as before.

## Panel only, without the picture

To use a phone, for example an old one on your desk, only as a control panel, connect with **Panel** (next to **Connect** in **Anywhere**), **Panel only** (under **Connect** in **Same network**) or **Pair and open only the panel** when pairing. The phone asks the computer for no picture, so nothing is captured or sent. The panel fills the page: clock, live stats, your buttons and **Voice**. **Show the screen** switches to the normal view; closing the panel disconnects. This is a screen connection without the picture, so the phone's access level still applies: a watch-only phone sees the stats but its buttons do nothing.

## Second screen

Add a virtual screen to the computer and pick it on the phone. See [Use your phone as a second screen](SECOND_SCREEN.md).

## Files

Click **Files** on the computer to choose which folders the phone may open. By default these are Desktop, Documents and Downloads; folders moved to OneDrive are found too. You can add or remove any folder, or switch file access off completely.

On the phone, open **Files** from the extra tools:

- **Recent** shows the newest files in your shared folders, which is handy for "I left the report on my PC".
- **Folders** lets you browse.
- **Search** finds files by name.
- **Send a folder** sends a whole folder with the folders inside it. On a computer you can also drag files or folders onto the page. Many files are sent three at a time; the rest wait their turn.
- **Send to computer** uploads from the phone. Uploads land in `Downloads\DeskLink` on the computer, or in the folder you choose under **Received files are saved here**. In a folder you marked as writable, the button becomes **Send to this folder**.

On the computer, **Send a file to the phone** offers one file to every connected phone, which can then download it.

Rules:

- The phone can never leave the shared folders. `..`, links and drive letters are refused, and hidden and system files are not listed.
- In **view-only** mode, files are switched off.
- The Android app saves downloads to `Downloads/DeskLink`. In a browser they go wherever your browser saves files.
- Uploads stop if the disk would run out of space.

This works on the same Wi-Fi and from anywhere.

### File settings on the computer

| Setting | Default | What it does |
| --- | --- | --- |
| The phone may look through shared folders and take files | On | Off: the phone sees no folders, recent files or search, but can still send files. |
| The phone may send files to this computer | On | Off: uploads are refused. |
| Block incoming programs and scripts | Off | Refuses `.exe`, `.msi`, `.bat`, `.cmd`, `.ps1`, `.vbs`, `.js`, `.lnk`, `.reg`, `.jar`, `.dll`, `.sh`, `.app` and similar. |
| Limit for one file | 4 GB | 100 MB, 1 GB or 4 GB. Applies both ways. |
| Received files are saved here | `Downloads\DeskLink` | Any folder. |
| The phone may also save files into this folder | Off, per shared folder | Lets the phone upload into that folder instead of the received-files folder. |

### Limits

- One file can be up to 4 GB.
- Three downloads and three uploads run at once; more wait their turn.
- A folder lists its first 2,000 items, and a search returns up to 200 results.
- In a phone's browser, a download is held in memory until it finishes, so files over about 1 GB may fail. The Android app writes straight to disk. On a computer, Chrome and Edge ask where to save and also write straight to disk.
- Speed depends on the slower internet connection of the two sides; on the same Wi-Fi it is fastest.

## Between two computers

The web app also runs in a computer's browser, so one computer can exchange files with another:

1. Turn on **Access from anywhere** on the computer that has the files, and copy its link.
2. On the other computer, click **Connect to another computer** in DeskLink (or open `isaayan.github.io/DeskLink/app/`), paste the link and pair. On the same network, use the address and PIN instead.
3. Connect with **Files** to swap files, or with **Connect** to see and control the other computer. Drag files or folders onto the page to send them.

You decide per device what it may do, so the same works phone to computer, computer to computer and computer to phone (the computer's **Send a file to the phone**). The web app works in any browser; if you prefer an app, the link at the bottom of the connect screen leads to the Android, Windows, macOS and Linux downloads.

## Power

The **Power** button on the phone can lock, sleep, hibernate, restart and shut down the computer. You confirm each one.

Restart and shut down wait 15 seconds so you can tap **Cancel**. Remember that after a shutdown you can only get the computer back by waking it (below).

## Waking a computer that is off or asleep

This is the part that depends on your hardware, so DeskLink checks what it can and tells you. Open **Remote power on** on the computer to see a ✓, ✗ or ? next to each condition.

### What must be true

Waking uses **Wake-on-LAN**: a special "magic packet" that the network card listens for while the rest of the computer is off.

| Condition | Why | How |
| --- | --- | --- |
| **Wired (Ethernet) connection** | Almost no Wi-Fi card can be woken from shutdown or hibernate. Some laptops wake from sleep over Wi-Fi ("Wake on Wireless LAN"), but it is rare and unreliable. | Plug in a cable. |
| **Wake on Magic Packet enabled on the network card** | The card must keep listening. | Windows: Device Manager → Network adapters → your Ethernet card → Properties. Under **Advanced**, set *Wake on Magic Packet* to Enabled. Under **Power Management**, tick *Allow this device to wake the computer* and *Only allow a magic packet*. |
| **Fast Startup off** (Windows) | With Fast Startup, "Shut down" is really a hibernate that often turns the network card off completely. | Control Panel → Power Options → *Choose what the power buttons do* → *Change settings that are currently unavailable* → untick **Turn on fast startup**. |
| **Wake-on-LAN enabled in BIOS/UEFI** | On many desktops it is off by default. DeskLink cannot check this. | Restart, enter setup (usually Del, F2 or F10) and look for *Wake on LAN*, *Power On By PCI-E* or *Resume by LAN*. Turn *ErP / EuP Ready* **off** if you see it, because it cuts power to the network card. |
| **The computer stays plugged in** | A laptop on battery, or a desktop on a switched-off power strip, cannot wake. | — |

**Sleep** wakes most reliably. **Hibernate** and **shutdown** need everything in the table.

### The options, and when each one works

DeskLink tries the options that need no extra hardware first, and offers the rest.

**1. Use sleep instead of shutdown.** Works with no setup on most computers, and is the most reliable. In the phone's power menu, use **Sleep**. A sleeping computer wakes from a magic packet on the same network.

**2. Wake from the Android app on the same Wi-Fi.** No extra hardware. The app sends the packet straight onto your home network. Browsers cannot send these packets, so this needs the Android app. Tap **Wake** next to the computer in **Anywhere**.

**3. Wake from the Android app over the internet.** No extra hardware, but you change a router setting.

- Your router must forward a UDP port (for example 9) to the computer's local IP. The Remote power on window shows both the local IP and your public IP.
- Some routers forget a sleeping computer after a few minutes, so give it a fixed (DHCP-reserved) address in the router.
- This does **not** work if your internet provider puts you behind CGNAT (common on mobile broadband and some fibre lines). If the public IP shown by DeskLink is different from what your router shows as its WAN address, you are behind CGNAT.
- Forwarding a port only lets magic packets in. It does not open DeskLink itself to the internet, and a magic packet can only switch the computer on.

**4. Wake through another computer at home (a helper).** This works from anywhere and needs no router changes. It needs a second computer at home that stays on and runs DeskLink, such as another PC or an old laptop.

- Turn on **Access from anywhere** on the helper too, and pair your phone with it.
- When you tap **Wake** on the sleeping computer, the phone asks the helper to send the magic packet on your home network.
- The helper and the sleeping computer must be on the same home network, and the sleeping computer still has to meet the conditions in the table.

The phone tries these in order: the Android app on the local network, then your public IP, then any paired helper that is online. If none can reach the computer, it says so.

## Troubleshooting

| Message | What to do |
| --- | --- |
| The computer is not online right now | DeskLink isn't running, the computer is asleep, or *Access from anywhere* is off. |
| The connection key did not match | Get a new link from the computer. The key may have been renewed. |
| This phone was removed on the computer | Pair again with a new link. |
| Nobody allowed it on the computer | Someone at the computer has to press **Allow** within a minute. To connect while nobody is there, see *Connecting while nobody is at the computer*. |
| This phone may only reach files | The phone's access is set to **Files only**. Connect with **Files**. |
| Could not connect | Check the phone's internet. If it keeps failing on one network, that network blocks direct links: a TURN key on the relay fixes this. |
| This id is used by another computer (on the computer) | Click **New id** in *Access from anywhere*. Phones need the new link. |

## Privacy

- The project's relay stores only each computer's id with a hash of its claim secret. It keeps no logs of screens, files or keystrokes, because it never receives them.
- Cloudflare, which hosts the relay, sees connection metadata such as IP addresses, as any web host does.
- Settings, paired phones and keys stay in DeskLink's settings file on your computer and in your phone's browser storage.
