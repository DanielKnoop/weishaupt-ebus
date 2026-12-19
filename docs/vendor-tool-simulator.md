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

The tool runs on **a second Windows PC without an eBUS adapter**. The owner installs it there from
his own copy of the vendor software. The simulator runs on the **Mac**. The two machines are on the
same tailnet, and the PC reaches the Mac over Tailscale. A Windows VM on the Mac is not used: it
would mean running the vendor software on the Mac, which the project does not do.

No address is written in this repository (rule 4). Both are read at run time.

### The owner's checklist

**Once: install the tool on the second PC.** Nothing of the vendor software passes through this
project. The owner installs from his own copy.

1. Check that no eBUS adapter is connected to that PC.
2. Run the 5.5.19 installer from his copy of the vendor software. It puts into one folder all the
   tool needs, and nothing more is needed:

   | File | Why |
   |---|---|
   | the program | the tool |
   | `Cxe.Ini` | interface settings; the program refuses to start without it |
   | `DL.Ini` | data-logger channels |
   | the 36 `.SYC` files | symbol tables of the boiler automats; the boiler windows need them |
   | the key library (`HL_DLL.dll`) | the hardware key, for the manufacturer level only |

   Do not use the loose copies of the program and of the key library from the vendor software
   folder: they are damaged ([record](../evidence/vendor-software-analysis.md)).
3. Copy the `b` executable from the service PC into the same folder, beside the program. The
   installer does not hold it.
4. Install nothing else. No USB-to-serial driver, no eBUS driver package, no bus monitor, no
   modem tool: "Mobile" uses neither a COM port nor a driver. The key maker's runtime is needed
   only with the hardware key. If the program does not start without it, note it for the log.

**Each session.**

1. Read the two tailnet addresses: on the Mac, `tailscale ip -4`; on the PC, the Tailscale window
   or `tailscale ip -4`.
2. On the PC, open Notepad as administrator, then open `C:\Windows\System32\drivers\etc\hosts`.
   Add one line at the end and save:

   ```
   <Mac tailnet address>  cocopc
   ```

   The tool looks the name `cocopc` up, so this line decides where it connects. The line can stay
   between sessions as long as the Mac's tailnet address does not change.
3. On the Mac, start the simulator:

   ```
   python3 scripts/toolsim.py bench/profiles/two-wtc-gb-manager-two-em.toml \
       --bind <Mac tailnet address> --allow <PC tailnet address> \
       --trace --log toolsim.log --state toolsim-state.json
   ```

   macOS may ask whether Python may accept incoming connections: allow it.
4. On the PC, check the path in PowerShell:
   `Test-NetConnection <Mac tailnet address> -Port 63154`. It must say `TcpTestSucceeded : True`.
   This test opens and closes a connection, which the simulator logs.
   - If it fails, the tailnet's access rules may block port 63154 from the PC to the Mac.
   - A connection from any other address is logged as `REFUSED`.
5. Start the `b` build and open the interface dialog. Choose the connection type "Mobile" and
   PC address `$FF`, then connect. The simulator logs `tool connected from <PC tailnet address>`,
   then `transparent mode: the bus starts`. The tool retries its version reads for about four
   seconds before the switch.
6. Before each screen, type `mark <screen>` in the simulator, then open the screen in the tool.

**Afterwards.**

1. In the tool, disconnect, then quit it.
2. Type `quit` in the simulator, which saves the state.
3. When no more sessions are planned, delete the `cocopc` line from the PC's hosts file (Notepad
   as administrator).

"Mobile" (and "PC-CXe-Adapter") are offered only at an access level above 3, set in the tool's
access level window by the owner's password or safety key. At a lower level the dialog lists only
the direct and modem types, and nothing more can be done with this simulator. The simulator does
not work around that access control. The passive COM route would also need that level, a virtual
serial port driver on the PC, and a separate decision.

## Running a session

```
python3 scripts/toolsim.py <profile> --bind <address> --allow <PC address> [--tree <release CSV tree>] [--no-cyclic] [--step-port 63155] [--trace] [--log FILE] [--state FILE]
```

- **Profile.** Any profile of `bench/profiles/` (format: `bench/profiles/README.md`). Each device
  answers at its slave address, with its identification. Its registers and memory are seeded from
  `evidence/fixtures.toml`, the readings of the circuits the profile gives it, then from
  `bench/toolsim-readings.toml`: recorded answers to reads of the tool that no message defines,
  each citing its record.
