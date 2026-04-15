# tac analysis: leaders, blocks, cfg, dominators, loops

# sample tac to test
code = [
    "i = 1",
    "sum = 0",
    "if i > 10 goto 9",
    "t1 = sum + i",
    "sum = t1",
    "t2 = i + 1",
    "i = t2",
    "goto 3",
    "EXIT"
]


def find_leaders(code):
    leaders = {0}  # first line

    for i in range(len(code)):
        line = code[i]

        if "goto" in line:
            parts = line.split("goto")

            if len(parts) > 1 and parts[1].strip().isdigit():
                target = int(parts[1].strip()) - 1

                leaders.add(target)

                if i + 1 < len(code):
                    leaders.add(i + 1)

    return sorted(leaders)


def build_blocks(code, leaders):
    blocks = {}

    for i in range(len(leaders)):
        start = leaders[i]
        end = leaders[i + 1] if i + 1 < len(leaders) else len(code)

        blocks[start] = list(range(start, end))

    return blocks


def build_cfg(code, blocks):
    succ = {}
    pred = {}

    keys = sorted(blocks.keys())

    for i in range(len(keys)):
        b = keys[i]
        succ[b] = []

        last = code[blocks[b][-1]]

        # conditional jump
        if "if" in last and "goto" in last:
            parts = last.split("goto")

            if len(parts) > 1 and parts[1].strip().isdigit():
                target = int(parts[1].strip()) - 1

                for k in keys:
                    if target in blocks[k]:
                        succ[b].append(k)
                        pred.setdefault(k, []).append(b)

            if i + 1 < len(keys):
                nxt = keys[i + 1]
                succ[b].append(nxt)
                pred.setdefault(nxt, []).append(b)

        # unconditional jump
        elif "goto" in last:
            parts = last.split("goto")

            if len(parts) > 1 and parts[1].strip().isdigit():
                target = int(parts[1].strip()) - 1

                for k in keys:
                    if target in blocks[k]:
                        succ[b].append(k)
                        pred.setdefault(k, []).append(b)

        # normal flow
        else:
            if i + 1 < len(keys):
                nxt = keys[i + 1]
                succ[b].append(nxt)
                pred.setdefault(nxt, []).append(b)

    return succ, pred


def dominators(blocks, pred):
    keys = sorted(blocks.keys())
    dom = {}

    all_b = set(keys)
    entry = keys[0]

    for b in keys:
        dom[b] = set(all_b)

    dom[entry] = {entry}

    changed = True
    while changed:
        changed = False

        for b in keys:
            if b == entry:
                continue

            preds = pred.get(b, [])
            if not preds:
                continue

            new = set(all_b)
            for p in preds:
                new = new.intersection(dom[p])

            new.add(b)

            if new != dom[b]:
                dom[b] = new
                changed = True

    return dom

#function to find back edge
def back_edges(succ, dom):
    edges = []

    for b in succ:
        for d in succ[b]:
            if d in dom[b]:
                edges.append((b, d))

    return edges


def natural_loop(edge, pred):
    tail, head = edge
    loop = {tail, head}
    stack = [tail]

    while stack:
        node = stack.pop()
        for p in pred.get(node, []):
            if p not in loop:
                loop.add(p)
                stack.append(p)

    return loop


#run here

leaders = find_leaders(code) #finding leaders first
print("leaders:", [x + 1 for x in leaders]) 

blocks = build_blocks(code, leaders) #building blocks
# map block starts to B0, B1, ...
keys = sorted(blocks.keys())
block_names = {}

for i in range(len(keys)):
    block_names[keys[i]] = f"B{i}"

print("\nbasic blocks:")
for b in keys:
    print(f"\n{block_names[b]}:")
    for i in blocks[b]:
        print(f"{i + 1}: {code[i]}")

succ, pred = build_cfg(code, blocks) #building program flow graph


print("\ncfg:")
for b in succ:
    name = block_names[b]
    targets = [block_names[x] for x in succ[b]]
    print(f"{name} -> {targets}")

dom = dominators(blocks, pred) #finding dominators

print("\ndominators:")
for b in dom:
    name = block_names[b]
    dset = [block_names[x] for x in dom[b]]
    print(f"{name}: {dset}")

edges = back_edges(succ, dom) #finding back-edges

print("\nback edges:")
for b, d in edges:
    print(f"{block_names[b]} -> {block_names[d]}")

print("\nnatural loops:")  #finding natural loops
for e in edges:
    loop = natural_loop(e, pred)
    loop_names = [block_names[x] for x in loop]
    print(f"{block_names[e[0]]} -> {block_names[e[1]]}: {loop_names}")