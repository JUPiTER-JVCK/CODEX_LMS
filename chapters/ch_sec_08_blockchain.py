from lib import *

# Cryptography part, section "Further topics". A blockchain is applied cryptography: hash chains, Merkle trees, proof of work, key pairs and signatures.
# Every labs and exercise here builds on the hashing, asymmetric and signatures chapters; the secp256k1 code is the same curve code as in those chapters.

blocks = [
    P('''[Modern Cryptography](#crypto-modern) ended with people who share a secret and know each other. A blockchain is not a new kind of cryptography. It is a particular *arrangement* of hashes, signatures and keys: hashes link records into a chain so that history cannot be altered quietly, a Merkle tree lets you prove one record belongs to a huge set, digital signatures authorise every change, key pairs stand in for identities, and a **consensus** rule lets thousands of computers that do
    not trust each other agree on one history without a referee. This chapter builds each of those pieces yourself (a hash chain, a Merkle tree, a proof-of-work miner, a wallet and a signed ledger), explains what they do and do not guarantee, covers the attacks and failures that have cost real money, and ends with the question that matters most: *when is a blockchain actually the right tool?*'''),

    H2('What a blockchain is, and what it is made of', 'what'),
    P('''A blockchain is an **append-only, tamper-evident, replicated log**. *Append-only* means new records go on the end and old ones are not edited. *Tamper-evident* means that if anyone *does* change an old record, everyone can tell. *Replicated* means many independent computers each hold a full copy and apply the same rules, so no single operator can rewrite history or switch it off. A **public** chain (Bitcoin, Ethereum) lets anyone read and write; a **permissioned**
    (private) chain restricts who may take part. The word **open public ledger** means exactly this: anyone can read every transaction ever made, which is a feature for auditing and a hazard for privacy.'''),
    TABLE(['Building block', 'Cryptographic tool', 'What it gives the chain'], [
        ['**Blocks linked by hash**', 'a hash function (SHA-256)', 'each block names the previous one by its hash, so changing any old block breaks every later link'],
        ['**Merkle tree**', 'hashing, applied pairwise', 'one 32-byte root commits to thousands of transactions, and a short proof shows one is included'],
        ['**Proof of work or stake**', 'hashing (work), or a deposit (stake)', 'makes adding a block expensive, so rewriting history costs more than it is worth'],
        ['**Transactions**', 'digital signatures (ECDSA or Ed25519)', 'only the owner of a key can spend what that key controls'],
        ['**Addresses and wallets**', 'key pairs; an older Bitcoin address is a hash of the public key, and a Taproot address contains the public key', 'an identity that needs no registration, and a key you can lose'],
        ['**Peer-to-peer gossip, consensus**', 'networking and a deterministic rule', 'everyone converges on the same valid chain: for proof of work, the one with the most accumulated work, or a finalised chain'],
    ], 'What a blockchain is built from'),

    H2('Blocks linked by hashes', 'chain'),
    P('''A **block** holds some data (transactions), a number called the **nonce** (more on that below), and the **hash of the previous block**. Its own hash covers all of that, so the chain looks like this:'''),
    ASCII('''
      ⟪b:block 0 (genesis)⟫              ⟪b:block 1⟫                        ⟪b:block 2⟫
      prev:  000000…                 prev:  ⟪g:hash of block 0⟫         prev:  ⟪g:hash of block 1⟫
      data:  alice pays bob 5        data:  bob pays carol 2        data:  carol pays dan 1
      nonce: 496                     nonce: 5179                    nonce: 858
      hash:  ⟪y:000385eb…⟫ ────────────▶ hash:  ⟪y:00029a7a…⟫ ────────────▶ hash:  ⟪y:000dd3ab…⟫

      ⟪d:change one word of block 1 and its hash changes; block 2's "prev" no longer matches;⟫
      ⟪d:so block 2's hash changes, and so on to the end⟫
    '''),
    RUN('''
    import hashlib

    ZEROS = "000"                                                      # a block is valid only if its hash starts with this

    def block_hash(b):
        return hashlib.sha256(f"{b['index']}|{b['prev']}|{b['data']}|{b['nonce']}".encode()).hexdigest()

    def mine(b):
        while not block_hash(b).startswith(ZEROS):
            b["nonce"] += 1
        return b

    def make_chain(items):
        chain, prev = [], "0" * 64
        for i, data in enumerate(items):
            block = mine({"index": i, "prev": prev, "data": data, "nonce": 0})
            prev = block_hash(block)
            chain.append(block)
        return chain

    def first_bad_block(chain):
        prev = "0" * 64
        for b in chain:
            if b["prev"] != prev or not block_hash(b).startswith(ZEROS):
                return b["index"]
            prev = block_hash(b)
        return None

    chain = make_chain(["alice pays bob 5", "bob pays carol 2", "carol pays dan 1"])
    for b in chain:
        print(f"block {b['index']}: nonce {b['nonce']:>5}  hash {block_hash(b)[:16]}…  prev {b['prev'][:8]}…")
    print("chain valid:", first_bad_block(chain) is None)

    chain[1]["data"] = "bob pays carol 200"                           # the attacker edits history
    print("after editing block 1, first bad block:", first_bad_block(chain))
    '''),
    P('''Edit one word and the hash changes, the next block's link no longer matches, and the proof of work is gone: the damage is *visible from that block onward*. To hide it the attacker must recompute the work for the edited block and **every block after it**. In the lab, edit a block and watch the links turn red; then mine to repair them.'''),
    WIDGET('chainlab', tab='chain'),

    H2('Merkle trees: one hash for many transactions', 'merkle'),
    P('''A block can hold thousands of transactions. Rather than hashing them all together, blockchains build a **Merkle tree** (Ralph Merkle, 1979): hash every transaction, hash the hashes in pairs, hash those in pairs, and so on to a single **Merkle root** that goes in the block header. (If a level has an odd number of nodes, the last one is paired with itself.) The root commits to *every* transaction: change one, and the root changes.'''),
    ASCII('''
                       ⟪y:root⟫ = H(H12 ‖ H34)
                      /              \\
            H12 = H(H1 ‖ H2)     H34 = H(H3 ‖ H4)
             /        \\             /        \\
          H1=H(tx1)  H2=H(tx2)  H3=H(tx3)  H4=H(tx4)

      ⟪g:To prove tx3 is in the block, send tx3 plus H4 and H12: two hashes, not the whole block.⟫
    '''),
    P('''The proof is the tree's real value: to show that a transaction is in a block of *n*, you need only about log₂(*n*) hashes. A phone wallet (an **SPV** client) can check a payment against the 80-byte block header and a handful of hashes without downloading the chain. The same structure underlies Git, ZFS, and **Certificate Transparency** logs ([the PKI chapter](#crypto-pki)), where a log proves a certificate was recorded.'''),
    RUN('''
    import hashlib

    H = lambda b: hashlib.sha256(b).digest()

    def merkle_root(leaves):
        level = [H(x) for x in leaves]
        while len(level) > 1:
            if len(level) % 2:
                level.append(level[-1])                                  # odd one out: pair it with itself
            level = [H(level[i] + level[i + 1]) for i in range(0, len(level), 2)]
        return level[0]

    def proof(leaves, index):                                            # the sibling hash at every level, and which side it is on
        level, path = [H(x) for x in leaves], []
        while len(level) > 1:
            if len(level) % 2:
                level.append(level[-1])
            path.append((level[index ^ 1], index % 2 == 1))
            level = [H(level[i] + level[i + 1]) for i in range(0, len(level), 2)]
            index //= 2
        return path

    def verify(leaf, path, root):
        h = H(leaf)
        for sibling, sibling_is_left in path:
            h = H(sibling + h) if sibling_is_left else H(h + sibling)
        return h == root

    txs = [b"alice>bob:5", b"bob>carol:2", b"carol>dan:1", b"dan>erin:1", b"erin>alice:3"]
    root = merkle_root(txs)
    p = proof(txs, 2)
    print("root:", root.hex()[:16] + "…", "  transactions:", len(txs), "  proof length:", len(p), "hashes")
    print("tx 3 is in the block:        ", verify(b"carol>dan:1", p, root))
    print("a changed tx 3 is not:       ", verify(b"carol>dan:100", p, root))
    print("changing any leaf changes the root:", merkle_root([b"alice>bob:6"] + txs[1:]) != root)
    '''),
    WIDGET('merkle'),

    H2('Proof of work: making history expensive to rewrite', 'pow'),
    P('''Linking blocks by hash makes tampering *detectable*; it does not make it *hard*, because an attacker can simply recompute the hashes. **Proof of work** makes it hard. A block is valid only if its hash, read as a number, is below a **target**: in our toy, only if it starts with a set number of zeros. Since a hash behaves like a random number, the only way to find a block whose hash starts with *d* zero hex digits is to try nonce after nonce, about 16ᵈ times on average, and the answer is trivial for anyone else to check with a single hash. Bitcoin does the same with
    SHA-256 applied twice and a 256-bit target, and it **adjusts the target every 2,016 blocks** so that, whatever the total computing power, a block appears about every ten minutes.'''),
    RUN('''
    import hashlib

    def sha(s):
        return hashlib.sha256(s.encode()).hexdigest()

    print("difficulty (leading zero hex digits) vs hashes tried:")
    for zeros in range(1, 5):
        nonce = 0
        while not sha(f"hello|{nonce}").startswith("0" * zeros):
            nonce += 1
        print(f"  {zeros} zero(s): nonce {nonce:>6}  ->  {sha(f'hello|{nonce}')[:20]}…   (expected about 16^{zeros} = {16 ** zeros:,} tries)")
    print("Each extra zero costs about 16 times more work, and checking the answer costs one hash.")
    '''),
    P('''Try different difficulties in the lab and see the measured hash rate and the time it takes. The economic argument follows from the numbers: to rewrite a block that is *k* blocks deep, an attacker must redo the work of those *k* blocks *and* outpace the honest network, so the more blocks that pile on top (**confirmations**), the more it would cost. If an attacker ever controls more than half of the computing power, they can out-run everyone: a **51% attack**, which has hit smaller proof-of-work chains (Ethereum Classic and Bitcoin Gold both suffered one).'''),
    WIDGET('chainlab', tab='mine'),
    P('''Why does waiting for confirmations help? Because the attacker has to *outrun* the honest chain from behind. The chart is the probability that an attacker with a given share of the hash power ever catches up, for each number of confirmations. Slide the share towards 50% and watch the lines stop falling.'''),
    WIDGET('forklab'),
    TABLE(['Consensus', 'How a block is agreed', 'Strengths', 'Weaknesses'], [
        ['**Proof of work** (Bitcoin)', 'the first to find a valid hash wins; the valid chain with the most accumulated work is the one nodes follow', 'simple, open to anyone, proven under attack', 'enormous energy use; slow; large miners dominate'],
        ['**Proof of stake** (Ethereum since 2022)', 'validators who locked up (staked) coins are chosen to propose and vote; cheating loses the stake (**slashing**)', 'about 99% less energy; faster finality', 'wealth concentrates; more complex; "nothing at stake" had to be solved'],
        ['**Byzantine fault tolerance** (PBFT and Tendermint: voting among a known set of validators; Raft for crash faults, from [Distributed Systems](#distributed/consensus))', 'a known set of validators vote in rounds; a supermajority decides', 'fast, final in seconds, no mining', 'needs a known, limited set of participants: permissioned or semi-open'],
        ['**Proof of authority**', 'a few approved identities sign blocks', 'simple, cheap, fast', 'trusts the authorities; not decentralised'],
    ], 'Ways to agree on the next block'),

    H2('Keys, addresses and wallets', 'keys'),
    P('''On a public blockchain there is no account to open and no name to register. An identity **is** a key pair: a random 256-bit number is the **private key**; multiplying it by the curve's base point (**secp256k1**, the curve from [the asymmetric chapter](#crypto-asymmetric)) gives the **public key**; and the **address** that people send money to is, for older Bitcoin addresses, a *hash* of the public key (Bitcoin: RIPEMD-160 of SHA-256, then Base58Check or Bech32; Ethereum: the last 20 bytes of the Keccak-256 hash). For those older addresses, hashing the key shortens the address and adds a layer of protection: the public key is revealed only when the coins are spent. A Taproot address contains the public key itself. A **wallet** is just software that stores the private keys and signs transactions. The coins are never "in" the wallet; they are records on the chain that only your key can spend.'''),
    RUN('''
    import hashlib

    p = 2**256 - 2**32 - 977                                           # secp256k1
    n = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
    G = (0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
         0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8)

    def add(P, Q):
        if P is None: return Q
        if Q is None: return P
        (x1, y1), (x2, y2) = P, Q
        if x1 == x2 and (y1 + y2) % p == 0: return None
        s = (3 * x1 * x1) * pow(2 * y1, -1, p) % p if P == Q else (y2 - y1) * pow(x2 - x1, -1, p) % p
        x3 = (s * s - x1 - x2) % p
        return x3, (s * (x1 - x3) - y1) % p

    def mul(k, P):
        result = None
        while k:
            if k & 1: result = add(result, P)
            P = add(P, P)
            k >>= 1
        return result

    def address_from(private):                                         # SIMPLIFIED: real chains use RIPEMD-160 / Keccak-256 and a checksum encoding
        x, y = mul(private, G)
        public = b"\\x04" + x.to_bytes(32, "big") + y.to_bytes(32, "big")        # the uncompressed public key, 65 bytes
        return public, hashlib.sha256(public).hexdigest()[:40]

    private = 0x1E99423A4ED27608A15A2616A2B0E9E52CED330AC530EDCC32C8FFC6A526AEDD     # an example number; a real one comes from a CSPRNG
    public, address = address_from(private)
    print("private key : 256 bits  (secret)")
    print("public key  :", len(public), "bytes ->", public.hex()[:24] + "…")
    print("address     :", address, "(a 20-byte hash of the public key)")

    # The "brainwallet" mistake: a private key chosen from a phrase anyone can guess
    weak = int.from_bytes(hashlib.sha256(b"password123").digest(), "big") % n
    print("brainwallet 'password123' gives the address:", address_from(weak)[1], " <- bots check these phrases all day")
    '''),
    P('''The private key *is* the money, and the only protection is its entropy and its secrecy. There is no bank, no reset, no refund: lose the key and the coins are gone; leak it and they are taken. That puts [the foundations chapter](#crypto)'s lessons at the centre. A key made from a guessable phrase (a **brainwallet**) is emptied within seconds by bots; a key from a weak random-number generator has lost real money more than once (Android's `SecureRandom` in 2013; the Profanity vanity-address tool in 2022). Several practices exist for exactly this reason. They follow the drawing of the seed.'''),
    P('''All of a wallet's keys come from one random number, through two standard steps. This is why the seed phrase is the whole wallet:'''),
    ASCII('''
      ⟪y:128-256 bits of entropy⟫ ──▶ ⟪b:12-24 words⟫ (BIP-39) ──▶ ⟪b:512-bit seed⟫ ──▶ ⟪c:master key⟫ (BIP-32)
                                                                               │
                           ┌───────────────────────────────────────────────────┤
                           ▼                              ▼                    ▼
                     child key #0                   child key #1         child key #2     ⟪d:...⟫
                           │                              │                    │
                    public key ──▶ hash ──▶ ⟪g:address 0⟫   ⟪g:address 1⟫           ⟪g:address 2⟫

      ⟪d:The words ARE the wallet: anyone who sees them can regenerate every key.⟫
      ⟪d:Write them down, keep them offline, and never type them into a website.⟫
    '''),
    UL('**Seed phrases (BIP-39).** A wallet generates 128 to 256 bits of entropy and encodes it as 12 to 24 words from a list of 2,048, with a checksum. Write the words down: they regenerate *every* key the wallet will ever make, through a tree derivation called an HD wallet (BIP-32). Whoever sees them owns everything, so never type them into a website.',
       '**Hardware wallets** keep the keys in a secure element that signs but never reveals them (the HSM idea from [the PKI chapter](#crypto-pki), in your pocket).',
       '**Multisignature** wallets need *m* of *n* keys to spend (2 of 3, say), so no single stolen key is enough, and one lost key is survivable: dual control, applied to money.',
       '**Custodial** services (an exchange) hold the keys for you: easier, but you now trust them, and exchange failures (Mt. Gox, 2014) have lost customers\' funds. "Not your keys, not your coins" is the slogan for the trade-off.'),

    H2('Transactions: signed, checked and ordered', 'tx'),
    P('''A transaction says *"move this much from this address to that one"* and is **signed with the sender's private key**. Every node checks the same four things before it accepts one: the signature is valid for the sender's public key; for an older Bitcoin address, the public key hashes to the sender's address, and a Taproot spend shows the public key itself; the sender has enough balance; and the transaction has not been seen before (a **nonce** or a sequence number, or in Bitcoin the rule that each output can be spent only once). Bitcoin tracks unspent outputs (the **UTXO** model); Ethereum tracks account balances. This is the same logic in a few lines, with real Ed25519 signatures in your browser:'''),
    JSRUN('''
    const enc = new TextEncoder();
    const hex = (b) => [...new Uint8Array(b)].map((x) => x.toString(16).padStart(2, '0')).join('');
    const unhex = (s) => Uint8Array.from(s.match(/../g).map((h) => parseInt(h, 16)));
    const sha = async (s) => hex(await crypto.subtle.digest('SHA-256', enc.encode(s)));

    async function wallet() {
      const kp = await crypto.subtle.generateKey({ name: 'Ed25519' }, true, ['sign', 'verify']);
      const pub = hex(await crypto.subtle.exportKey('raw', kp.publicKey));
      return { ...kp, pub, address: (await sha(pub)).slice(0, 16) };      // the address is a hash of the public key
    }
    const alice = await wallet(), bob = await wallet(), mallory = await wallet();
    const balances = { [alice.address]: 10, [bob.address]: 0 };
    const nextNonce = { [alice.address]: 0 };
    const body = (t) => `${t.from}>${t.to}:${t.amount}#${t.nonce}`;

    async function pay(w, to, amount, nonce) {
      const t = { from: w.address, to, amount, nonce, pub: w.pub };
      t.sig = hex(await crypto.subtle.sign('Ed25519', w.privateKey, enc.encode(body(t))));
      return t;
    }
    async function accept(t) {                                              // what every node does with a transaction
      const key = await crypto.subtle.importKey('raw', unhex(t.pub), 'Ed25519', false, ['verify']);
      if ((await sha(t.pub)).slice(0, 16) !== t.from) return 'rejected: public key does not match the sender address';
      if (!(await crypto.subtle.verify('Ed25519', key, unhex(t.sig), enc.encode(body(t))))) return 'rejected: bad signature';
      if (t.nonce !== (nextNonce[t.from] ?? 0)) return 'rejected: wrong nonce (replay or gap)';
      if ((balances[t.from] ?? 0) < t.amount) return 'rejected: insufficient balance';
      balances[t.from] -= t.amount;
      balances[t.to] = (balances[t.to] ?? 0) + t.amount;
      nextNonce[t.from] = t.nonce + 1;
      return 'accepted';
    }

    const t1 = await pay(alice, bob.address, 4, 0);
    console.log('alice pays bob 4        :', await accept(t1));
    console.log('the same one replayed   :', await accept(t1));
    console.log('mallory pretends to be alice:', await accept({ ...(await pay(mallory, mallory.address, 5, 0)), from: alice.address }));
    console.log('amount edited 4 -> 9    :', await accept({ ...(await pay(alice, bob.address, 4, 1)), amount: 9 }));
    console.log('alice pays bob 20       :', await accept(await pay(alice, bob.address, 20, 1)));
    console.log('balances (alice, bob)   :', balances[alice.address], balances[bob.address]);
    ''', browser=True),
    P('''Each rejection is one of the earlier chapters at work. The forged sender fails because the key does not hash to the address; the edited amount fails because a signature covers every field (integrity); the replay fails because of the nonce (freshness, which a signature alone does not give); the overspend fails because of the ledger rule. The one thing no signature can stop is the **double spend**: signing two valid transactions that spend the same coins and sending them to different parts of the network. That is the problem the chain, and its consensus, exists to solve: whichever transaction ends up in the agreed history wins, and the other is rejected for lack of balance.'''),

    H2('Smart contracts and what they add', 'contracts'),
    P('''A **smart contract** is a program stored on the chain, run by every node, whose result everyone must agree on. Ethereum's contracts run on the EVM and pay **gas** for every step so that no one can loop forever. The file below is **Solidity**, the language of those contracts. Because the chain is append-only, a deployed contract usually **cannot be patched**, and because it holds money, bugs are attacked within minutes. The famous case is **reentrancy**: a contract sends money to the caller *before* updating its own records, and the caller's code calls back in and withdraws again, and again. The DAO lost tens of millions of dollars this way in 2016. Spot the bug:'''),
    FILE('Wallet.sol', '''
    // VULNERABLE: the external call happens before the balance is zeroed
    function withdraw() public {
        uint amount = balances[msg.sender];
        (bool ok, ) = msg.sender.call{value: amount}("");   // the caller's code runs HERE and can call withdraw() again
        require(ok);
        balances[msg.sender] = 0;
    }

    // FIXED: checks, then effects, then interactions
    function withdraw() public {
        uint amount = balances[msg.sender];
        balances[msg.sender] = 0;                            // update the state first
        (bool ok, ) = msg.sender.call{value: amount}("");
        require(ok);
    }
    '''),
    P('''Contracts also cannot see the outside world: they need an **oracle** to feed in a price or a result, and the oracle becomes the trusted party the blockchain was meant to remove. Treat a contract like any security-critical code: tests, formal checks where possible, independent audits, small value at first, and a plan for the day it fails (a pause switch, which of course reintroduces some trust).'''),

    H2('How blockchains fail', 'attacks'),
    TABLE(['Attack or failure', 'What happens', 'Real example', 'Defence'], [
        ['**51% attack**', 'a majority of mining power rewrites recent blocks and double-spends', 'Ethereum Classic, Bitcoin Gold', 'more confirmations; chains with large honest power; proof of stake with slashing'],
        ['**Double spend**', 'the same coins are spent twice before the network settles', 'fast-payment shops accepting zero-confirmation transactions', 'wait for confirmations; finality'],
        ['**Sybil / eclipse**', 'an attacker floods the network with fake nodes, or isolates a victim from honest peers', 'eclipse attacks on Bitcoin and Ethereum nodes', 'peer diversity; fixed connection rules'],
        ['**Weak or reused randomness**', 'predictable private keys or reused ECDSA nonces', 'Android `SecureRandom` 2013; Profanity 2022', 'a CSPRNG; deterministic nonces; hardware'],
        ['**A lying signing screen**', 'the people who hold the keys approve a transaction that is not the one their screen shows', 'Bybit 2025: changed code in the web page of its wallet service, about $1.5 billion', 'a hardware wallet that decodes and shows what it signs; a second look on an independent device'],
        ['**Stolen keys and seed phrases**', 'phishing, malware, clipboard hijackers that swap an address, fake wallet apps, SIM swaps (taking over a phone number so a login code arrives at the attacker) against exchange accounts', 'countless; the dominant loss in practice', 'hardware wallets, multisig, checking addresses, never sharing a seed'],
        ['**Smart-contract bugs**', 'reentrancy, access-control mistakes, arithmetic errors', 'The DAO 2016', 'audits, formal verification, small deployments'],
        ['**Bridge and validator compromise**', 'the keys or logic that move assets between chains are attacked', 'Ronin 2022 (validator keys stolen, about $600 million); Wormhole 2022 (a signature-verification flaw)', 'more validators, hardware keys, rigorous verification'],
        ['**Deanonymisation**', 'transaction graphs link addresses to people through exchanges and patterns', 'routine blockchain analytics', 'treat the ledger as public; privacy tools carry legal risk'],
    ], 'Where blockchains go wrong'),
    P('''Notice the pattern again. The hash chain and the signatures held up. The losses are almost all **keys, randomness, code and people**: the bottom rows of the attack table in [Cryptography Foundations](#crypto).'''),

    H2('When is a blockchain the right tool?', 'fit'),
    P('''A blockchain is **slow, expensive and public** compared with a database, and it only pays off in one situation: **several parties who do not trust each other need to share one history, and there is no trusted party they would all accept to keep it.** Ask in order:'''),
    OL('Do you need a **shared** record, written by more than one party? If one organisation writes it, use a database.',
       'Do those parties **distrust** one another, or is there no referee they would all accept? If a trusted operator will do, use a database with an audit log.',
       'Do you need **tamper evidence** without a trusted operator? A signed, hash-chained log gives you that cheaply without any consensus.',
       'Can you tolerate **public data, slow writes, fees, and no deletion**? Immutability conflicts with the right to erasure, and with fixing mistakes.'),
    P('''Most "blockchain" use cases fail question 2 and are better served by the cheapest piece of the design, the **hash-chained log**. This is how a tamper-evident audit log for your own servers works; each line's hash covers the line and the hash before it, so changing or deleting a line breaks every later one. It is also close to how Certificate Transparency logs, Git history and `immudb`-style databases work:'''),
    RUN('''
    import hashlib

    def chain_log(lines):
        prev, out = "0" * 64, []
        for line in lines:
            prev = hashlib.sha256((prev + line).encode()).hexdigest()
            out.append((line, prev))
        return out

    def verify_log(entries):
        prev = "0" * 64
        for i, (line, digest) in enumerate(entries):
            prev = hashlib.sha256((prev + line).encode()).hexdigest()
            if prev != digest:
                return i
        return None

    log = chain_log(["02:14 login ok root", "02:15 sudo cat /etc/shadow", "02:19 logout root"])
    print("log is intact:", verify_log(log) is None, "  head hash:", log[-1][1][:16] + "…")

    forged = list(log)
    forged[1] = ("02:15 ls", forged[1][1])                          # an intruder rewrites the incriminating line
    print("first broken entry after tampering:", verify_log(forged))
    print("Publish or sign the head hash somewhere else, and the intruder cannot rebuild the tail either.")
    '''),

    ]

