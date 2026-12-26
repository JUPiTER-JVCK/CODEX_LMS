# Research brief: Windows and Active Directory

This file is a research brief for a later coding agent. It is not the finished chapter. The prose uses British spelling. Every Windows command is **UNTESTED**. No event log was collected on a Windows machine. Any command output in this brief is a sketch of structure, not a captured run.

Access date for sources fetched for this brief: **25 December 2026** (America/New_York).

Decided by Gotti: chapter ID `win-ad`; title **Windows and Active Directory**; the chapter sits after `#sec-access`; needs `#sec-identity`, `#sec-access` and `#files`; the project is 90 minutes.

The reader’s machine is a Mac. Real tools are taught. The project has a full offline route on supplied exports.

---

## 1. Goals, prerequisites and position in the book

### Position

After `#sec-access`. That chapter ends with sessions. This chapter asks who signed in on a Windows network, which token they received, and how an account became an administrator. `#sec-identity` already teaches the Kerberos cinema analogy, names Active Directory, a service account and the domain controller, and names Kerberoasting and the golden ticket in two sentences. This chapter links that section for the basics and then teaches the domain protocols, the logs, and the defender’s response. It does not repeat the cinema paragraph.

`#sec-access` is authorisation for applications: OAuth, broken access control, sessions. Windows tokens and access-control lists are a different mechanism. One sentence and a link.

`#files` is the home of Unix owners and mode bits. One contrast with an access-control list.

### After this chapter the reader can

- Read a PowerShell pipeline as objects, and use `Get-WinEvent` to select Security events.
- Read a user and a group, on a Windows machine or from a supplied export.
- Say what a SID is, what an access token holds, and why an administrator’s desktop uses a filtered token until elevation.
- Step an access check through a DACL, including a deny that must come before an allow.
- Follow a domain logon through Kerberos, and say when NTLM is used instead. Link `#sec-identity` for the ticket idea.
- Read events 4624, 4625, 4662, 4672, 4720, 4728, 4732, 4740, 4768, 4769, 4771 and 4776.
- Place Group Policy in local, site, domain and OU order, including enforced links and blocked inheritance.
- For password spraying, Kerberoasting, pass-the-hash, DCSync, a golden ticket, and an account added to an admin group: say what the abuse depends on, which logs can show it, how a defender looks for it, and how to reduce it. No attack tool commands.
- Say that a domain needs a domain controller, and which optional home-lab path is documented for an Intel Mac and for an Apple silicon Mac.

### Before this chapter

`#sec-identity`, `#sec-access`, `#files`. Decided.

### Time and level

Intermediate. Planned chapter time: 170 minutes, by the formula in section 3. The project is 90 minutes and is outside that total.

### What this chapter is not

It is not a second Kerberos introduction. It is not a set of attack procedures. It names each abuse, the condition it needs, the events a defender can read, and the controls that reduce it. It does not give tool commands, password lists, ticket formats to forge, or steps for copying secrets. The reader practises on labelled lab exports. An optional home lab is only on a Windows machine the reader is allowed to use.

---

## 2. What the book already covers, and what is new

### Already covered

Read for this revision:

- `#sec-identity`, `chapters/ch_sec_13_identity.py`. Kerberos is the cinema: one login, a day pass, a ticket for each film. Active Directory is named as Microsoft’s directory. A service account should not be used for an interactive login. The two attack names and the two defences — long service passwords, and guarding the domain controller — are already there. The chapter has a ticket lab.
- `#sec-access`, `chapters/ch_sec_13b_access.py`. Authorisation is “is it yours?”. The models are roles, attributes and relations. Sessions and session fixation are the rest. Nothing in that chapter is a Windows token or a DACL.
- `#files`, `data/base/files.json`. The chapter is “Files, Folders & Permissions”. It teaches the Mac tree, absolute and relative paths, `ls -l`, owners, groups and the nine permission bits, `chmod`, and that `Permission denied` can come from the bits, the owner or an ACL. It also teaches `find`, archives and checksums. It does not teach Windows tokens or DACL order. `data/base/` was checked for the other needs. The directory holds the base chapters, including `files` and `devtools`. It does not hold `sec-identity`, `sec-access`, `cloud` or `hdmi`. `#sec-identity` and `#sec-access` were read from `chapters/ch_sec_13_identity.py` and `chapters/ch_sec_13b_access.py`.
- `#sec-detect`, read because the win-ad project is a log investigation. That chapter already teaches log sources, correlation, thresholds, false alarms, and “do not switch the machine off, because memory is evidence.” It uses SSH and a SIEM lab. It does not teach Windows event IDs. Link it for thresholds and false alarms. Do not repeat the SIEM lesson.
- `#hack-blue` turns earlier attacks into a detection inventory and teaches report severity. Link it for the report habit only if the project text needs it. Do not repeat the inventory.

### What is new

PowerShell objects and pipelines; `Get-WinEvent`; reading users and groups; SIDs and tokens in a domain; UAC; DACL order; Kerberos ticket requests as events; NTLM; the twelve event IDs; Group Policy processing order; six abuses read from the defender’s side; an optional Mac home lab.

---

## 3. Section outline with the time budget

### Formula

Minutes = words / 200 + lines of code / 6 + 0.5 for each runnable example + 12 for a Python or JavaScript exercise + 5 for a terminal or thinking exercise + 1 for a checkpoint question + 5 for a lab. Command cards, pictures and the project count as 0.

