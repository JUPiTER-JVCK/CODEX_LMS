from lib import *

# Ethical Hacking, chapter 5 of 10 (inserted between Enumeration and SSH).
# Answers the "ports on a host vs a router, a shell vs SSH vs a USB cable" question from chapter 4 directly:
# this is the physical/local half of "how do you get access", as opposed to the network half.
# No payload or boot-bypass code is given; every exercise classifies or reads given, inert data.

blocks = [
    P('''[Active Reconnaissance](#hack-enum) assumed you could only reach a target over a network: a port, a banner, a login prompt. That is one whole half of "how do you get access", and the first four chapters stay inside it. This chapter is the other half: what happens when the
    question is not *which port is open* but *can I touch the machine, or something plugged into it*. Physical and local access routinely beats every network control a target has, because most of those controls were never designed to stop someone standing in front of the device.'''),
    WIDGET('hkhero', ch='physical'),
    CALLOUT('deep', 'A different kind of lens: the hardware is the trust boundary',
            'Every network chapter in this course asked what a protocol trusts. Here the question moves down a layer: what does the **machine itself** trust, before an operating system password even applies? Firmware trusts whatever boot device it is pointed at; a USB port trusts whatever class of device '
            'identifies itself, with no verification that the claim is true; a powered-on, unlocked session trusts whoever is sitting at the keyboard. On a Mac laptop with Apple silicon, a new USB accessory may need approval before it can connect. Full-disk encryption, a firmware password and device-control policy exist specifically to move that trust boundary back up to something a password can protect.'),

    H2('Remote or physical: what each of them needs', 'vectors'),
    P('''[Active Reconnaissance](#hack-enum) built a checklist from an open port to a plan. Physical access skips every step of that checklist, because it does not go through the network stack at all. Both are real, both are "gaining access", and a tester or an attacker picks whichever one the engagement\'s scope and the
    target\'s actual exposure make available, not whichever is more impressive.'''),
    TABLE(['Vector', 'What it needs', 'What it bypasses', 'Where this course covers it'], [
        ['An open service on the **host** (SSH, a web app, a database)', 'network reachability, then a valid credential or a flaw in the service', 'nothing by itself: the service\'s own authentication still applies', '[SSH](#hack-ssh), [Web and API](#hack-web)'],
        ['An open service on **network infrastructure** (a router\'s admin page, SNMP on a switch)', 'network reachability to the device itself, often on a management VLAN', 'per-host controls: compromising the router can affect every host behind it', '[Enumeration](#hack-enum), [Spoofing](#hack-spoof)'],
        ['A **remote shell** (SSH, RDP, a reverse shell from an exploited web app)', 'a running network service, and something that lets you authenticate or exploit it', 'physical presence entirely: the operator can be anywhere', '[SSH](#hack-ssh), [Privilege Escalation: Machines, Containers and Cloud](#hack-priv)'],
        ['**Physical console or keyboard access**', 'being at the machine while it is unlocked, or able to power/reboot it', 'network-facing controls completely: firewalls and closed ports are irrelevant', 'this chapter'],
        ['A **USB device** (storage, or a device posing as a keyboard)', 'a few seconds at an exposed, working port', 'login prompts that assume "whatever types on this keyboard is the user"', 'this chapter'],
        ['**Booting from other media** (a USB installer, a recovery partition)', 'the ability to change what the firmware boots, briefly, once', 'the operating system\'s own login entirely, unless the disk is encrypted', 'this chapter'],
    ], 'The same question, remote or physical'),
    P('''Read the third column, "What it bypasses", as the point of the whole table: a remote shell over SSH is *stopped cold* by a correct password or a disabled account, because SSH enforces authentication on every connection. Booting a machine from a USB installer is stopped by
    **nothing the operating system does**, because the operating system has not started yet; only encryption of the disk itself, checked before boot, closes that gap. That is the one idea this chapter keeps coming back to.'''),

    H2('An unlocked session: the fastest door there is', 'unlocked'),
    P('''The cheapest version of physical access needs no tool at all: a screen that is on, logged in, and briefly unattended. From there, every account the logged-in user can reach is reachable, instantly, with no password prompt, because the operating system already did that work. The standard
    controls are correspondingly simple, and worth stating because they are so often skipped in practice: a short automatic screen lock, a lock screen that actually requires re-authentication rather than a swipe, and a **culture** of locking a screen on leaving a desk, which no setting enforces by itself.'''),
    P('`pmset -g` shows how soon the display sleeps, and a separate setting under Lock Screen decides whether waking it asks for the password: check both settings, not just one. [The card for `pmset`](#system/cmd-pmset) says how to change the first.'),
    SH('pmset -g | grep displaysleep'),

    H2('USB: a port that trusts whatever it is told', 'usb'),
    P('''USB was designed so that plugging something in should "just work", and the cost of that convenience is the trust it extends. A USB **mass-storage** device gets read access the moment it is mounted, which is enough for the oldest physical attack there is: plug in a drive, copy files off (or
    malware on), unplug, leave. A more targeted device exploits a different assumption: the **Human Interface Device (HID)** class, used by keyboards and mice, is trusted implicitly, because the operating system has no way to ask "are you really a keyboard, or a program pretending to be one?" A device that
    enumerates as a keyboard can simply **type**, at machine speed, once it is plugged into an unlocked session and, on a Mac laptop with Apple silicon, once the accessory is allowed to connect. It can then open a terminal and run whatever its author wrote into it. [Know Your Wi-Fi Adapter: Alfa AWUS036AXML](#rfdev-alfa) already showed the USB device descriptor, and that any device can claim any ID. This is the idea behind "BadUSB" and commercial red-team tools built on it; this course does not give you a payload to
    build one, because the interesting, teachable half is the trust gap itself and the defence, not the firmware.'''),
    CALLOUT('why', 'Why "is this a keyboard?" is the wrong question to be able to ask',
            'The honest answer is that the operating system has no reliable way to tell a real keyboard from a tiny computer pretending to be one; both send the identical HID protocol. That is exactly the shape of every earlier chapter\'s protocol lens, moved onto a cable: ARP believes any reply, a resolver '
            'believes any plausible DNS answer, and a USB port believes any device that claims the keyboard class. The fix each time is the same, too: stop trusting the claim by default, and require something extra (a static ARP entry, DNSSEC, or here, a device-control policy that only honours hardware '
            'IDs you have already approved) before the claim is acted on.'),
    TABLE(['Control', 'What it does'], [
        ['Device control / allow-listing (Jamf or Intune, both device-management services, or a Group Policy on Windows)', 'only pre-approved USB hardware IDs are allowed to enumerate at all; an unknown keyboard or drive is refused before it can send anything'],
        ['Accessory approval on a Mac laptop with Apple silicon', 'the default asks before a new USB accessory can connect; refusing leaves the keyboard or drive unrecognised'],
        ['Disabling unused ports, or physical port blockers', 'removes the vector entirely on machines that have no legitimate need for removable USB'],
        ['Full-disk encryption', 'makes a stolen or briefly unattended **storage device** itself unreadable, independent of USB policy'],
        ['Logging USB attach/detach events and reviewing them', 'a HID device that appears for a few seconds and then is removed is an unusual pattern worth an alert; see the USB exercise in Practice'],
    ], 'Defending the USB port'),
    P('''The signature a defender looks for is **timing**, not the device type: a real keyboard is attached once, for the length of a session, by a person who is still there. An injection device typically enumerates, types for a second or two, and is gone. A connection log, read the way
    [DNS Through an Attacker\'s Eyes](#hack-dns) and [Active Reconnaissance](#hack-enum) read theirs, makes that pattern visible. [Rules, Law and Your Lab](#hack-rules) lists the evidence files; it does not read a USB log.'''),
    WIDGET('hkusb'),

    H2('Boot and firmware: the layer before the login prompt', 'boot'),
    P('''An operating system login is enforced by the operating system. Change what boots, and there may be no login at all: a machine can be started from a USB installer, a recovery partition, or a second drive, and from there its **storage** is just a disk to read, with none of its own protections
    intact. This is how a lost password is legitimately reset by a repair shop, and it is exactly as available to anyone else who can briefly control what the machine boots.'''),
    TABLE(['Protection', 'What it stops', 'What it does not stop'], [
        ['Firmware password (Macs with an Intel processor), a UEFI/BIOS supervisor password', 'changing the boot device or boot order without the password', 'a boot change when the password is blank, default, or resettable by a jumper (a small connector on the board that clears the setting) or an NVRAM clear (wiping the firmware\'s stored settings); taking an unencrypted drive out and reading it elsewhere'],
        ['Secure Boot', 'booting an unsigned or tampered operating system image', 'booting a **different, legitimately signed** OS or recovery tool, which is often all that is needed'],
        ['Full-disk encryption (FileVault, BitLocker)', 'reading the disk\'s contents at all without the unlock key, however it is booted', 'a session that is already unlocked when the machine is taken; it protects data at rest only, as [Defending Your Mac and Servers](#defend/macos) also says of FileVault'],
    ], 'What stops an alternate boot, and what only encryption stops'),
    P('''That table has one conclusion worth stating plainly: **of the three, only full-disk encryption protects the data once someone controls the boot process.** A firmware password and Secure Boot raise the difficulty of getting there; encryption is what makes getting there not matter.'''),
    P('''And your own Mac? One with Apple silicon has no firmware password. It checks every system before it starts it, and for the rest Apple refers you to FileVault, which [gives the equivalent protection there](https://support.apple.com/en-us/102384). On a current Mac, then, the first row is empty and the third carries the weight.'''),
    WIDGET('hkboot'),
    CALLOUT('danger', 'The social-engineering half of physical access',
            'None of this needs a technical bypass if an attacker can simply be let in: a tailgated door, a convincing "I\'m here for IT support" and an unattended logged-in desk achieve the same result as every technique above, for free. [OSINT and Passive Reconnaissance](#hack-osint/people) shows how a phishing list is built from public '
            'information; the physical defence is procedural, not technical: a visitor and badge policy that is actually enforced, a culture where challenging an unbadged stranger is normal rather than awkward, and the same "lock your screen" habit this chapter opened with.'),
    H2('Practice', 'practice'),
    EX('hack-physical-ex-usb-log', 'Spot the device that typed and vanished', 'py',
       '''`EVENTS` is a list of `(time_seconds, device_class, action)` triples from a USB connection log, one machine, one afternoon. Write `suspicious(events)`, returning the sorted list of distinct devices (identify a device by its `device_class` string) whose **entire** attached period, from `attach`
       to the matching `detach`, was **under 5 seconds**, for class `"keyboard"` only. Assume attaches and detaches for the same class are not nested. Print each one.''',
       '''
       EVENTS = [
           (0,    "keyboard", "attach"), (14000, "keyboard", "detach"),      # a real keyboard, present all afternoon
           (120,  "mouse",    "attach"), (13990, "mouse",    "detach"),
           (4210, "keyboard-2", "attach"), (4212, "keyboard-2", "detach"),   # two seconds, then gone
           (9000, "storage",  "attach"), (9480, "storage",  "detach"),
       ]

       def suspicious(events):
           opened = {}
           flagged = set()
           for t, cls, action in events:
               if action == "attach":
                   opened[cls] = t
               elif action == "detach" and cls in opened:
                   if cls.startswith("keyboard") and (t - opened[cls]) < 5:
                       flagged.add(cls)
                   del opened[cls]
           return sorted(flagged)

       for d in suspicious(EVENTS):
           print(d)
       ''',
       hints=['Track when each class was last attached in a dictionary; when its detach arrives, you can compute how long it was connected.', 'Only classes starting with "keyboard" matter here; a short-lived storage device is a different kind of finding, not this one.'],
       why='''The real keyboard, present for the whole afternoon, is correctly left alone; `keyboard-2`, present for two seconds, is exactly the shape an injection attack leaves, because typing a payload takes a second or two at machine speed and the device has no reason to stay attached afterwards.
       A rule this simple, run on a real device-control log, is a genuinely used detection, not a toy: the one piece of judgement it still needs is a human deciding what the normal duration is on a given fleet before setting the threshold.''',
       starter='''
       EVENTS = [
           (0,    "keyboard", "attach"), (14000, "keyboard", "detach"),
           (120,  "mouse",    "attach"), (13990, "mouse",    "detach"),
           (4210, "keyboard-2", "attach"), (4212, "keyboard-2", "detach"),
           (9000, "storage",  "attach"), (9480, "storage",  "detach"),
       ]

       def suspicious(events):
           return []

       for d in suspicious(EVENTS):
           print(d)
       ''',
       check='''
       assert suspicious(EVENTS) == ["keyboard-2"], suspicious(EVENTS)
       assert suspicious([(0, "keyboard", "attach"), (3, "keyboard", "detach")]) == ["keyboard"], "a single short-lived keyboard class is still flagged"
       assert out.strip() == "keyboard-2", repr(out)
       '''),
    EX('hack-physical-ex-posture', 'Classify what is actually exposed on a given device', 'py',
       '''`DEVICES` lists dicts with `name`, `locked` (bool, screen state right now), `fde` (bool, full-disk encryption on), `firmware_password` (bool) and `usb_policy` (one of `"open"`, `"allowlist"`, `"disabled"`). Write `exposure(d)`, returning a sorted list of the vectors that are **actually** viable
       against one device, from: `"unlocked session"` (if not `locked`), `"usb injection"` (if `usb_policy == "open"`), `"alternate boot reads disk"` (if not `fde`, regardless of the firmware password, since that only slows reaching the boot menu, not what an alternate boot can then read). Print each
       device\'s name and its exposure list.''',
       '''
       DEVICES = [
           {"name": "alice-laptop", "locked": True,  "fde": True,  "firmware_password": True,  "usb_policy": "allowlist"},
           {"name": "lab-kiosk",    "locked": False, "fde": False, "firmware_password": False, "usb_policy": "open"},
           {"name": "dev-vm",       "locked": True,  "fde": False, "firmware_password": True,  "usb_policy": "disabled"},
       ]

       def exposure(d):
           v = []
           if not d["locked"]:
               v.append("unlocked session")
           if d["usb_policy"] == "open":
               v.append("usb injection")
           if not d["fde"]:
               v.append("alternate boot reads disk")
           return sorted(v)

       for d in DEVICES:
           print(d["name"], exposure(d))
       ''',
       hints=['Each check is independent; a device can have zero, one, or several.', 'A firmware password does not appear in the output on its own: it changes how hard reaching an alternate boot is, not whether `fde` protects the disk once there.'],
       why='''`dev-vm` is the instructive case: locked, with a firmware password, and still fully exposed to "alternate boot reads disk" because `fde` is `False`. The firmware password protects the **path** to an alternate boot; only encryption protects what that boot can then read. Conflating the two
       is the single most common mistake in a physical-security review.''',
       starter='''
       DEVICES = [
           {"name": "alice-laptop", "locked": True,  "fde": True,  "firmware_password": True,  "usb_policy": "allowlist"},
           {"name": "lab-kiosk",    "locked": False, "fde": False, "firmware_password": False, "usb_policy": "open"},
           {"name": "dev-vm",       "locked": True,  "fde": False, "firmware_password": True,  "usb_policy": "disabled"},
       ]

       def exposure(d):
           return []

       for d in DEVICES:
           print(d["name"], exposure(d))
       ''',
       check='''
       assert exposure(DEVICES[0]) == [], "fully protected"
       assert exposure(DEVICES[1]) == ["alternate boot reads disk", "unlocked session", "usb injection"], exposure(DEVICES[1])
       assert exposure(DEVICES[2]) == ["alternate boot reads disk"], exposure(DEVICES[2])
       assert out.strip().split("\\n") == ["alice-laptop []", "lab-kiosk ['alternate boot reads disk', 'unlocked session', 'usb injection']", "dev-vm ['alternate boot reads disk']"], repr(out)
       '''),
    EX('hack-physical-ex-audit', 'Audit your own machine\'s physical posture', 'terminal',
       '''On your Mac, check three things from this chapter and save the output: whether FileVault is on, how quickly the screen sleeps, and how strictly the Mac checks a system before starting it.''',
       '''fdesetup status | tee ~/lab/engagement/recon/filevault.txt
pmset -g | grep displaysleep | tee ~/lab/engagement/recon/displaysleep.txt
sudo bputil -d | grep 'Security Mode' | tee ~/lab/engagement/recon/startup-security.txt''',
       hints=['`bputil -d` only displays the settings, and `Full` is what you want to read. Leave its other options alone: they change how your Mac starts.', 'On an older Mac with an Intel processor there is no `bputil`. Use `sudo firmwarepasswd -check` there. It answers `Password Enabled: Yes` or `No`.', 'Pair the FileVault result with the earlier chapters\' habit: save evidence, don\'t just read it and move on.'],
       why='''This is the same three-line shape as every other audit in this course: a command, a saved result, a judgement. Now you know how your own Mac would do in this chapter's table: who gets at the start, who gets at the disk, and how long the session stays open when you walk away.'''),
    CHECK('hack-physical-checkpoint', 'Physical and local access checkpoint',
          Q('Why does a remote SSH shell need a valid credential while a USB keyboard-emulating device does not?',
            [('USB devices are always trusted more by policy', False), ('SSH enforces authentication on every connection; a HID device is trusted by class alone, with no equivalent challenge', True), ('SSH is less secure than USB', False), ('USB devices cannot send keystrokes', False)],
            'A network service can and does demand proof of identity on every connection. A USB port has no equivalent question to ask a device that claims to be a keyboard, which is exactly the trust gap this chapter is about.'),
          Q('A laptop has a firmware password and Secure Boot enabled, but full-disk encryption turned off. What is still exposed?',
            [('Nothing: the two protections cover everything', False), ('Someone who defeats or is not stopped by the boot protections can still read the entire disk once booted from alternate media', True), ('Only the firmware itself is at risk', False), ('The laptop cannot be booted at all', False)],
            'Firmware passwords and Secure Boot protect the path to an alternate boot. Only encryption protects what that boot can then read, which is why the exercise\'s dev-vm case flags "alternate boot reads disk" despite its firmware password.'),
          Q('In the USB connection-log exercise, what made `keyboard-2` suspicious rather than its device class alone?',
            [('It was named differently from "keyboard"', False), ('It was attached for only two seconds, unlike a real keyboard present for the whole session', True), ('It used a different port', False), ('It was a mouse, not a keyboard', False)],
            'Timing, not the class name, is the signal: an injection device typically enumerates, types in a second or two, and disconnects, which a normal keyboard never does mid-session.'),
          Q('What is the single most effective, free defence against an unlocked, unattended session?',
            [('A firmware password', False), ('A short screen-sleep time paired with "require password immediately"', True), ('Full-disk encryption', False), ('Disabling USB ports', False)],
            'Encryption protects data at rest, not an already-unlocked session; a short lock time-out that actually re-demands a password closes the specific gap an unattended, logged-in screen leaves open.'),
          Q('Why is a visitor/badge policy considered a physical-security control rather than an IT control?',
            [('It is not a real control', False), ('Every technical protection in this chapter assumes the attacker cannot simply walk up to the device; a social or procedural bypass defeats all of them for free', True), ('Badges encrypt the disk', False), ('It only matters for network security', False)],
            'Tailgating and pretexting reach the same outcome as a technical bypass, without needing one, which is why physical access control and a challenge culture matter as much as any setting covered in this chapter.')),
    PROJECT('hack-physical-pr-posture', 'A physical-access posture review', 'basics', 60,
            ['FileVault/BitLocker', 'firmware password', 'device control', 'USB logging'],
            P('''Review your own Mac (or a VM you own) against this chapter\'s three protections, and prove the gap a missing one leaves.'''),
            H3('1. Baseline'),
            P('''Record the state of FileVault, the screen lock (time and policy) and the start-up security, exactly as in the terminal exercise.'''),
            H3('2. Show what a missing protection costs'),
            P('''On a **VM you own**, disable disk encryption (or use one you never encrypted) and boot it from its installer or recovery media. Mount the disk and read one file from it without ever seeing the operating system\'s own login prompt. This demonstrates the lesson, safely, on hardware you control.'''),
            H3('3. Fix and re-check'),
            P('''Turn on full-disk encryption on that VM, and repeat step 2: show that the same recovery boot can no longer read the disk\'s contents without the unlock key.'''),
            H3('4. Write the table'),
            P('''For your own real Mac: one row per protection (FileVault, lock time-out, start-up security, USB policy), its current state, and, for anything not fully set, the specific setting you would change.''')),
    H2("See it for real: how protected is this Mac if someone picks it up?", "real"),
    P("Read your device's protections."),
    SH("fdesetup status"),
    SH("csrutil status"),
    SH("ioreg -p IOUSB -w0"),
    SH("pmset -g | grep -iE \"sleep|autopoweroff\""),
    P("FileVault and System Integrity Protection settings, what is plugged in right now and when the Mac sleeps. A Mac that is asleep rather than off with FileVault on is a different risk from one that is fully powered off."),
    CALLOUT("warn", "Your own systems only", "Everything here only reads. Run it on your own Mac, your own network or a lab target you built, never on a system you do not have written permission to test."),

    H2('Key terms and what comes next', 'next'),
    P('''Next: [SSH, Attack, Pivot, Defend](#hack-ssh) goes from the machine you can touch back to the one you reach over the network. What makes an account resistant to being taken over, regardless of how it is reached, you know from [Authentication](#sec-identity).'''),]

