# A simulated installation for the vendor service tool

`scripts/toolsim.py` is a closed eBUS loop that the vendor service tool (WCM-Diagnose 5.5.19a)
connects to as if to its own adapter. Virtual devices answer its reads and take its writes. Through
the tool's own screens we see:

- which telegrams each screen and each button sends;
- how the tool shows the bytes we choose (factors, value lists, units, "no value" texts);
- the forms of devices we do not have (another automat, a solar controller, more modules), taken
  from a bench profile.

**What it proves, and what it does not.** It proves what the tool sends and how it reads an answer.
It never proves that a real device has a register or holds a value: every answer comes from the
simulator. A display seen only here is a hint for the next read on a real bus, not evidence for a
definition (rule 3). The simulator's log is evidence of the tool's requests: the telegram, the
service, the register or memory address, and the screen it was opened from.

## Safety

- **The tool runs on a second Windows PC without an eBUS adapter**, never on the service PC
  that is wired to the installation. With no adapter on that PC, no click in the tool can reach
  a real bus: that is what guarantees rule 7. The tool's port settings alone would not.
- No eBUS adapter is in the loop. The simulator is a TCP server and nothing else: it has no code
  that opens a serial port.
- It listens on one address (`--bind`, never all interfaces). It accepts connections only from
  the address of the tool's PC (`--allow`); any other connection is closed at once and logged as
  `REFUSED`.
- Writes the tool sends (`50 23`, `09 03`) go to the virtual devices only. They change the
  simulated state, so a later read shows the written value.
- The tool rewrites its interface settings file (`Cxe.Ini`) when the connection changes. That
  copy belongs to the second PC only; the service PC's settings are not touched.
- Nothing of the vendor software is copied into this repository: the log holds telegrams, register
  numbers, and the screen names the operator types.

## How the tool reaches the simulator