### Mix

| Item | Count | Minutes |
| --- | ---: | ---: |
| Prose | 12,500 words | 12,500 / 200 = **62.5** |
| Code | 54 lines | 54 / 6 = **9** |
| Runnable examples | 3 | 3 × 0.5 = **1.5** |
| Labs | 8 | 8 × 5 = **40** |
| Python exercises | 2 | 2 × 12 = **24** |
| Terminal or thinking | 5 | 5 × 5 = **25** |
| Checkpoint questions | 8 | 8 × 1 = **8** |
| **Total** | | **170** |

**62.5 + 9 + 1.5 + 40 + 24 + 25 + 8 = 170 minutes.**

### Section budgets (must sum to 170)

| Section | Words | Code lines | Runnables | Labs | Py | Term | Q | Minutes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Opening situation and picture | 500 | 0 | 0 | 0 | 0 | 0 | 0 | 2.500 |
| PowerShell: objects and the pipeline | 1,100 | 18 | 1 | 1 | 0 | 0 | 0 | 14.000 |
| SIDs, tokens and UAC | 1,000 | 6 | 0 | 1 | 0 | 0 | 0 | 11.000 |
| Access-control lists and their order | 900 | 0 | 0 | 1 | 0 | 0 | 0 | 9.500 |
| Kerberos in a domain, and NTLM | 1,400 | 0 | 0 | 1 | 0 | 0 | 0 | 12.000 |
| Security events and Get-WinEvent | 1,500 | 12 | 1 | 1 | 0 | 0 | 0 | 15.000 |
| Domain, groups and Group Policy | 1,100 | 0 | 0 | 1 | 0 | 0 | 0 | 10.500 |
| Six abuses, read by a defender | 2,400 | 0 | 0 | 1 | 0 | 0 | 0 | 17.000 |
| Users and groups | 900 | 12 | 1 | 1 | 0 | 0 | 0 | 12.000 |
| Optional home lab | 500 | 6 | 0 | 0 | 0 | 0 | 0 | 3.500 |
| Common mistakes, In short, See it for real, terms | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 2.000 |
| Practice | 800 | 0 | 0 | 0 | 2 | 5 | 8 | 61.000 |
| **Sum** | **12,500** | **54** | **3** | **8** | **2** | **5** | **8** | **170** |

Word check: 500+1100+1000+900+1400+1500+1100+2400+900+500+400+800 = 12,500. Line check: 18+6+12+12+6 = 54.

The path from a new account to an administrator is taught in the events section and the defender section, practised in Lab 8, and tested once in Python exercise A. It is not a checkpoint question.

### Chapter shape

The shape in `docs/restructure/STYLE.md`. See it for real uses `Get-WinEvent` when the reader has a Windows machine, and the supplied export otherwise. The project works offline.

---

## 4. Research notes per section, with sources

### PowerShell

PowerShell passes objects, not text. An object has a type, properties and methods. `Get-Member` lists them. In a pipeline, each command receives objects and passes objects on. https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_objects and https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_pipelines, both accessed 25 December 2026.

`Get-WinEvent` reads event logs. `-LogName Security` selects the Security log. `-FilterHashtable` filters, including by `Id`. `-MaxEvents` limits the count. The cmdlet page’s examples include a Security-log query. https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.diagnostics/get-winevent, accessed 25 December 2026.

Illustrative shape, **UNTESTED**, not a captured run:

```
Get-WinEvent -FilterHashtable @{ LogName = 'Security'; Id = 4624 } -MaxEvents 20 |
  Select-Object TimeCreated, Id
```

The reader on a Mac uses the supplied export. The command is still taught, because the home lab and See it for real use it.

Reading users and groups, pages accessed 25 December 2026:

- `Get-LocalUser` gets local user accounts, including built-in accounts. `-Name` and `-SID` select an account. The output includes `Name` and `Enabled`. The LocalAccounts module is not available in 32-bit PowerShell on a 64-bit system. https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.localaccounts/get-localuser
- `Get-LocalGroupMember` gets members of a local group. The page’s example is `Get-LocalGroupMember -Group "Administrators"`. The same 32-bit note applies. https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.localaccounts/get-localgroupmember
- `Get-ADUser` gets Active Directory users. `-Identity` accepts a distinguished name, GUID, SID or SAM account name. A search of more than one user uses `-Filter`. The cmdlet returns a default property set; `-Properties` asks for more. https://learn.microsoft.com/en-us/powershell/module/activedirectory/get-aduser
- `Get-ADGroupMember` gets the members of an Active Directory group. Members can be users, groups and computers. `-Identity` accepts a distinguished name, GUID, SID or SAM account name. `-Recursive` includes members of child groups. https://learn.microsoft.com/en-us/powershell/module/activedirectory/get-adgroupmember

The Active Directory cmdlets need the Active Directory module. A stock Windows client may not have it. The Mac reader uses the supplied export. The commands are still taught. They were not run on Windows.

### SIDs, tokens, UAC

A SID identifies an account or group. A domain SID is the domain SID plus a relative identifier. SIDs are not reused. An access token holds the user SID and group SIDs. https://learn.microsoft.com/en-us/windows/security/identity-protection/access-control/security-identifiers, accessed 25 December 2026.

