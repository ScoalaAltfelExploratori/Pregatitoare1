"""Check the seven laboratory exports against trajectories recorded in the ScratchJr editor."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CAPTURES = ROOT / 'capturi_laborator'
HOME = (144, 276)
START = {'baterie': (96, 312), 'camera': (48, 312)}
TRAY = {'baterie': (408, 312), 'camera': (456, 312)}


def pos(frame, actor):
    obj = frame['a']['p1_' + actor]
    return obj['x'], obj['y']


def check(project):
    key = project['key']
    run = json.loads((CAPTURES / (key + '.json')).read_text(encoding='utf-8'))
    archive = (ROOT / 'solutii_curier' / project['file']).read_bytes()
    assert hashlib.sha256(archive).hexdigest() == run['sha256'] == project['sha256']
    frames = run['frames']
    assert frames[-1]['go'] == 'go on'
    actors = project['pages'][0]['sprites']
    for actor in actors:
        for i in range(len(actor['scripts'])):
            assert (CAPTURES / f"{key}-{actor['id']}-{i}.jpg").is_file()
    if key == 'start':
        assert all(not a['scripts'] for a in actors)
        assert all(f['a'] == frames[0]['a'] and not f['speech'] for f in frames)
        return 0
    assert any(f['go'] == 'go off' for f in frames)
    if key == 'm1':
        assert all(pos(f, 'robot') == HOME and pos(f, 'camera') == START['camera'] for f in frames)
        assert pos(frames[-1], 'baterie') == (144, 240)
        assert not any(f['speech'] for f in frames)
        return 0
    order = ['camera', 'baterie'] if key == 'r2' else ['baterie', 'camera']
    if key == 'm2':
        order = ['baterie']
        assert all(pos(f, 'camera') == START['camera'] for f in frames)
    cursor = 0
    for part in order:
        pick = next(i for i,f in enumerate(frames) if pos(f, part) != START[part])
        assert pick >= cursor
        depart = next(i for i in range(pick,len(frames)) if pos(frames[i],'robot') != HOME)
        assert all(pos(f,'robot') == HOME for f in frames[cursor:depart])
        unload = next(i for i in range(depart,len(frames)) if pos(frames[i],'robot') == (336,276))
        for f in frames[depart:unload]:
            x,y = pos(f,'robot')
            assert pos(f,part) == (x,y-36), (key,part,x,y)
        landed = next(i for i in range(unload,len(frames)) if pos(frames[i],part) == TRAY[part])
        assert all(pos(f,'robot') == (336,276) for f in frames[unload:landed])
        assert all(pos(f,part) == TRAY[part] for f in frames[landed:])
        cursor = next(i for i in range(landed,len(frames)) if pos(frames[i],'robot') == HOME)
    assert any(f['speech'] for f in frames[cursor:])
    assert not any(f['speech'] for f in frames[:cursor])
    assert pos(frames[-1],'robot') == HOME
    if key == 'creatie':
        # Each crossing of the barrier's column must clear the full height of both sprites.
        for f in frames:
            rx,ry = pos(f,'robot')
            bx,by = pos(f,'bariera')
            if abs(rx-bx) < (108+48)/2:
                assert ry + 54/2 < by - 36/2
    return next(f['t'] for f in frames if pos(f,'robot') != HOME) - frames[0]['t']


if __name__ == '__main__':
    projects = json.loads((ROOT / 'curier.json').read_text(encoding='utf-8'))['projects']
    load_times = {p['key']:check(p) for p in projects}
    assert load_times['r1'] > 1.5 * load_times['m3']
    print('PASS: seven imported projects, visible deliveries, color order, empty returns, barrier, slow loading and final reply.')