These are facts from the tool's code, read without running it
([evidence/vendor-software-analysis.md](../evidence/vendor-software-analysis.md), "The connection
types"). The interface dialog of the tool's "CoCo" protocol offers four connection types:

| Type | What the tool does | Simulator |
|---|---|---|
| Adapter direct, adapter by modem | the vendor adapter's handshake on a COM port | not used |
| **PC-CXe-Adapter** | treats the adapter as passive: no handshake, raw eBUS on the COM port at once | not used: the simulator opens no serial port |
| **Mobile** | ignores the COM port and connects by TCP to the host name `cocopc`, port 63154, then runs the handshake | the only route |

The handshake on the TCP route is a few ten-byte requests: two version reads, then a request that
switches the adapter to "transparent mode". The tool accepts the switch when the answer frame comes
back, or when any `aa` byte arrives. The simulator does not answer the version reads (the tool
retries each one four times, about four seconds in all). It answers the switch with that frame and
starts the bus. Its answers are its own, not those of a real adapter.

After the switch the tool reads the raw bus. Read from its code, it sends each telegram to the
adapter as a frame: `0d 00 00 40 00 00`, the telegram unescaped without CRC, a 16-bit sum. It
sends no SYN and no acknowledgement. The simulator plays the adapter, with its own guess of what a
real one does:
- it puts the telegram on the simulated bus, so its wire form comes back to the tool;
- the slave answers;
- the simulator acknowledges the answer and sends a SYN.

Bytes outside a frame are taken as raw bus symbols and echoed (`--no-echo` turns the echo off).
The simulator sends a SYN every 40 ms while nobody holds the bus.
`--trace` logs every chunk the tool sends, as hex, before parsing. With it, a first session shows
what the tool really sends even where the simulator's guess is wrong.

## Where it runs

The tool runs on **a second Windows PC without an eBUS adapter**, installed there by the owner from
his own copy of the vendor software. The simulator runs either on the Mac, reached over a private
network (route 1), or on that PC itself (route 2). A Windows VM on the Mac is not used: it would
mean running the vendor software on the Mac, which the project does not do.

### Installing the tool on the second PC (the owner)

Nothing of the vendor software passes through this project; the owner installs from his copy.

- **Run the 5.5.19 installer.** It puts in one folder everything the program needs: the
  program, the key library, the 36 symbol files of the boiler automats (`.SYC`, needed for the
  boiler windows), and the two settings files (`Cxe.Ini`, which the program requires at start,
  and `DL.Ini`). Do not use the loose copies of the program and of the key library from the vendor
  software folder: they are damaged ([record](../evidence/vendor-software-analysis.md)).
- **Add the `b` build.** It is not in the installer. Copy the owner's `b` executable from the
  service PC into the installed folder, beside the other program.
- **Not needed:** the USB-to-serial driver, the eBUS driver package, the bus monitor, the
  remote-control software, the modem tool. "Mobile" uses neither a COM port nor a driver.
- **The hardware key** is needed only for the manufacturer level. Without it, the user and
  installer levels open. Its library loads the key maker's runtime. If the program does not start
  without that runtime, or without the key, note it: that is a finding, not a fault of the setup.

### Route 1: the simulator on the Mac, over Tailscale (preferred)

The Mac runs the simulator, and the session can be followed live from the Mac (console and log).
This needs both machines on the same tailnet, with port 63154 from the PC to the Mac allowed by
the tailnet's access rules.

1. On the Mac, `tailscale ip -4` gives the Mac's tailnet address. On the PC, the Tailscale window
   or `tailscale ip -4` gives the PC's.
2. Check the path from the PC, in PowerShell, once the simulator is started (step 4):
   `Test-NetConnection <Mac tailnet address> -Port 63154` must say `TcpTestSucceeded : True`.
3. On the PC, open Notepad as administrator, then open
   `C:\Windows\System32\drivers\etc\hosts`. Add one line at the end and save:

   ```
   <Mac tailnet address>  cocopc
   ```

   The tool looks the name `cocopc` up, so this line decides where it connects.
4. On the Mac:

   ```
   python3 scripts/toolsim.py bench/profiles/two-wtc-gb-manager-two-em.toml \
       --bind <Mac tailnet address> --allow <PC tailnet address> --trace --log toolsim.log --state toolsim-state.json
   ```

   macOS may ask whether Python may accept incoming connections: allow it.

### Route 2: the simulator on the second PC

If the PC cannot reach the Mac. Everything then stays on the PC, on the loopback address.

- **Python 3.11 or later** for Windows (python.org). No package beyond the standard library.
- **The minimal set of workbench files**, about 600 KB, in the same layout:
  `scripts/toolsim.py`, `scripts/busim.py`, `scripts/fixtures.py`, `scripts/metadata.py`,
  `evidence/fixtures.toml`, and the profiles wanted from `bench/profiles/`. A clone of the
  workbench works too.
- Hosts line: `127.0.0.1  cocopc`.
- Start, in a command prompt in that folder:

  ```
  python scripts\toolsim.py bench\profiles\two-wtc-gb-manager-two-em.toml --bind 127.0.0.1 --allow 127.0.0.1 --trace --log toolsim.log --state toolsim-state.json
  ```

- The owner types the `mark` commands himself and sends back `toolsim.log`.

### The session (both routes)

1. In the tool (the `b` build), open the interface dialog. Choose the connection type "Mobile",
   PC address `$FF`, then connect. The simulator logs `tool connected from <address>`, then
   `transparent mode: the bus starts`.
2. Before each screen, type `mark <screen>` in the simulator.

**Afterwards:** disconnect and quit the tool; type `quit` in the simulator (it saves the state).
Delete the `cocopc` line from the hosts file of the second PC, unless more sessions follow.

If "Mobile" is missing from the `b` build, nothing more can be done with this simulator. The
passive COM route would need a virtual serial port driver on the PC, and a separate decision.

## Running a session

```
python3 scripts/toolsim.py <profile> --bind <address> --allow <PC address> [--trace] [--log FILE] [--state FILE]
```

- **Profile.** Any profile of `bench/profiles/` (format: `bench/profiles/README.md`). Each device
  answers at its slave address, with its identification. Its registers and memory are seeded from
  `evidence/fixtures.toml`, the readings of the circuits the profile gives it. Periodic traffic of
  the profile is not sent.
- **State.** Registers by number (`50 22`, `09 02` reads; `50 23`, `09 03` writes, where a
  `50 23` with several pairs takes the last one, as the devices do). Memory by area and address
  (`50 00`, items `<n><area> <low>` and `06 <high>`). `--state` saves it on `save` and `quit`,
  and loads it at the next start.
- **What the state does not hold.** An unknown register answers `0x8000` (shown by the tool as no
  value; `--unknown zero` answers 0, `--unknown silent` does not answer). An unknown memory byte
  answers `00`. Both are logged. An absent slave, and a service the simulator does not know, get no
  answer.
- **Console** (type in the simulator's window):

| Command | Effect |
|---|---|
| `mark <screen>` | names the tool screen the next telegrams come from; every log line carries it |
| `set <slave> reg <number> <value>` | changes a register (decimal or `0x…`), e.g. `set 15 reg 0x25 3` |
| `set <slave> mem <area> <address> <hex bytes>` | changes memory, e.g. `set 08 mem 2 0x200 31 02` |
| `show <slave> reg <number>` | prints a register |
| `save`, `quit` | saves the state; saves and stops |

**Method for one screen** (as in `docs/service-tool-protocol.md`, phase 2): type `mark <screen>`,
open the screen, wait until every value is shown, and note what it displays. Then compare with the
log: each label against its telegram and the value the simulator gave. To see how a value is shown,
`set` it to a chosen raw value, refresh the screen, and note the display. For example: `0x8000`, a
negative value, each index of a value list.

## Log

One line per telegram, with a timestamp to the millisecond and the screen marker:

```
2026-12-18 11:16:43.142 [-] ff 08 5000 05 ec 06 02 92 00  / 0b 00 31 02 8c 06 2a 64 5e 2f c6 27  EEPROM 0x0200+10
2026-12-18 11:16:44.174 [-] ff 15 5022 05 48 0c 00 0d 00  / 04 96 00 54 02  read 12,13
```

Source, target, service, length and data of the request, then the answer (length, data) and the
decoding: registers read, `WRITE <register> = <value>, was <old>`, memory area and address, a
Weishaupt checksum that does not match, unknown registers or bytes. Requests that get no answer
say why.

## First session log

*Scripted, 2026-12-18, on the Mac:* a test client sends what the tool's code sends on "Mobile": the
handshake, then send frames. The bytes are from the code, not from the tool itself. A connection
from an address not allowed is refused and logged. It reads the boiler's EEPROM at `0x0200` and registers 12 and 13 of the system
manager. It writes register 37 (`BlockingTime`) and reads it back, by `50 22` and by `09 02`. It
reads an unknown register, and asks an absent slave for its identification. All are answered as
above (`tests/test_toolsim.py`, which runs in `python3 -m unittest discover -s tests`).

*With the tool:* not run yet. The first session settles three things the code does not:

1. whether the `b` build offers "Mobile", and whether its handshake goes through on the TCP route;
2. what the tool sends on each route, and whether the simulator's reply as the adapter (the bus
   traffic, its acknowledgement and SYN) is what the tool reads (`--trace`);
3. whether the tool's timing tolerates the simulated bus (one byte every 4.2 ms, SYN every 40 ms)
   over the network;
4. whether the program starts on the second PC without the hardware key and its runtime.

Then: the bus scan, one window per device of the profile (identification, info values,
parameters), one history tab (selector write `09 03`, then reads), each logged under its marker.
The log goes into a record under `evidence/` (`vendor-tool-simulator-<date>.md`), the screens as
the operator names them, nothing else of the vendor's.