UAC: an administrator sign-in creates a standard token and an administrator token. The desktop uses the standard token until elevation. https://learn.microsoft.com/en-us/windows/security/application-security/application-control/user-account-control/how-it-works, accessed 25 December 2026.

### DACL order

If an object has no DACL, access is granted. If it has a DACL, the system reads ACEs in order. A matching deny of a requested right stops the check and denies access. Allows accumulate until every requested right is granted. If the list ends with a right still not granted, access is denied. Order matters: a deny that sits after an allow may never be read. https://learn.microsoft.com/en-us/windows/win32/secauthz/how-dacls-control-access-to-an-object, accessed 25 December 2026. The ACL overview says an empty DACL denies everyone. https://learn.microsoft.com/en-us/windows/win32/secauthz/access-control-lists, accessed 25 December 2026.

Windows defines a preferred ACE order so that a deny actually denies. Explicit ACEs come before inherited ACEs. Inside the explicit group, deny ACEs come before allow ACEs. Inherited ACEs follow the order of inheritance, and at each level deny comes before allow. https://learn.microsoft.com/en-us/windows/win32/secauthz/order-of-aces-in-a-dacl, accessed 25 December 2026. The access check still reads the list in the order the ACEs are stored. An explicit allow that sits before an inherited deny can grant the right and end the check, so the inherited deny is never read. The preferred order is what Windows tools normally write. A list that is not in that order can give a different result.

### Kerberos in a domain, and NTLM

Link `#sec-identity/kerberos` for the ticket idea. This chapter adds the domain events.

4768: a domain controller writes this when the KDC issues a TGT. A failure has a result code other than `0x0`. Failures with result codes `0x10` and `0x18` are not written as 4768; 4771 is written instead. https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4768, accessed 25 December 2026. Windows Server 2016 and later show an updated 4768 after the 14 January 2025 update. The chapter says the fields can differ by update, and the project fixture states which shape it uses.

4769: a domain controller writes this for a service-ticket request. Ticket encryption type `0x17` is RC4-HMAC. The 4769 page’s monitoring note says that, starting with Windows Vista and Windows Server 2008, a type other than `0x11` and `0x12` should be monitored, because those two are the AES types. Failure code `0x20` means an expired service ticket and is usually informational. https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4769, accessed 25 December 2026.

KB5073381, accessed 25 December 2026, is the later rule for domain controllers. The page was first published on 13 January 2026. Windows updates on and after 14 April 2026 change the default `DefaultDomainSupportedEncTypes` to AES-SHA1 only (`0x18`) when that value is not set explicitly, for accounts that have no explicit `msDS-SupportedEncryptionTypes`. An administrator can still allow RC4 explicitly on a service account. If RC4 must stay after April 2026, the page says to enable it in `msDS-SupportedEncryptionTypes` on the services that need it. Audit events KDCSVC 201 to 209 are written to the System log on Windows Server 2012 and later domain controllers. Event 205 is written when `DefaultDomainSupportedEncTypes` is defined to include anything except AES-SHA1. Windows updates in or after July 2026 remove the `RC4DefaultDisablementPhase` rollback. https://support.microsoft.com/kb/5073381. The chapter uses the April 2026 default. It still teaches `0x17` on event 4769, because an explicit RC4 setting can still produce that type.

4771: Kerberos pre-authentication failed. Written only on domain controllers. Not written if the account has “Do not require Kerberos preauthentication”. https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4771, accessed 25 December 2026.

NTLM is a challenge/response protocol. The client hashes the password, the server sends a challenge, the client returns a response, and the domain controller checks it. The password is not sent. Negotiate prefers Kerberos and falls back to NTLM. Stand-alone logon uses NTLM. https://learn.microsoft.com/en-us/windows/win32/secauthn/microsoft-ntlm, accessed 25 December 2026.

4776: written when credentials are validated with NTLM, on the computer that is authoritative for those credentials. For a domain account, that is a domain controller. The event shows the source workstation, not the destination server. https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4776, accessed 25 December 2026.

### The other events

- 4624: a logon session was created, on the computer that was accessed. https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4624
- 4625: a logon failed, on the computer where the attempt was made. Logon type 2 is interactive, 3 is network, 10 is Remote Desktop. https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4625
- 4662: an operation was performed on a directory object, only if the SACL asks for it. Written on domain controllers. https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4662
- 4672: special privileges were assigned to a new logon. SYSTEM logons produce many of these. https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4672
- 4720: a user account was created. The event names the creator and the new account’s SID. https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4720
- 4732: a member was added to a security-enabled local group. https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4732
- 4728: the dedicated page returned 404 on 25 December 2026. Microsoft’s Audit Security Group Management page says 4728 is the same event as 4732, for a global security group, and that it is generated only for domain groups. https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/audit-security-group-management. Appendix L lists 4728 as “A member was added to a security-enabled global group.” https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/appendix-l--events-to-monitor
- 4740: a user account was locked out. The caller computer name is recorded. https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4740

All of those pages were accessed 25 December 2026, except 4728, which was read through the two pages named above.

### Group Policy

Processing order: local GPO, then site, then domain, then OUs, parent before child. A later policy can override an earlier one. The closest container overrides a higher one, unless the higher link is enforced or the lower container blocks inheritance. Enforced wins over block inheritance. A container can have more than one link; the lowest link order has precedence. Computer policy applies at startup. User policy applies at sign-in. https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing, accessed 25 December 2026.