blocks += [
    H2('Practice', 'practice'),
    EX('blockchain-ex-verify-chain', 'Find the first tampered block', 'py',
       '''Each block is a dict with `index`, `prev`, `data` and `nonce`; its hash is the SHA-256 hex of `f"{index}|{prev}|{data}|{nonce}"`, and a block is valid only if that hash starts with `ZEROS` zeros. Write `first_bad_block(chain)` that returns the **index of the first invalid block**, or `None` if the chain is sound. A block is bad if its `prev` is not the hash of the block before (the first block's `prev` must be 64 zeros) or its own hash lacks the required zeros.''',
       '''
       import hashlib

       ZEROS = "000"

       def block_hash(b):
           return hashlib.sha256(f"{b['index']}|{b['prev']}|{b['data']}|{b['nonce']}".encode()).hexdigest()

       def first_bad_block(chain):
           prev = "0" * 64
           for b in chain:
               if b["prev"] != prev or not block_hash(b).startswith(ZEROS):
                   return b["index"]
               prev = block_hash(b)
           return None

       def mine(b):
           while not block_hash(b).startswith(ZEROS):
               b["nonce"] += 1
           return b

       chain, prev = [], "0" * 64
       for i, data in enumerate(["alice pays bob 5", "bob pays carol 2", "carol pays dan 1"]):
           chain.append(mine({"index": i, "prev": prev, "data": data, "nonce": 0}))
           prev = block_hash(chain[-1])
       print(first_bad_block(chain))
       chain[1]["data"] = "bob pays carol 200"
       print(first_bad_block(chain))
       ''',
       hints=['Walk the chain once, keeping the previous block\'s hash in a variable that starts as `"0" * 64`.', 'A block is bad if its `prev` does not equal that variable, or its own hash does not start with `ZEROS`.'],
       why='''Notice that the edited block is reported, not the one after it: its own proof of work fails first. An attacker who also re-mines block 1 gets caught one block later, because block 2's `prev` no longer matches, and so on down the chain: the cost of tampering grows with every block that follows.''',
       starter='''
       import hashlib

       ZEROS = "000"

       def block_hash(b):
           return hashlib.sha256(f"{b['index']}|{b['prev']}|{b['data']}|{b['nonce']}".encode()).hexdigest()

       def first_bad_block(chain):
           return None

       def mine(b):
           while not block_hash(b).startswith(ZEROS):
               b["nonce"] += 1
           return b
       ''',
       check='''
       def build(items):
           chain, prev = [], "0" * 64
           for i, d in enumerate(items):
               chain.append(mine({"index": i, "prev": prev, "data": d, "nonce": 0}))
               prev = block_hash(chain[-1])
           return chain
       good = build(["a", "b", "c", "d"])
       assert first_bad_block(good) is None, "A sound chain returns None"
       t = build(["a", "b", "c", "d"]); t[2]["data"] = "x"
       assert first_bad_block(t) == 2, "Editing block 2 breaks block 2"
       r = build(["a", "b", "c", "d"]); r[1]["data"] = "y"; mine(r[1])
       assert first_bad_block(r) == 2, "Re-mining block 1 fixes it, but block 2 no longer links to it"
       s = build(["a", "b", "c"]); s[0]["prev"] = "1" * 64
       assert first_bad_block(s) == 0, "The first block must link to 64 zeros"
       '''),

    EX('blockchain-ex-merkle-root', 'Compute a Merkle root', 'py',
       '''Write `merkle_root(leaves)` for a list of byte strings: hash each leaf with SHA-256, then repeatedly hash neighbouring pairs (concatenate the two 32-byte digests, then hash). If a level has an odd number of hashes, pair the last one with itself. Return the root as a hex string. Print the root for the leaves `tx0` to `tx4`.''',
       '''
       import hashlib

       def merkle_root(leaves):
           level = [hashlib.sha256(x).digest() for x in leaves]
           while len(level) > 1:
               if len(level) % 2:
                   level.append(level[-1])
               level = [hashlib.sha256(level[i] + level[i + 1]).digest() for i in range(0, len(level), 2)]
           return level[0].hex()

       print(merkle_root([f"tx{i}".encode() for i in range(5)]))
       ''',
       hints=['Start with `level = [sha256(leaf) ...]`. While more than one hash remains, duplicate the last if the count is odd, then hash each pair `level[i] + level[i + 1]`.'],
       why='''Twenty lines of hashing give a fingerprint of the whole set. Because the same duplication rule is used by Bitcoin, one subtle quirk follows: a list with a repeated last element has the *same* root as the shorter list, which is a real vulnerability that Bitcoin handles with extra checks.''',
       starter='''
       import hashlib

       def merkle_root(leaves):
           return ""
       ''',
       check='''
       leaf = lambda n: [("tx%d" % i).encode() for i in range(n)]
       assert merkle_root(leaf(1)) == "95cd603fe577fa9548ec0c9b50b067566fe07c8af6acba45f6196f3a15d511f6", "One leaf: the root is its hash"
       assert merkle_root(leaf(2)) == "9db4d4c69f3d7236f4de569987d746845d8d85250703351226c5a3cdaf1f66ea", "Two leaves: hash of the two hashes joined"
       assert merkle_root(leaf(3)) == "726da7d399987671da491c4886e07dacd532fb6e7e48862732701d2443e3b532", "Three leaves: the odd one is paired with itself"
       assert merkle_root(leaf(5)) == "16eef23ee6e2c2a9a42a944da0f25b543af1d834b60e594d60c417ed4e38cb1a", "Five leaves"
       assert "16eef23e" in out, "Print the root for five leaves"
       '''),

    EX('blockchain-ex-find-nonce', 'Mine a block', 'py',
       '''Write `mine(data, zeros)` that finds the smallest integer `nonce` such that the SHA-256 hex digest of `data + str(nonce)` (the text of `data` followed by the decimal nonce) starts with `zeros` zero characters, and returns the nonce. Mine `"block 7 prev=ab12"` with 4 zeros and print the nonce.''',
       '''
       import hashlib

       def mine(data, zeros):
           nonce = 0
           while not hashlib.sha256((data + str(nonce)).encode()).hexdigest().startswith("0" * zeros):
               nonce += 1
           return nonce

       print(mine("block 7 prev=ab12", 4))
       ''',
       hints=['Try nonce 0, 1, 2, … and test the hash prefix with `startswith("0" * zeros)`.'],
       why='''About 16⁴ = 65,536 hashes on average were needed, and verifying the answer takes one. That asymmetry, expensive to find and cheap to check, is the entire design of proof of work. The same function with 8 zeros would take about 4 billion tries.''',
       starter='''
       import hashlib

       def mine(data, zeros):
           return 0
       ''',
       check='''
       import hashlib
       n = mine("block 7 prev=ab12", 4)
       assert hashlib.sha256(("block 7 prev=ab12" + str(n)).encode()).hexdigest().startswith("0000"), "That nonce does not give 4 leading zeros"
       assert n == 3143, "Return the smallest nonce. Expected 3143, got " + str(n)
       assert mine("x", 1) == mine("x", 1) and hashlib.sha256(("x" + str(mine("x", 2))).encode()).hexdigest().startswith("00"), "Must work for other data and difficulties"
       assert "3143" in out, "Print the nonce"
       '''),

    EX('blockchain-ex-right-tool', 'Does this need a blockchain?', 'think',
       '''Say whether each needs a blockchain, or something simpler, and why: (a) a hospital wants a tamper-evident log of who opened each patient record; (b) a group of competing shipping companies and customs agencies want one shared, trusted record of container handovers, with no single company in control; (c) a shop wants to store its customers\' order history; (d) a software team wants proof that a build artefact was not changed after release.''',
       '''(a) no: one operator writes it. A hash-chained, signed log (head hash published or stored off-site) gives tamper evidence at a fraction of the cost
(b) possibly yes: several parties, mutual distrust, and no neutral operator, so a shared ledger (probably permissioned, not public) can fit. Check first whether a neutral consortium database would do
(c) no: it is private data written by one party, and a blockchain conflicts with deleting customer data on request
(d) no: sign the artefact (Sigstore, `codesign`) and record it in a transparency log. That is signatures plus a Merkle log, with no consensus needed''',
       hints=['Use the four questions in the chapter: a shared record, mutual distrust with no referee, tamper evidence, and tolerance for public, slow, permanent data.'],
       why='''The cheap, boring part of the design, a hash-chained log with signatures, does most of the useful work in most cases. Consensus (the expensive part) is justified only when no one can be trusted to hold the log.'''),

    CHECK('blockchain-ch-blockchain-checkpoint', 'Blockchain checkpoint',
          Q('Why does editing an old block invalidate every later block?', [('Each block is encrypted with the previous one', False), ('Each block contains the hash of the previous block, so a change alters that hash and breaks the next link, cascading to the end', True), ('The nonce is shared', False), ('Blocks are signed by miners', False)],
            'The hash chain is the whole tamper-evidence mechanism: every block commits to its predecessor, and therefore to all history before it.'),
          Q('What does proof of work make expensive?', [('Reading the chain', False), ('Adding a block, and therefore rewriting history, because finding a hash below the target takes many attempts', True), ('Checking a signature', False), ('Generating an address', False)],
            'Finding a valid nonce takes about 16^d tries for d zero hex digits, but checking it takes one hash. An attacker must redo that work for every block they want to change.'),
          Q('Why is a Merkle proof short?', [('It only includes the root', False), ('It needs only the sibling hashes along one path to the root: about log2(n) hashes for n transactions', True), ('It compresses transactions', False), ('It uses a smaller hash', False)],
            'Each level of the tree needs one sibling hash to recompute the parent, so the proof grows with the depth of the tree, not the number of transactions.'),
          Q('Which statement about a blockchain address is correct?', [('It is the private key, base64-encoded', False), ('An older Bitcoin address is derived from a hash of the public key, and the private key must stay secret because it alone can spend the funds', True), ('It encrypts the transactions', False), ('It is assigned by the network', False)],
            'Identity is a key pair. An older Bitcoin address is a hash of the public key. A Taproot address contains the public key itself. Whoever holds the private key controls the coins, with no recovery.'),
          Q('A signed transaction is replayed to the network. What stops it from being accepted twice?', [('The signature expires', False), ('A nonce or sequence number (or spending an output once), because a signature alone does not prove freshness', True), ('The hash chain', False), ('Nothing', False)],
            'A valid signature is valid every time. Chains add a per-account nonce (Ethereum) or the single-spend rule (Bitcoin outputs).'),
          Q('Which statement best describes when a blockchain is the right tool?', [('Whenever you need a database', False), ('When several mutually distrusting parties must share one history and no trusted operator is acceptable', True), ('Whenever you want data to be private', False), ('Whenever you need speed', False)],
            'Blockchains are slow, public and permanent. They pay off only when the problem is shared record-keeping without a trusted referee; otherwise a signed, hash-chained log is cheaper.')),

    PROJECT('blockchain-pr-minichain', 'minichain: a tiny signed ledger', 'intermediate', 60,
            ['hash chains', 'proof of work', 'signatures', 'CLI design'],
            P('''Build `minichain.py`, a small program that keeps a ledger in a JSON file and refuses to accept anything that breaks the rules. It combines hashing, proof of work and signatures from this part of the book. It needs no network: the goal is to make every rule from this chapter a line of code you wrote.'''),
            H3('1. Blocks and the chain'),
            P('''A block holds an index, the previous hash, a list of transactions, a timestamp and a nonce. Write `block_hash`, `mine` (leading zeros, configurable) and `verify_chain`, which reports the **first** invalid block. Store the chain in `chain.json` and load it on every run.'''),
            H3('2. Wallets and signed transactions'),
            P('''Use `cryptography`'s Ed25519 to generate a wallet (`minichain.py new-wallet alice`), derive an address as a hash of the public key, and sign transactions as `from>to:amount#nonce`. Write `validate_transaction` to check the signature, that the key matches the address, the balance, and the nonce, exactly as the browser example did.'''),
            H3('3. Mempool, mining and balances'),
            P('''`minichain.py send alice bob 5` appends a signed transaction to a pending list; `minichain.py mine` takes the pending, valid transactions, includes a Merkle root of them in the block header, and mines. Compute balances by replaying the whole chain, and refuse a block that spends more than a sender has.'''),
            H3('4. Attack it'),
            P('''Write tests that (a) edit an old amount, (b) replay a transaction, (c) double-spend the same balance in two transactions, (d) forge a sender, and (e) re-mine an old block and show that the *next* block rejects it. Then add a second node that keeps its own chain file and accept the valid chain with the most accumulated work: you have just built the fork-choice rule.''')),

    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P("You can now explain a blockchain as hash-linked blocks, a Merkle tree, a consensus rule and signed transactions; build and verify a hash chain and compute Merkle roots and proofs; describe keys, addresses and wallets; name the main blockchain attacks and failures; and decide when a blockchain, or just a signed hash-chained log, is the right tool."),
    P("You have now followed cryptography from plaintext and ciphers through hashes, encryption, signatures and certificates to a system built from all of them. Where blockchains lost money, the cryptography mostly held. Keys, code and people did not. Next: [Threat Modelling: Think Before You Build](#sec-threat) is a way to find such weak places before others do. Then [Network Security Fundamentals](#netsec) applies the tools of this part to a network."),
]

