from more import *

blocks = [
    P('[TLS](#tls) and [IPsec](#ipsec) hide what is said. An observer on the path still sees who talks to whom, and when. A message can be protected in two ways. You can hide **what** it says, and you can hide **that** it was sent, by whom, to whom and when. The first is solved so well that billions of people use it every day without noticing. The second is much harder. This chapter follows both, from the clever key machinery inside your messenger to networks that try to hide who is talking at all, and says honestly where each of them ends.'),
    H2('X3DH: writing to somebody who is asleep', 'x3dh'),
    P('In [TLS](#tls) both sides are awake and agree on a key by sending messages back and forth. A messenger has a harder task. You want to write now, and your friend’s phone is switched off. So everybody leaves a few public keys at the server in advance, like a row of open padlocks. You take one, lock your message with it, and mention which one you used.'),
    LAB('x3dh', 'Watch four small key agreements melt into one secret. Then ask for each of the four what would be missing without it.'),
    P('The server hands out the padlocks and could swap them for its own. That is what the **safety number** or the QR code in your messenger is for. Comparing it once, face to face, closes the hole. Newer systems put all public keys into a public, append-only log, so that a swap would be visible to everybody.'),
    H2('The double ratchet: a new key for every message', 'ratchet'),
    P('Suppose somebody copies your phone tonight. What can they read? With one key per conversation: everything, past and future. The **double ratchet** changes the key with every message and destroys the old one. The first wheel turns with each message, and it turns only forwards: from today’s key nobody can compute yesterday’s. The second wheel mixes in fresh randomness whenever the other side answers, so that a thief who copied everything is shut out again a few messages later.'),
    LAB('ratchet', 'Write a few messages, then let the phone be stolen. Mark which messages the thief can read. Then answer from the other side and see when the thief goes blind.'),
    RUN('''
    import hashlib, hmac

    def turn(chain):
        """One step of the first wheel: a key for this message, and a new chain."""
        return hmac.new(chain, b"message", hashlib.sha256).digest(), hmac.new(chain, b"chain", hashlib.sha256).digest()

    chain, keys = hashlib.sha256(b"what we agreed on").digest(), []
    for n in range(1, 7):
        if n == 4:
            stolen = chain                                   # the phone is copied before message 4
        key, chain = turn(chain)
        keys.append(key)

    guess, readable = stolen, []
    for n in range(4, 7):
        key, guess = turn(guess)
        readable.append(keys.index(key) + 1)
    print("the thief can read messages", readable, "and none before")
    print("after an answer the chain is mixed with a fresh secret:")
    fresh = hmac.new(chain, b"new Diffie-Hellman secret", hashlib.sha256).digest()
    print("the thief computes the same key?", turn(guess)[0] == turn(fresh)[0])
    '''),
    TABLE(['Property', 'Means', 'Thanks to'], [
        ['Forward secrecy', 'Whoever gets today’s keys cannot read yesterday’s messages', 'the first wheel, and deleting'],
        ['Post-compromise security', 'After a theft the conversation heals itself', 'the second wheel'],
        ['Deniability', 'Your friend knows the message is from you, and cannot prove it to a judge', 'shared keys instead of signatures'],
    ]),
    P('Since 2023 Signal, and since 2024 iMessage, mix a post-quantum agreement into this machinery, because recorded messages could otherwise be read by a future quantum computer. See [Modern Cryptography](#crypto-modern).'),
    H2('Group chats with MLS', 'groups'),
    P('In a group of a thousand people everybody could write to everybody else separately. When one person leaves, all remaining ones need new keys from everybody. **MLS**, a standard since 2023, arranges the members as the leaves of a tree. A change touches only the path from one leaf to the root.'),
    LAB('mls', 'Remove a member and count the keys that change. Then compare with the number of pairs.'),
    H2('Metadata: what the envelope tells', 'metadata'),
    P('The content is safe. What remains visible to the provider, and often to others: who writes to whom, when, how often, from where, and how long the messages are. A call to a debt advisor, then to a doctor, then to a lawyer tells a story without one word. Michael Hayden, a former head of the NSA, said in 2014: “We kill people based on metadata.”'),
    P('The same is true for browsing. The page is encrypted, but three things travel in the open: the question to the name server, the address of the server, and in many cases its name in the first message of the TLS handshake.'),
    LAB('ech', 'You are the censor. Block one site by name. Then close one leak after the other and see which information you still have.'),
    H2('Three strangers in a row: Tor', 'tor'),
    P('To hide who talks to whom you need helpers, and you must not have to trust any of them alone. **Tor** wraps your request in three layers of encryption and sends it through three volunteers’ computers. The first knows you and not your destination. The last knows the destination and not you. The one in the middle knows neither.'),
    LAB('tor', 'Compromise one relay, then another. Which two together are enough?'),
    LAB('onionservice', 'The same for servers. Neither side learns where the other is. They meet at a relay in the middle that knows neither.'),
    P('Tor is slow, and some sites block it. It hides your address, not your habits: if you log in with your real name, you are no longer anonymous. The Tor Browser therefore makes all its users look alike, down to the size of the window.'),
    H3('What it cannot do'),
    P('Tor passes everything on at once, because browsing has to feel alive. Somebody who watches both the entrance and the exit can compare the rhythm.'),
    LAB('trafficcorr', 'You recorded somebody’s pattern at the entrance. Find it among the streams at the exit. Then switch on constant dummy traffic and try again.'),
    P('A **mix network** is the answer for people who can wait: it collects messages, shuffles them and sends them on, so a watcher who compares timing has more streams to confuse.'),
    LAB('mixnet', 'The answer for people who can wait: collect messages, shuffle, send. Choose how long to wait and see how many people you hide among.'),
    TABLE(['System', 'Delay', 'Holds against', 'Does not hold against'], [
        ['VPN', 'none', 'the café, your provider', 'The VPN company sees what your internet provider saw before: who you connect to, not the contents of a TLS session.'],
        ['Tor', 'about a second', 'any single relay, the site', 'somebody who sees both ends'],
        ['Mix network', 'minutes', 'even that', 'impatience'],
    ]),
    H2('Censorship and bridges: getting past a wall', 'censorship'),
    P('In some countries Tor is blocked. Then the connection must not look like Tor. Bridges are entrances that are not in any public list. Disguises make the traffic look like a video call or like noise. Each of them defeats one method of the censor, and the censors learn as well.'),
    LAB('censorship', 'Try to get through. Each time you are stopped, read which rule caught you and choose the disguise that answers it.'),
    H2('Data minimisation and k-anonymity: collect less', 'less'),
    P('If you build services yourself, the best protection is the data you do not have. For every field ask what you need it for, how long, and whether a rougher value would do: the year instead of the birthday, the region instead of the address.'),
    EX('secpriv-ex-kanon', 'Hide in a group', 'py',
       'A table without names can still reveal people: there may be only one 87-year-old in a postcode. Write `smallest_group(rows, fields)`: how many rows does the smallest group have that share the same values in the given fields? Then write `coarsen(row)`, which returns a copy with `age` replaced by a decade such as `"30-39"` and `postcode` shortened to its first two digits followed by `**`.',
       '''
       from collections import Counter

       def smallest_group(rows, fields):
           return min(Counter(tuple(r[f] for f in fields) for r in rows).values())

       def coarsen(row):
           decade = row["age"] // 10 * 10
           return {**row, "age": f"{decade}-{decade + 9}", "postcode": row["postcode"][:2] + "**"}
       ''',
       hints=['Count the combinations with a Counter over tuples.', 'Do not change the original row.'],
       starter='def smallest_group(rows, fields):\n    return len(rows)\n\ndef coarsen(row):\n    return row',
       check='''
       rows = [dict(age=31, postcode="0151", ill="flu"), dict(age=38, postcode="0159", ill="asthma"), dict(age=34, postcode="0151", ill="flu"), dict(age=62, postcode="5003", ill="gout"), dict(age=67, postcode="5011", ill="flu")]
       assert smallest_group(rows, ["age", "postcode"]) == 1
       assert coarsen(rows[0]) == {"age": "30-39", "postcode": "01**", "ill": "flu"} and rows[0]["age"] == 31
       assert smallest_group([coarsen(r) for r in rows], ["age", "postcode"]) == 2
       ''',
       why='The smallest group is the person who is easiest to find. Coarser values make the groups larger and the table less useful, and you have to choose. If everybody in a group shares the same diagnosis, the group size does not protect them at all.'),
    P('A group of two is not much of a hiding place. And if everybody in a group has the same illness, the group protects nobody. For published statistics use [differential privacy](#data-stream/privacy), which does not depend on guessing what others already know.'),
    H2('Practice', 'practice'),
    EX('secpriv-ex-turn', 'Step the ratchet', 'py',
       '''Write `turn(chain)` that performs one step of the **first wheel** from the double ratchet **RUN** block (the message key for this step and the updated chain, each a 32-byte digest). Starting from `chain = hashlib.sha256(b"start").digest()`, print the hex of the key for the first three messages.''',
       '''
       import hashlib, hmac

       def turn(chain):
           key = hmac.new(chain, b"message", hashlib.sha256).digest()
           new = hmac.new(chain, b"chain", hashlib.sha256).digest()
           return key, new

       chain = hashlib.sha256(b"start").digest()
       for n in range(3):
           key, chain = turn(chain)
           print(n + 1, key.hex())
       ''',
       hints=['The double ratchet **RUN** block defines a small function for one chain step.', 'You return two digests; the chain argument is not the same as the chain you return.'],
       why='''Forward secrecy comes from throwing away old chain values: knowing today's `chain` lets you compute future message keys, but not earlier ones.''',
       starter='''
       import hashlib, hmac

       def turn(chain):
           return chain, chain
       ''',
       check='''
       import hashlib, hmac
       def ref(chain):
           return hmac.new(chain, b"message", hashlib.sha256).digest(), hmac.new(chain, b"chain", hashlib.sha256).digest()
       c = hashlib.sha256(b"x").digest()
       for _ in range(3):
           assert turn(c) == ref(c)
           _, c = turn(c)
       start = hashlib.sha256(b"lab").digest()
       def message_keys(chain, n):
           keys = []
           for _ in range(n):
               k, chain = turn(chain)
               keys.append(k)
           return keys, chain
       all_keys, _ = message_keys(start, 8)
       stolen_chain = start
       for _ in range(3):
           _, stolen_chain = turn(stolen_chain)
       guess = stolen_chain
       thief_keys = []
       for _ in range(4):
           k, guess = turn(guess)
           thief_keys.append(k)
       assert thief_keys == all_keys[3:7], "After three turns, the thief matches keys for messages 4–7"
       wrong, _ = turn(start)
       assert wrong not in thief_keys, "The first message key is not reachable from the stolen chain"
       assert "1 " in out and "3 " in out
       '''),
    EX('secpriv-ex-metadata-list', 'What stays visible?', 'py',
       '''A provider hands over an export for one account. The messenger row has `sender`, `recipient`, `sent_at`, `byte_count` and an empty `body`. A browser row from the same week has `site`, `looked_up` and an empty `page`. Write `still_in_the_export(row)` that returns the **sorted** tuple of fields whose values the export still holds. Leave out a field that is empty, including the hidden text. Print the messenger row and the browser row.''',
       '''
       def still_in_the_export(row):
           hidden = {"body", "page"}
           return tuple(sorted(key for key, value in row.items() if value not in (None, "") and key not in hidden))

       message = {"sender": "ana", "recipient": "bo", "sent_at": "2026-12-01T09:14:00Z", "byte_count": 480, "body": None}
       visit = {"site": "shop.example", "looked_up": "shop.example", "page": None}
       print(still_in_the_export(message))
       print(still_in_the_export(visit))
       ''',
       hints=['Keep a field only when the export actually contains its value.', 'The metadata section says what encryption hides and what the provider still stores.'],
       why='''Security reviews must list what is left in the clear, because that is often enough to tell a story without reading a single word.''',
       starter='''
       def still_in_the_export(row):
           return ("body",)
       ''',
       check='''
       message = {"sender": "ana", "recipient": "bo", "sent_at": "2026-12-01T09:14:00Z", "byte_count": 480, "body": None}
       visit = {"site": "shop.example", "looked_up": "shop.example", "page": None}
       assert still_in_the_export(message) == ("byte_count", "recipient", "sender", "sent_at")
       assert still_in_the_export(visit) == ("looked_up", "site")
       assert "body" not in still_in_the_export(message)
       '''),
    EX('secpriv-ex-tor-knows', 'What each Tor relay knows', 'py',
       '''Three relay logs come from one circuit. The laptop is `203.0.113.9` and the site is `news.example`. Any other address in a log is another relay. Write `named_by(seen)` that returns `"client"` when the log contains the laptop address, `"destination"` when it contains the site, and `"neither"` when it contains neither. Print the result for a log that saw the laptop, a log that saw only relays, and a log that saw the site.''',
       '''
       def named_by(seen):
           if "203.0.113.9" in seen:
               return "client"
           if "news.example" in seen:
               return "destination"
           return "neither"

       print(named_by(["203.0.113.9", "198.51.100.20"]))
       print(named_by(["198.51.100.20", "198.51.100.30"]))
       print(named_by(["198.51.100.30", "news.example"]))
       ''',
       hints=['Read each log for the laptop address and for the site name.', 'The Tor section says what a volunteer next to the reader can see, and what a volunteer next to the site can see.'],
       why='''Tor's security goal is that no single volunteer should be enough to link client and destination. An adversary who sees both ends is a different problem.''',
       starter='''
       def named_by(seen):
           return "client"
       ''',
       check='''
       assert named_by(["203.0.113.9", "198.51.100.20"]) == "client"
       assert named_by(["198.51.100.20", "198.51.100.30"]) == "neither"
       assert named_by(["198.51.100.30", "news.example"]) == "destination"
       assert named_by(["203.0.113.9", "news.example"]) == "client"
       assert out.splitlines() == ["client", "neither", "destination"], repr(out)
       '''),
    EX('secpriv-ex-ratchet-property', 'Name the wheel', 'py',
       '''A phone is stolen after message 3. The thief copies only the chain state that message 3 left behind. Later messages use keys derived from that state. Earlier keys were destroyed. Write `still_hidden(stolen_after, message_number)` that returns `True` when the thief cannot open that message from the stolen state. Print the result for messages 1, 3 and 4.''',
       '''
       def still_hidden(stolen_after, message_number):
           return message_number < stolen_after

       for number in (1, 3, 4):
           print(number, still_hidden(3, number))
       ''',
       hints=['The stolen state is the state after message 3. Ask which earlier keys that state can still produce.', 'The ratchet section says what a theft of today\'s state can and cannot recover.'],
       why='''Knowing what a theft of today's state can still recover is how you read a messenger's promise about earlier messages.''',
       starter='''
       def still_hidden(stolen_after, message_number):
           return False
       ''',
       check='''
       assert still_hidden(3, 1) is True
       assert still_hidden(3, 2) is True
       assert still_hidden(3, 3) is False
       assert still_hidden(3, 4) is False
       assert out.splitlines() == ["1 True", "3 False", "4 False"], repr(out)
       '''),
    CHECK('secpriv-check', 'Check your understanding',
          Q('Your phone is copied. Why can the thief not read last month’s messages from the network?', [('Each message key was destroyed, and old ones cannot be computed from new ones', True), ('They are encrypted with your PIN', False)], 'That is forward secrecy. Messages still stored on the phone are another matter.'),
          Q('What does end-to-end encryption not hide?', [('Who talks to whom and when', True), ('The text', False), ('The pictures', False)], 'The envelope stays readable for whoever delivers it.'),
          Q('Whom do you have to trust when you use a VPN?', [('The VPN provider', True), ('Nobody', False)], 'It sees what your internet provider saw before.'),
          Q('Somebody can watch your connection and the server’s. Does Tor help?', [('Not reliably, the timing can be compared', True), ('Yes, because of three layers of encryption', False)], 'Encryption hides the content, not the rhythm.')),
    H2('See it for real: check your own envelope', 'real'),
    UL('In Signal, open a contact and compare the safety number the next time you meet. In iMessage the feature is called Contact Key Verification.',
       'See what your DNS questions reveal: `sudo tcpdump -i en0 -n port 53` while you open a page. If nothing appears, your questions are encrypted or answered from a cache.',
       'See whether your browser hides the server name: open `https://tls-ech.dev` and read the verdict.',
       'Try the [Tor Browser](https://www.torproject.org/download/) for an hour and look at the circuit it shows next to the address.'),
    P('The specifications of the [double ratchet](https://signal.org/docs/specifications/doubleratchet/) and of [MLS](https://www.rfc-editor.org/rfc/rfc9420) are readable with what you know now.'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Whoever records your messages today may be able to open them one day, with a computer that does not exist yet. Next: [Modern Cryptography](#crypto-modern) has the locks for that day, and protocols that calculate with secrets nobody sees.'),
]

CHAPTER = chapter('sec-privacy', 'Private Messages and Hidden Paths',
                  'From the ratchet in your messenger to Tor and mix networks: hiding what is said, and that it was said.', 'ipsec', 120,
                  ['Explain how a messenger changes keys for every message', 'Say what remains visible despite encryption', 'Compare VPN, Tor and mix networks', 'Reduce what a data set reveals about a person'],
                  blocks, [('double ratchet', 'a method that gives every message its own key and recovers after a theft'),
                           ('safety number', 'a fingerprint of both keys that two people compare to exclude a man in the middle'),
                           ('metadata (messages)', 'data about a message: who, to whom, when, how long'),
                           ('onion routing', 'sending data through several relays, each of which removes one layer'),
                           ('mix network', 'a set of relays that collect messages, shuffle them and send them on, so timing is harder to match'),
                           ('post-compromise security', 'the property that a conversation heals after a theft, because a later reply mixes in a fresh secret'),
                           ('k-anonymity (data release)', 'the property that every combination of values is shared by at least k people')],
                  part='sec', file='42.11-privacy.gm',
                  needs=['tls', 'crypto-asymmetric', 'crypto-hashing'],
                  summary=[
                      'A messenger can write to somebody whose phone is off, by using public keys left at the server in advance.',
                      'The double ratchet gives every message its own key. A later reply mixes in a fresh secret, so a thief who copied the phone is shut out again.',
                      'Encryption hides what is said. Metadata still shows who talks to whom, and when.',
                      'Tor hides the path through three relays. A mix network collects messages, shuffles them and sends them on, so timing is harder to match.',
                      'Collecting less data is the protection that encryption cannot give. k-anonymity means every combination of values is shared by at least k people.',
                  ])
