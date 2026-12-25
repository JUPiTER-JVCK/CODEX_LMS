from lib import *

blocks = [
    P("[TypeScript](#typescript) ended with typed props: every component names the shape of its inputs. [The DOM](#dom) left you updating a table by hand. A filter changes which rows appear in a table. With direct DOM code, your event handler finds old rows and reconciles them with the new filter. In React the handler changes state and the component describes the tree that belongs to that state. React compares the result with the existing tree and applies the necessary changes."),
    CALLOUT('tip', 'Compute what you can from the inputs', 'Keep the query in state and derive the filtered rows during rendering. Then there is one source of truth for the list.'),
    TABLE(['Concern', 'Direct DOM code', 'React'], [
        ['Create elements', 'document.createElement', 'JSX returns element descriptions'],
        ['React to input', 'Set fields and call a rendering function', 'Update state and let React render'],
        ['Identify repeating items', 'Track elements by an application key', 'Give sibling items stable keys'],
        ['Synchronise a connection', 'Set up and tear down explicitly', 'Use an effect with cleanup'],
    ]),
    H2('Read JSX as an element description', 'jsx'),
    P('''A **JSX** tag describes an element or component. Its **props** are the attributes, and its children are nested content. Expressions use braces. A **fragment** groups children without inserting another DOM wrapper. Use `className` and `htmlFor` because those are the DOM property names. JSX normally escapes strings when it renders them, so displaying user-supplied text does not interpret it as markup.'''),
    FILE('example.tsx', '''
    type Router = { id: string; name: string; online: boolean };
    function RouterRow({ router }: { router: Router }) {
      return <li className={router.online ? "up" : "down"}>{router.name}</li>;
    }
    ''', literal=True),
    P('''A transform can turn the row into a call to `jsx` or `createElement` with a tag and props. The call creates a description; the renderer decides how that description becomes DOM. Capitalised JSX tags refer to imported or local components. The same description can be built without JSX. This helper returns a tag, props and children:'''),
    JSRUN('''
    function h(tag, props, ...children) {
      return { tag, props: props ?? {}, children };
    }
    const row = h("li", { className: "up" }, "Router");
    console.log(JSON.stringify(row));
    '''),
    WIDGET('jsxcompile'),
    H3('Follow one keystroke'),
    P('You type `s` into a filter containing three devices. Which parts of the screen need to change? The input should show the letter, the list should shrink and the count should follow. Store a single fact about the interaction, the typed query. The other two values can be calculated each time.'),
    ASCII('''
    keyboard → onChange → setQuery("s")
                               ↓
                      render with query "s"
                         ↙             ↘
                   input value      matching rows → count
                         ↘             ↙
                        commit DOM edits
    '''),
    P('Rendering calls components to work out the next description of the screen. Committing applies the chosen changes to the DOM. A render may run more than once before a commit. Sending a message or starting a timer inside the component body would repeat that work whenever React re-runs the calculation.'),
    JSRUN('''
    const devices = ["Router", "Switch", "Sensor"];
    for (const query of ["", "s", "se", "sea"]) {
      const shown = devices.filter(name => name.toLowerCase().includes(query));
      console.log(shown.length + " | " + (shown.join(", ") || "No matches"));
    }
    ''', '3 | Router, Switch, Sensor\n2 | Switch, Sensor\n1 | Sensor\n0 | No matches'),
    P('Change the second query to an uppercase S. The text now misses both devices. Compare this with the component below, which converts both sides to the same case. A pure filtering function is easy to test before the first component exists.'),
    H2('Render from props and state', 'state'),
    P('''Treat rendering as a pure calculation of the current state and props. Props carry inputs to a component, including composition through children. `useState` stores state across renders. Pass the next value, or use a functional updater when the update depends on prior state. React batches updates; a handler still sees the **state snapshot** it started with.'''),
    FILE('FilterList.tsx', '''
    import { useState } from "react";

    type Device = { id: string; name: string };
    export function FilterList({ devices }: { devices: Device[] }) {
      const [query, setQuery] = useState("");
      const shown = devices.filter(device => device.name.toLowerCase().includes(query.toLowerCase()));
      return <>
        <label htmlFor="filter">Filter devices</label>
        <input id="filter" value={query} onChange={event => setQuery(event.target.value)} />
        <p role="status">{shown.length} matching devices</p>
        <ul>{shown.map(device => <li key={device.id}>{device.name}</li>)}</ul>
      </>;
    }
    ''', literal=True),
    P('''Use immutable updates, such as appending a row with an array spread or mapping an existing array to new objects. Mutating the original array and handing React the same reference may produce no update. A **controlled input** renders the state value and reports edits through `onChange`. If several components need to agree on the value, lift it to their common parent. A stable key tracks the item through inserts and reordering; an array position tracks the slot instead.'''),
    ANAT('A controlled input', [
        ('value={query}', 'The committed input displays the value from this render.'),
        ('onChange=', 'Give React a function to call when the user edits the input.'),
        ('event.target.value', 'Read the text from the element that changed.'),
        ('setQuery(…)', 'Request another render with the next text.'),
    ]),
    H3('Predict three updates from one click'),
    P('Imagine a button adds three reserved seats. Its handler calls `setCount(count + 1)` three times. When the handler starts with a count of zero, all three expressions evaluate to one. Try three replacements in this queue. Clear it and enqueue three functions instead.'),
    WIDGET('reactqueue'),
    P('The first queue stores three instructions to replace the value with one. An updater such as `n => n + 1` receives the pending value after the previous step. Now queue two updaters, one replacement and one more updater. The intermediate values are 1, 2, 1, 2. Undo the last two steps to check where the earlier work was lost.'),
    JSRUN('''
    const snapshot = 0;
    const replace = () => snapshot + 1;
    const add = n => n + 1;
    const queue = [add, add, replace, add];
    console.log(queue.reduce((pending, update) => update(pending), snapshot));
    ''', '2'),
    P('This JavaScript model reduces functions in insertion order. In React keep updater functions pure. If you also need to send a booking request, perform it in the relevant event handler. The state calculation may be called again in development to help expose mistakes.'),
    H2('Lifting state up: which component should remember the selection?', 'state-owner'),
    P('A device list highlights the selected row. Beside it a details panel shows the selected device, and a toolbar has a Clear button. If the row stores its own selected flag, clicking a second row has to tell the first to switch off. The details panel must find the row that currently believes it is selected. Clearing the choice requires visiting every possible owner.'),
    P('Draw a small tree with a board at the top and list, details and toolbar underneath. The first place where all three branches meet is the board. Give that component a single selected ID, with an explicit empty value when nothing is selected. The board can pass the ID down to the list and a callback that lets a row request a change.'),
    CODE('tsx', '''
    const [selectedId, select] = useState<string | null>(null);
    const selected = devices.find(d => d.id === selectedId);

    return (<>
      <DeviceList rows={devices} active={selectedId} onPick={select} />
      <Details device={selected} />
      <button onClick={() => select(null)}>Clear</button>
    </>);
    '''),
    P('In this sketch the list calls `onPick` with a device ID. The parent handles the change and renders the children with the next selection. The details panel needs an empty view because the search can return undefined. Storing an entire second copy of the selected device would introduce a synchronisation problem when new readings arrive for that same ID.'),
    P('Now filter the list so the selected row is hidden. Should the details panel remain open? A technician comparing readings may want the choice to survive filtering. Another product might require every visible detail to have a visible row. Searching the full device collection implements the first interpretation. Searching only the filtered rows hides the details under the second. The selection can still reappear when the filter is removed unless the ID is also cleared.'),
    P('This choice illustrates why lifting state up is a design tool. It puts the rule where the components that depend on it can share one answer.'),
    H2('Closures and renders: why a timer remembers yesterday’s screen', 'render-closures'),
    P('A technician selects East, presses “Remind me” and immediately switches to West. Three seconds later a message says “Check East”. Some developers call this a stale value. The technician may consider it exactly right. Before changing the program, ask which moment the reminder is supposed to describe.'),
    P('Consider the handler below inside a component. During one render, `site` is the string East. React receives a button whose click handler was created during that call to the component. When the button is pressed, the handler schedules another function for later. JavaScript keeps that function connected to the surrounding variables it uses. This relationship is a **closure**, a function together with the scope it was created in ([JavaScript in Depth](#js-deeper/closures)).'),
    CODE('tsx', '''
    const [site, setSite] = useState("East");

    function remind() {
      setTimeout(() => {
        console.log("Check " + site);
      }, 3000);
    }
    '''),
    P('Switching to West asks React to render the component again. That new call has its own `site` binding and produces a new handler. It does nothing to the callback already waiting in the browser’s timer queue. The old function can finish its job even though the screen now offers a button created by a different call.'),
    H3('Two seemingly similar requirements'),
    P('For “Remind me to check the site I selected”, capturing the original site is useful. For “Show how many reminders are still outstanding”, an old count could be a problem. Suppose three timers begin when the count is zero. If each later sets the completed count to `count + 1` using that captured zero, all three ask for one.'),
    P('A functional update such as `setCompleted(n => n + 1)` describes a change to the pending count. React can apply three such changes in sequence. The callback can still use its captured site to identify the correct reminder. One part of the same event deliberately remembers the past while another requests an update based on the latest count.'),
    P('Draw the sequence again with two reminders set for East and one for West. Label the three callbacks with their original sites. Then write the pending count beside each completion. This separates the identity of the task from the order in which it finishes.'),
    H2('Keys: which row owns the draft?', 'identity'),
    P('Suppose a technician is editing the Router row when a sort puts Switch first. With a key based on position, the first child of the same type can keep its draft even though it now represents Switch. With stable device IDs, React can follow the Router child to its new place among siblings.'),
    WIDGET('reacttree'),
    TABLE(['Edit', 'Identity', 'What happens to local state?'], [
        ['Reverse rows with stable IDs', 'Same keys and component types under one parent', 'Each draft follows its device'],
        ['Change the name used as a key', 'New key', 'A new child starts with fresh state'],
        ['Filter a row out completely', 'Child removed', 'Its local draft disappears on unmount, when React removes the child from the tree'],
        ['Keep drafts in the parent by device ID', 'Parent remains mounted', 'Hidden rows can recover drafts when restored'],
    ]),
    CALLOUT('tip', 'Test identity with an unfinished edit', 'The visible labels may look right even when the draft moved. In a local copy give each row an uncontrolled input with a default value. An uncontrolled input keeps its own value, instead of taking `value` from state. Type a distinctive word, reverse the list, then try the same experiment with an index key.'),
    H3('Make the disappearing draft visible'),
    P('This small DOM experiment reproduces just the key lookup. Each input element holds its own draft. Type “replace cable” next to Router, then reverse the order. Now choose position keys, which starts a fresh example. Repeat the experiment. Watch the words move to a different device even though both labels are correct.'),
    CODE('webplay', '''
    <label>Key <select><option>ID</option><option>Position</option></select></label>
    <button>Reverse</button>
    <section></section>
    --- css
    body { font: 15px system-ui; padding: 8px; }
    section label { display:grid; grid-template-columns: 6em 1fr; margin:10px 0; }
    input, select, button { min-width:0; font: inherit; padding:4px; }
    --- js
    const rows = [{id: "r1", name: "Router"}, {id: "s2", name: "Switch"}];
    const inputs = new Map();
    const mode = document.querySelector("select");
    const list = document.querySelector("section");
    function render() {
      list.replaceChildren();
      rows.forEach((row, index) => {
        const key = mode.value === "ID" ? row.id : index;
        if (!inputs.has(key)) inputs.set(key, document.createElement("input"));
        const label = document.createElement("label");
        label.append(row.name, inputs.get(key));
        list.append(label);
      });
    }
    document.querySelector("button").onclick = () => {
      rows.reverse();
      render();
    };
    mode.onchange = () => {
      inputs.clear();
      render();
    };
    render();
    ''', title='Who owns these notes?', tabs='js,html,css', height='180'),
    P('Here a map explicitly keeps the inputs alive. React also considers the element type, parent and which children remain mounted. That comparison of the new tree with the old one is **reconciliation**; the lab names that column. Inspect the two values this example uses as keys. Why would a random key generated on each render clear both drafts?'),
    H2('Immutable updates: why a copied list can still change the old screen', 'shared-references'),
    P('A maintenance board shows a list of devices and a second panel comparing the current selection with a saved version. You copy the array, mark a device repaired and update the list. Suddenly the saved version also says repaired. How can a copy reach back into the past?'),
    P('Imagine an array as a row of numbered slips, each bearing directions to a device card. Spreading an array into a new one copies the slips. Spreading copies only one level deep, as [JavaScript Fundamentals](#js-basics/spread-and-rest) showed. Both rows still lead to the same cards. Replacing a slip in one row affects only that row. Writing on a card changes what everyone following either slip will read.'),
    JSRUN('''
    const saved = [{ name: "East", fixed: false }];
    const draft = [...saved];
    console.log(saved === draft, saved[0] === draft[0]);
    draft[0].fixed = true;
    console.log(saved[0].fixed);
    ''', 'false true\ntrue'),
    P('Compare the outer arrays with `===` and then compare their first objects. The outer comparison is false. The inner comparison is true. An earlier render that kept a reference to the device can now see data belonging to a later interaction.'),
    CODE('tsx', '''
    setDevices(previous => previous.map(device =>
      device.id === selectedId
        ? { ...device, fixed: true }
        : device
    ));
    '''),
    H3('How much needs copying?'),
    P('The mapping creates a new list. For the matching ID it constructs a new device with the changed field. Other devices can safely be shared if the program treats them as immutable. Their unchanged identity also gives a **memoised** child a chance to skip work when its other props are unchanged. A memoised child is one that React may skip when its props compare equal to the previous render.'),
    P('What if the repair status lives inside `device.service.fixed`? Spreading the device alone copies the reference to service. Build a new service object, a new device containing that object and a new list containing the device. Trace the route from the changed leaf to the state value. Each container on that route needs its own updated version. Copying the entire inventory on every click would do unnecessary work and hide which entries really changed.'),
    H2('Effects and shared state', 'effects'),
    P('''A **hook** is a function whose name starts with `use` and that lets a component keep state or synchronise with something outside React. `useState` and `useEffect` are hooks. Use `useEffect` for synchronising with something outside React, such as a subscription. Include every reactive dependency the effect reads. Return a cleanup function to unsubscribe or abort an in-flight request; React runs cleanup before changing dependencies and on unmount. Keep hooks at the top level of components or custom hooks. A custom hook packages stateful behaviour. `useContext` makes a value available to descendants without passing it through every child. `useReducer` names state transitions when a view has several coordinated updates.'''),
    FILE('useDevice.ts', '''
    import { useEffect, useState } from "react";

    export function useDevice(path: string) {
      const [record, setRecord] = useState<unknown>(null);
      const [error, setError] = useState<string | null>(null);
      useEffect(() => {
        const control = new AbortController();
        setRecord(null);
        setError(null);
        fetch(path, { signal: control.signal })
          .then(response => {
            if (!response.ok) throw new Error(`HTTP ${response.status}`);
            return response.json();
          })
          .then(value => { if (!control.signal.aborted) setRecord(value); })
          .catch(reason => { if (!control.signal.aborted) setError(String(reason)); });
        return () => control.abort();
      }, [path]);
      return { record, error };
    }
    ''', literal=True),
    H2('Race conditions in effects: when the slower search wins', 'effect-race'),
    P('A search box requests devices after the selected site changes. At time zero the visitor chooses East. A hundred milliseconds later they choose West. West replies after another hundred milliseconds. East takes a full second. A handler that always displays the last reply leaves the West heading above East’s devices.'),
    TABLE(['Elapsed time', 'Event', 'What the visitor wants'], [
        ['0 ms', 'East request begins', 'East'],
        ['100 ms', 'West request begins', 'West'],
        ['200 ms', 'West responds', 'West'],
        ['1,000 ms', 'East responds', 'Still West'],
    ]),
    P('The most recent reply and the reply to the most recent request are different things. Put one lifetime around each request. A setup starts work for the selected site. When that selection changes, the cleanup retires the earlier work. Only the active lifetime can use its reply to update the display.'),
    CODE('tsx', '''
    useEffect(() => {
      let active = true;
      loadDevices(site).then(
        rows => { if (active) setResult({ site, rows }); },
        error => { if (active) setFailure({ site, error }); }
      );
      return () => { active = false; };
    }, [site]);
    '''),
    P('Here `loadDevices` is a stable function defined outside the component that returns a promise. Each setup creates a separate variable. East’s cleanup changes the variable seen by East’s callbacks. West’s setup begins with a new one. Guard the failure handler as well. An old error can be as misleading as old data.'),
    H3('What happens while the next reply is pending?'),
    P('An old result can already be stored when the selection changes. Render a loading view when the stored result belongs to a different site. In a complete component, combine success, pending and failure into one request state and track a request ID if repeated visits to the same site must be distinguished. Decide explicitly whether to show the previous data during refresh.'),
    P('The flag prevents obsolete updates after cleanup. The underlying operation may still consume resources. For a fetch that supports cancellation, an AbortController can also ask it to stop. Test the component with deliberately delayed replies in both orders. A consistently fast development server often hides this bug.'),
    H3('Draw a race between two responses'),
    P('Here are the same two requests as a timeline for `useDevice`, under [Effects and shared state](#react/effects). Read that hook again and locate the exact operation that invalidates the first request.'),
    ASCII('''
    East    start ─────── abort ───────────── late result
    West                 start ─── commit
    screen  loading      loading   West
    '''),
    P('An abort signal can stop a fetch. It may arrive after some work has already completed. Check the signal before publishing results from additional asynchronous processing. Associate the displayed record with the selected ID so a previous success cannot masquerade as the new selection during a transition.'),
    P('Read the queue diagrams in [Queueing a Series of State Updates](https://react.dev/learn/queueing-a-series-of-state-updates). Then use [Preserving and Resetting State](https://react.dev/learn/preserving-and-resetting-state) to explain why an editor might deliberately use a new key when the recipient changes.'),
    H2('Practice', 'practice'),
    EX('react-ex-queue', 'Replay replacements and updaters', 'js',
       'Reduce a queue from an initial number. Each item is either the next number or a pure function of the pending number. Return the final value. Include zero as a valid replacement.',
       '''
       function replay(initial, updates) {
         let pending = initial;
         for (const update of updates) {
           pending = typeof update === "function" ? update(pending) : update;
         }
         return pending;
       }
       ''',
       starter='function replay(initial, updates) { return initial; }',
       check='''
       const add = n => n + 1;
       if (replay(0, [add, add, 1, add]) !== 2) throw Error("mixed updates");
       if (replay(9, [0, add]) !== 1) throw Error("replace with zero");
       if (replay(4, []) !== 4) throw Error("empty queue");
       ''',
       hints=['Go through the list with a variable for the pending value.', '`typeof update === "function"` decides whether to call or to replace.'],
       why='This is what React does with several calls of a setter before the next render. `setN(n + 1)` twice replaces with the same number both times. `setN(n => n + 1)` twice really adds two.'),
    EX('react-ex-filter', 'Derive the visible devices', 'js',
       'Return a new array of devices matching the case-insensitive name fragment. When onlineOnly is true, also require online to be true. Preserve the source order.',
       '''
       function visible(rows, query, onlineOnly) {
         return rows.filter(row => row.name.toLowerCase().includes(query.toLowerCase())
           && (!onlineOnly || row.online === true));
       }
       ''',
       starter='function visible(rows, query, onlineOnly) { return rows; }',
       check='''
       const rows = [{name:"Switch",online:false},{name:"Sensor",online:true},{name:"Router"}];
       const filtered = visible(rows, "S", true);
       if (filtered.length !== 1 || filtered[0] !== rows[1]) throw Error("combine filters");
       if (visible(rows,"s",false).length !== 2) throw Error("include offline");
       if (visible(rows,"",false) === rows || rows.length !== 3) throw Error("return a fresh array");
       ''',
       hints=['`filter` returns a new array and leaves the old one alone.', 'Convert both the name and the query to lower case. The second condition reads: `!onlineOnly || row.online === true`.'],
       why='What can be calculated from the props and the state should not be stored a second time. Two copies of the truth sooner or later disagree.'),
    EX('react-ex-reducer', 'Update a keyed list without mutation', 'js',
       'For a rename action, return a new array with the named item updated. Preserve unaffected records. Unknown actions return the prior array.',
       '''
       function reduce(items, action) {
         if (action.type !== "rename") return items;
         return items.map(item => item.id === action.id ? { ...item, name: action.name } : item);
       }
       console.log(reduce([{ id: "a", name: "Router" }], { type: "rename", id: "a", name: "Gateway" })[0].name);
       ''',
       starter='function reduce(items, action) { return items; }',
       check='''
       const before = [{ id: "a", name: "Router" }, { id: "b", name: "Switch" }];
       const after = reduce(before, { type: "rename", id: "a", name: "Gateway" });
       if (after === before || after[0].name !== "Gateway" || before[0].name !== "Router" || after[1] !== before[1])
         throw Error("Preserve the original and update only the matching item");
       if (reduce(before, { type: "ignore" }) !== before) throw Error("Unknown action should leave state alone");
       ''',
       hints=['`map` makes a new array. Return the same item for all records that are not meant.', '`{ ...item, name: action.name }` is a new object with one changed field.'],
       why='React compares whether it is the **same** object. A changed copy tells it what to draw again, an unchanged item tells it what may stay. If you alter the old object, nothing seems to have happened.'),
    CHECK('react-check', 'Check your understanding',
          Q('What does a JSX transform produce?', [('An element description call', True), ('A new DOM document', False)], 'The renderer later applies the element description.'),
          Q('What belongs in state?', [('A filter the user controls', True), ('A second copy of every filtered row', False)], 'Filtered rows can be derived from the query and source list.'),
          Q('Which key should a sorted device list use?', [('Array position', False), ('Device ID', True)], 'The identity stays with the device across sorting.'),
          Q('When does effect cleanup run?', [('Before rerunning for changed dependencies and on unmount', True), ('Only when the tab closes', False)], 'Cleanup ends whatever the effect started.'),
          Q('Which setter should build on the previous value?', [('A functional updater', True), ('A direct mutation', False)], 'React supplies the previous value to the updater.')),
    PROJECT('react-project', 'Build a multi-filter device table', 'intermediate', 70, ['React', 'JSX', 'state', 'accessibility'],
            H3('Describe the rows'), P('Start with a local fixture matching the /api/devices practice server from [Web APIs](#apis). Give each row a stable ID and label every filter.'),
            H3('Connect the filters'), P('Add a text search and an online-only checkbox. Lift their state into the table component. Derive the displayed rows and counts.'),
            H3('Attach the local API'), P('When the table works with fixtures, point it at a local devices API that returns id, name and online, and allows the Vite origin. The practice server in this book lives only inside the page. `devices-http.js` from [Building Servers with Node](#node-servers) listens on port 3000 and does not yet return `online` or allow another origin, so add those before you fetch `http://127.0.0.1:3000/api/devices`. Model loading, error and success, validate the payload and abort obsolete reads. Use the React DevTools to inspect why each component renders.')),
    H2('See it for real: the React toolchain', 'real'),
    SH('npm create vite@latest device-table -- --template react-ts\ncd device-table\nnpm install\nnpm run dev\nnpm run build'),
    P('Keep the development server running and use a second terminal in `device-table` for the build. To try the filter, save `FilterList.tsx` in `src` and replace the starter `src/App.tsx` with this entry point. Try `se`, clear the field, then paste the name of a missing device.'),
    FILE('src/App.tsx', '''
    import { FilterList } from "./FilterList";

    const devices = [
      { id: "r1", name: "Router" },
      { id: "s2", name: "Switch" },
      { id: "s3", name: "Sensor" }
    ];

    export default function App() {
      return <main><h1>Equipment</h1><FilterList devices={devices} /></main>;
    }
    ''', literal=True),
    P('Use Vite for the development server and production bundle. Inspect hooks and render updates in React DevTools. Read [Learning React](https://react.dev/learn) and the [useEffect reference](https://react.dev/reference/react/useEffect).'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Next: [Server Basics](#servers), the machine your components talk to.'),
]

CHAPTER = chapter('react', 'React and JSX: Components, State & Effects',
                  'Describe a UI from state and keep browser work at the edges.', 'typescript', 95,
                  ['Read the JSX transform', 'Model list updates and controlled inputs', 'Use effects with cleanup'],
                  blocks, [('state snapshot', 'the state values seen by one render and the handlers created during it'),
                           ('updater function', 'a function that computes the next state from pending state'),
                           ('React key', 'an identity hint for matching a child among its siblings across renders'),
                           ('JSX', 'syntax that describes an element tree in JavaScript or TypeScript'),
                           ('controlled input', 'an input whose value comes from component state'),
                           ('effect cleanup', 'the work that ends a subscription or request before it is replaced')],
                  part='web', file='38b-react.gm',
                  needs=['typescript', 'dom', 'js-deeper'],
                  summary=[
                      'JSX describes an element tree. A transform turns each tag into a call that returns a description; React decides how that becomes DOM.',
                      'State belongs in the nearest common parent of the components that need it. A controlled input shows the state value and reports edits through `onChange`.',
                      'A stable key follows a row through sorting. An index key follows the slot, so a draft can move to the wrong device.',
                      'Spreading copies one level. Copy every container on the path from the changed field to the state value.',
                      'An effect synchronises with something outside React. Cleanup retires the previous request so a slower reply cannot overwrite the later search.',
                  ])