### Six abuses, defender’s side

No tool commands. The mechanism is only what a defender needs in order to read a log and choose a control. `#sec-identity` already names Kerberoasting and the golden ticket. This section links those sentences and adds the logs and the controls.

**Password spraying.** The abuse tries one common password against many accounts, so that no single account reaches the lockout threshold. What it leaves: many 4625 or 4771 events, often from one source, spread across accounts, inside a short window. A lockout, 4740, may appear for an account that was tried too often. Detection: count distinct accounts with a failure from one source, not only failures of one account. `#sec-detect` already teaches that one failure is noise and a burst is not. Stop: ban common passwords, require a second factor, and set lockout so that a spray still trips a cross-account rule. Do not print a password list or a tool.

**Kerberoasting.** `#sec-identity` already says a weak service-account password can be guessed offline from a service ticket. What it leaves: 4769 requests for service accounts. Since 14 April 2026, an updated domain controller defaults to AES-SHA1 for a service account that has no explicit encryption setting. On such a domain, a 4769 with type `0x17` is no longer the ordinary case. It means RC4 was still issued, which the KB ties to an explicit RC4 setting or to a domain controller that has not taken the change. One 4769 is normal. A burst of service-ticket requests for many service accounts is still the pattern to investigate. An RC4 ticket on a domain whose controllers default to AES is a second signal, not proof by itself. Also look at KDCSVC events 201 to 209 in the System log, which the KB adds for RC4 dependency. Stop: long random service passwords, or a managed service account; keep the April 2026 AES default; do not add an explicit RC4 setting unless a named service cannot use AES. Do not describe how to request or crack a ticket.

**Pass-the-hash.** NTLM credentials include a hash of the password. The NTLM page says the client proves it has the hash, and the password is not sent. If someone else has that hash, the same proof can be made without the password. This brief does not describe how a hash is taken from a machine. What it leaves: a network logon, 4624 type 3, and a 4776 on the domain controller, for an account that should not be signing in from that workstation. Detection: NTLM logons for privileged accounts, and logons from unexpected workstations. Stop: Credential Guard, where the edition and hardware allow it. The Credential Guard page says it protects NTLM hashes and Kerberos tickets, and that it helps against pass-the-hash. It is not supported as a recommendation on domain controllers. Starting with Windows 11 22H2, it is enabled by default on domain-joined non-DC systems that meet the requirements. https://learn.microsoft.com/en-us/windows/security/identity-protection/credential-guard/, accessed 25 December 2026. Also: unique local administrator passwords, and fewer privileged logons on ordinary workstations.

**DCSync.** A domain controller replicates directory data. The AD DS overview says domain controllers replicate a copy of the domain. https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/virtual-dc/active-directory-domain-services-overview, accessed 25 December 2026. The abuse is a request for that replication by an account that is not a domain controller. Microsoft lists the two rights:

- DS-Replication-Get-Changes, display name “Replicating Directory Changes”, rights GUID `1131f6aa-9c07-11d1-f79f-00c04fc2dcd2`. https://learn.microsoft.com/en-us/windows/win32/adschema/r-ds-replication-get-changes
- DS-Replication-Get-Changes-All, display name “Replicating Directory Changes All”, rights GUID `1131f6ad-9c07-11d1-f79f-00c04fc2dcd2`. The page says this right allows replication of secret domain data. https://learn.microsoft.com/en-us/windows/win32/adschema/r-ds-replication-get-changes-all

Both pages were accessed 25 December 2026. What the abuse can leave: 4662, if the directory object’s SACL audits the operation. The 4662 page does not use the name DCSync. Detection: a 4662 on the domain object whose properties include one of those two GUIDs, and whose subject is not a domain controller. Stop: only domain controllers hold those two rights. Review 4662 on the domain object.

**Golden ticket.** `#sec-identity` already says theft of the ticket-signing key lets someone print day passes. The defender’s problem is that a forged ticket is meant to be accepted as a real one. This brief did not find a Microsoft event page that says one event proves a golden ticket. The chapter says that, and it does not invent a detection recipe. Stop: guard the domain controller and limit who can reach it. After a compromise of the ticket-signing key, Microsoft’s forest-recovery page says to reset the `krbtgt` password twice, and to wait 10 hours between the two resets. Ten hours is the default maximum lifetime of a user ticket and of a service ticket. If that lifetime was changed, the wait must be longer than the configured value. The password history of `krbtgt` is 2, so two resets clear the old passwords. The page says the password typed in the dialog does not matter, because the system generates a strong password. The procedure applies to writable domain controllers, not to read-only domain controllers. https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/forest-recovery-guide/ad-forest-recovery-reset-the-krbtgt-password, accessed 25 December 2026. The chapter may summarise those facts. It does not turn the reset into a lab on a domain the reader does not own. Do not describe how a ticket is forged.

**Adding an account to an admin group.** 4720 if the account is new. 4728 if the group is a domain global group such as Domain Admins. 4732 if the group is a local group such as Administrators. The subject is who made the change. A later 4624 and 4672 show that account signing in with special privileges. Detection: every add to Domain Admins, Enterprise Admins and Administrators. Appendix L marks 4728 as low potential criticality on its own; the chapter says one add is investigated when the group is an admin group, and quotes that the appendix says environments differ. Stop: few members, a change alert, and no daily account in those groups.