- **Cyclic telegrams** (`--tree`, the CSV tree of an unpacked release, for the message IDs). The
  tool reads some windows from the installation's own traffic and asks nothing: the boiler
  window's process values, the system manager's heat control. With `--tree` the simulator sends,
  where the profile has the circuits: the boilers' status `50 0a` and load `05 04` to the system
  manager (`03`/`13` → `10`), the manager's status broadcast (`f1` → `fe`), its heat demands to
  the boilers (`05 07`, `10` → `03`/`13`), the room units' demands (`05 07` → `f1`) and their
  `50 14` to the modules, with the module's answer. Bytes: the passive readings of
  `evidence/fixtures.toml`. Periods: 20 s for `05 07` (recorded), 10 s for the boilers' telegrams
  and 20 s for the others (assumed). Each is logged as `cyclic <message>`. The tool goes first: a cyclic telegram starts only
  right after a SYN, when the tool holds no transaction, has nothing half sent and has been quiet
  for 150 ms; one telegram per slot, each followed by a SYN; one that cannot go waits for a later
  slot. Without `--tree`, or with `--no-cyclic`, the bus carries only the tool's own telegrams
  and the SYN.
- **State.** Registers by number (`50 22`, `09 02` reads; `50 23`, `09 03` writes, where a
  `50 23` with several pairs takes the last one, as the devices do). Memory by area and address
  (`50 00`, items `<n><area> <low>` and `06 <high>`). `--state` saves it on `save` and `quit`,
  and loads it at the next start.
- **What the state does not hold.** An unknown register answers `0x8000` (shown by the tool as no
  value; `--unknown zero` answers 0, `--unknown silent` does not answer). An unknown memory byte
  answers `00`. Both are logged. An absent slave, and a service the simulator does not know, get no
  answer.
- **EEPROM check bytes.** Before it shows some EEPROM blocks of a boiler automat (the
  Manufacturer tab, for one), the tool recomputes the block's check byte and shows "CRC-Error!" on
  a mismatch. Where the state lacks a check byte, the simulator computes it from the block as the
  state holds it (unknown bytes 0), and logs `check byte computed`. Blocks, for automat software
  11.xx: `0x02`–`0x17` checked at `0x18`, `0x1b`–`0x50` at `0x51`, `0x53`–`0x88` at `0x89`
  ([record](../evidence/vendor-software-analysis.md), "EEPROM check bytes").
