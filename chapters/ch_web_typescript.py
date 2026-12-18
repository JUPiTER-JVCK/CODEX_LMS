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
    H2('Generic functions preserve relationships', 'generics'),
    P('''A generic function describes how the argument and return types relate. extends limits what operations the function may assume. Partial makes fields optional, Pick keeps named fields, Omit removes named fields, Record maps keys to a value type and ReturnType extracts the return type of a function.'''),
    CODE('ts', '''
    function findById<T extends { id: string }>(items: T[], id: string): T | undefined {
      return items.find(item => item.id === id);
    }
    type DevicePatch = Partial<Omit<Device, "id">>;
    type DeviceSummary = Pick<Device, "id" | "online">;
    '''),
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
    H2('Practice', 'practice'),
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
    SH('npx tsc --noEmit\nnpx tsx adapter.ts'),
    P('Node 22.18 and later enable type stripping by default for erasable syntax. The runtime does not type-check the program. Read the [Node TypeScript notes](https://nodejs.org/docs/latest-v22.x/api/typescript.html) and the [TypeScript narrowing handbook](https://www.typescriptlang.org/docs/handbook/2/narrowing.html).'),
    H2('Glossary and next steps', 'glossary-and-next-steps'),
    P('Add typed component props in [React and JSX](#react).'),
]

CHAPTER = chapter('typescript', 'TypeScript: Types, Narrowing & Contracts',
                  'Describe JavaScript values and check the boundary where real data enters.', 'apis', 75,
                  ['Model a discriminated union', 'Preserve types with generics', 'Validate an API payload'],
                  blocks, [('narrowing', 'using a test to reduce the possible types of a value'),
                           ('type erasure', 'removing type syntax before execution'),
                           ('type guard', 'a condition that proves a more specific type')],
                  part='web', file='38a-typescript.gm')