### Optional home lab

A domain needs a domain controller. A Windows client alone is not a domain.

**Intel Mac.** The Windows Server 2025 evaluation is a 64-bit download. The evaluation expires in 180 days, and it must be activated over the internet in the first 10 days. https://www.microsoft.com/en-us/evalcenter/download-windows-server-2025, accessed 25 December 2026. Windows Server 2025 requires a 64-bit processor compatible with the x64 instruction set. https://learn.microsoft.com/en-us/windows-server/get-started/hardware-requirements, accessed 25 December 2026. An Intel Mac has that instruction set. The evaluation page does not say that the image runs on a Mac. Apple’s Boot Camp page documents Windows 10 on named Intel Macs, not Windows Server. https://support.apple.com/en-us/102622, accessed 25 December 2026. The chapter may offer the Server 2025 evaluation as the optional Intel path, and it must say that neither Microsoft page is a Mac install guide. The lab is a virtual machine or a separate disk the reader is allowed to use. It is not required.

**Apple silicon.** The Windows Server requirements page specifies x64. The Server 2025 evaluation download is labelled 64-bit, and that page does not offer an Arm server image. Microsoft’s Mac page covers Windows 11 on M1, M2 and M3, including Parallels for Arm Windows 11 Pro and Enterprise, and Windows 365. It does not offer a domain controller. https://support.microsoft.com/en-us/windows/experience/platform-variants/options-for-using-windows-11-with-mac-computers-with-apple-m1-m2-and-m3-chips, accessed 25 December 2026. That page does not mention M4 or M5.

Samba’s wiki documents setting up Samba as an Active Directory domain controller on a Unix system: `samba-tool domain provision`, a static address, and the DC acting as DNS for domain members. https://wiki.samba.org/index.php/Setting_up_Samba_as_an_Active_Directory_Domain_Controller, accessed 25 December 2026. The wiki tutorial is written for a fresh Unix install. This brief did not install Samba on macOS, and it did not find a Samba page that says the domain-controller role is supported on macOS. On Apple silicon, the documented optional path is a Linux virtual machine or another Linux host running Samba as the domain controller, if the reader can run one. The Windows events in this chapter come from a Windows domain controller. A Samba domain is a way to see users, groups and Kerberos. It is not a source of the Windows Security event IDs. The project’s offline route does not need either lab.

**LIKELY TO CHANGE:** the evaluation period, Parallels versions, Windows 365 prices, and the chip list.

The home lab is optional. The chapter and the project do not require it.

### What is simplified

Lab SIDs and the lab domain are teaching fixtures. A real domain has more groups, trusts and audit settings. Many of the events above are written only if the matching audit policy is on. Appendix L says default logging varies by version. The chapter says a missing event can mean auditing was off.

---

## 5. Analogy, pictures and lab specifications

### Main analogy

The token is the badge. The DACL is the list on the door, read from the top. Group Policy is a stack of notices, and the last notice that is allowed to speak wins. A log is the visitor book. Say once that none of these is the directory itself.

### Pictures

Original drawings: a pipeline of three commands; a token; a DACL read in order; a TGT request and a service-ticket request; the LSDOU order; a timeline from 4720 to 4728 to 4624. Do not copy Microsoft diagrams.

### Accessibility rules for every lab

Offline. Keyboard. One column at about 390 px. Light and dark, state not by colour alone. Reduced motion: step buttons. Say when the lab is a simplified model.

### Lab 1 — Build a pipeline (step-through)

- **Teaches:** each stage receives objects and passes objects on.
- **Reader controls:** add or remove a `Where-Object` stage and a `Select-Object` stage; step the pipeline one object at a time.
- **On screen:** the object entering a stage, the property the stage reads, and the objects that leave.
- **Rules:** the teaching input is four event objects with `Id` 4624, 4625, 4624 and 4740, and with `TimeCreated` 10:00, 10:01, 10:02 and 10:03. A filter `Id -eq 4624` passes the first and third. `Select-Object TimeCreated` then keeps only `TimeCreated`. `Select-Object Id` keeps `Id`, so a later filter on `Id` still works. The failing order is `Select-Object TimeCreated` and then `Where-Object Id -eq 4624`. The objects that reach the filter have no `Id`, and the lab reports that the property is gone.
- **Failure to discover:** put `Select-Object TimeCreated` before the filter on `Id` and see the filter fail.
- **Sketch:** pipeline slots, Step, the current object.
- **Simplified:** four objects, two properties.

### Lab 2 — Token after a rename (step-through)

- **Teaches:** the token carries SIDs; a rename does not change them.
- **Reader controls:** rename the account; step sign-in; open the token.
- **On screen:** name, SID, group SIDs, filtered or full token.
- **Rules:** rename keeps SID `S-1-5-21-1-2-3-1104`. An administrator who has not elevated has the filtered token. Elevation is a separate step.
- **Failure to discover:** read the new name as a new account, or read the desktop token as the full administrator token.
- **Sketch:** account card, Step, token panel.
- **Simplified:** two groups.

### Lab 3 — Step the DACL (step-through)