- **Console** (type in the simulator's window):

| Command | Effect |
|---|---|
| `mark <screen>` | names the tool screen the next telegrams come from; every log line carries it |
| `set <slave> reg <number> <value>` | changes a register (decimal or `0x…`), e.g. `set 15 reg 0x25 3` |
| `set <slave> mem <area> <address> <hex bytes>` | changes memory, e.g. `set 08 mem 2 0x200 31 02` |
| `show <slave> reg <number>` | prints a register |
| `unset <slave> reg <number>`, `unset <slave> mem <area> <address>` | removes a value the state holds (a register the tool wrote that the state did not hold) |
| `save`, `quit` | saves the state; saves and stops |

What a batch changed, and whether a restore is exact: `scripts/toolsim_statediff.py <before>
<after>` lists the registers and bytes that differ (`identical`, exit 0, when none);
`--restore` prints the console commands that undo them, so a write batch is set back without a
restart. The write batches and their checks: [vendor-tool-write-tests.md](vendor-tool-write-tests.md).

**Method for one screen** (as in `docs/service-tool-protocol.md`, phase 2): type `mark <screen>`,
open the screen, wait until every value is shown, and note what it displays. Then compare with the
log: each label against its telegram and the value the simulator gave. To see how a value is shown,
`set` it to a chosen raw value, refresh the screen, and note the display. For example: `0x8000`, a
negative value, each index of a value list.

## Batches of steps

Each screen as a separate exchange costs minutes of messages for seconds of bus. A batch runs
10–20 steps in a row instead:

1. **Plan.** One line per step: window, tab, field, value before, value after, register if known.
   A read (opening a tab, `Read`) is a step too. Writes go to the simulator only.
2. **Approval.** The owner approves the whole batch once, in the chat of the session that drives
   the tool.
3. **Run.** With `--step-port`, the PC that drives the tool sends one line before and after each
   step to that port (same address and peers as the tool's): `step <n> start <text>`, then
   `step <n> end`. The simulator writes them into the log and answers `ok`; any other line is
   logged as ignored and answered `?`, and changes nothing. The run stops at the first dialog of
   the tool, refusal or unexpected screen, and reports it with the step number.
4. **Report.** `python3 scripts/toolsim_report.py <log> --tree <release CSV tree> [--steps a-b]`
   gives, per step: each write (target, register, bytes, decoded value, value before and after in
   the state, the message of the release that defines the register and the service ebusd writes
   it with), the registers answered "not available", and what the simulator could not parse. A
   step without an end marker is flagged as interrupted.

From a Windows PC, one marker line, for example in PowerShell:

```
$c = [Net.Sockets.TcpClient]::new('<simulator address>', 63155); $w = [IO.StreamWriter]::new($c.GetStream()); $w.AutoFlush = $true
$w.WriteLine('step 1 start FS#1+2 User: type of operation (0) -> (3)'); ...; $w.WriteLine('step 1 end'); $c.Close()
```

## Running another installation of the bench

Any profile of `bench/profiles/` is an installation the simulator can play: its devices, their
identifications, the readings of their circuits in `evidence/fixtures.toml`, and its own passive
telegrams (added to the cyclic ones with `--tree`). For a read-only sweep of the tool's windows
on recorded data only:

    scripts/toolsim.py bench/profiles/<profile>.toml --bind <address> --allow <PC> \
        --unknown nan --unknown-mem silent --tree <release CSV tree> \
        --state out/toolsim/<profile>.json --log out/toolsim/<profile>.log --step-port 63155

A register no record holds is answered "no value" (`0x8000`); a memory request with a byte no
record holds is not answered, and no check byte is computed over a block the records do not
hold whole: the tool shows nothing that is not on record. Each profile gets its own state file,
never the one of the installation of the earlier sessions. Then

    scripts/toolsim_report.py out/toolsim/<profile>.log --coverage --tree <release CSV tree>

gives, per step and device, the requests and what a record answered, and per device the
registers and memory bytes the tool asked for that no record holds: the reads to ask a
contributor for.

The tool finds participants with `07 04` to a fixed list of addresses (`f6 08 18 38 78 f8 84 35
75 f5 1c 3c 7c fc 24 15`, as logged on 2026-12-18): a device of a profile at another address
(`05`, `16`, `50`–`57`, `70`) gets no window of its own. A switch of profile is a restart of the simulator, so the tool's
connection has to be reset on the PC (below).

## Restarting the simulator

Restart it rarely. When the simulator quits, the tool does not notice that its connection is
gone: it keeps "Connect" greyed, sends its bus scan into the closed connection and reports no
device, and Disconnect does not reset it (seen on 2026-12-18). What reset it once was changing
the tool's interface (Extras → Options → Interface) to "eBUS", which drops the connection, then
back to "W-EA/Modem" and Connect; once the access level is set, no dialog comes up (the first
time it did, and only the owner clears it). Otherwise the tool must be restarted. Save the state (`save` at the
console) before quitting, and check after the restart that the reloaded state is identical.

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

*With the tool, 2026-12-18, second Windows PC:* first at the tool's default access level it
offered only the direct and modem types ("Mobile" needs a level above 3, see above). At the
owner's level, the session went through:
[evidence/vendor-tool-simulator-2026-12-18.md](../evidence/vendor-tool-simulator-2026-12-18.md).
The handshake, the switch to transparent mode, the bus scan, the boiler windows' parameters, the
fault history and the room units' live values worked on the simulated bus. Three gaps came out
and are fixed since: no cyclic telegrams (now `--tree`), the Manufacturer tab's "CRC-Error!" (the
EEPROM check byte, now computed), and the statistics counters, which stay empty with the real
bus too (a tool behaviour, nothing to fix).

**A tool bug, not the simulator's:** opening the window of a boiler automat shows an access
violation in the tool (a write to a near-null address), each time, on both boilers; the window
opens after it. The owner sees the same with the real interface.

**Next:** with the Terminal of the tool (Extras), the telegrams exchanged while a boiler window
opens, once on the simulator and once on the real interface (the owner's side, read only); the
difference says what the simulator still lacks. Then the screens one by one, each under its
`mark`.
