import json, os, random, sys, urllib.request

USER = "dekronite"
LENGTH = 7          # snake length
SPEED = 0.09        # seconds per step, lower is faster
SNAKE, HEAD = "#c0344d", "#ff4d63"
LEVELS = ["#221530", "#4b2a73", "#7a4bb0", "#b08a3e", "#f0cf7a"]
NAMES = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]

def fetch():
    q = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
    weeks{contributionDays{weekday contributionLevel}}}}}}"""
    req = urllib.request.Request("https://api.github.com/graphql",
        json.dumps({"query": q, "variables": {"u": USER}}).encode(),
        {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"]})
    data = json.load(urllib.request.urlopen(req, timeout=30))
    weeks = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return {(x, d["weekday"]): NAMES.index(d["contributionLevel"])
            for x, w in enumerate(weeks) for d in w["contributionDays"]}

def demo():
    random.seed(1)
    return {(x, y): random.choice([0, 0, 0, 1, 2, 3, 4]) for x in range(53) for y in range(7)}

def route(cells):
    food = {c for c, l in cells.items() if l}
    pos = (-1, 3)
    path = [(-LENGTH - 1 + i, 3) for i in range(LENGTH + 1)]
    eaten = {}
    while food:
        t = min(food, key=lambda c: (abs(c[0]-pos[0]) + abs(c[1]-pos[1]), c))
        while pos != t:
            x, y = pos
            if x != t[0]: x += 1 if t[0] > x else -1
            else: y += 1 if t[1] > y else -1
            pos = (x, y)
            path.append(pos)
            if pos in food:
                food.remove(pos)
                eaten[pos] = len(path) - 1
    path += [(pos[0] + i, pos[1]) for i in range(1, 60)]   # slither off
    return path, eaten

def draw(cells):
    path, eaten = route(cells)
    n = len(path)
    dur = f"{n * SPEED:.2f}s"
    px = lambda v: 4 + v * 14
    w = px(max(x for x, _ in cells)) + 16
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="104" viewBox="0 0 {w} 104">',
           f'<rect width="{w}" height="104" rx="8" fill="#140a1e"/>']
    for (x, y), level in sorted(cells.items()):
        r = f'<rect x="{px(x)}" y="{px(y)}" width="11" height="11" rx="2" fill="{LEVELS[level]}"'
        if (x, y) in eaten:
            r += (f'><animate attributeName="fill" calcMode="discrete" values="{LEVELS[level]};{LEVELS[0]}" '
                  f'keyTimes="0;{eaten[(x, y)] / n:.5f}" dur="{dur}" repeatCount="indefinite"/></rect>')
        else:
            r += "/>"
        out.append(r)
    for i in reversed(range(LENGTH)):
        pts = [path[max(k - i, 0)] for k in range(n)]
        xs = ";".join(str(px(x)) for x, _ in pts)
        ys = ";".join(str(px(y)) for _, y in pts)
        out.append(f'<rect x="-99" y="-99" width="11" height="11" rx="3" fill="{HEAD if i == 0 else SNAKE}">')
        for attr, vals in (("x", xs), ("y", ys)):
            out.append(f'<animate attributeName="{attr}" calcMode="discrete" values="{vals}" dur="{dur}" repeatCount="indefinite"/>')
        out.append("</rect>")
    return "".join(out) + "</svg>"

if __name__ == "__main__":
    is_demo = "--demo" in sys.argv
    with open("preview.svg" if is_demo else "snake.svg", "w") as f:
        f.write(draw(demo() if is_demo else fetch()))
