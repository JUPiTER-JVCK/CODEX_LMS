from lib import *

blocks = [
    P("[Web APIs](#apis) filled every answer with objects of a certain shape. A JavaScript function can be called with an object of any shape. TypeScript checks how the program uses those shapes before it runs. The generated JavaScript still needs a runtime check at boundaries such as an HTTP response or a local JSON file."),
    CALLOUT('note', 'Types disappear at runtime', 'An annotation records what the checker knows. Use a parser or a guard to establish facts about values that arrive from outside the program.'),
    TABLE(['Shape', 'Example', 'Use it for'], [
        ['Primitive', 'string, number, boolean', 'One value'],
        ['Array and tuple', 'string[], [string, number]', 'A list or a fixed-position record'],
        ['Object', '{ id: string; online?: boolean }', 'Named fields with optional presence'],
        ['Union and intersection', 'Ready | Failed, Device & Tagged', 'One of several alternatives, or both contracts together'],
    ]),
    H2('Interfaces and type aliases: describe a contract', 'contracts'),
    P('''An **interface** names an object contract and can be extended. A **type alias** can also name tuples, unions and mapped types. A **mapped type** builds a new object type by walking the keys of another. An optional property can be absent. A readonly property prevents reassignment through that view; an object can still change through another mutable reference.'''),
    CODE('ts', '''
    interface Device {
      readonly id: string;
      online?: boolean;
    }
    type Tagged = { tags: string[] };
    type TaggedDevice = Device & Tagged;
    const choices = ["online", "offline"] as const;
    const labels = { online: "Ready", offline: "Away" } satisfies Record<typeof choices[number], string>;
    '''),
    P('''`as const` on `choices` makes TypeScript treat `"online"` and `"offline"` as those two literal strings, not as `string`. `typeof choices[number]` is then `"online" | "offline"`. `Record<K, V>` is an object type whose keys are `K` and whose values are `V`. `satisfies` checks that `labels` matches that record type, and still keeps the narrower type of the object you wrote.'''),
    H3('Read a type error from the inside out'),
    P('A dashboard labels a switch as online even though the API sent `"false"`. Compare a string containing five letters with the boolean value. Both look plausible in a log. Which branch does JavaScript take?'),
    JSRUN('''
    for (const online of ["false", false, undefined]) {
      console.log(typeof online, online ? "up" : "down");
    }
    ''', 'string up\nboolean down\nundefined down'),
    P('A non-empty string is truthy. A missing value follows the same branch as a real negative even though it might mean “never measured”. Represent all three cases before writing the view. The following local TypeScript snippet deliberately includes one mistake.'),
    CODE('ts', '''
    function statusText(d: Device) {
      if (d.online === undefined) return "unmeasured";
      return d.online ? "up" : "down";
    }

    const report = { id: "r1", online: "false" };
    statusText(report);
    '''),
    ANAT('Read the compiler’s explanation', [
        ('Argument of type …', 'Start with the supplied expression, here `report`.'),
        ('parameter of type Device', 'This is the contract at the call site.'),
        ('property online', 'The ID matched. Follow the error down to this field.'),
        ('string', 'The supplied value contains text where a boolean was expected. Fix the producer or parse the value.'),
    ]),
    P('Change the string to `false`. Then remove the property altogether. The first edit displays “down” and the second “unmeasured”. Optional means the field may be missing. Turn on `exactOptionalPropertyTypes` to distinguish omission from explicitly writing `undefined` when the declared value type excludes it.'),
    H2('Structural typing: what exactly has the compiler promised?', 'assignability'),
    P('A device card displays a name and an online indicator. The inventory service returns thirty fields for each device. Should the card’s author have to describe all thirty? Consider what happens when a future version of the service stops reporting the purchase order. A display that never used that field should be able to keep working.'),
    P('In TypeScript an object type describes the properties a caller can rely on. Think of a value moving through a doorway. To call the following function, the value needs a string name and a boolean status. The function can use either property without asking again. The manufacturer, serial number and date of purchase play no part in the calculation.'),
    CODE('ts', '''
    type Card = { name: string; online: boolean };

    function label(card: Card) {
      return card.name + (card.online ? " up" : " down");
    }

    const item = { name: "Hall", online: true, rack: 4 };
    const text = label(item);
    const view: Card = item;
    '''),
    P('The assignment on the last line gives us a narrower view of the same object. The checker will object to `view.rack` because the declared contract does not promise a rack. The object itself still contains that property. Serialising the view would include it. To send only the displayed fields, build a new object that selects exactly those two fields.'),
    H3('Compare shapes instead of names'),
    CODE('ts', '''
    const observed = { id: "r1", online: true, rack: 7 };
    const device: Device = observed;
    observed.online = false;
    console.log(device.online);
    '''),
    P('This assignment succeeds because the required shape is present. Both variables refer to the same object, so the log prints false.'),
    H3('Why a literal can behave differently'),
    P('Try passing `{ name: "Hall", online: true, rack: 4 }` directly to `label`. In this position, as when it is assigned directly to a declared type such as `Device`, a fresh object literal receives an extra check for unexpected properties. The checker has a good opportunity to catch a spelling mistake when the object is written specifically for the call. In contrast, a previously created inventory record can have many legitimate uses beyond this card.'),
    P('Remove `online` from `item`, in the program with `label`, and try again. Now even the variable fails the check. Extra information and missing required information create different problems. The function body tells you why. Without a boolean it cannot tell a known offline device from a value that never supplied its status.'),
    H2('Narrow a union', 'narrowing'),
    P('''A literal tag such as `state` makes a **discriminated union**: several object types that share one field whose value says which alternative this is. A switch on the tag tells the checker which fields exist in each case. Assign what remains to never to find a newly added case that the switch forgot. The type `never` has no possible values, so the assignment type-checks only when no case is left.'''),
    CODE('ts', '''
    type Result =
      | { state: "ready"; devices: string[] }
      | { state: "failed"; reason: string };

    function label(result: Result): string {
      switch (result.state) {
        case "ready": return result.devices.join(", ");
        case "failed": return result.reason;
        default: {
          const unexpected: never = result;
          return unexpected;
        }
      }
    }
    '''),
    WIDGET('tsnarrow'),
    H3('Make a new case break the build'),
    P('Select `retrying` in the lab. A retrying operation has an attempt count but no device list or final reason. Extend `Result` with `| { state: "retrying"; attempt: number }` before its terminating semicolon. The old default now receives a real value. That makes the assignment to `never` fail at compile time.'),
    CODE('ts', '''
    // Add this branch before default inside label.
    case "retrying": return "Attempt " + result.attempt;
    '''),
    P('Check **Handle retrying** and trace the remaining possibilities. A default branch that always returned “unknown” would have hidden this new case. Exhaustiveness is especially useful when a protocol gains a state and several screens must change together.'),
    H2('State as a union: making impossible screens difficult to describe', 'state-union'),
    P('A device panel can be waiting for a reply, showing a device or explaining a failure. Begin with three independently editable properties. A boolean says whether the panel is loading. A device and an error message can each be present or absent. How many combinations have we given the caller?'),
    P('There are two choices for each property, so there are eight combinations if we consider only presence. Some are easy to draw. A spinner alone makes sense. A device alone makes sense. Now draw a screen with the spinner, a device and an error all at once. Is that a stale device after a refresh failure, or did somebody forget to clear two properties?'),
    CODE('ts', '''
    type Panel =
      | { tag: "waiting" }
      | { tag: "ready"; device: { name: string } }
      | { tag: "failed"; reason: string };

    function caption(panel: Panel): string {
      switch (panel.tag) {
        case "waiting": return "Looking up device";
        case "ready": return panel.device.name;
        case "failed": return panel.reason;
      }
      const unhandled: never = panel;
      return unhandled;
    }
    '''),
    P('The shared property `tag` tells the checker which properties travel together. Inside the ready case, every remaining possibility has a device. The return leaves the function, removing that possibility from the code below. After the third return there should be no possible panel left. [Narrow a union](#typescript/narrowing) uses the type `never` for that empty set.'),
    H3('A new requirement becomes a useful error'),
    P('The same check with `never` is in [Narrow a union](#typescript/narrowing): add a fourth member and the assignment fails until the new case is handled. Here, add a member with tag `refreshing` and an old device. Before editing the function, predict where the checker will complain. That is a useful reminder to decide what a person should see during refresh.'),
    P('A union cannot settle that design decision for you. It gives you a precise place to record the outcome and a way to locate other code that relied on the old list being complete. If the interface really can show stale data alongside a warning, give that state a name and make both pieces required there.'),
    H2('Generic functions preserve relationships', 'generics'),
    P('''A **generic** function describes how the argument and return types relate. `extends` limits what operations the function may assume. `Partial` makes fields optional, `Pick` keeps named fields, `Omit` removes named fields, `Record` maps keys to a value type and `ReturnType` extracts the return type of a function.'''),
    CODE('ts', '''
    function findById<T extends { id: string }>(items: T[], id: string): T | undefined {
      return items.find(item => item.id === id);
    }
    type DevicePatch = Partial<Omit<Device, "id">>;
    type DeviceSummary = Pick<Device, "id" | "online">;
    '''),
    H3('Watch a generic preserve information'),
    CODE('ts', '''
    const inventory = [{ id: "r1", ports: 8 }, { id: "r2", ports: 0 }];
    const match = findById(inventory, "r2");
    const portCount = match?.ports ?? "missing";
    console.log(portCount);
    '''),
    P('The constraint tells the function it can read an ID. Inference also preserves the caller’s `ports` field in the result. An explicitly broad return type such as `{ id: string } | undefined` would lose it. Replace `??` with `||` and the genuine zero becomes “missing”.'),
    JSRUN('''
    const inventory = [{id: "r1", ports: 8}, {id: "r2", ports: 0}];
    for (const id of ["r2", "r3"]) {
      const match = inventory.find(item => item.id === id);
      console.log(id, match?.ports ?? "missing");
    }
    ''', 'r2 0\nr3 missing'),
    H2('keyof and indexed types: trace a type through a function call', 'generic-inference'),
    P('Imagine a dashboard that lets a visitor choose which device property to display. Selecting `name` should produce a string. Selecting `online` should produce a boolean. We could declare a result of `string | boolean` for both calls. That would cover every possible value while forgetting something the caller already knows when it names a particular field.'),
    CODE('ts', '''
    function readField<T, K extends keyof T>(row: T, key: K): T[K] {
      return row[key];
    }

    const sensor = { name: "East", online: true, count: 0 };
    const locationName = readField(sensor, "name");
    const available = readField(sensor, "online");
    const total = readField(sensor, "count");
    '''),
    P('Read the first call by substitution. The checker learns `T` from the sensor object. The expression `keyof T` describes the three permitted property names: `keyof` is the union of an object type\'s keys. The literal argument narrows `K` to one of them, `"name"`. The result expression `T[K]` is an **indexed type**: it asks for the type stored at that key. In this call it resolves to string. Repeat the substitution for the other calls and you get boolean and number.'),
    P('Remove the constraint on K on paper. What permission would the function body now be assuming? A caller could pass a key unrelated to the row. The checker could no longer justify indexing T with it. The constraint is useful inside the function as well as at its call sites.'),
    P('A visitor’s choice read from a form starts as an arbitrary string. Check it against the supported property names first. If the result is still a choice between name and online, the returned value is correspondingly a choice between string and boolean. The function preserves the information available at the call. It cannot infer which option the visitor will choose tomorrow.'),
    P('Finally try a misspelt key and read the compiler’s suggestion. Compare that with misspelling a heading inside data read from a file. Static checking can inspect the literal in our source immediately. The file needs its own examination when it arrives.'),
    H2('Validate what crosses the boundary', 'boundaries'),
    P('''`unknown` makes you check before reading a field. `any` disables those checks. `fetch` can return a non-success response or a JSON value of the wrong shape. Check the status, assign the parsed JSON to `unknown` and validate it. Use `strict` and `noUncheckedIndexedAccess` so missing values appear in the type checker. Set `moduleResolution` to the tool that actually loads the imports.'''),
    FILE('tsconfig.json', '''
    {
      "compilerOptions": {
        "strict": true,
        "noUncheckedIndexedAccess": true,
        "module": "NodeNext",
        "moduleResolution": "NodeNext",
        "noEmit": true
      }
    }
    '''),
    H3('Test the boundary with hostile shapes'),
    P('This inspector follows the optional `online` contract at the start of the chapter. Try null, an array, a numeric ID, a missing flag and an explicit false. Then delete a closing brace. At which point is the value rejected before a field check even runs?'),
    WIDGET('tsboundary'),
    P('Here is the corresponding guard for JSON values. `typeof null` is `"object"`, so the guard excludes `null` first. `Array.isArray` recognises an array, which is also an object. Once the object test passes, `in` can establish field presence. A user-written **type predicate** (`value is Device`) is a promise to the compiler. A predicate that always returns true can type-check while giving its callers unsafe information. Test rejected cases too.'),
    FILE('adapter.ts', '''
    interface Device { readonly id: string; online?: boolean }

    function isDevice(value: unknown): value is Device {
      if (typeof value !== "object" || value === null || Array.isArray(value)) return false;
      if (!("id" in value) || typeof value.id !== "string") return false;
      return !("online" in value) || typeof value.online === "boolean";
    }

    const value: unknown = JSON.parse('{"id":"r1","online":false}');
    if (isDevice(value)) console.log(value.id, value.online ?? "unknown");
    '''),
    H2('Missing values: when a lookup has no answer', 'missing-values'),
    P('A rack of devices is numbered from zero. A visitor types position 7. The application holds an array of three names. What comes back from `names[7]`? At runtime JavaScript produces `undefined` for that missing element. Many learners are surprised to find that an ordinary TypeScript array lookup can nevertheless be treated as returning a string.'),
    P('An array type tells the checker what kind of elements it contains. A general numeric index might arrive from a text box at runtime. The usual array type carries no proof that this particular position exists. Enable `noUncheckedIndexedAccess` alongside strict checking to make this uncertainty visible on ordinary indexed reads. This option needs separate attention even in a strict project.'),
    CODE('ts', '''
    function display(names: string[], index: number): string {
      const found = names[index];
      if (found === undefined) return "Unknown position";
      return found === "" ? "Unnamed device" : found.toUpperCase();
    }
    '''),
    P('The local variable holds the result we actually inspected. After the early return, the remaining path has a string. The second test treats a present but empty name as its own condition. A single truthiness test would merge those two cases. A **non-null assertion** after the lookup, `names[index]!`, would remove the warning while leaving the failed method call possible. The `!` tells the checker to treat the value as present.'),
    H3('Which facts belong in the type?'),
    P('A fixed coordinate pair offers a useful comparison. Declare it as a tuple `[number, number]` and the checker knows positions zero and one exist in a value satisfying that contract. A literal index of two can be rejected immediately. A list of devices can grow while the application runs, so a fixed tuple would misdescribe it.'),
    P('For an experiment, check the same function with and without the compiler option after temporarily removing the early return. Then put the return back and try a negative index, the first element, an empty string and an index equal to the array length. The last example illustrates why a length of three gives a highest ordinary index of two.'),
    H3('Inspect an array lookup'),
    TABLE(['Expression', 'With strict checks and noUncheckedIndexedAccess', 'Establish before use'], [
        ['`devices[0]` on a Device array', 'Device or undefined', 'An item exists'],
        ['`device.online`', 'boolean or undefined', 'The flag was supplied'],
        ['`device.id`', 'string', 'The record already passed the boundary guard'],
    ]),
    P('Try adding `const devices: Device[] = []; console.log(devices[0].id);` to `adapter.ts`. Compare the error with the [indexed access option](https://www.typescriptlang.org/tsconfig/noUncheckedIndexedAccess.html). Repair it with a missing-item branch. The practice task below then tightens the contract to require a non-empty ID and a reported flag.'),
    H2('From a text field to a typed port', 'port'),
    P('An HTML number control accepts `1e3`, because `1e3` is a valid floating-point number; this page uses a text field, so the parser still has to decide which strings it allows. An empty box yields the empty string. Converting that with `Number` produces zero. Specify the wire format before converting.'),
    P('This live page runs the JavaScript a browser receives. Try `443`, `00080`, an empty field and `1e3`. Open the JavaScript tab and comment out the first line containing an if statement. Which inputs now pass the range check?'),
    CODE('webplay', r'''
    <label>Service port <input id="port" value="443" inputmode="numeric"></label>
    <p><output for="port"></output></p>
    --- css
    body { font: 15px system-ui; padding: 8px; }
    input { width: 7em; font: inherit; padding: 5px; }
    output { font-family: monospace; }
    --- js
    function parsePort(text) {
      if (!/^[0-9]+$/.test(text)) return { ok: false, error: "Use decimal digits" };
      const port = Number(text);
      if (port < 1 || port > 65535) return { ok: false, error: "Outside 1–65535" };
      return { ok: true, port };
    }
    const input = document.querySelector("#port");
    const output = document.querySelector("output");
    function render() {
      const result = parsePort(input.value);
      output.textContent = result.ok ? "Connect to " + result.port : result.error;
    }
    input.addEventListener("input", render);
    render();
    ''', title='Inspect a form boundary', tabs='js,html,css', height='125'),
    H3('Describe the result without an impossible state'),
    CODE('ts', '''
    type PortResult =
      | { ok: true; port: number }
      | { ok: false; error: string };

    function explain(result: PortResult) {
      if (!result.ok) return result.error;
      return "Connect to " + result.port;
    }
    '''),
    P('Copy the JavaScript function locally and give it the signature `function parsePort(text: string): PortResult`. Replace the success return with `{ ok: true }`. The compiler now catches a missing port. A type with two optional properties, `port?` and `error?`, would also permit a result with neither.'),
    H2('Practice', 'practice'),
    EX('typescript-ex-flag', 'Parse an optional flag without truthiness', 'js',
       'Write the JavaScript runtime parser for a legacy source. Return booleans for true, false and the exact strings "true" and "false". Return undefined for absent or unsupported inputs.',
       '''
       function flag(value) {
         if (value === true || value === "true") return true;
         if (value === false || value === "false") return false;
         return undefined;
       }
       ''',
       starter='function flag(value) { return Boolean(value); }',
       check='''
       for (const input of [false, "false"]) if (flag(input) !== false) throw Error("false flag");
       for (const input of [true, "true"]) if (flag(input) !== true) throw Error("true flag");
       for (const input of [1, null, "False", undefined]) if (flag(input) !== undefined) throw Error("unknown");
       ''',
       hints=['`"false"` is a non-empty string and therefore truthy. Compare with `===`.', 'There are three answers: true, false and “I do not know”.'],
       why='`Boolean("false")` is `true`, and more than one feature has been switched on by it. An unknown value stays visible as `undefined`, so the caller can decide on a default instead of getting one by accident.'),
    EX('typescript-ex-port', 'Parse a decimal service port', 'js',
       'Return the numeric port for a string of ASCII digits representing 1 through 65535 inclusive. Return null on invalid input. Reject other input types, signs and spaces.',
       '''
       function port(text) {
         if (typeof text !== "string" || !/^[0-9]+$/.test(text)) return null;
         const n = Number(text);
         return n >= 1 && n <= 65535 ? n : null;
       }
       ''',
       starter='function port(text) { return Number(text); }',
       check='''
       if (port("080") !== 80 || port("1") !== 1 || port("65535") !== 65535) throw Error("valid port");
       for (const v of ["", " 80", "+1", "1e3", "0", "65536", 443]) {
         if (port(v) !== null) throw Error("expected null");
       }
       ''',
       hints=['Check the type first, then the shape with `/^[0-9]+$/`, and only then convert.', 'Do not forget the limits: 0 and 65536 consist of digits as well.'],
       why='`Number("")` is 0, `Number(" 80 ")` is 80 and `Number("0x50")` is 80 too. The check of the shape comes before the conversion because the conversion is far too friendly.'),
    EX('typescript-ex-guard', 'Guard an API record', 'js',
       'Return true only for a non-array object with a non-empty string id and a boolean online field.',
       '''
       function isDevice(value) {
         return value !== null && typeof value === "object" && !Array.isArray(value)
           && typeof value.id === "string" && value.id.length > 0 && typeof value.online === "boolean";
       }
       console.log(isDevice({ id: "sw-1", online: false }));
       ''',
       starter='function isDevice(value) { return false; }',
       check='''
       if (!isDevice({ id: "sw-1", online: false })) throw Error("valid device");
       for (const value of [null, [], {}, { id: "", online: true }, { id: "sw-1", online: "no" }])
         if (isDevice(value)) throw Error("invalid device accepted");
       ''',
       hints=['`typeof null` is `"object"`. Exclude it first.', 'An array is an object too. `Array.isArray` recognises it.'],
       why='A type in TypeScript disappears when the program is compiled. What arrives over the network is checked only by code that runs. After this guard the compiler and reality agree.'),
    CHECK('typescript-check', 'Check your understanding',
          Q('Can a type annotation establish the fields of an API response?', [('Yes', False), ('The value needs validation', True)], 'The annotation is erased from the JavaScript.'),
          Q('What can unknown protect?', [('Accidental field access before a check', True), ('A failed network request', False)], 'The checker requires narrowing the value.'),
          Q('Which type records that an impossible branch remains?', [('any', False), ('never', True)], 'After handling all members of a closed union, nothing remains.'),
          Q('Why constrain a generic with extends?', [('To make a runtime copy', False), ('To require operations the function uses', True)], 'The type parameter retains the caller’s more specific type.'),
          Q('What does noUncheckedIndexedAccess reveal?', [('An indexed lookup may be absent', True), ('Whether an HTTP endpoint is reachable', False)], 'A collection can lack the requested key or index.')),
    PROJECT('typescript-project', 'Write a checked API adapter', 'intermediate', 60, ['TypeScript', 'fetch', 'validation'],
            H3('Define the boundary'), P('Model a device record from [Web APIs](#apis). Fetch it from a local URL, for example `http://127.0.0.1:3000/api/devices` once a local devices API returns that record. Keep response data as unknown until the adapter validates it.'),
            H3('Handle both outcomes'), P('Return a discriminated result for a valid response or a failure. Write tests for an absent field, a wrong field type and an unsuccessful status.'),
            H3('Verify'), P('Run tsc --noEmit and your tests. Add one more result case and confirm the exhaustive switch asks you to handle it.')),
    H2('See it for real: check and run', 'real'),
    P('Save `adapter.ts` and `tsconfig.json` together in an empty local folder. Install the checker and runner with `npm install --save-dev typescript tsx`. Run the commands below from that folder. A clean check is silent. [Building Servers with Node](#node-servers) showed that Node runs a TypeScript file itself: `node adapter.ts` prints `r1 false`. `npx tsx adapter.ts` prints the same.'),
    SH('npx tsc --noEmit\nnode adapter.ts\nnpx tsx adapter.ts'),
    P('Node 22.18 and later enable type stripping by default for erasable syntax. The runtime does not type-check the program. Since version 7 the checker `tsc` is a native program that gets through large projects many times faster. The language and these commands have stayed the same. Read the [Node TypeScript notes](https://nodejs.org/api/typescript.html) and the [TypeScript narrowing handbook](https://www.typescriptlang.org/docs/handbook/2/narrowing.html).'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Next: [React and JSX](#react), where every component has typed props. Those files are TSX, the TypeScript form of JSX.'),
]

CHAPTER = chapter('typescript', 'TypeScript: Types, Narrowing & Contracts',
                  'Describe JavaScript values and check the boundary where real data enters.', 'apis', 85,
                  ['Model a discriminated union', 'Preserve types with generics', 'Validate an API payload'],
                  blocks, [('discriminated union', 'alternatives distinguished by a shared field with specific literal values'),
                           ('generic', 'a definition parameterised by types that preserve relationships between inputs and outputs'),
                           ('never', 'the TypeScript type with no possible values'),
                           ('narrowing', 'using a test to reduce the possible types of a value'),
                           ('type erasure', 'removing type syntax before execution'),
                           ('type guard', 'a condition that proves a more specific type')],
                  part='web', file='38a-typescript.gm',
                  needs=['js-deeper', 'apis', 'node'],
                  summary=[
                      'An interface or a type alias writes down the shape a caller may rely on. TypeScript compares shapes, not names.',
                      'A discriminated union plus a switch on the tag lets the checker see which fields exist. Assigning what remains to `never` fails when a new case is forgotten.',
                      'A generic keeps the relationship between argument and result. `keyof` and an indexed type `T[K]` trace a property through a call.',
                      'Types disappear at runtime. Values from `fetch` or a file stay `unknown` until a guard checks them.',
                      '`noUncheckedIndexedAccess` makes a missing array lookup visible. A non-null assertion `!` hides that warning without making the lookup safe.',
                  ])
