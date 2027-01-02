"""Tip heights, the way of the robot, payload, the joint tables, and the command that makes the numbers."""
import csv
import importlib.util
import json
import math
import re

import pytest

import make_geometry
from cobot_gripper import geometry as geo
from cobot_gripper import gripper_registers as reg


def test_rail_tips_never_move():
    for kind in ('rail', 'iris'):
        assert {geo.tip_height(kind, mm) for mm in range(geo.drive(kind).full + 1)} == {geo.numbers(kind)['tip']}
        assert geo.tip_move(kind, 140, 0) == geo.dip(kind, 140, 0) == 0


@pytest.mark.parametrize('start, end', [(140, 0), (140, 60), (20, 140), (80, 80), (100, 35)])
def test_tip_move_keeps_the_tips_at_one_height(start, end):
    """Robot flange at height z over the table, tool pointing down: tips at z - tip_height."""
    z = 300.0
    before = z - geo.tip_height('link', start)
    after = z - geo.tip_move('link', start, end) - geo.tip_height('link', end)
    assert before == pytest.approx(after)


def test_direction_of_the_move():
    """Open tips are nearer to the robot flange. Closing pushes them toward the table, so the robot must go back."""
    assert geo.tip_height('link', 140) < geo.tip_height('link', 40)
    assert geo.tip_move('link', 140, 40) == -geo.tip_move('link', 40, 140) < -15
    assert 'TOWARD THE ROBOT' in geo.tip_words('link') and 'same height' in geo.tip_words('rail')


def test_the_registers_fit_the_motion_file():
    """tip_drop_mm in motion.json counts toward the robot, the register the other way."""
    m = json.loads((make_geometry.MECH / 'link/motion.json').read_text(encoding='utf-8'))
    at, drop = (m['curve_columns'].index(c) for c in ('opening_mm', 'tip_drop_mm'))
    for row in m['curve']:
        if 0 <= row[at] <= reg.STROKE:
            assert reg.tip_shift(reg.GripperType.LINK, row[at]) == pytest.approx(-row[drop], abs=.15)


def test_readmes_say_how_far_the_tips_move():
    way = -geo.tip_move('link', 140, 0)
    for name in ('host', 'robot', 'robot/dobot_cr3', 'robot/ur', 'ros2'):
        text = (make_geometry.HERE.parent / name / 'README.md').read_text(encoding='utf-8')
        told = re.findall(r'about (\d+) mm (?:nearer to|toward) the robot', text)
        assert told and all(abs(int(t) - way) < 1.5 for t in told), name


def test_where_the_fingers_of_iris_stand():
    """Against the numbers of the CAD: three arms turn on three pivots, every finger lies on the part. And what the robot pages say."""
    spec = importlib.util.spec_from_file_location('iris_params', make_geometry.MECH / 'iris/params.py')
    cad = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cad)
    for mm in (3, 25, 40, 80, 150):
        for i, pivot in enumerate(cad.PIVOTS):
            turned = math.radians(pivot + 180 + cad.phi(mm))           # closed every arm points to the middle
            x, y = (cad.R * f(math.radians(pivot)) + cad.L * f(turned) for f in (math.cos, math.sin))
            assert math.hypot(x, y) == pytest.approx(mm / 2 + cad.FINGER_R)
            assert math.degrees(math.atan2(y, x)) % 360 == pytest.approx((geo.finger_angle(mm) + 120 * i) % 360)
    for name in ('robot/dobot_cr3', 'robot/ur'):
        text = (make_geometry.HERE.parent / name / 'README.md').read_text(encoding='utf-8')
        told = re.search(r'stands (\d+) degrees from \+X toward \+Y on a 25 mm part, (\d+) at 40 mm, (\d+) at 80 mm', text)
        assert [int(t) for t in told.groups()] == [round(geo.finger_angle(mm)) for mm in (25, 40, 80)]
        assert f'needs {2 * cad.FINGER_R + 5:g} mm of free room beside the part: {2 * cad.FINGER_R:g} mm for itself and 5 mm to open' in text


def test_dip():
    assert geo.dip('link', 140, 60) == 0                                    # the end is the lowest point
    assert geo.dip('link', 140, 0) == max(reg.TIP_SHIFT_LINK) > 0           # near 30 mm the tips are lower than closed
    assert geo.dip('link', 100, 10) == pytest.approx(max(reg.TIP_SHIFT_LINK) - reg.tip_shift(2, 10))


def test_other_finger():
    assert geo.tip_height('rail', 0, finger=80) == geo.tip_height('rail', 0) + 18
    assert geo.numbers('link', 80)['mass'] > geo.numbers('link')['mass'] == geo.numbers('link', '62')['mass']
    with pytest.raises(ValueError, match='no finger 70'):
        geo.tip_height('rail', 0, 70)


@pytest.mark.parametrize('kind', ['rail', 'link', 'iris'])
def test_payload(kind):
    n = geo.numbers(kind)
    assert geo.payload(kind) == (n['mass'], pytest.approx(n['com']))
    kg, com = geo.payload(kind, .3)
    assert kg == n['mass'] + .3 and n['com'][2] < com[2] < geo.tip_height(kind, 70)