terms = [
    ('physical access', 'the ability to touch, operate or connect something to a device directly, as opposed to reaching it over a network'),
    ('HID (Human Interface Device)', 'the USB device class used by keyboards and mice, trusted implicitly with no way to verify a device\'s claim to be one'),
    ('BadUSB', 'the general technique of a USB device identifying itself as a keyboard and typing commands at machine speed into an unlocked session; Apple silicon Mac laptops must first allow the accessory'),
    ('device control', 'a policy that only allows pre-approved hardware to enumerate over USB or similar buses'),
    ('firmware password', 'a password, set below the operating system, required to change what a machine boots from'),
    ('Secure Boot', 'a firmware feature that only boots operating system images signed by a trusted authority'),
    ('full-disk encryption (FDE)', 'encrypting an entire storage volume so its contents are unreadable without the unlock key, however the disk is accessed'),
    ('data at rest', 'data as stored on disk, as opposed to in use on an unlocked, running system'),
    ('tailgating', 'following an authorised person through a physical access control without presenting credentials of your own'),
    ('pretexting', 'inventing a plausible false reason or identity to gain physical or informational access'),
]

CHAPTER = chapter('hack-physical', 'Physical and Local Access',
                  'Remote vectors vs. physical ones, unlocked sessions, USB mass storage and HID injection, what firmware passwords and Secure Boot do and do not stop, and why only full-disk encryption protects data once someone controls the boot process',
                  'hack-enum', 60,
                  ['Say of a given way in whether it is remote or physical, whether it aims at a host or at the infrastructure, and which chapter covers it',
                   'Explain why a USB keyboard-class device is trusted with no equivalent of a network service\'s authentication check',
                   'Detect a HID-injection-shaped device from connection timing in a given log',
                   'State precisely what a firmware password, Secure Boot and full-disk encryption each stop, and which one alone protects data once an alternate boot is reached',
                   'Audit a real device\'s physical-access posture and show, on a VM you own, what a missing protection actually costs'],
                  blocks, terms, level='basics', part='hack', file='43h-05-physical.gm',
                  needs=['hack-enum', 'defend', 'hack-rules'],
                  summary=[
                      'Physical access skips the network checklist. A machine you can touch is a different door from a port that answers over the network.',
                      'An unlocked, unattended session is the fastest door. A short lock that asks for the password again closes it.',
                      'A USB port trusts the class a device claims. A keyboard-class device can type on an unlocked session, and on a Mac laptop with Apple silicon once the accessory is allowed to connect. A defender looks at how long it stayed attached.',
                      'A firmware password and Secure Boot raise the cost of starting another system. Only full-disk encryption protects the data once someone controls the boot.',
                      'A tailgated door or a convincing pretext reaches the same result without a technical bypass. The defence is a visitor policy that is actually enforced.',
                  ])