terms = [
    ('blockchain', 'an append-only, tamper-evident, replicated log made of blocks linked by hashes and agreed by a consensus rule'),
    ('block (blockchain)', 'a batch of transactions plus the hash of the previous block, a nonce and other header fields'),
    ('hash chain', 'records each containing the hash of the previous one, so any change breaks every later link'),
    ('Merkle tree', 'a tree of hashes whose root commits to a whole set of items and gives short inclusion proofs'),
    ('Merkle root', 'the single hash at the top of a Merkle tree, stored in the block header'),
    ('proof of work', 'finding a nonce whose hash is below a target: costly to find, trivial to check'),
    ('nonce (mining)', 'the number miners vary to search for a hash below the target'),
    ('difficulty', 'how small the target is; Bitcoin adjusts it every 2,016 blocks to keep blocks about ten minutes apart'),
    ('proof of stake', 'a consensus method where validators lock up coins and lose them if they misbehave'),
    ('51% attack', 'controlling a majority of mining power so as to rewrite recent history and double-spend'),
    ('double spend', 'spending the same coins twice; the problem consensus exists to prevent'),
    ('wallet', 'software or hardware that stores private keys and signs transactions'),
    ('seed phrase', 'a list of 12 to 24 words (BIP-39) encoding the entropy from which all of a wallet\'s keys are derived'),
    ('UTXO', 'unspent transaction output: Bitcoin\'s model, where each output can be spent exactly once'),
    ('smart contract', 'a program stored and executed on a blockchain, whose result all nodes agree on'),
    ('reentrancy', 'a contract bug where a call back into the contract runs before its state is updated'),
    ('open public ledger', 'a blockchain that anyone can read, and in which anyone can take part'),
]