- **Teaches:** the check reads ACEs in order and stops at the first deny of a requested right.
- **Reader controls:** reorder three ACEs; choose the user; step the check.
- **On screen:** the ACE being read, and allow, deny, or still checking.
- **Rules:** ACE order in the failing case is allow Everyone read, then deny the user read. The allow is read first, read is granted, and the deny is never reached. Moving the deny above the allow makes the same user denied. A second case places an explicit allow for the user before an inherited deny for the same read. The explicit allow is read first and the user is allowed. Windows tools normally write explicit denies before explicit allows, and explicit ACEs before inherited ACEs, so that a deny is read before a later allow can end the check.
- **Failure to discover:** leave the deny below the allow and expect the deny to win, or assume an inherited deny always beats an explicit allow.
- **Sketch:** ACE list, Move up, Step.
- **Simplified:** one right, read.

### Lab 4 — Kerberos or NTLM (investigation)

- **Teaches:** which events a domain logon can write, and which machine writes them.
- **Reader controls:** choose a domain logon or a local logon; choose Kerberos available or not; open the event list the lab says should exist.
- **On screen:** 4768 and 4769 on the domain controller for Kerberos; 4776 when NTLM validated the credential; 4624 on the computer that was accessed.
- **Rules:** a domain Kerberos logon shows 4768 then 4769 on the domain controller, and 4624 on the target. If Kerberos cannot be used, the lab shows 4776 instead of 4768. A local logon does not show 4768.
- **Failure to discover:** look for 4768 on the workstation, or expect 4768 for a local logon.
- **Sketch:** three machines and an event tray the reader opens.
- **Simplified:** one successful logon, no trusts.

### Lab 5 — Filter the export (investigation)

- **Teaches:** `Get-WinEvent` selection, done here on the supplied export.
- **Reader controls:** choose event IDs; set a time window; step through the matching rows.
- **On screen:** the matching rows, and the rows the filter hid.
- **Rules:** the fixture has 4624, 4625, 4720, 4728 and 4740. A filter of 4625 inside the spray window shows the failures. A filter that also hides 4728 removes the admin-group add from view.
- **Failure to discover:** filter so narrowly that the group add disappears, then conclude nobody became an administrator.
- **Sketch:** ID ticks, time window, row stepper.
- **Simplified:** twenty fixture rows.

### Lab 6 — Which policy wins (build)

- **Teaches:** local, site, domain, OU; later wins unless enforced or blocked.
- **Reader controls:** set a value at local, domain and OU; mark the domain link enforced; block inheritance on the OU; apply.
- **On screen:** the winning value and the link that supplied it.
- **Rules:** with no enforced link and no block, the OU value wins when the OU sets one. If the OU sets its own value, blocking inheritance changes nothing: the OU value already wins. The case that shows the block is an OU with no value of its own. Without the block, the domain value applies. With the block, and with the domain link not enforced, the domain value does not apply. If the domain link is enforced, the domain value wins even when the OU blocks inheritance.
- **Failure to discover:** block inheritance on an OU that already sets the value, and conclude that the block changed the result. Or block inheritance and expect it to defeat an enforced domain link.
- **Sketch:** three link cards and two toggles.
- **Simplified:** one setting.

### Lab 7 — Spray or burst (adjust)

- **Teaches:** a spray is many accounts; a burst is many failures of one account.
- **Reader controls:** slide the time window; set the distinct-account threshold; step the failures.
- **On screen:** failures per account, distinct accounts, and spray, burst, or neither.
- **Rules:** the fixture has eight accounts with one failure each from one source in ten minutes, and one other account with six failures. At a threshold of five distinct accounts, the eight are a spray. The six failures of one account are a burst, not a spray. A window of one minute splits the eight and the spray disappears.
- **Failure to discover:** count only total failures, or shrink the window until the spray no longer meets the threshold.
- **Sketch:** timeline, two sliders, classification.
- **Simplified:** teaching thresholds, not a quoted standard.

### Lab 8 — Who became an administrator (investigation)

- **Teaches:** the path is a sequence: create or find the account, add it to the group, then see it sign in.
- **Reader controls:** order the events; mark the creator, the member and the group; check the later logon.
- **On screen:** the path, or the missing event.
- **Rules:** the fixture path is 4720 for `helpdesk`, then 4728 adding `helpdesk` to `Domain Admins`, then 4624 and 4672 for `helpdesk`. A second fixture has the 4728 but no later 4624. The lab accepts “added, not yet seen signing in” for that fixture. A fixture with 4732 into a local Administrators group is a local admin path, not Domain Admins.
- **Failure to discover:** stop at the successful logon and miss the earlier group add, or call a local 4732 a Domain Admins change.
- **Sketch:** event cards the reader orders, and a path line.
- **Simplified:** one domain, two groups.

Eight labs. Kinds: step-through, investigation, build, adjust.

---

## 6. Exercises and checkpoint questions with answers

Hints move one step. Commands **UNTESTED**. The checks were run against each starter and each solution. See section 8.

### Python exercise A — The path to administrator

**Task.** `admin_path(events)` receives a list of dicts. Each dict has `id`, `time`, and the fields that event needs: `subject`, `member`, `group`, `account`. Return a dict with `member`, `group`, `added_by`, and `signed_in`. `signed_in` is true only if a 4624 for that member occurs after the group add. Consider only groups `Domain Admins` and `Administrators`. If several such adds exist, use the earliest. Raise `ValueError` if no such add exists. Ignore a 4728 or 4732 for any other group.

**Starter.** Return the account of the last 4624. That fails when the administrator logon is not the account that was added, and when the add has no later logon.

