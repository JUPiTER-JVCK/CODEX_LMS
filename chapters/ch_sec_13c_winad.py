from more import *
from pathlib import Path

WINAD = Path(__file__).resolve().parents[1] / 'data' / 'win-ad'
HASHES = (WINAD / 'SHA256SUMS').read_text(encoding='utf-8')
CAPTURE_NOTE = (WINAD / 'local-events-note.txt').read_text(encoding='utf-8')
NOT_CAPTURED = (WINAD / 'not-captured.txt').read_text(encoding='utf-8')
AUDIT_NOTE = (WINAD / 'audit-note.txt').read_text(encoding='utf-8')

blocks = [
    P('[Authorisation and Sessions](#sec-access) ended with a session: a server that already knows who you are, and a cookie that carries that fact. A Windows network asks a different pair of questions. Who signed in, which token did that sign-in receive, and how did an account become an administrator? [Authentication](#sec-identity) already named Kerberos, Active Directory, a service account and the domain controller. This chapter uses those names. It does not repeat the cinema paragraph. Link [#sec-identity/kerberos](#sec-identity/kerberos) when you want the ticket idea again.'),
    P('[Authorisation and Sessions](#sec-access) is authorisation for applications: OAuth, broken access control and sessions. A Windows access token and a discretionary access-control list are a different mechanism. [Files, Folders & Permissions](#files) is the home of Unix owners and mode bits. An access-control list is the Windows contrast: a list of entries, read in order, on the object itself.'),
    P('The taught path needs no Windows machine. The captured local events, the captured user lists, and the project log are enough. The project log is constructed for this book, not exported from a real machine. Domain events 4662, 4728, 4768, 4769 and 4771 were not captured, because the capture runner was not a domain controller. Those IDs appear in the constructed log only, and that file says so.'),
    CALLOUT('note', 'What this chapter will not do',
            'No attack tool commands, no password lists, no ticket formats to forge, and no steps for copying secrets. Each abuse is named with the condition it needs, the events a defender can read, and the controls that reduce it. An optional home lab is only on a machine you are allowed to use.'),

    H2('Who signed in', 'opening'),
    ASCII('''
      badge     the access token, with the user SID and the group SIDs
      door      the DACL, read from the first entry
      notices   Group Policy, last allowed notice wins
      book      the Security log
      none of these is the directory itself
    '''),
    P('A help-desk ticket says a new name signed in to a file server and opened a share that ordinary staff cannot open. The session chapter would ask whether the cookie was stolen. Here the first question is which account signed in, and the second is whether that account was added to an admin group before the sign-in. The visitor book is the Security log. A missing line can mean the visit did not happen, or that auditing was off.'),
    P('The token is the badge. The DACL is the list on the door, read from the top. Group Policy is a stack of notices, and the last notice that is allowed to speak wins. A log is the visitor book. None of these is the directory itself. Active Directory holds the accounts. The token, the list, the policy and the log are how a Windows machine uses that directory, or how a stand-alone machine uses its own accounts.'),
    P('The captured local events come from a GitHub-hosted Windows runner. They are a filtered Security log, not a full one. The note that ships with them lists the captured IDs: 4624, 4625, 4672, 4720, 4732, 4740 and 4776. The user list names `booklab`, `runneradmin` and the built-in accounts. The Administrators list names `booklab` and `runneradmin`. Those files are real output. They do not name the member of the 4732 row, because the capture kept only `Id`, `TimeCreated`, `MachineName` and `Provider`.'),
    P('Read those four fields once, because every later export uses them. `Id` is the event number. `TimeCreated` in the capture is written as `2026-12-26 05:49:25`, without a time zone in the filtered JSON. `MachineName` is the computer that wrote the event. In the capture that name is `runnervm8z2it`. `Provider` is `Microsoft-Windows-Security-Auditing`. A constructed row in the project log keeps those four fields in the same shape, then adds documented EventData fields. The constructed file says, in the file itself, that it is constructed for this book, not exported from a real machine.'),
    P('A Security log is not a transcript of every action on the machine. An event is written when an audit policy, and sometimes a SACL, asks for it. Appendix L of the AD DS planning guide says default logging varies by version. If you open a real log and the ID you expected is absent, write that down. The absence is a finding about auditing as well as a finding about the account. The captured note says the file is not a full Security log, and that no passwords, tokens or keys are included.'),
    P('The help-desk story stays inside supplied files. You do not need to sign in to a Windows machine to follow it. You do need to keep two piles of evidence apart. The first pile is captured: local events, local users, local Administrators, and the capture note. The second pile is constructed: the project log, the teaching user list, and the audit-policy note for that log. Mixing the piles is how a constructed 4728 gets reported as if a domain controller had exported it.'),
    P('The rest of the chapter walks the badge, the door, the notices and the book, in that order. PowerShell comes first because the book is read as objects. Users and groups come late because the path to administrator needs the event IDs. The optional home lab stays optional. The project asks the opening question again, with hashes and a timeline.'),
    P('Keep a notebook with four columns: time, machine, event ID, and the field you actually read. A captured row fills the first three and leaves the fourth thin, because the capture kept four fields. A constructed row can fill the fourth, and the notebook must mark that row as constructed. The project report is that notebook, plus the hashes, plus the limits. A sentence that cannot point at a row does not go in the report.'),
    P('The chapter is intermediate because the pieces are already named elsewhere. Kerberos, authorisation and Unix permissions have homes. What is new is the Windows reading of those ideas: an object pipeline, a SID, a DACL order, a domain event on a named machine, a policy order, and a defender’s count. If a paragraph starts to reteach the cinema story or the Unix mode bits, it has left this chapter. Link the home and return to the log.'),
    P('Nothing in the labs needs the network. The page holds the teaching models and the file bytes. A download is a local save of those bytes. The copy fallback exists for a host that will not save a file. After the copy, `base64 -d` on the Mac restores the file, and `shasum -a 256` checks it. That path was the method already used for packet captures in the book. This chapter reuses it.'),
    P('When a lab asks you to check, the check is the moment the hidden rows or the winning value appear. Before that, the lab shows the controls and a short prompt. After that, the result line says what the model did. The chapter text around the lab teaches the rule. It does not print the lab’s check line in advance. Work the lab, then read on.'),

    H2('PowerShell: objects and the pipeline', 'powershell'),
    P('PowerShell passes objects, not text. An object has a type, properties and methods. `Get-Member` lists them. In a pipeline, each command receives objects and passes objects on. A later command can read a property only if an earlier command left that property on the object. Microsoft’s pages `about_Objects` and `about_Pipelines`, read on 26 December 2026, are the source of that rule.'),
    P('`Get-WinEvent` reads event logs. `-LogName Security` selects the Security log. `-FilterHashtable` filters, including by `Id`. `-MaxEvents` limits the count. The cmdlet page, read on 26 December 2026, includes a Security-log query. A Windows command in this chapter was not run on a Windows machine during writing. `Get-WinEvent` stays untested until a captured run shows it. The shape below is the documented shape, not a captured run:'),
    SH('''
    Get-WinEvent -FilterHashtable @{ LogName = 'Security'; Id = 4624 } -MaxEvents 20 |
      Select-Object TimeCreated, Id
    '''),
    P('On a Mac you use the supplied export. The command is still taught, because See it for real and an optional Windows lab use it. `Where-Object` keeps objects whose property matches a test. `Select-Object` builds a new object that holds only the properties you named.'),
    P('The pipeline lab uses four captured rows from `local-events.json`. The captured rows stay hidden until you check. Step each pipeline, then check.'),
    WIDGET('winadpipeline', id='winad-pipeline', title='Build a pipeline',
           about='Choose a pipeline of captured rows, step one stage at a time, then check. The rows stay as objects. A later stage can read only the properties the earlier stage left. The captured rows stay hidden until you check.'),
    P('If you keep `Id`, a later filter on `Id` still has something to read. If you keep only `TimeCreated`, a later filter on `Id` has nothing to read.'),
    P('Try the order that keeps `TimeCreated` and then filters on `Id`, as well as the two orders that keep `Id` available. The lab reports what the objects still hold after each stage.'),
    RUN('''
    rows = [
        {"Id": 4624, "TimeCreated": "2026-12-26 05:49:00"},
        {"Id": 4625, "TimeCreated": "2026-12-26 05:49:12"},
        {"Id": 4624, "TimeCreated": "2026-12-26 05:49:22"},
        {"Id": 4740, "TimeCreated": "2026-12-26 05:49:12"},
    ]

    def where_id(objects):
        if any("Id" not in row for row in objects):
            raise KeyError("Id")
        return [row for row in objects if row["Id"] == 4624]

    kept = [{"TimeCreated": row["TimeCreated"]} for row in where_id(rows)]
    print(kept)
    try:
        where_id([{"TimeCreated": row["TimeCreated"]} for row in rows])
    except KeyError as err:
        print("missing", err)
    ''', out='''
    [{'TimeCreated': '2026-12-26 05:49:00'}, {'TimeCreated': '2026-12-26 05:49:22'}]
    missing 'Id'
    '''),
    P('The printed times are the captured times of the two 4624 rows used by the lab. The `KeyError` is the Python stand-in for a filter that no longer has `Id`. It is not PowerShell output.'),
    P('A pipeline is a left-to-right reading of objects. The command on the left of `|` runs, and the objects it emits become the input of the command on the right. Nothing in that hand-off converts the objects to the text you would see if you printed them. `Format-Table` and `Out-String` are display commands. They are useful at the end of a pipeline, when a person needs a picture. They are a poor start to a pipeline, because the next command then receives formatted text, or objects that no longer carry the original properties. This chapter keeps display at the end, and keeps `Where-Object` and `Select-Object` in the middle.'),
    P('`Where-Object` does not change the properties of an object. It keeps the object or drops it. After `Where-Object { $_.Id -eq 4624 }`, a kept object still has `Id` and `TimeCreated`, and it still has every other property the row arrived with. The lab rows have four properties, because that is what the capture kept. A fuller event object would still keep its other properties through a `Where-Object` stage. The teaching point is the same: the filter reads a property, and it does not rebuild the object.'),
    P('`Select-Object` does rebuild the object. `Select-Object TimeCreated` emits objects whose only named property is `TimeCreated`. `Select-Object TimeCreated, Id` emits objects that hold both. The order of the names in `Select-Object` is the order of the properties on the new object. It is not a filter. A later `Where-Object` can still read `Id` after `Select-Object Id`. A later `Where-Object` cannot read `Id` after `Select-Object TimeCreated`. The lab asks you to step those orders and to read what the objects still hold.'),
    P('`Get-Member` is the command that lists the type, the properties and the methods of the objects currently in hand. If a pipeline surprises you, pipe the objects at that stage to `Get-Member` and read the property names. A property that is not listed cannot be filtered. This chapter did not run `Get-Member` on a Windows machine. The name is taught because the object model is the reason the lab exists.'),
    P('`-FilterHashtable` is the efficient way to ask `Get-WinEvent` for a subset. The hash table can name `LogName`, `Id`, `StartTime` and `EndTime`. Filtering in the cmdlet is not the same as piping every Security event into `Where-Object`. On a busy log the first form asks the log for the rows. The second form reads more than you need. On the Mac you have only the export, so the lab’s ID ticks and time window are the offline form of the same selection. See it for real returns to the cmdlet, still marked untested.'),
    P('The captured local file is ordered with later times first, as a newest-first export often is. The lab reorders four of those rows into the teaching order 4624, 4625, 4624, 4740. The times on those rows stay the captured times. A filter on `Id` does not care about that teaching order except that the first and third objects in the lab are the two 4624 rows. After a successful filter and a `Select-Object TimeCreated`, the objects that remain hold those two captured times and no `Id`.'),
    P('PowerShell comparison is usually case-insensitive for strings, and event IDs are numbers. The lab compares `Id` with the number 4624. A filter written against the text `"4624"` can still match in PowerShell, and it is a weaker habit, because the property is a number in the export. The Python exercise later uses numbers for the same reason. Keep the type the export uses.'),
    P('Errors in a pipeline can be terminating or not. A missing property in a strict filter is the failure the lab reports. In a real shell the message depends on the version and on whether you asked for strict mode. This chapter does not quote a PowerShell error string, because that command was not run. The lab sentence is the lab’s own report: the property is gone.'),
    P('Objects also have methods. A method is an action the object can perform. `Get-Member -MemberType Method` lists methods. This chapter uses properties more than methods, because the Security-log reading is a reading of fields: `Id`, `TimeCreated`, `MachineName`. A method call is still part of the object model. If a command returns a string, that string is an object of type string, with its own properties. The pipeline still passes objects. The type changed. The next command must be a command that accepts that type.'),
    P('The Security log is one log among several. System, Application and the PowerShell logs are others. `Get-WinEvent -ListLog *` lists log names. This chapter stays on Security, because the twelve IDs live there, except the KDCSVC events 201 to 209, which the KB places in the System log. A defender who looks only at Security will miss those System events. A reader of this chapter should know that the RC4 audit events named by KB5073381 are System-log events, and should not look for them as Security IDs.'),
    P('`-MaxEvents` is a cap, not a filter. It returns the newest matching events, up to the number you named, unless you also set a time range. A cap of 20 on a busy domain controller can hide an older 4728 that the investigation needs. The export in this chapter is already small. On a live log, set the time window first, then the ID, and only then a cap if the result is still large. The filter lab’s time window is the offline form of that habit.'),
    P('Exporting events to JSON is a separate step from reading them. `Get-WinEvent` emits objects. A later command can select properties and convert them. The capture workflow did that filtering and wrote `local-events.json`. You are reading the result, not repeating the capture. The note says the file is filtered. Treat every missing field as not exported, not as absent from the original event.'),
    P('Practise the reading on paper as well as in the lab. Take one captured row and write the four fields. Then take one constructed 4768 and write the machine name and the account. If the machine is not the domain controller, the constructed row would contradict the Microsoft page, and you should stop. In the shipped log the constructed 4768 rows are on `BOOK-DC`. That check is part of reading the fixture, not a lab answer.'),

    H2('SIDs, tokens and UAC', 'tokens'),
    P('A security identifier, or SID, identifies an account or a group. A domain SID is the domain SID plus a relative identifier. SIDs are not reused. Microsoft’s security-identifiers page, read on 26 December 2026, is the source. Renaming an account changes the name people type. It does not change the SID. The token still carries the SID, so a rename is not a new account.'),
    P('An access token holds the user SID and the group SIDs of the signed-in session. An access check compares those SIDs with the entries on the object. User Account Control, or UAC, changes which token the desktop uses. Microsoft’s UAC page, read on 26 December 2026, says an administrator sign-in creates a standard token and an administrator token. The desktop uses the standard token until elevation. Elevation is a separate step. Reading the desktop token as the full administrator token is a misreading of UAC.'),
    P('The token lab uses a teaching SID, `S-1-5-21-1-2-3-1104`. That SID is a fixture for the lab. It is not a SID from the capture runner. The captured user list has names and an Enabled flag, and it does not include SIDs.'),
    WIDGET('winadtoken', id='winad-token', title='Token after a rename',
           about='Rename the account, step the sign-in, and open the token. Elevation is a separate button. The lab is a simplified model of a SID and two groups.'),
    P('Rename the account, then open the token before and after elevation. The name on the card can change. Look at the SID and at whether the token is filtered.'),
    P('A SID is written as a string that starts with `S-1-`. The next numbers name the revision, the identifier authority, and then the sub-authorities. For a domain account the last sub-authority is the relative identifier, or RID. Well-known SIDs are shorter. `S-1-5-18` is Local System. `S-1-5-32-544` is the built-in Administrators group. `S-1-5-32-545` is the built-in Users group. The lab’s teaching SID `S-1-5-21-1-2-3-1104` uses the domain form with small teaching numbers. It is not a SID from the capture runner, and the capture did not export SIDs.'),
    P('Because SIDs are not reused, a deleted account’s SID does not become a new account’s SID. A log that recorded the old SID still names the old account, even if a new account was later given the same display name. That is why an investigation copies the SID from the event, not only the name. The constructed project log includes SIDs for that reason. The captured local events do not, so a report that uses only the capture cannot name a SID from those rows.'),
    P('The token is built at sign-in. It holds the user SID, the SIDs of the groups the account belonged to at that moment, and other facts the access check needs, including privileges. Adding the account to a group after the sign-in does not rewrite a token that already exists. The new membership appears at a later sign-in, when a new token is built. That is one reason the path to administrator looks at the group add and then at a later 4624, not at a logon that happened before the add.'),
    P('Group SIDs in a token can be enabled, disabled, or marked deny-only. An access check ignores a group SID that is not enabled. UAC uses that machinery. The filtered administrator token still lists the Administrators SID, and that SID is deny-only until elevation. Deny-only means the SID can still match a deny ACE, and it does not match an allow ACE. The desktop therefore runs with the rights of a standard user, plus the denies that apply to Administrators. Elevation builds the full token, in which the Administrators SID is enabled.'),
    P('The lab simplifies that picture to two labels: filtered token, and full administrator token. It does not draw deny-only SIDs. The sentence to keep is the one the UAC page supports: the desktop uses the standard token until elevation. Opening the token before elevation and reading “administrator” as “full administrator token” skips that sentence.'),
    P('A rename is a change to the account’s name attributes. The SID stays. Scripts, ACEs and log rows that stored the SID still match. Scripts that stored only the old name do not. After the lab rename, the account card shows the new name and the same SID. If you expected a new SID, you were reading the name as the identity. Windows reads the SID.'),
    P('Local accounts and domain accounts both have SIDs. A local SID is unique to that computer’s account database. A domain SID is unique in the domain. The same RID on two computers is not the same account. The capture machine name `runnervm8z2it` is the local authority for `booklab`. The constructed domain `BOOKLAB` is a different authority. Do not join those two piles by name alone.'),
    P('Privileges are not the same thing as group membership, though membership often brings privileges with it. Event 4672 lists sensitive privileges assigned to a new logon. The privileges named on the Microsoft page include `SeDebugPrivilege`, `SeBackupPrivilege` and `SeTcbPrivilege`. SYSTEM logons produce many 4672 events. A 4672 for a newly added help-desk account is interesting because of who the subject is, not because 4672 exists.'),
    P('The access check uses the token of the thread that asks for access. If that thread is impersonating another user, the check uses the impersonation token. Most of the reading in this chapter is the ordinary case: the process runs as the signed-in user, and the primary token is the badge. Impersonation appears in the privilege list as `SeImpersonatePrivilege`. Seeing that privilege on a service account can be ordinary. Seeing it on an account that should not impersonate is a reason to look further. This chapter does not teach impersonation attacks.'),
    P('A logon ID, written in events as a hexadecimal value such as `0x8c01`, ties a 4624 to a later 4672 and to other events of the same session. When the field is present, use it. When the capture omitted it, do not invent one. The constructed log includes logon IDs so that the project can join `helpdesk`’s 4624 and 4672. Those values are teaching values.'),
    P('Enabled and disabled accounts still have SIDs. A disabled account should not sign in. A 4624 for a disabled account is a finding. The captured user list marks three accounts disabled. The capture events do not name accounts, so this chapter cannot say from the capture alone whether those disabled accounts signed in. The constructed user list marks its teaching accounts enabled. Read the file you are using.'),
    P('UAC prompts are a user-interface moment. The security fact behind the prompt is the token split. A standard user who is asked for administrator credentials is a different path: another account’s token is used. The lab models the administrator who signs in and has not elevated. It does not model the credential prompt. If you remember only one UAC sentence, remember that the administrator desktop token is filtered until elevation.'),

    H2('Access-control lists and their order', 'dacl'),
    P('If an object has no DACL, the system grants access. If it has a DACL, the system reads the access-control entries, or ACEs, in order. A matching deny of a requested right stops the check and denies access. Allows accumulate until every requested right is granted. If the list ends with a right still not granted, access is denied. Microsoft’s page How AccessCheck Works, read on 26 December 2026, is the source. An empty DACL denies everyone, which the ACL overview states separately.'),
    P('Order matters. A deny that sits after an allow may never be read, because an earlier allow can grant the requested right and end the check. “A deny always wins” is false when an earlier allow already ended the check. Windows defines a preferred ACE order so that a deny actually denies. Explicit ACEs come before inherited ACEs. Inside the explicit group, deny ACEs come before allow ACEs. Inherited ACEs follow the order of inheritance, and at each level deny comes before allow. The page Order of ACEs in a DACL, read on 26 December 2026, is the source.'),
    P('The access check still reads the list in the order the ACEs are stored. An explicit allow that sits before an inherited deny can grant the right and end the check, so the inherited deny is never read. The preferred order is what Windows tools normally write. A list that is not in that order can give a different result. The lab uses one right, read.'),
    WIDGET('winaddacl', id='winad-dacl', title='Step the DACL',
           about='Choose an ACE order, step the check, and move the deny. The lab reads one right, read, and stops when that right is granted or denied.'),
    P('Step the case where the allow sits above the deny, the case where the deny sits above the allow, and the case where an explicit allow sits above an inherited deny. Then say, from the steps you saw, which entry the check actually reached.'),
    P('An ACE names a trustee, an effect, and a set of rights. The trustee is a SID. The effect is allow or deny. The rights are the operations the ACE speaks about, such as read or write. The lab uses one right, read, so that the order is visible. A real DACL often has several rights in one ACE, and the check tracks which requested rights are still outstanding. The stopping rules stay the same: a matching deny of any requested right ends the check with a denial; allows accumulate until every requested right has been granted.'),
    P('The token supplies the SIDs that the check compares. The user SID is one. Each enabled group SID is another. A deny that names a group the user belongs to is a matching deny if that group SID is present for the check. A deny-only SID, as in a filtered administrator token, can still match a deny. That is why a deny ACE can still apply on a desktop that is not elevated. The lab does not model deny-only SIDs. It does model the order of the ACEs.'),
    P('If the object has no DACL, the check grants access. That is different from an empty DACL. An empty DACL is present and grants nobody. A missing DACL is the case where the system grants access. When you read a permission dialog, you are usually looking at a DACL that exists. The distinction matters when a tool reports that no list is present. This chapter’s lab always has a list.'),
    P('Inheritance copies ACEs from a parent object to a child. An inherited ACE is marked as inherited. An explicit ACE was written on this object. The preferred order puts every explicit ACE before every inherited ACE. Inside each of those groups, denies come before allows. Windows tools normally write that order, so that a deny is read before a later allow can end the check. A list that is not in the preferred order is still checked in the order it is stored. The check does not sort the list first.'),
    P('That last sentence is the one the lab is for. If an explicit allow for the user sits before an inherited deny for the same read, the check reads the allow first. The right is granted. The inherited deny is not reached. “Inherited denies always beat explicit allows” is therefore false for a list stored in that order. The preferred order would have placed the inherited deny after the explicit ACEs, and inside the inherited group it would have placed deny before allow. The lab’s third case is the list that is not in that preferred order.'),
    P('Moving an ACE changes the result only when the move changes which matching ACE is read first. Moving a deny from below an allow to above it changes the result for a user who matches both. Moving an ACE that does not match the user changes nothing for that user. The lab’s Move deny up button is there so that you can change the order and step the check again, rather than trusting a slogan about denies.'),
    P('Unix mode bits, from the Files chapter, answer a smaller question: owner, group, other, and three bits each. A Windows DACL can name many trustees, can allow and deny, and can inherit. The contrast is one sentence, because Files owns the Unix model. The new skill is the ordered read. After you can step three ACEs, a longer list is the same algorithm with more steps.'),
    P('Ownership is a separate fact. The owner of an object can usually change the DACL, even when the DACL does not grant the owner ordinary access. This chapter does not teach ownership changes. It teaches the check that uses the DACL as it stands. When a log says access was denied, the next question is which ACE the check would have read, not only who the owner is.'),
    P('A SACL is the other list on the object. It says which access attempts are written to the Security log. The DACL decides allow or deny. The SACL decides whether an event is written. Event 4662 is the directory case: the page says the event is generated only if the SACL asks for it. A missing 4662 can mean the operation did not happen, or that the SACL did not ask. The audit note for the constructed log says that fixture assumes a SACL on the domain object. A real domain needs its own SACL reading.'),
    P('Trustees in ACEs are SIDs, even when a dialog shows names. If a name cannot be resolved, the SID remains. That is the same rule as the event fields. When you compare a token with a DACL, compare SIDs. The lab uses names, `Everyone` and `alex`, because the model has two trustees and one right. The real check uses SIDs from the token.'),
    P('Deny ACEs are not a substitute for leaving a right ungranted. If no ACE grants a right, the check ends in an implicit deny. An explicit deny is useful when a broader allow would otherwise grant the right, and you need to exclude one trustee. For that exclusion to work, the deny must be read before the allow ends the check. That is the whole of the order lesson. The preferred order exists so that the exclusion is read in time.'),
    P('Write the check as a short trace: ACE 1, match or skip, allow or deny, stop or continue. The lab’s Step button is that trace. After you have stepped the three cases, you can read a longer list the same way. Do not start from the slogan. Start from the first ACE.'),

    H2('Kerberos in a domain, and NTLM', 'kerberos'),
    P('Link [#sec-identity/kerberos](#sec-identity/kerberos) for the ticket idea. This section adds the domain events and the machine that writes each one. A domain logon that can use Kerberos asks the domain controller for a ticket-granting ticket, then for a service ticket, then presents that service ticket to the computer that holds the resource.'),
    P('Event 4768 is written when the Key Distribution Center issues a ticket-granting ticket. The Microsoft page, read on 26 December 2026, says the event is generated only on domain controllers. A failure has a result code other than `0x0`. Failures with result codes `0x10` and `0x18` are not written as 4768; 4771 is written instead. Windows Server 2016 and later show an updated 4768 after the 14 January 2025 update. The fields can differ by update. The project log states that it uses the updated shape, and it omits ticket bytes.'),
    P('Event 4769 is written when a domain controller receives a service-ticket request. The page, read on 26 December 2026, says this event is generated only on domain controllers. Ticket encryption type `0x17` is RC4-HMAC. The monitoring note on that page says that, starting with Windows Vista and Windows Server 2008, a type other than `0x11` and `0x12` should be monitored, because those two are the AES types. Failure code `0x20` means an expired service ticket and is usually informational.'),
    P('KB5073381, read on 26 December 2026, was first published on 13 January 2026. Windows updates on and after 14 April 2026 change the default `DefaultDomainSupportedEncTypes` to AES-SHA1 only (`0x18`) when that value is not set explicitly, for accounts that have no explicit `msDS-SupportedEncryptionTypes`. An administrator can still allow RC4 explicitly on a service account. If RC4 must stay after April 2026, the page says to enable it in `msDS-SupportedEncryptionTypes` on the services that need it. Audit events KDCSVC 201 to 209 are written to the System log on Windows Server 2012 and later domain controllers. Event 205 is written when `DefaultDomainSupportedEncTypes` is defined to include anything except AES-SHA1. This chapter uses the April 2026 default. It still teaches `0x17` on event 4769, because an explicit RC4 setting can still produce that type. One `0x17` ticket is not proof of Kerberoasting.'),
    P('Event 4771 is Kerberos pre-authentication failed. The page, read on 26 December 2026, says it is written only on domain controllers, and that it is not written if the account has “Do not require Kerberos preauthentication”.'),
    P('NTLM is a challenge-and-response protocol. The client proves it holds the password material, the server sends a challenge, the client returns a response, and the computer that is authoritative for the account checks it. The password is not sent. Negotiate prefers Kerberos and falls back to NTLM. A stand-alone logon uses NTLM. Microsoft’s NTLM page, read on 26 December 2026, is the source. Event 4776 is written when credentials are validated with NTLM, on the computer that is authoritative for those credentials. For a domain account, that is a domain controller. For a local account, that is the local computer. The event shows the source workstation, not the destination server. The captured local events include six 4776 rows from the runner, which is authoritative for its local accounts.'),
    P('Event 4624 is a logon session created on the computer that was accessed. Event 4625 is a failed logon on the computer where the attempt was made. Logon type 2 is interactive, 3 is network, and 10 is Remote Desktop. Those pages were read on 26 December 2026. A workstation 4624 does not, by itself, say which protocol the domain controller used.'),
    WIDGET('winadlogon', id='winad-logon', title='Kerberos or NTLM',
           about='Choose a domain logon or a local logon, and whether Kerberos is available. Answer where 4768 is written, then open the event list. Domain rows in the list come from the log that is constructed for this book, not exported from a real machine.'),
    P('Look on the workstation and on the domain controller separately. A local logon and a domain logon do not write the same set of events.'),
    P('Kerberos in a domain has three parties: the client, the domain controller that issues tickets, and the service that accepts a service ticket. The client asks for a ticket-granting ticket once. Event 4768 is that request, written on the domain controller. The client then asks for a service ticket for the service it wants. Event 4769 is that request, again written on the domain controller. The service computer that accepts the ticket writes 4624 when the logon session is created there. If you have only the service computer’s log, you can see the 4624. You cannot see the 4768, because that event is not written on the service computer.'),
    P('A failed ticket-granting ticket request is not always a 4768. The 4768 page says failures with result codes `0x10` and `0x18` are written as 4771 instead. `0x18` is a wrong password in the usual mapping of Kerberos failure codes. A spray that uses Kerberos therefore often leaves 4771 rows on the domain controller, not 4768 failure rows. A spray that uses NTLM leaves 4776 rows on the authoritative computer, and 4625 rows where the attempt was made. The project log uses 4771 for the teaching spray, and 4625 with 4776 for the teaching burst.'),
    P('NTLM does not issue a ticket. The client and the server exchange a challenge and a response. The computer that is authoritative for the account checks the response. For a local account, that computer is the local machine, which is why the capture runner wrote 4776 for its own local failures. For a domain account, the authoritative computer is a domain controller, even when the user is sitting at a workstation and reaching a file server. The 4776 row names the source workstation. It does not name the destination server. If you need the destination, you look for 4624 on that destination.'),
    P('Negotiate is the package that chooses. It prefers Kerberos. It falls back to NTLM when Kerberos cannot be used, or when the caller did not give enough information for Kerberos. A 4624 whose authentication package is Negotiate does not, by itself, prove which protocol won. The package name on a 4624 can be Negotiate, Kerberos or NTLM. The constructed log uses Kerberos on the helpdesk file-server logon and NTLM on the clerk’s NTLM logon, so that the two paths can be told apart. Those package names are documented field values. They are not captured rows.'),
    P('Logon type is a separate field. Type 2 is interactive, at the machine itself. Type 3 is network. Type 10 is Remote Desktop. A type 3 logon can be Kerberos or NTLM. The type tells you how the session was created. It does not replace the event that names the protocol. A workstation 4624 type 3 with no 4768 on that workstation is the ordinary shape of a network logon. The missing 4768 is expected on that machine.'),
    P('The updated 4768 and 4769 shapes, after the 14 January 2025 update, add encryption fields that the older shape did not show in the same way. The project log uses the updated shape and records that choice in the file. It omits ticket bytes and ticket hashes. A reader does not need those bytes to see which account asked, which service was named, and which encryption type was issued. Ticket bytes are also the wrong thing to copy into a textbook exercise.'),
    P('A local logon of a local account does not ask a domain controller for a ticket. The lab’s local choice therefore shows no 4768. A domain logon with Kerberos unavailable shows 4776 on the domain controller and 4624 on the target, and it does not show 4768. Those are lab rules, matching the pages: 4768 is only on domain controllers, and only when a ticket-granting ticket is requested.'),
    P('Time order matters when you join the three machines. The 4768 is first, the 4769 is next, and the 4624 on the target follows. Clocks can differ by a little. The constructed log uses one-second steps so that the order is readable. A real investigation allows for clock skew and for events that were not audited. The lab shows one successful logon and no trusts, which is the simplified model named on the lab.'),
    P('A domain controller is not only a Kerberos issuer. It holds a copy of the directory, and it is the authoritative computer for domain-account NTLM checks. That is why 4776 for a domain account is written there, and why 4768 and 4769 are written there. A member server holds resources and writes 4624 for sessions created on itself. A workstation does the same for its own sessions. The machine name on the event is the first sort key. The ID is the second.'),
    P('Service accounts appear in 4769 as the service name, not as the user who requested the ticket. The user is `TargetUserName`. The service is `ServiceName`. A burst of 4769 rows for many service names, from one user, is the pattern the defender section asks you to investigate. One 4769 for `cifs/FILE1` after a 4768 is an ordinary file-server visit in the constructed log. Read both fields before you call a row unusual.'),
    P('Pre-authentication is the step that fails in 4771. The account proves knowledge of the password material before the domain controller issues the ticket-granting ticket. If the account is marked not to require pre-authentication, 4771 is not written for that account. A missing 4771 is therefore not proof that no failure occurred. The page states that exception. The constructed spray assumes pre-authentication was required, and the audit note says the fixture assumes Kerberos authentication auditing.'),
    P('The chapter does not draw Microsoft’s ticket diagrams. The ASCII sketch in the opening is original. The sequence to remember is request on the domain controller, service ticket on the domain controller, session on the target. If a report puts 4768 on the file server, the report has the wrong machine.'),

    H2('Security events and Get-WinEvent', 'events'),
    P('Twelve event IDs are the reading list of this chapter. Each one is named with the machine that writes it, where the Microsoft page says so. A missing event can mean auditing was off. Appendix L of the AD DS planning guide says default logging varies by version.'),
    TABLE(['ID', 'What the page says', 'Where it is written'], [
        ['4624', 'A logon session was created', 'The computer that was accessed'],
        ['4625', 'A logon failed', 'The computer where the attempt was made'],
        ['4662', 'An operation was performed on a directory object, if the SACL asks', 'A domain controller'],
        ['4672', 'Special privileges were assigned to a new logon', 'The computer of that logon. SYSTEM logons produce many of these'],
        ['4720', 'A user account was created. The event names the creator and the new SID', 'Domain controllers, member servers and workstations'],
        ['4728', 'A member was added to a security-enabled global group', 'Domain groups only. The dedicated event URL returned 404 on 26 December 2026'],
        ['4732', 'A member was added to a security-enabled local group', 'Domain controllers, member servers and workstations'],
        ['4740', 'A user account was locked out. The caller computer name is recorded', 'Domain controllers, member servers and workstations'],
        ['4768', 'A ticket-granting ticket was requested', 'Only on domain controllers'],
        ['4769', 'A service ticket was requested', 'Only on domain controllers'],
        ['4771', 'Kerberos pre-authentication failed', 'Only on domain controllers'],
        ['4776', 'Credentials were validated with NTLM', 'The computer authoritative for the account'],
    ]),
    P('The dedicated 4728 page returned 404 on 26 December 2026. Microsoft’s Audit Security Group Management page, read that day, says 4728 is the same event as 4732, for a global security group, and that it is generated only for domain groups. Appendix L lists 4728 as “A member was added to a security-enabled global group,” with low potential criticality on its own. Environments differ. One add is investigated when the group is an admin group.'),
    P('The captured local file holds 4624, 4625, 4672, 4720, 4732, 4740 and 4776. It does not hold 4662, 4728, 4768, 4769 or 4771. Those five IDs were not captured. The project log, constructed for this book, not exported from a real machine, includes all twelve IDs so that a reader can practise the domain path offline. The format of `Id`, `TimeCreated`, `MachineName` and `Provider` follows the captured local events.'),
    P('The path from a new account to an administrator is a sequence. 4720 if the account is new. 4728 if the group is a domain global group such as Domain Admins. 4732 if the group is a local group such as Administrators. The subject is who made the change. A later 4624 and 4672 show that account signing in with special privileges. A successful administrator logon does not say how the account got the group. Stopping at the logon misses the earlier add.'),
    WIDGET('winadfilter', id='winad-filter', title='Filter the export',
           about='Choose event IDs and a time window, then check. Matching rows stay hidden until you check. The rows come from the log that is constructed for this book, not exported from a real machine. 4728 was not captured on the Windows runner.'),
    P('Filter for the failures, then try a narrower filter and see which other IDs leave the view. A filter that hides the group-add event can make the later logon look unexplained.'),
    P('Each ID answers a different question. 4624 answers that a session was created, and it names the account, the logon type and the authentication package when those fields were exported. The capture kept only the four common fields, so a captured 4624 in this chapter tells you that a successful logon was written, on which machine, and when. It does not tell you which account. The constructed log adds `TargetUserName`, `LogonType` and `AuthenticationPackageName`, so the project can ask who signed in. Say which file you used.'),
    P('4625 answers that a logon failed, on the computer where the attempt was made. The documented fields include status and sub-status. `0xC000006A` is a bad password. `0xC0000234` is a locked account. The capture’s 4625 rows do not include those codes. The constructed burst uses `0xc000006a` and authentication package NTLM, with matching 4776 rows on the teaching domain controller. A failure count without the account name cannot separate a spray from a burst. That is why the spray lab uses the constructed log, whose rows name the account.'),
    P('4662 is an operation on a directory object, and only if the SACL on that object asks for the audit. The page says the event is generated on a domain controller. The constructed row names the domain object and the two replication-rights GUIDs used later in the defender section. 4662 was not captured. A project report that mentions 4662 must say that the row is constructed.'),
    P('4672 answers that a new logon received special privileges. The subject is the account that received them. Correlate 4672 with 4624 by the logon ID when that field is present. The capture has 4672 rows and no logon IDs. The constructed log gives `helpdesk` a 4624 and a 4672 with the same logon ID `0x8c01`, after the group add. SYSTEM’s 4672 at the start of that file is the ordinary noise the page warns about.'),
    P('4720 answers that a user account was created. The subject is the creator. The new account’s SID is on the event. The capture has one 4720 and does not name the creator or the new account. The constructed log has 4720 for `helpdesk` and for `nia`, both created by `admin.lab`. 4728 answers that a member was added to a domain global group. It was not captured. The constructed log has 4728 for `helpdesk` into Domain Admins, and a later 4728 for `nia` into Domain Admins with no later 4624 for `nia`.'),
    P('4732 answers that a member was added to a local group. The capture has one 4732. The constructed log has 4732 on `WS-HELP`, adding a member to Administrators. For a local group the member name field is often `-`, and the member SID identifies the account. The constructed row follows that documented habit. 4740 answers that an account was locked out. The capture has one 4740. The constructed log has 4740 for `kim` after six failures. The documented caller computer name is not in the Microsoft XML sample on the event page, so the constructed 4740 does not invent that field.'),
    P('4768, 4769 and 4771 were not captured. In the constructed log they appear only on `BOOK-DC`. 4776 appears in the capture, on the runner, for local accounts. In the constructed log it appears on `BOOK-DC` for domain accounts. The machine name is part of the reading. An ID without a machine name is only half of the event.'),
    P('The filter lab uses the constructed log because the brief’s fixture needs 4728, and 4728 was not captured. The lab says so. Rows stay hidden until you check. Choose the IDs and the time window, then check. If a group-add row leaves the view, widen the ID list and check again.'),
    P('A useful investigation filter is rarely one ID. Start with the ID that matches the question, then add the IDs that explain it. For a failed sign-in, start with 4625 and 4771, then look for 4740. For a new administrator, start with 4720, 4728 and 4732, then look for 4624 and 4672. For a domain logon, start with 4768 and 4769 on the domain controller, then 4624 on the target. The twelve IDs are a set. A single ID is a starting point.'),
    P('Time windows hide as effectively as ID filters. A window that covers the failures and misses the earlier 4728 will show a privileged logon with no add. The constructed log places the `helpdesk` add at 08:11 and the later logon at 08:40. A window that starts at 08:30 misses the add. Write the window in the report. “No 4728 in the log” and “no 4728 in this window” are different sentences.'),
    P('The captured rows can still be filtered by ID and time, even without account names. You can say how many 4625 rows the capture holds, and when the 4740 was written. You cannot say, from the capture alone, which account failed. The project uses both files and asks you to say which limit belongs to which file.'),
    P('`Select-Object` after `Get-WinEvent` is the pipeline from the first lab, applied to real event objects. Select the properties the report needs. If you select only `TimeCreated`, you cannot then group by `Id`. The first lab’s failure is the same failure here, on a longer object.'),
    P('`Get-WinEvent` is the real tool for this selection on a Windows machine. The untested shape for failures is:'),
    SH('''
    Get-WinEvent -FilterHashtable @{ LogName = 'Security'; Id = 4625 } -MaxEvents 20 |
      Select-Object TimeCreated, Id, MachineName
    '''),

    H2('Group Policy', 'policy'),
    P('Group Policy is processed in this order: local GPO, then site, then domain, then organisational units, parent before child. A later policy can override an earlier one. The closest container overrides a higher one, unless the higher link is enforced or the lower container blocks inheritance. An enforced link wins over block inheritance. A container can have more than one link; the lowest link order has precedence. Computer policy applies at startup. User policy applies at sign-in. Microsoft’s Group Policy processing page, read on 26 December 2026, is the source. LSDOU is the short name for local, site, domain, OU.'),
    P('The lab uses one setting. Local and site stay unset, so the contest is between the domain and the OU. Apply each case, then check. The winning value stays hidden until you check.'),
    WIDGET('winadpolicy', id='winad-policy', title='Which policy wins',
           about='Set whether the OU has its own value, mark the domain link enforced, block inheritance on the OU, then apply and check. The lab uses one setting. The winning value stays hidden until you check.'),
    P('If the OU sets its own value, that value wins when the domain link is not enforced. Blocking inheritance on an OU that already sets the value changes nothing, because the OU value already wins. The case that shows the block is an OU with no value of its own. Without the block, the domain value applies. With the block, and with the domain link not enforced, the domain value does not apply. If the domain link is enforced, the domain value wins even when the OU blocks inheritance.'),
    P('Try an OU that already sets the value, and an OU that sets no value. Then enforce the domain link and apply again.'),
    P('A Group Policy Object, or GPO, is a named collection of settings. A link attaches a GPO to a site, a domain or an OU. The local GPO lives on the computer. Processing starts with the local GPO, then the site, then the domain, then each OU from the parent down to the OU that holds the computer or the user. A later setting overrides an earlier setting for the same policy, unless a rule below stops that override.'),
    P('Enforced means the link is marked so that a lower container cannot override it by blocking inheritance, and so that a lower setting does not replace it. Block inheritance means the container asks not to receive settings from above. Enforced wins over block inheritance. If the domain link is enforced, the domain value applies even when the OU blocks inheritance. If the domain link is not enforced, and the OU blocks inheritance, and the OU sets no value of its own, the domain value does not apply.'),
    P('The lab leaves local and site unset, so you can see the domain and the OU without extra cards. That is a simplification. A real computer can have a local value, a site value, a domain value and several OU values. The order still starts at local and ends at the closest OU. Computer settings apply at startup. User settings apply at sign-in. A user who is in one OU and a computer that is in another OU can receive different user and computer settings. The lab does not model that split. It models one setting and the two rules that surprise people: block inheritance on an OU that already set the value, and block inheritance against an enforced domain link.'),
    P('Link order matters when one container has more than one GPO linked. The lowest link order has precedence. The lab has one domain value, so link order does not appear. If two domain GPOs set the same policy to different values, the link order decides which domain value is the domain’s value before the OU is considered. Read link order on the container you are studying. Do not assume the last GPO you opened is the one that won.'),
    P('Group Policy is not the Security log. A policy can change who may sign in, which audit categories are on, and which rights an account holds. The log then records the events those settings allow. If audit policy was never applied, the events section’s IDs may be missing even though the sign-in happened. When you read a constructed log, the audit note says which policies the fixture assumes. When you read a real log, you need the policy that was actually applied, or you say that you do not know.'),
    P('Security filtering and WMI filtering can stop a linked GPO from applying to a particular user or computer. The lab does not model those filters. If a setting did not apply, the processing order is the first check, and filtering is the next. This chapter stays with LSDOU, enforced links and blocked inheritance, which is the reading the plan asks for.'),
    P('Write the winning value and the link that supplied it. “The OU won” is incomplete if you do not say whether the OU set a value, whether inheritance was blocked, and whether the domain link was enforced. The lab’s check prints those facts after you apply. Before you apply, the lab does not print the winner.'),

    H2('Six abuses, read by a defender', 'defender'),
    P('This section names each abuse, the condition it needs, the events a defender can read, and the controls that reduce it. It does not give tool commands, password lists, ticket formats, or steps for copying secrets. [#sec-identity](#sec-identity) already names Kerberoasting and the golden ticket in two sentences. This section links those sentences and adds the logs and the controls. [#sec-detect](#sec-detect) already teaches that one failure is noise and a burst is not, and it teaches thresholds and false alarms. This section uses that habit on Windows events. It does not repeat the SIEM lesson.'),
    P('**Password spraying.** The abuse tries one common password against many accounts, so that no single account reaches the lockout threshold. What it leaves: many 4625 or 4771 events, often from one source, spread across accounts, inside a short window. A lockout, 4740, may appear for an account that was tried too often. Detection: count distinct accounts with a failure from one source, not only failures of one account. Stop: ban common passwords, require a second factor, and set lockout so that a spray still trips a cross-account rule. The captured local events have six 4625 rows and one 4740, and those captured rows do not name the account. The spray lab uses the constructed log, whose rows name the account. Counts stay hidden until you check.'),
    WIDGET('winadspray', id='winad-spray', title='Spray or burst',
           about='Slide the time window, set the distinct-account threshold, name the pattern, then check. Counts stay hidden until you check. The failures come from the log that is constructed for this book, not exported from a real machine. The thresholds are teaching values, not a quoted standard.'),
    P('The constructed project log has eight 4771 failures, one each for eight accounts, from one address, one minute apart, and six 4625 failures of one account a few seconds apart. A spray is many accounts. A burst is many failures of one account. Counting only the total number of failures mixes the two. Shrinking the window can split the eight single failures so that they no longer meet the threshold.'),
    P('**Kerberoasting.** [#sec-identity](#sec-identity) already says a weak service-account password can be guessed offline from a service ticket. What it leaves: 4769 requests for service accounts. Since 14 April 2026, an updated domain controller defaults to AES-SHA1 for a service account that has no explicit encryption setting. On such a domain, a 4769 with type `0x17` is no longer the ordinary case. It means RC4 was still issued, which the KB ties to an explicit RC4 setting or to a domain controller that has not taken the change. One 4769 is normal. A burst of service-ticket requests for many service accounts is still the pattern to investigate. An RC4 ticket on a domain whose controllers default to AES is a second signal, not proof by itself. Also look at KDCSVC events 201 to 209 in the System log. Stop: long random service passwords, or a managed service account; keep the April 2026 AES default; do not add an explicit RC4 setting unless a named service cannot use AES. This chapter does not describe how to request or crack a ticket. The constructed log has one 4769 with type `0x17` for `svc.files`. That row is a reason to check the encryption setting. It is not proof of Kerberoasting. 4769 was not captured on the Windows runner.'),
    P('**Pass-the-hash.** NTLM credentials include a hash of the password. The NTLM page says the client proves it has the hash, and the password is not sent. If someone else has that hash, the same proof can be made without the password. This chapter does not describe how a hash is taken from a machine. What it leaves: a network logon, 4624 type 3, and a 4776 on the computer that is authoritative for the account, for an account that should not be signing in from that workstation. Detection: NTLM logons for privileged accounts, and logons from unexpected workstations. Stop: Credential Guard, where the edition and hardware allow it. The Credential Guard page, read on 26 December 2026, says it protects NTLM hashes and Kerberos tickets, and that it helps against pass-the-hash. It is not supported as a recommendation on domain controllers. Starting with Windows 11 22H2, it is enabled by default on domain-joined non-DC systems that meet the requirements. Also: unique local administrator passwords, and fewer privileged logons on ordinary workstations.'),
    P('**DCSync.** A domain controller replicates directory data. The AD DS overview says domain controllers replicate a copy of the domain. The abuse is a request for that replication by an account that is not a domain controller. Microsoft lists two rights. DS-Replication-Get-Changes has the display name “Replicating Directory Changes” and rights GUID `1131f6aa-9c07-11d1-f79f-00c04fc2dcd2`. DS-Replication-Get-Changes-All has the display name “Replicating Directory Changes All” and rights GUID `1131f6ad-9c07-11d1-f79f-00c04fc2dcd2`. The second page says this right allows replication of secret domain data. Both pages were read on 26 December 2026. What the abuse can leave: 4662, if the directory object’s SACL audits the operation. The 4662 page does not use the name DCSync. Detection: a 4662 on the domain object whose properties include one of those two GUIDs, and whose subject is not a domain controller. Stop: only domain controllers hold those two rights. Review 4662 on the domain object. 4662 was not captured on the Windows runner. The constructed log has one 4662 on the teaching domain object, with both GUIDs, and with subject `sync.help`, which is not a domain controller. That row is teaching data.'),
    P('**Golden ticket.** [#sec-identity](#sec-identity) already says theft of the ticket-signing key lets someone print day passes. The defender’s problem is that a forged ticket is meant to be accepted as a real one. This chapter found no Microsoft event page that says one event proves a golden ticket. The logs may not prove it. Do not invent a detection recipe. Stop: guard the domain controller and limit who can reach it. After a compromise of the ticket-signing key, Microsoft’s forest-recovery page, read on 26 December 2026, says to reset the `krbtgt` password twice, and to wait 10 hours between the two resets. Ten hours is the default maximum lifetime of a user ticket and of a service ticket. If that lifetime was changed, the wait must be longer than the configured value. The password history of `krbtgt` is 2, so two resets clear the old passwords. The page says the password typed in the dialog does not matter, because the system generates a strong password. The procedure applies to writable domain controllers, not to read-only domain controllers. This chapter summarises those facts. It does not turn the reset into a lab on a domain you do not own, and it does not describe how a ticket is forged.'),
    P('**Adding an account to an admin group.** 4720 if the account is new. 4728 if the group is a domain global group such as Domain Admins. 4732 if the group is a local group such as Administrators. A later 4624 and 4672 show that account signing in with special privileges. Detection: every add to Domain Admins, Enterprise Admins and Administrators. Appendix L marks 4728 as low potential criticality on its own; one add is investigated when the group is an admin group, and the appendix says environments differ. Stop: few members, a change alert, and no daily account in those groups. A 4672 is not, by itself, an attack. SYSTEM produces 4672 often. The constructed log opens with a SYSTEM 4624 and 4672 for that reason.'),
    P('The six names are not a procedure. For each one, write the condition, the events, the defender’s count or join, and the control. Password spraying depends on passwords that many people share, and on a lockout rule that watches one account at a time. The events are 4625 or 4771, and sometimes 4740. The defender counts distinct accounts from one source inside a window. The controls are banned common passwords, a second factor, and a cross-account rule. The spray lab is the count. The Python exercise is the same count in code.'),
    P('Kerberoasting depends on a service account whose password can be guessed offline from a service ticket. The event is 4769. The defender treats one 4769 as normal, investigates a burst of service-ticket requests for many service accounts, and treats `0x17` after the April 2026 default as a reason to check encryption settings. The controls are a long random service password or a managed service account, and the AES default. This chapter does not describe the offline guess.'),
    P('Pass-the-hash depends on NTLM’s use of a password hash as the proof. The events are 4624 type 3 and 4776. The defender looks for NTLM logons by privileged accounts and for logons from unexpected workstations. The controls are Credential Guard where it is supported, unique local administrator passwords, and fewer privileged logons on ordinary workstations. This chapter does not describe how a hash is taken from a machine.'),
    P('DCSync depends on an account that is not a domain controller holding replication rights on the domain object. The event is 4662, if the SACL audits the operation. The defender looks for the two GUIDs and for a subject that is not a domain controller. The control is that only domain controllers hold those rights. A missing 4662 can mean the SACL was not set. The constructed row exists so that the GUIDs can be read. It is not a captured detection.'),
    P('A golden ticket depends on the ticket-signing key. The defender does not have a Microsoft page, found for this chapter, that names one event as proof. The controls are guarding the domain controller, and, after a compromise of that key, the two `krbtgt` resets with the wait the forest-recovery page states. The earlier identity chapter owns the name. This chapter owns the caution about the logs.'),
    P('An admin-group add depends on someone with the right to change the group. The events are 4720, 4728 or 4732, then possibly 4624 and 4672. The defender reads the add, the subject who made it, and whether the member later signed in. The controls are few members, a change alert, and no daily account in those groups. Lab 8 is that path. The captured local files show a local account created and added on a machine that is not a domain controller. They do not show Domain Admins.'),
    P('Join events by time, by account and by machine. A 4728 on the domain controller, then a 4624 on a file server for the same account, is a path. A 4624 alone is a logon. A 4672 for SYSTEM is ordinary. A 4740 names a lockout, not the whole spray. Write the join in the report. Do not write a tool command in its place.'),
    P('[Detection and Response](#sec-detect) is the home of thresholds, correlation and false alarms. Use that habit here. One 4625 is noise. Eight accounts with one failure each, from one source, inside ten minutes, is a pattern. Six failures of one account is a different pattern. The teaching threshold of five distinct accounts is a lab value, not a quoted standard. A real threshold is chosen for the network, and a false alarm is investigated rather than ignored.'),

    H2('Users and groups', 'accounts'),
    P('`Get-LocalUser` gets local user accounts, including built-in accounts. `-Name` and `-SID` select an account. The output includes `Name` and `Enabled`. The LocalAccounts module is not available in 32-bit PowerShell on a 64-bit system. The cmdlet page was read on 26 December 2026. The captured `local-users.json` is the offline export of that idea: five names, each with `Enabled`. `booklab` and `runneradmin` are enabled. `DefaultAccount`, `Guest` and `WDAGUtilityAccount` are disabled.'),
    P('`Get-LocalGroupMember` gets members of a local group. The page’s example is `Get-LocalGroupMember -Group "Administrators"`. The same 32-bit note applies. The captured `local-admins.json` names `runnervm8z2it\\booklab` and `runnervm8z2it\\runneradmin`. Those two commands were not run during the writing of this chapter. The JSON files are the captured exports.'),
    P('`Get-ADUser` gets Active Directory users. `-Identity` accepts a distinguished name, GUID, SID or SAM account name. A search of more than one user uses `-Filter`. The cmdlet returns a default property set; `-Properties` asks for more. `Get-ADGroupMember` gets the members of an Active Directory group. Members can be users, groups and computers. `-Identity` accepts a distinguished name, GUID, SID or SAM account name. `-Recursive` includes members of child groups. Both pages were read on 26 December 2026. The Active Directory cmdlets need the Active Directory module. A stock Windows client may not have it. The Mac reader uses the supplied export. `project-users.json` is constructed for this book, not exported from a real machine. It names the teaching accounts, including `helpdesk`, `nia` and `admin.lab`, and the groups Domain Admins and Administrators.'),
    P('The path from the add to the logon is the same sequence as the events section. Lab 8 practises it. Python exercise A tests it. A 4732 into local Administrators is a local admin path, not a Domain Admins change. The captured local events include one 4720 and one 4732. Those rows do not name the new account or the member. The later captured Administrators list does name `booklab`.'),
    WIDGET('winadadmin', id='winad-admin', title='Who became an administrator',
           about='Choose a fixture, order the events, then check. One fixture is the Domain Admins path. One fixture has an add and no later logon. One fixture is a local Administrators add. Domain rows come from the log that is constructed for this book, not exported from a real machine.'),
    P('Order the path cards before you decide who became an administrator. An add with no later 4624 is a different finding from an add followed by a logon. A local 4732 is a different finding from a Domain Admins change.'),
    P('A user object has a name, a SID, and an enabled flag. The captured local export has the name and the enabled flag. `booklab` and `runneradmin` are enabled. The three built-in names in that file are disabled. A disabled account is not a deleted account. Its SID remains. The export does not show last logon, password state or group membership. Those facts live in other views. The Administrators export is the group view for the capture: `booklab` and `runneradmin` are members.'),
    P('On a domain, group membership is nested. `Get-ADGroupMember` without `-Recursive` lists direct members. A group can be a member of another group. `-Recursive` walks those child groups. A report that says “the members of Domain Admins” should say whether nested groups were expanded. The constructed `project-users.json` lists direct members only: `admin.lab`, `helpdesk` and `nia` in Domain Admins, and `helpdesk` in Administrators. That file is constructed for this book, not exported from a real machine.'),
    P('`Get-ADUser -Identity` wants one user. `-Filter` wants a search. Using `-Identity` for a search is the wrong parameter. The default property set is small. `-Properties *` asks for every property and is noisy. Ask for the properties the question needs, such as `SID` and `Enabled`. This chapter did not run the cmdlet. The parameter names are from the Microsoft page read on 26 December 2026.'),
    P('The path lab has three fixtures. The first is the full path: create, add to Domain Admins, then logon and special privileges. The second is an add with no later logon: added, not yet seen signing in. The third is a local Administrators add, which is not a Domain Admins change. Order the cards by time before you name the finding. Stopping at a successful logon misses the add that made the logon privileged.'),
    P('Who made the add is the subject of 4728 or 4732. In the constructed log that subject is `admin.lab` for both Domain Admins adds. A report names the subject. “Someone added helpdesk” is weaker than the event, which names the account that requested the change. If the subject is unexpected, that is part of the finding. If the subject is the usual administrator, the add can still be unexpected because of the member and the group.'),
    P('The captured files and the constructed files answer different questions. The capture can support a sentence about `booklab` being enabled and present in the local Administrators export after the run. It cannot support a sentence that names the member of the captured 4732, because that field was not kept. The constructed log can support a sentence about `helpdesk` and Domain Admins, and the sentence must say that the log is constructed. The project asks you to keep those sentences apart.'),
    P('A later 4624 for the added member is evidence that the account signed in after the add. It is not evidence of how the account received the group. An earlier 4624, before the add, is a different session. The Python exercise uses times for that comparison. The lab uses the order of the cards. Both are the same rule: the add comes first, and the logon is about that member.'),

    H2('Optional home lab', 'homelab'),
    P('A domain needs a domain controller. A Windows client alone is not a domain. The home lab is optional. The chapter and the project do not require it. The project’s offline route does not need either lab. Install steps below were not run during writing, and they stay untested.'),
    CALLOUT('tip', 'Optional: a domain controller you are allowed to use',
            P('This box is optional. Use only a virtual machine or a separate disk you are allowed to use.'),
            P('On an Intel Mac, the Windows Server 2025 evaluation is a 64-bit download. The evaluation expires in 180 days, and it must be activated over the internet in the first 10 days. The evaluation page and the hardware-requirements page were read on 26 December 2026. Windows Server 2025 requires a 64-bit processor compatible with the x64 instruction set. An Intel Mac has that instruction set. Neither Microsoft page is a Mac install guide. Apple’s Boot Camp page documents Windows 10 on named Intel Macs, not Windows Server. The evaluation is not called a supported Mac install here.'),
            P('On Apple silicon, the Windows Server requirements page specifies x64. The Server 2025 evaluation download is labelled 64-bit, and that page does not offer an Arm server image. Microsoft’s Mac page, read on 26 December 2026, covers Windows 11 on M1, M2 and M3, including Parallels for Arm Windows 11 Pro and Enterprise, and Windows 365. It does not offer a domain controller. That page does not mention M4 or M5, so this chapter does not claim those chips.'),
            P('Samba’s wiki documents setting up Samba as an Active Directory domain controller on a Unix system. The wiki tutorial is written for a fresh Unix install. This chapter did not install Samba on macOS, and it did not find a Samba page that says the domain-controller role is supported on macOS. On Apple silicon, the documented optional path is a Linux virtual machine or another Linux host running Samba as the domain controller, if you can run one. A Samba domain is a way to see users, groups and Kerberos. It is not a source of the Windows Security event IDs. Those events come from a Windows domain controller.'),
            P('LIKELY TO CHANGE: the evaluation period, Parallels versions, Windows 365 prices, and the chip list.')),

    H2('Common mistakes', 'mistakes'),
    UL(
        'Reading a PowerShell pipeline as text. It passes objects.',
        'Treating a rename as a new account. The SID stays.',
        'Reading an administrator’s desktop token as the full administrator token before elevation.',
        'Saying a deny always wins. An earlier allow can end the check.',
        'Looking for 4768 on the workstation. The page says the event is generated only on domain controllers.',
        'Calling five failures a spray. A spray is many accounts.',
        'Calling every 4672 an attack. SYSTEM produces 4672 often.',
        'Calling one 4769, or one `0x17` ticket, proof of Kerberoasting.',
        'Calling one event proof of a golden ticket. No Microsoft page found for this chapter says so.',
        'Treating a missing event as proof that nothing happened. Auditing may have been off.',
        'Calling a local 4732 a Domain Admins change.',
        'Calling the constructed project log an export from a real machine. It is constructed for this book, not exported from a real machine.',
    ),

    H2('Practice', 'practice'),
    P('The two Python exercises read event lists. The thinking exercises stay on the pipeline, the DACL, the machine that writes 4768, lockout, and the golden ticket. The checkpoint and the project close the chapter. Hints move one step. They do not write the answer. The path from a new account to an administrator is tested in the first Python exercise, not in the checkpoint. The spray rule is Lab 7 and the second Python exercise, not a checkpoint question.'),
    EX('winad-ex-admin', 'The path to administrator', 'py',
       'Write `admin_path(events)`. `events` is a list of dicts. Each dict has `id`, `time`, and the fields that event needs: `subject`, `member`, `group`, `account`. Return a dict with `member`, `group`, `added_by`, and `signed_in`. `signed_in` is true only if a 4624 for that member occurs after the group add. Consider only groups `Domain Admins` and `Administrators`. If several such adds exist, use the earliest. Raise `ValueError` if no such add exists. Ignore a 4728 or 4732 for any other group.',
       '''
       def admin_path(events):
           adds = [
               event for event in events
               if event["id"] in (4728, 4732) and event.get("group") in {"Domain Admins", "Administrators"}
           ]
           if not adds:
               raise ValueError("no admin group add")
           add = min(adds, key=lambda event: event["time"])
           signed = any(
               event["id"] == 4624 and event.get("account") == add["member"] and event["time"] > add["time"]
               for event in events
           )
           return {
               "member": add["member"],
               "group": add["group"],
               "added_by": add["subject"],
               "signed_in": signed,
           }
       ''',
       hints=['Find the group add first.', 'The logon is evidence about that member, not a substitute for the add.'],
       starter='''
       def admin_path(events):
           logons = [event for event in events if event["id"] == 4624]
           last = max(logons, key=lambda event: event["time"])
           return {"member": last["account"], "group": "unknown", "added_by": "unknown", "signed_in": True}
       ''',
       check='''
       events = [
           {"id": 4720, "time": 1, "subject": "admin", "account": "helpdesk"},
           {"id": 4728, "time": 2, "subject": "admin", "member": "helpdesk", "group": "Domain Admins"},
           {"id": 4624, "time": 3, "account": "helpdesk"},
           {"id": 4624, "time": 4, "account": "kim"},
       ]
       got = admin_path(events)
       assert got == {"member": "helpdesk", "group": "Domain Admins", "added_by": "admin", "signed_in": True}, got
       no_logon = [event for event in events if not (event["id"] == 4624 and event.get("account") == "helpdesk")]
       assert admin_path(no_logon)["signed_in"] is False
       other = events + [{"id": 4732, "time": 0, "subject": "admin", "member": "kim", "group": "Users"}]
       assert admin_path(other)["member"] == "helpdesk"
       try:
           admin_path([{"id": 4624, "time": 1, "account": "kim"}])
       except ValueError:
           pass
       else:
           raise AssertionError("missing add")
       ''',
       why='A successful administrator logon does not say how the account got the group. The add event names who changed the membership.'),
    EX('winad-ex-spray', 'Spray or burst', 'py',
       'Write `classify_failures(events, window_seconds, spray_accounts)`. Look at events with id 4625 or 4771. Find the densest window of `window_seconds`. Inside that window, if the number of distinct accounts is at least `spray_accounts`, return `"spray"`. Else if any one account has at least 5 failures, return `"burst"`. Else return `"ordinary"`. A window that is both a spray and a burst returns `"spray"`, because the cross-account pattern is the one a per-account lockout misses. The densest window is the one with the most distinct accounts; break ties by failure count. A window that starts at a failure includes later failures whose time is less than `window_seconds` after that start.',
       '''
       def classify_failures(events, window_seconds, spray_accounts):
           fails = [(event["time"], event["account"]) for event in events if event["id"] in (4625, 4771)]
           if not fails:
               return "ordinary"
           best_accounts = 0
           best_count = 0
           best_burst = False
           for start, _acc in fails:
               window = [(time, acc) for time, acc in fails if start <= time < start + window_seconds]
               accounts = {acc for _time, acc in window}
               if len(accounts) > best_accounts or (len(accounts) == best_accounts and len(window) > best_count):
                   best_accounts = len(accounts)
                   best_count = len(window)
                   counts = {}
                   for _time, acc in window:
                       counts[acc] = counts.get(acc, 0) + 1
                   best_burst = any(count >= 5 for count in counts.values())
           if best_accounts >= spray_accounts:
               return "spray"
           if best_burst:
               return "burst"
           return "ordinary"
       ''',
       hints=['Count distinct accounts inside one window.', 'A total is not a spray.'],
       starter='''
       def classify_failures(events, window_seconds, spray_accounts):
           fails = [event for event in events if event["id"] in (4625, 4771)]
           if len(fails) >= 5:
               return "burst"
           return "ordinary"
       ''',
       check='''
       spray = [{"id": 4625, "time": i * 10, "account": f"u{i}"} for i in range(8)]
       burst = [{"id": 4771, "time": i, "account": "kim"} for i in range(6)]
       ordinary = [{"id": 4625, "time": 1, "account": "ann"}]
       assert classify_failures(spray, 600, 5) == "spray"
       assert classify_failures(burst, 600, 5) == "burst"
       assert classify_failures(ordinary, 600, 5) == "ordinary"
       both = spray + [{"id": 4771, "time": 5, "account": "u0"} for _ in range(5)]
       assert classify_failures(both, 600, 5) == "spray"
       ''',
       why='Lockout watches one account. A spray stays under that limit on each account and still shows up as many accounts.'),
    EX('winad-ex-pipeline', 'A select before a filter', 'think',
       'A pipeline selects `Id` and then filters on `TimeCreated`. Why does the filter see nothing useful?',
       '`Select-Object Id` passes on objects that no longer have `TimeCreated`.',
       hints=['The pipeline carries the objects the previous command emitted.', 'Lab 1 keeps or drops properties on purpose.'],
       starter='The filter sees nothing useful because …',
       why='A later command can read only the properties the earlier command left on the object.'),
    EX('winad-ex-dacl', 'A deny below an allow', 'think',
       'A deny ACE sits below an allow ACE for the same read. The user matches both. What does the access check do?',
       'It reads the allow first, grants read, and stops. The deny is not reached.',
       hints=['The check stops when the requested rights are granted or denied.', 'Lab 3 steps that order.'],
       starter='The access check …',
       why='Order matters. A deny that sits after an allow may never be read.'),
    EX('winad-ex-krb', 'No 4768 on the workstation', 'think',
       'A workstation log shows 4624 type 3. The reader looks on that workstation for 4768 and finds none. Does that prove Kerberos was not used?',
       'No. 4768 is written on the domain controller, not on the workstation.',
       hints=['The 4768 page says which computers generate the event.', 'Lab 4 opens the event list by machine.'],
       starter='The missing 4768 on the workstation …',
       why='The 4768 page says the event is generated only on domain controllers.'),
    EX('winad-ex-lockout', 'What lockout misses', 'think',
       'Eight accounts each fail once from one source. One account fails six times. Which pattern does a per-account lockout miss?',
       'The eight single failures. Each account stays under a lockout of five. The six failures are the pattern lockout is built for.',
       hints=['Lockout watches one account.', 'Lab 7 counts distinct accounts.'],
       starter='A per-account lockout misses …',
       why='Spraying spreads the failures across accounts.'),
    EX('winad-ex-ticket', 'What this chapter adds for a golden ticket', 'think',
       '[Authentication](#sec-identity) already says to guard the domain controller. What does this chapter add for a golden ticket?',
       'That a forged ticket is meant to look valid, that this chapter found no Microsoft page naming one event as proof, and that the signing key and the domain controller are the things to protect. After that key is compromised, Microsoft’s forest-recovery page says to reset the `krbtgt` password twice and to wait 10 hours between the resets. It does not add a forging procedure.',
       hints=['The earlier chapter owns the name and the two-sentence defence.', 'This chapter owns the log caution.'],
       starter='This chapter adds …',
       why='The earlier chapter owns the name and the two-sentence defence. This chapter owns the log caution.'),
    CHECK('winad-check', 'Windows and Active Directory checkpoint',
          Q('What does a PowerShell pipeline pass from one command to the next?',
            [('Objects', True), ('Only text lines', False), ('Only event IDs', False)],
            'PowerShell passes objects, with properties a later command can read.'),
          Q('Which cmdlet reads the Security log?',
            [('Get-WinEvent', True), ('Get-LocalUser', False), ('Get-ADUser', False)],
            'Get-WinEvent reads event logs, including the Security log.'),
          Q('Does renaming an account change its SID?',
            [('No', True), ('Yes', False), ('Only on a domain controller', False)],
            'A SID is not reused, and a rename does not issue a new one.'),
          Q('Where is a DACL read from?',
            [('From the first ACE, in order', True), ('From the last ACE, in reverse', False), ('From the owner SID only', False)],
            'The access check reads ACEs in the order they are stored.'),
          Q('Where is event 4768 written?',
            [('On a domain controller', True), ('On the workstation that signed in', False), ('On every member server', False)],
            'The 4768 page says the event is generated only on domain controllers.'),
          Q('What does event 4776 record?',
            [('An NTLM credential validation, on the computer that is authoritative for the account', True),
             ('A Kerberos ticket-granting ticket, on the workstation', False),
             ('A Group Policy refresh', False)],
            '4776 is written when credentials are validated with NTLM, on the authoritative computer.'),
          Q('In Group Policy, which link wins over block inheritance?',
            [('An enforced link', True), ('The local GPO, always', False), ('The lowest OU link order, always', False)],
            'An enforced link wins over block inheritance.'),
          Q('Which event says a member was added to a domain global group?',
            [('4728', True), ('4732', False), ('4624', False)],
            '4728 is the global-group add. 4732 is the local-group add.')),
    PROJECT('winad-project', 'Who logged in, and how did they become an administrator?', 'intermediate', 90,
            ['Security events', 'hashes', 'admin-group path', 'spray and burst'],
            P('Question: who logged in, and how did they become an administrator? Level intermediate. Time 90 minutes. Needs this chapter. A Windows machine is optional. The supplied exports are enough.'),
            P('The project log is constructed for this book, not exported from a real machine. The captured local events are real filtered output from a Windows runner. Domain events 4662, 4728, 4768, 4769 and 4771 were not captured. Do not treat the constructed rows as an export.'),
            H3('Collect the files'),
            P('Download each project file from the box below. Hash each file with `shasum -a 256`. The recorded hashes are:'),
            TEXT(HASHES),
            P('If a hash differs, stop and download the file again. The copy fallback is in the same box: copy the base64, then decode it. `#HEX` may show an export as bytes. Do not claim that a panel parses Windows events.'),
            WIDGET('winaddownload', id='winad-files', title='Project files',
                   about='Download each file, or copy it as base64. The constructed log and the constructed user list are labelled: constructed for this book, not exported from a real machine.'),
            H3('Inspect'),
            P('Read `audit-note.txt` and `not-captured.txt` before you explain a missing ID. Separate Kerberos failures from NTLM failures in the project log. Find the spray or the burst. Find 4720, 4728 or 4732, and the later 4624 and 4672. Use `project-users.json` for the teaching names, and `local-users.json` with `local-admins.json` for the captured local names.'),
            H3('Explain and report'),
            P('Say who signed in, which account was added to which admin group, who made the add, and what the logs do not prove. The report names the group-add event, not only the later logon. It includes the hashes, a timeline, and a sentence that a missing event can mean auditing was off. It does not include attack commands. It stays inside the fixture. It says that the project log is constructed for this book, not exported from a real machine.'),
            P('Stretch: say whether any 4769 in the project log uses encryption type `0x17`. Then say what KB5073381 changed on 14 April 2026: an updated domain controller defaults to AES-SHA1 when the account has no explicit encryption setting. An RC4 ticket after that date is a reason to check for an explicit RC4 setting, or for a domain controller that has not taken the update. Do not call one `0x17` ticket proof of Kerberoasting.'),
            P('The offline route is the whole project. No Windows machine. No account. If a Windows lab exists, you may also run the taught `Get-WinEvent` filter and keep that output. That command remains untested in this chapter. Ordinary command: `shasum -a 256`.')),

    H2('Command reference', 'reference'),
    P('The cards below are for looking a command up. The sections above already said what each command is for. Windows commands in this chapter were not run during writing, and they stay untested. The Mac hash command was used on the project files.'),
    H3('Read events and accounts', 'ref-windows'),
    CMD('Get-WinEvent', 'sec-winad', 'windows', 'Read Windows event logs.',
        "Get-WinEvent -FilterHashtable @{ LogName = 'Security'; Id = 4624 }",
        ['`-LogName` selects the log. `-FilterHashtable` filters, including by `Id`. `-MaxEvents` limits the count.',
         'This command was not run on a Windows machine during writing. It is untested. On a Mac, use the supplied export.'],
        flags=[('-LogName', 'the log to read'), ('-FilterHashtable', 'a filter, including Id'), ('-MaxEvents', 'the maximum number of events')],
        examples=[('sh', 'Select successful logons', "Get-WinEvent -FilterHashtable @{ LogName = 'Security'; Id = 4624 } -MaxEvents 20", '')],
        gotchas=['A missing event can mean auditing was off.', '4768 is written on a domain controller, not on the workstation.']),
    CMD('Get-LocalUser', 'sec-winad', 'windows', 'List local user accounts.',
        'Get-LocalUser',
        ['The output includes `Name` and `Enabled`. `-Name` and `-SID` select an account.',
         'This command was not run during writing. The captured file `local-users.json` is the offline export.'],
        flags=[('-Name', 'select one account by name'), ('-SID', 'select one account by SID')],
        examples=[('sh', 'List local users', 'Get-LocalUser', '')],
        gotchas=['The LocalAccounts module is not available in 32-bit PowerShell on a 64-bit system.']),
    CMD('Get-LocalGroupMember', 'sec-winad', 'windows', 'List members of a local group.',
        'Get-LocalGroupMember -Group "Administrators"',
        ['The documented example names the Administrators group.',
         'This command was not run during writing. The captured file `local-admins.json` is the offline export.'],
        flags=[('-Group', 'the local group to read')],
        examples=[('sh', 'List Administrators', 'Get-LocalGroupMember -Group "Administrators"', '')],
        gotchas=['A local Administrators add is event 4732, not 4728.']),
    CMD('Get-ADUser', 'sec-winad', 'windows', 'Read Active Directory users.',
        'Get-ADUser -Identity NAME',
        ['`-Identity` accepts a distinguished name, GUID, SID or SAM account name. `-Filter` searches. `-Properties` asks for more than the default set.',
         'This command was not run during writing. The constructed file `project-users.json` is the offline teaching list, labelled as constructed.'],
        flags=[('-Identity', 'one user'), ('-Filter', 'a search'), ('-Properties', 'extra properties')],
        examples=[('sh', 'Read one user', 'Get-ADUser -Identity helpdesk', '')],
        gotchas=['The Active Directory module is required. A stock Windows client may not have it.']),
    CMD('Get-ADGroupMember', 'sec-winad', 'windows', 'List members of an Active Directory group.',
        'Get-ADGroupMember -Identity "Domain Admins"',
        ['Members can be users, groups and computers. `-Recursive` includes members of child groups.',
         'This command was not run during writing.'],
        flags=[('-Identity', 'the group'), ('-Recursive', 'include members of child groups')],
        examples=[('sh', 'List Domain Admins', 'Get-ADGroupMember -Identity "Domain Admins"', '')],
        gotchas=['A Domain Admins add is event 4728.']),
    H3('Hash a project file', 'ref-hash'),
    P('`shasum -a 256 FILE` hashes a file. The existing card is [shasum](#files/cmd-shasum). The recorded hashes of the project files are:'),
    TEXT(HASHES),

    H2('See it for real', 'real'),
    P('The labs used simplified models so that the page works offline. On a Windows machine you are allowed to use, `Get-WinEvent` is the real tool. That command was not run during writing, so no Windows output is quoted here. On a Mac, use the supplied export. Hash the files and compare the result with the recorded hashes.'),
    SH('''
    shasum -a 256 local-events.json local-users.json local-admins.json project-log.json project-users.json audit-note.txt
    '''),
    P('The captured local note, as shipped:'),
    TEXT(CAPTURE_NOTE),
    P('The not-captured note, as shipped:'),
    TEXT(NOT_CAPTURED),
    P('The audit-policy note, as shipped:'),
    TEXT(AUDIT_NOTE),
    P('Read the constructed log as teaching data. Its label is: constructed for this book, not exported from a real machine.'),
    P('On the Mac, open each downloaded file as text. `local-events.json` is a JSON array of captured rows. Count the IDs if you wish, and compare the count with the capture note. The note lists the captured IDs and says that domain events were not requested. `not-captured.txt` lists 4662, 4728, 4768, 4769 and 4771 as not captured. If you find one of those IDs in `local-events.json`, the file is not the capture this chapter shipped. Stop and download again.'),
    P('`project-log.json` is an object with a `label`, a `shape` sentence, and an `events` array. Confirm the label before you read a row. Then pick one constructed 4624 and compare its four common fields with a captured 4624. The shape of `Id`, `TimeCreated`, `MachineName` and `Provider` should match. The extra fields on the constructed row are documented EventData names. They were not present in the capture.'),
    P('`local-users.json` and `local-admins.json` are the captured account exports. `project-users.json` is the constructed teaching list. Hash each file and compare the digest with `SHA256SUMS`. A matching hash says the bytes are the bytes this chapter recorded. It does not say that a constructed file came from a domain controller.'),
    P('If you do have a Windows machine you are allowed to use, the untested `Get-WinEvent` shape in the events section is the live form of the filter lab. Keep the output you actually see. Do not paste a textbook row in its place. If the live log lacks an ID, write that the ID was absent, and say whether you know the audit policy. This chapter cannot supply that live output, because the command was not run during writing.'),
    P('`#HEX` and a hex dump show bytes. They do not parse a Windows event. The JSON is already text. Read it as text, or load it in a small program you write. The project’s ordinary command remains `shasum -a 256`.'),
    P('The optional home lab, if you built one, is a separate machine. A Samba domain controller does not write the Windows Security IDs. A Windows domain controller you administer may write them, if auditing is on. Either lab is optional. The project does not require it.'),
    P('When you finish, you should be able to point at a captured row and a constructed row and say which is which, name the machine that writes 4768, and name the group-add event that comes before an administrator logon. Those three habits are the chapter. The next chapter returns to the browser.'),

    H2('Key terms and what comes next', 'terms'),
    P('You can now read a PowerShell pipeline as objects, read a SID and a token, step a DACL, place a domain logon on the machine that writes each event, and follow an admin-group add to a later logon. Next: [The Browser’s Defences](#sec-web).'),
]

