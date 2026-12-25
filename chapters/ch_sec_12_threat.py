from more import *

blocks = [
    P('[Blockchain](#blockchain) ended where the cryptography mostly held and the keys, the code and the people did not. Most security work happens after something has broken. **Threat modelling** happens before anything is built. You draw what you are planning, walk round it with a fixed list of nasty questions, and write down what you would hate to happen. It takes an afternoon, a pencil, and no special knowledge. It finds the mistakes that no scanner can find, because a scanner does not know what your system is for.'),
    H2('Four questions', 'questions'),
    P('Adam Shostack, who has taught this for twenty years, puts it like this.'),
    TABLE(['Question', 'What you produce'], [
        ['What are we working on?', 'a drawing'],
        ['What can go wrong?', 'a list of threats'],
        ['What are we going to do about it?', 'a decision for each: fix, avoid, accept, or hand to somebody else'],
        ['Did we do a good job?', 'a check, now and again after every larger change'],
    ]),
    P('Security is not a list of settings. Before you ask what can go wrong, answer three smaller questions. **What am I protecting?** Your files, accounts, keys, the NAS backups: these are the **assets**. **From whom?** An opportunistic scanner, a thief who steals the laptop, someone on the same Wi-Fi, a phishing email. **How would they get in?** Through the **attack surface**: open ports, installed software, reused passwords, people. The answers decide what is worth doing, because a control that stops one of these attackers may do nothing against the next.'),
    H2('Data-flow diagrams: draw where the data go', 'dfd'),
    P('A **data-flow diagram** needs four symbols. People and foreign systems are boxes. Programs are circles. Stored data are two parallel lines. Data on the move are arrows. Then add the fifth and most important line, a dashed one, wherever data pass from one zone of trust to another: from the internet to your server, from one customer to another, from an ordinary account to an administrator.'),
    P('Nearly everything interesting happens where an arrow crosses a dashed line. There, data arrive from somebody you do not control.'),
    ASCII('''
    ┌──────────┐        ╎        ╭─────────╮        ╎     ═══════════
    │  person  │ ───────╎──────▶ │ program │ ───────╎───▶  stored data
    └──────────┘        ╎        ╰─────────╯        ╎     ═══════════
      outside us     boundary       ours         boundary
    '''),
    H2('STRIDE: six nasty questions', 'stride'),
    P('STRIDE is a list from Microsoft, made in 1999 and still the best start. Each letter is the opposite of something you want.'),
    TABLE(['', 'Threat', 'You wanted', 'Ask'], [
        ['**S**', 'Spoofing', 'authenticity', 'Could somebody pretend to be this?'],
        ['**T**', 'Tampering', 'integrity', 'Could somebody change it on the way or in storage?'],
        ['**R**', 'Repudiation', 'accountability', 'If somebody denies having done it, can we show otherwise?'],
        ['**I**', 'Information disclosure', 'confidentiality', 'Could somebody read what is not meant for them?'],
        ['**D**', 'Denial of service', 'availability', 'Could somebody make it stop working?'],
        ['**E**', 'Elevation of privilege', 'authorisation', 'Could somebody do what only others may do?'],
    ]),
    P('Not every question suits every symbol. A person cannot be “disclosed”, and an arrow cannot gain privileges. The lab knows which ones make sense. Walk round the shop, read the threats, and only then look at the list of controls.'),
    WIDGET('threatlab'),
    P('One of the controls in the lab is passkeys for customers and staff: a login that uses a key pair instead of a password, which [Authentication: Passwords, Passkeys and Tickets](#sec-identity/passkeys) explains.'),
    TABLE(['Try', 'And think about'], [
        ['Switch on only TLS, which many people call “making it secure”', 'How many threats are left?'],
        ['Find the three controls that reduce the total risk most', 'Is it the three you would have built first?'],
        ['Look for a threat that no control answers', 'What would you do about it, and who decides?'],
        ['Compare the shop and the support tool', 'Which one would you attack, and which one gets more attention in most companies?'],
    ]),
    H2('Ranking risks: how bad is it?', 'risk'),
    P('Thirty-nine threats are too many for one week. Sort them. Risk combines how **likely** something is with how much it would **hurt**. Three steps for each are enough: low, middle, high. More precise numbers only pretend to know what nobody knows. One of the names in the exercise below is passkeys: a login that uses a key pair instead of a password, which [Authentication: Passwords, Passkeys and Tickets](#sec-identity/passkeys) explains.'),
    EX('secth-ex-rank', 'Sort the list', 'py',
       'Each threat is a dictionary with `name`, `likely` and `impact` (1 to 3), and `cost`, the days needed to fix it. Write `plan(threats, days)`: go through the threats from the highest risk (likely × impact) to the lowest, the cheaper one first if two are equal, and pick each one that still fits into the remaining days. Return the names in that order.',
       '''
       def plan(threats, days):
           chosen = []
           for t in sorted(threats, key=lambda t: (-t["likely"] * t["impact"], t["cost"])):
               if t["cost"] <= days:
                   days -= t["cost"]
                   chosen.append(t["name"])
           return chosen
       ''',
       hints=['Sort by a tuple: negative risk, then cost.', 'If one does not fit, look at the next. Do not stop.'],
       starter='def plan(threats, days):\n    return [t["name"] for t in threats]',
       check='''
       T = [dict(name="audit", likely=2, impact=2, cost=5), dict(name="passkeys", likely=3, impact=3, cost=4), dict(name="owner check", likely=3, impact=3, cost=1), dict(name="quota", likely=2, impact=2, cost=2)]
       assert plan(T, 7) == ["owner check", "passkeys", "quota"]
       assert plan(T, 3) == ["owner check", "quota"]
       assert plan(T, 0) == []
       ''',
       why='The list is a decision and not a truth: likelihood and impact are estimates. Its value is that everybody can see why something comes later. Write down what was left out, too, because leaving it out is a decision as well.'),
    P('For every threat there are four honest answers. **Fix** it. **Avoid** it by dropping the feature: data you never collect cannot be stolen. **Hand it over**, for example to a payment provider or an insurance. Or **accept** it, in writing, with the name of the person who accepts it. “We did not think of it” is not on the list, and after this chapter you cannot say it any more.'),
    H2('Design principles: build it so that mistakes hurt less', 'principles'),
    TABLE(['Principle', 'In practice'], [
        ['Least privilege', 'The support tool may read orders and not change prices. The backup job may write and not delete.'],
        ['Refuse by default', 'Everything that is not allowed is forbidden, including the page somebody adds next year.'],
        ['Check in one place', 'One function decides who may see an order, and every page calls it.'],
        ['More than one layer', 'If the password is stolen, the second factor holds: a second kind of proof, such as a code from a phone. If that fails, the audit log tells you.'],
        ['Fail closed', 'If the permission service does not answer, the answer is no.'],
        ['Keep it small', 'Every feature, open port and dependency is something to defend.'],
        ['Assume you will be broken into', 'So: separate networks, short-lived keys, logs somewhere else, a backup that was tested.'],
    ]),
    RUN('''
    ORDERS = {17: {"owner": "ari", "total": 40}, 18: {"owner": "dana", "total": 95}}

    def rights(user):                     # sometimes the permission service is down
        if user == "crash":
            raise ConnectionError("no answer")
        return {"mina": {"support"}}.get(user, set())

    def open_version(user, number):       # fails open
        try:
            if ORDERS[number]["owner"] != user and "support" not in rights(user):
                return "forbidden"
        except ConnectionError:
            pass
        return ORDERS[number]

    def closed_version(user, number):     # fails closed
        try:
            allowed = ORDERS[number]["owner"] == user or "support" in rights(user)
        except (ConnectionError, KeyError):
            allowed = False
        return ORDERS[number] if allowed else "not found"

    for user in ["dana", "ari", "mina", "crash"]:
        print(f"{user:6} open: {str(open_version(user, 18)):34} closed: {closed_version(user, 18)}")
    '''),
    P('Look at the last line. An attacker does not need to break the permission service. Overloading it is enough. The OWASP list of 2025 has a category of its own for this, *Mishandling of Exceptional Conditions*. Notice also that the closed version says “not found” instead of “forbidden”. The second answer would confirm that order 18 exists.'),
    H2('People are part of the system', 'people'),
    P('Your diagram has a box called “support staff”. Somebody will phone them, sound desperate, and ask to have an address changed. No arrow in the drawing shows that call. Add it. For every role ask: what can this person do, who could talk them into it, and what would they have to notice? Then change the process, not the person: a callback to the number on file, a second pair of eyes for refunds above a limit. “Be careful” is not a control.'),
    H2('Write abuse stories', 'stories'),
    P('Requirements describe what users want: “As a customer I can change my delivery address.” Write down its evil twin: “As a thief I change the delivery address of an order that is already paid.” Now it is obvious what is missing, namely a confirmation to the old address and a lock after dispatch. Ten such stories fit on one page, and testers can turn each into a test.'),
    H2('Practice', 'practice'),
    CHECK('secth-check', 'Check your understanding',
          Q('Where in a data-flow diagram do you look first?', [('Where an arrow crosses a trust boundary', True), ('At the largest circle', False), ('At the database', False)], 'There, data arrive from somebody you do not control.'),
          Q('A customer changes the order number in the address bar and sees somebody else’s order. Which letter is it?', [('I, information disclosure', True), ('S, spoofing', False), ('D, denial of service', False)], 'The customer is who they say they are. The program does not check whose order it is.'),
          Q('Your manager decides to live with a risk. What should you have?', [('A written note with name, date and reason', True), ('Nothing, it is their decision', False)], 'Accepting is a legitimate answer. Forgetting is not.'),
          Q('The login service is down. What should the application do with a request that needs a permission check?', [('Refuse it', True), ('Let it through and log it', False)], 'Otherwise overloading the login service becomes the attack.')),
    PROJECT('secth-project', 'Model something you use', 'basics', 75, ['threat modelling', 'diagrams', 'writing'],
            H3('Draw it'), P('Choose your home network, a club’s website, or a project from this book. Draw boxes, circles, stores and arrows, and the dashed lines. One page.'),
            H3('Ask'), P('Go through every element with the letters that suit it. Write at least fifteen threats as concrete sentences: who does what, and what happens then.'),
            H3('Decide'), P('Give each a risk from 1 to 9. Choose fix, avoid, hand over or accept for the ten highest. Do one of the fixes this week.')),
    H2('See it for real: a model as a text file', 'real'),
    P('OWASP Threat Dragon is a free drawing program for such models. If you prefer text that lives next to your code, `pytm` describes the system in Python and produces the drawing and a list of threats.'),
    FILE('shop.py', '''
    # python3 -m pip install pytm
    from pytm import TM, Actor, Boundary, Dataflow, Datastore, Server

    tm = TM("Shop", description="Orders and support", isOrdered=True)
    internet, inside = Boundary("Internet"), Boundary("Our servers")
    customer, web, db = Actor("Customer"), Server("Web app"), Datastore("Orders")
    customer.inBoundary, web.inBoundary, db.inBoundary = internet, inside, inside

    login = Dataflow(customer, web, "Login and orders")
    login.protocol, login.isEncrypted = "HTTPS", True
    query = Dataflow(web, db, "Queries")
    query.isEncrypted = False
    tm.process()                       # python3 shop.py --dfd | dot -Tpng -o shop.png
    '''),
    P('The [Threat Modeling Manifesto](https://www.threatmodelingmanifesto.org/) fits on one page. The [OWASP cheat sheet](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html) has a compact procedure.'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Your drawing shows where data crosses from one place to another. Next: [Network Security Fundamentals](#netsec) puts the first controls on those lines. [Authentication: Passwords, Passkeys and Tickets](#sec-identity) is the answer to the first letter.'),
]

CHAPTER = chapter('sec-threat', 'Threat Modelling: Think Before You Build',
                  'Draw a system, walk round it with six nasty questions, and decide what to fix first.', 'blockchain', 35,
                  ['Say what you protect, from whom, and how they could get in', 'Draw a data-flow diagram with trust boundaries', 'Find threats with STRIDE', 'Rank risks and choose an answer for each', 'Design programs that fail closed'],
                  blocks, [('threat model', 'a drawing of a system with a list of what can go wrong and what is done about it'),
                           ('attack surface', 'everything an attacker can try to interact with: open ports, software, accounts, people'),
                           ('trust boundary', 'a line across which data come from somebody you do not control'),
                           ('STRIDE', 'six kinds of threat: spoofing, tampering, repudiation, information disclosure, denial of service, elevation of privilege'),
                           ('fail closed', 'refusing when a check cannot be carried out'),
                           ('abuse story', 'a requirement written from the attacker’s point of view')],
                  level='core', part='sec', file='42.04-threat.gm',
                  needs=['py-data', 'sql', 'http'],
                  summary=[
                      'Threat modelling draws a system, walks round it with a fixed list of questions, and writes down what you would hate to happen, before anything is built.',
                      'A data-flow diagram uses boxes, circles, stores and arrows, and a dashed trust boundary wherever data come from somebody you do not control.',
                      'STRIDE asks six questions: spoofing, tampering, repudiation, information disclosure, denial of service and elevation of privilege.',
                      'Risk combines how likely something is with how much it would hurt. The four honest answers are fix, avoid, hand over, or accept in writing.',
                      'Design so that mistakes hurt less: least privilege, refuse by default, fail closed, and more than one layer.',
                  ])