**Hint.** Find the group add first. The logon is evidence about that member, not a substitute for the add.

**Solution sketch.** Keep events whose id is 4728 or 4732 and whose group is one of the two admin groups. Take the earliest by time. Look for a later 4624 whose account equals that member. Return the four fields.

**Why.** A successful administrator logon does not say how the account got the group. The add event names who changed the membership.

### Python exercise B — Spray or burst

**Task.** `classify_failures(events, window_seconds, spray_accounts)` looks at events with id 4625 or 4771. It finds the densest window of `window_seconds`. Inside that window, if the number of distinct accounts is at least `spray_accounts`, return `"spray"`. Else if any one account has at least 5 failures, return `"burst"`. Else return `"ordinary"`. A window that is both a spray and a burst returns `"spray"`, because the cross-account pattern is the one a per-account lockout misses.

**Starter.** Count all failures and return `"burst"` if the total is at least 5. The spray fixture has eight failures across eight accounts and is classified as a burst, so the check fails.

**Hint.** Count distinct accounts inside one window. A total is not a spray.

**Solution sketch.** Collect failure times and accounts. For each failure as a window start, count failures and distinct accounts in the next `window_seconds`. Keep the window with the most distinct accounts, and break ties by failure count. Then apply the three rules.

**Why.** Lockout watches one account. A spray stays under that limit on each account and still shows up as many accounts.

### Thinking 1

**Task.** A pipeline selects `Id` and then filters on `TimeCreated`. Why does the filter see nothing useful?

**Answer.** `Select-Object Id` passes on objects that no longer have `TimeCreated`.

**Why.** The pipeline carries the objects the previous command emitted.

### Thinking 2

**Task.** A deny ACE sits below an allow ACE for the same read. The user matches both. What does the access check do?

**Answer.** It reads the allow first, grants read, and stops. The deny is not reached.

**Why.** The check stops when the requested rights are granted or denied. Order matters.

### Thinking 3

**Task.** A workstation log shows 4624 type 3. The reader looks on that workstation for 4768 and finds none. Does that prove Kerberos was not used?

**Answer.** No. 4768 is written on the domain controller, not on the workstation.

**Why.** The 4768 page says the event is generated only on domain controllers.

### Thinking 4

**Task.** Eight accounts each fail once from one source. One account fails six times. Which pattern does a per-account lockout miss?

**Answer.** The eight single failures. Each account stays under a lockout of five. The six failures are the pattern lockout is built for.

**Why.** Spraying spreads the failures across accounts.

### Thinking 5

**Task.** `#sec-identity` already says to guard the domain controller. What does this chapter add for a golden ticket?

**Answer.** That a forged ticket is meant to look valid, that this brief found no Microsoft page naming one event as proof, and that the signing key and the domain controller are the things to protect. After that key is compromised, Microsoft’s forest-recovery page says to reset the `krbtgt` password twice and to wait 10 hours between the resets. It does not add a forging procedure.

**Why.** The earlier chapter owns the name and the two-sentence defence. This chapter owns the log caution.

### Checkpoint

1. **What does a PowerShell pipeline pass from one command to the next?** Objects.
2. **Which cmdlet reads the Security log?** `Get-WinEvent`.
3. **Does renaming an account change its SID?** No.
4. **Where is a DACL read from?** From the first ACE, in order.
5. **Where is event 4768 written?** On a domain controller.
6. **What does event 4776 record?** An NTLM credential validation, on the computer that is authoritative for the account.
7. **In Group Policy, which link wins over block inheritance?** An enforced link.
8. **Which event says a member was added to a domain global group?** 4728.

The spray rule is not a checkpoint. Lab 7 and exercise B already test it.

---

## 7. The project

**Question.** Who logged in, and how did they become an administrator?

**Level.** Intermediate.  
**Time.** 90 minutes. Decided. Not part of the chapter total.  
**Needs.** This chapter. A Windows machine is optional. The supplied exports are enough.

### Files to ship

- A Security-log export with the twelve event IDs used in the chapter, labelled as a lab fixture.
- A user and group export.
- A short note of which audit policies the fixture assumes.
- Recorded hashes of those files.

### Loop

1. **Question.** Write the question above.
2. **Collect.** Hash the exports with `shasum -a 256`. **UNTESTED.** If a Windows lab exists, the reader may also run the taught `Get-WinEvent` filter and keep that output. The offline route uses the export.
3. **Inspect.** Separate Kerberos failures from NTLM failures. Find the spray or the burst. Find 4720, 4728 or 4732, and the later 4624 and 4672.
4. **Explain.** Say who signed in, which account was added to which admin group, who made the add, and what the logs do not prove.
5. **Report.** The question, the hashes, the timeline, and the limits.

### Expected evidence

Hashes, a timeline, and a sentence that a missing event can mean auditing was off.

### Rubric

The report names the group-add event, not only the later logon. It does not include attack commands. It stays inside the fixture.

### Stretch

Say whether any 4769 in the fixture uses encryption type `0x17`. Then say what KB5073381 changed on 14 April 2026: an updated domain controller defaults to AES-SHA1 when the account has no explicit encryption setting. An RC4 ticket after that date is a reason to check for an explicit RC4 setting, or for a domain controller that has not taken the update. Do not call one `0x17` ticket proof of Kerberoasting.

### Offline route

