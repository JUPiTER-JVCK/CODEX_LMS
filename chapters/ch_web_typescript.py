from lib import *

blocks = [
    P("A JavaScript function can be called with an object of any shape. TypeScript checks how the program uses those shapes before it runs. The generated JavaScript still needs a runtime check at boundaries such as an HTTP response or a local JSON file."),
    CALLOUT('note', 'Types disappear at runtime', 'An annotation records what the checker knows. Use a parser or a guard to establish facts about values that arrive from outside the program.'),
    TABLE(['Shape', 'Example', 'Use it for'], [
        ['Primitive', 'string, number, boolean', 'One value'],
        ['Array and tuple', 'string[], [string, number]', 'A list or a fixed-position record'],
        ['Object', '{ id: string; online?: boolean }', 'Named fields with optional presence'],
        ['Union and intersection', 'Ready | Failed, Device & Tagged', 'One of several alternatives, or both contracts together'],
    ]),
    H2('Describe a contract', 'contracts'),
    P('''An interface names an object contract and can be extended. A type alias can also name tuples, unions and mapped types. An optional property can be absent. A readonly property prevents reassignment through that view; an object can still change through another mutable reference.'''),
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
    H3('Compare shapes instead of names'),
    CODE('ts', '''
    const observed = { id: "r1", online: true, rack: 7 };
    const device: Device = observed;
    observed.online = false;
    console.log(device.online);
    '''),
    P('This assignment succeeds because the required shape is present. Both variables refer to the same object, so the log prints false. Extra properties on a fresh object literal assigned directly to `Device` can receive an excess-property diagnostic. Assigning an existing compatible object need not strip any fields.'),
    H2('Narrow a union', 'narrowing'),
    P('''A literal tag such as state makes a discriminated union. A switch on the tag tells the checker which fields exist in each case. Assign what remains to never to find a newly added case that the switch forgot.'''),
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
    H2('Generic functions preserve relationships', 'generics'),
    P('''A generic function describes how the argument and return types relate. extends limits what operations the function may assume. Partial makes fields optional, Pick keeps named fields, Omit removes named fields, Record maps keys to a value type and ReturnType extracts the return type of a function.'''),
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
    H2('Validate what crosses the boundary', 'boundaries'),
    P('''unknown makes you check before reading a field. any disables those checks. Fetch can return a non-success response or a JSON value of the wrong shape. Check the status, assign the parsed JSON to unknown and validate it. Use strict and noUncheckedIndexedAccess so missing values appear in the type checker. Set moduleResolution to the tool that actually loads the imports.'''),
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
    P('Here is the corresponding guard for JSON values. Once the object test passes, `in` can establish field presence. A user-written type predicate is a promise to the compiler. A predicate that always returns true can type-check while giving its callers unsafe information. Test rejected cases too.'),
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
    H3('Inspect an array lookup'),
    TABLE(['Expression', 'With strict checks and noUncheckedIndexedAccess', 'Establish before use'], [
        ['`devices[0]` on a Device array', 'Device or undefined', 'An item exists'],
        ['`device.online`', 'boolean or undefined', 'The flag was supplied'],
        ['`device.id`', 'string', 'The record already passed the boundary guard'],
    ]),
    P('Try adding `const devices: Device[] = []; console.log(devices[0].id);` to the local file. Compare the error with the [indexed access option](https://www.typescriptlang.org/tsconfig/noUncheckedIndexedAccess.html). Repair it with a missing-item branch. The practice task below then tightens the contract to require a non-empty ID and a reported flag.'),
    H2('From a text field to a typed port', 'port'),
    P('An HTML number control exposes a string through `value`. An empty box yields the empty string. Converting that with `Number` produces zero. A different control might accept `1e3` as a number even though your written contract only allows decimal digits. Specify the wire format before converting.'),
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
       '''),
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
       '''),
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
       '''),
    CHECK('typescript-check', 'Check your understanding',
          Q('Can a type annotation establish the fields of an API response?', [('Yes', False), ('The value needs validation', True)], 'The annotation is erased from the JavaScript.'),
          Q('What can unknown protect?', [('Accidental field access before a check', True), ('A failed network request', False)], 'The checker requires narrowing the value.'),
          Q('Which type records that an impossible branch remains?', [('any', False), ('never', True)], 'After handling all members of a closed union, nothing remains.'),
          Q('Why constrain a generic with extends?', [('To make a runtime copy', False), ('To require operations the function uses', True)], 'The type parameter retains the caller’s more specific type.'),
          Q('What does noUncheckedIndexedAccess reveal?', [('An indexed lookup may be absent', True), ('Whether an HTTP endpoint is reachable', False)], 'A collection can lack the requested key or index.')),
    PROJECT('typescript-project', 'Write a checked API adapter', 'intermediate', 60, ['TypeScript', 'fetch', 'validation'],
            H3('Define the boundary'), P('Model a device record from [Web APIs](#apis). Keep response data as unknown until the adapter validates it.'),
            H3('Handle both outcomes'), P('Return a discriminated result for a valid response or a failure. Write tests for an absent field, a wrong field type and an unsuccessful status.'),
            H3('Verify'), P('Run tsc --noEmit and your tests. Add one more result case and confirm the exhaustive switch asks you to handle it.')),
    H2('See it for real: check and run', 'real'),
    P('Save `adapter.ts` and `tsconfig.json` together in an empty local directory. Install the checker and runner with `npm install --save-dev typescript tsx`. Run the commands below from that directory. A clean check is silent. The runner prints `r1 false`.'),
    SH('npx tsc --noEmit\nnpx tsx adapter.ts'),
    P('Node 22.18 and later enable type stripping by default for erasable syntax. The runtime does not type-check the program. Read the [Node TypeScript notes](https://nodejs.org/docs/latest-v22.x/api/typescript.html) and the [TypeScript narrowing handbook](https://www.typescriptlang.org/docs/handbook/2/narrowing.html).'),
    H2('Glossary and next steps', 'glossary-and-next-steps'),
    P('Add typed component props in [React and JSX](#react).'),
]

CHAPTER = chapter('typescript', 'TypeScript: Types, Narrowing & Contracts',
                  'Describe JavaScript values and check the boundary where real data enters.', 'apis', 75,
                  ['Model a discriminated union', 'Preserve types with generics', 'Validate an API payload'],
                  blocks, [('discriminated union', 'alternatives distinguished by a shared field with specific literal values'),
                           ('generic', 'a definition parameterised by types that preserve relationships between inputs and outputs'),
                           ('never', 'the TypeScript type with no possible values'),
                           ('narrowing', 'using a test to reduce the possible types of a value'),
                           ('type erasure', 'removing type syntax before execution'),
                           ('type guard', 'a condition that proves a more specific type')],
                  part='web', file='38a-typescript.gm')