CHAPTER = chapter('win-ad', 'Windows and Active Directory',
                  'Read who signed in, which token they received, and how an account became an administrator.',
                  'sec-access', 170,
                  ['Read a PowerShell pipeline as objects, and use Get-WinEvent to select Security events',
                   'Read a user and a group, on a Windows machine or from a supplied export',
                   'Say what a SID is, what an access token holds, and why an administrator’s desktop uses a filtered token until elevation',
                   'Step an access check through a DACL, including a deny that must come before an allow',
                   'Follow a domain logon through Kerberos, and say when NTLM is used instead',
                   'Read events 4624, 4625, 4662, 4672, 4720, 4728, 4732, 4740, 4768, 4769, 4771 and 4776',
                   'Place Group Policy in local, site, domain and OU order, including enforced links and blocked inheritance',
                   'For six named abuses, say what the abuse depends on, which logs can show it, how a defender looks for it, and how to reduce it',
                   'Say that a domain needs a domain controller, and which optional home-lab path is documented for an Intel Mac and for an Apple silicon Mac'],
                  blocks,
                  [('SID', 'a security identifier for an account or a group, not reused after the account is gone'),
                   ('access token', 'the badge of a signed-in session, holding the user SID and the group SIDs'),
                   ('UAC', 'User Account Control: an administrator desktop uses a filtered token until elevation'),
                   ('DACL', 'the discretionary access-control list on an object, read from the first ACE'),
                   ('ACE', 'one entry in an access-control list, allowing or denying rights for a trustee'),
                   ('domain controller', 'the server that holds the domain directory and, for Windows, writes the domain Security events'),
                   ('Kerberos', 'the ticket protocol of a domain logon; the ticket idea is taught in Authentication'),
                   ('NTLM', 'a challenge-and-response protocol used when Kerberos is not used'),
                   ('Group Policy', 'settings applied in local, site, domain and OU order'),
                   ('Security log', 'the Windows visitor book of audited events')],
                  level='intermediate', part='sec', file='42.0555-winad.gm',
                  needs=['sec-identity', 'sec-access', 'files'],
                  summary=[
                      'A PowerShell pipeline passes objects. A later command can read only the properties the earlier command left.',
                      'A SID identifies an account. A rename does not change it. An administrator desktop uses a filtered token until elevation.',
                      'A DACL is read from the first ACE. An earlier allow can end the check before a later deny is read.',
                      '4768 and 4769 are written on the domain controller. 4776 records an NTLM validation on the authoritative computer.',
                      'An enforced Group Policy link wins over block inheritance. The closest container wins unless a higher link is enforced.',
                      'The path to administrator is the group add, then the later logon. The project log is constructed for this book, not exported from a real machine.',
                  ])