@pytest.mark.parametrize('kind, finger', [(k, f) for k in geo.KINDS for f in geo.NUMBERS[k]['fingers']])
def test_heaviest_part(kind, finger):
    """Both readings of the CR3 manual."""
    n, tip = geo.numbers(kind, finger), max(geo.tip_height(kind, mm, finger) for mm in range(141))
    mild, strict = geo.heaviest_part(kind, 3, 80, finger), geo.heaviest_part(kind, 3, 80, finger, strict=True)
    assert mild * tip + n['mass'] * n['com'][2] == pytest.approx(3 * 80) and n['mass'] + mild < 3
    assert strict < mild and (strict == 0) == (n['com'][2] >= 80)
    if strict:
        assert (strict * tip + n['mass'] * n['com'][2]) / (strict + n['mass']) == pytest.approx(80)


@pytest.mark.parametrize('kind', ['rail', 'link', 'iris'])
def test_drive(kind):
    d = geo.drive(kind)
    motion = json.loads((make_geometry.MECH / kind / 'motion.json').read_text(encoding='utf-8'))
    assert d.free_opening() == d.full or d.pull(d.free_opening()) == pytest.approx(motion['heat']['for_ever_Nm'], abs=.01)
    assert d.wait <= d.free_opening() + 3        # as make_grippers.py allows
    assert d.pull(d._at[-1]) < .01 if d.parks else d.pull(d.full) > d.pull(100)
    assert d.share == motion.get('fingers', 2) / 2 and d.closed == motion['opening'][0]
    for mm in range(0, d.full + 1, 7):
        assert min(d.spring(mm), d.hold_for_hours(mm)) <= d.grip_for_ever(mm) <= max(d.possible_force(mm), d.spring(mm)) <= d.most
    assert (d.grip_for_ever(d.full) < d.spring(d.full)) == (kind != 'rail')      # wide open their plastic may hold less for hours than their springs press with
    some = d.possible_force(60)
    assert d.steady_force(60, d.torque(60, some)) == pytest.approx(some)


@pytest.mark.parametrize('bad', ['both', 0, 4, None])
def test_type_names(bad):
    with pytest.raises(ValueError, match="'rail', 'link' or 'iris'"):
        geo.as_type(bad)


def test_model_tables(tmp_path):
    """The files that mechanical/cadkit/export_robot.py writes, made small."""
    folder = tmp_path / 'link'
    folder.mkdir()
    joints = {'arm': dict(kind='turn', lead=True, mimic=False), 'copy': dict(kind='turn', lead=False, mimic=True),
              'rack': dict(kind='slide', lead=False, mimic=False)}
    (folder / 'link.json').write_text(json.dumps(dict(joints=joints)))
    with open(folder / 'link_curves.csv', 'w', newline='') as f:
        csv.writer(f).writerows([['opening_mm', 'arm_rad', 'copy_rad', 'rack_m', 'tip_height_m'],
                                 [0, 0, 0, 0, .2], [70, -.4, .4, .01, .2], [140, -1, 1, .03, .19]])
    m = geo.Model(folder)
    assert m.lead == 'arm' and m.published == ['arm', 'rack']
    assert m.value('arm', 35) == pytest.approx(-.2) and m.value('rack', 105) == pytest.approx(.02)
    assert m.value('arm', 200) == -1 and m.value('arm', -5) == 0
    for mm in (0, 20, 70, 111, 140):
        assert m.opening(m.value('arm', mm)) == pytest.approx(mm)


def test_texts_fit_the_numbers():
    """If this fails: python make_geometry.py --no-cad"""
    assert make_geometry.texts(check=True) == []


def test_closing_speeds_fit_the_test_plan():
    """If this fails: python make_geometry.py --no-cad, then python dev/tools/text_numbers.py"""
    assert make_geometry.CLOSING.read_text(encoding='utf-8') == make_geometry.closing_text()


def test_generator(monkeypatch, capsys):
    """If it fails: python make_geometry.py --no-cad. A gripper whose CAD cannot be read keeps its numbers, and nobody is told that all is well."""
    text = make_geometry.data_text(geo.NUMBERS, make_geometry.drives())
    assert text == make_geometry.DATA.read_text(encoding='utf-8')
    space = {}
    exec(text, space)
    assert space['NUMBERS'] == geo.NUMBERS and set(space['DRIVE']) == {'rail', 'link', 'iris'}
    assert len(reg.TIP_SHIFT_LINK) == reg.STROKE // reg.TIP_STEP + 1

    class Failed:
        returncode, stdout, stderr = 1, '', 'Traceback\nKeyError: a part is missing'
    monkeypatch.setattr(make_geometry.subprocess, 'run', lambda *a, **k: Failed)
    assert make_geometry.read_cad(geo.NUMBERS) == (geo.NUMBERS, False) and 'THE CAD CANNOT BE READ' in capsys.readouterr().out
    Failed.stderr = "Traceback\nModuleNotFoundError: No module named 'numpy'"            # no mistake, this Python just has no CAD packages
    assert make_geometry.read_cad(geo.NUMBERS) == (geo.NUMBERS, None) and "CAD part not checked: this Python has no module named 'numpy'" in capsys.readouterr().out