CHAPTER = chapter('blockchain', 'Blockchain',
                  'Build a hash chain, a Merkle tree and a miner; see how keys, addresses and signed transactions work; and learn how blockchains fail and when they are the right tool',
                  'crypto-modern', 130,
                  ['Explain a blockchain as hash-linked blocks, a Merkle tree, a consensus rule and signed transactions',
                   'Build and verify a hash chain in Python, and show why editing history is detected and expensive',
                   'Compute Merkle roots and proofs, and compare proof of work, proof of stake and permissioned consensus',
                   'Describe keys, addresses and wallets, why entropy and key custody decide who owns the coins, and how a signed transaction is checked',
                   'Name the main blockchain attacks and failures, and decide when a blockchain, or just a signed hash-chained log, is the right tool'],
                  blocks, terms, part='sec', file='41.08-blockchain.gm',
                  needs=['crypto-hashing', 'crypto-signatures', 'crypto-asymmetric'],
                  summary=[
                      'A blockchain is an append-only, tamper-evident, replicated log of blocks linked by hashes.',
                      'A Merkle tree commits to many transactions with one root, and a short proof shows that one of them is included.',
                      'Proof of work makes rewriting history expensive. Nodes follow the valid chain with the most accumulated work.',
                      'An address is derived from a key pair. An older Bitcoin address is a hash of the public key; a Taproot address contains the public key itself.',
                      'Most losses came from keys, code and people. A blockchain is the right tool only when several parties who distrust each other need one shared history.',
                  ])