The whole project works from the exports. No Windows machine. No account. `Get-WinEvent` is the real tool on the optional lab, with the export as the offline route.

### iTERMiNAL

`#HEX` may show an export as bytes. Ordinary command: `shasum -a 256`. Do not claim a panel parses Windows events unless the fact sheet says so.

---

## 8. Risks, disputed points and anything you could not verify

### Checked on the research machine

| Item | What happened | Consequence |
| --- | --- | --- |
| Lab rules, Python exercises and the time table | `python3 docs/expand/research/win-ad-checks.py` reads the Lab 1 event IDs and times, the Lab 6 cases, the DCSync GUIDs and the other examples from this brief, then runs the models on those values. A previous script passed while it tested different values from the text. | The script fails if the brief’s example text and the tested values diverge. It does not test a finished lab. |

### Could not verify

| Item | What happened | Consequence |
| --- | --- | --- |
| Any Windows command | Not executed. | `Get-WinEvent` and every other Windows command stay UNTESTED. |
| Event 4728 page | The usual event URL returned 404. The group-management page and Appendix L were read instead. | Cite those two pages. Recheck the event URL on the day of writing. |
| Golden-ticket detection | No Microsoft event page said one event proves it. | Say the logs may not prove it. Do not invent a recipe. |
| Samba as a domain controller on macOS | The Samba wiki documents the role on a Unix host. No install was tried on this Mac, and no Samba page said the role is supported on macOS. | Offer Samba on a Linux host. Do not claim a macOS Samba domain controller. |
| Windows Server 2025 on an Intel Mac | The evaluation and the x64 requirement were read. Neither page says the image runs on a Mac. Apple’s Boot Camp page documents Windows 10, not Windows Server. | Do not call the evaluation a supported Mac install. |
| M4 and M5 | The Microsoft Mac page names M1, M2 and M3 only. | Do not claim the other chips. |
| Fixture bytes | Not built. | Do not invent export rows. |

### Risks

- The defender section can slide into attack steps. The handoff forbids tool commands and forging steps.
- `#sec-identity` already names two attacks. This chapter links that paragraph and adds logs and controls.
- Audit policy can be off. A missing event is not proof that nothing happened.
- A Mac reader cannot run `Get-WinEvent`. The export is the course. The command is still taught.
- The Microsoft Mac page is narrower than current hardware. Say what the page says.

### Easy to oversimplify

- “The pipeline passes text.” False. It passes objects.
- “A deny always wins.” False if an earlier allow already ended the check.
- “4768 is on the workstation.” False.
- “Five failures are a spray.” A spray is many accounts.
- “A 4672 means an attack.” SYSTEM produces 4672 often.
- “One 4769 proves Kerberoasting.” False.

---

## 9. Handoff to the coding agent

Do not choose file names, lab IDs or widget structure. Chapter ID `win-ad`, title, position, prerequisites and project time are decided.

### Decisions already made

1. Title: Windows and Active Directory.
2. Position: after `#sec-access`.
3. Needs: `#sec-identity`, `#sec-access`, `#files`.
4. Project: 90 minutes. Question: “Who logged in, and how did they become an administrator?”
5. Real tools are taught. The project has a full offline route.

### Still open

None of the identity decisions. The coding agent still recounts the finished chapter.

### Deliverables

1. **Chapter shell** in the book’s shape. Finish: goals, needs, opening, sections, mistakes, In short, Practice, command reference, See it for real, terms.
2. **PowerShell section and Lab 1.** Finish: objects, pipeline order, and the failure when `Select-Object TimeCreated` runs before the filter on `Id`. `Select-Object Id` keeps `Id`.
3. **SID, token, UAC section and Lab 2.**
4. **DACL section and Lab 3.** Finish: a deny below an allow does not win. Say that Windows tools normally put explicit denies first, and that an explicit allow can still beat an inherited deny.
5. **Kerberos and NTLM section and Lab 4.** Link `#sec-identity/kerberos`. Finish: 4768 is on the domain controller.
6. **Events section, Get-WinEvent, Lab 5.** Finish: all twelve event IDs appear, each with the machine that writes it where the page says so.
7. **Group Policy section and Lab 6.** Finish: LSDOU, enforced, block inheritance, and the case where the OU has no value of its own.
8. **Defender section and Lab 7.** Finish: the six abuses, each with logs, detection and a stop. No tool commands.
9. **Users and groups section and Lab 8.** Finish: `Get-LocalUser`, `Get-LocalGroupMember`, `Get-ADUser` and `Get-ADGroupMember`, and the path from the add to the logon.
10. **Optional home lab.** Finish: a domain needs a server. Intel path: Windows Server 2025 evaluation, 180 days, with the caveat that the Microsoft pages are not a Mac install guide. Apple silicon path: no x64 Server image; Samba on a Linux host is the documented domain-controller option, and it does not produce the Windows Security events.
11. **Python A and B, five thinking exercises, eight checkpoint questions.**
12. **Project**, 90 minutes, offline route.
13. **Time recount** to 160–180. The plan is 170.
14. **Links** to `#sec-identity`, `#sec-access`, `#files`, `#sec-detect`.

### Dependencies

- 2 before 6 and 9.
- 5 before 6.
- 6 before 8 and 9.
- 12 after 8 and 9.
- 13 last.

---

*End of brief. Windows and Active Directory only.*
