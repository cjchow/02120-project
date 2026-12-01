from export_data import symlog_x, snapshot_indices, scenario_dict, clean, report_dict
import numpy as np
from main import T0

def test_symlog_x():
    """
    tests that symlog_x (that i made the x axis correctly)
    
    t# refers to trial time inputs

    i use assert < 1e-6 bc floats can have rounding errors, which would fail ==
    """
    t1 = 0
    assert abs(symlog_x(t1) - 0.0) < 1e-6
    # t <= 1, so t = pos

    t2 = 0.5
    assert abs(symlog_x(t2) - 0.5) < 1e-6
    # t <= 1, so t = pos

    t3 = 1
    assert abs(symlog_x(t3) - 1.0) < 1e-6
    # t <= 1, so t = pos

    t4 = 10
    assert abs(symlog_x(t4) - 2.0) < 1e-6
    # t > 1, so pos = 1 + log10(10) = 1 + 1 = 2

    t5 = 60
    assert 2.0 < symlog_x(t5) and symlog_x(t5) < 3.0
    # t > 1, so pos = 1 + log10(60), and 10 < 60 < 100, so between (2,3)

def test_snapshot_indices():
    """
    tests that snapshot_indices is correctly: 
        1. producing the right number of snapshots
        2. the snapshot times are correct (tests that the first 3 values match)
        3. the last index is still within run()'s array length
    """
    snapshots: list[int] = snapshot_indices(60)

    assert len(snapshots) == 71

    assert snapshots[0:3] == [0, 30, 60] # aka 0 days/steps elapsed, 30 steps passed, 60 steps passed at the start, month 1, and month 2

    assert snapshots[-1] < 21915

def test_scenario_dict():
    """
    tests that scenario_dict is correctly turning the output of run() into a dictionary
    """
    a = np.array([10.0, 20.0, 30.0, 40.0])
    wob = np.array([[10.0, 20.0, 30.0], [12.0, 24.0, 36.0], [7.0, 14.0, 21.0], [6.7, 6.7, 6.7]])
    results = [a, a, a, a, a, wob]
    idx = [0,2]
    idx67 = [0, 3]

    assert scenario_dict(results,idx)["Ts"] == [10.0, 30.0]
    assert scenario_dict(results,idx67)["web"] == [[10.0, 20.0, 30.0], [6.7, 6.7, 6.7]]
    # making sure they correspond to their appropriate list values
    
    wob2 = wob * 67
    results2 = [a, 2*a, 4*a, a+1, a*67, wob2]
    assert scenario_dict(results2, idx)["trans"] == [20.0, 60.0]
    assert scenario_dict(results2, idx)["Ts"] == [40.0, 120.0]
    assert scenario_dict(results2, idx)["prod"] == [670.0, 2010.0]

def test_clean():
    """
    tests that clean() is correctly translating nan -> None for json.dump and that a normal number is unchanged
    """
    assert clean(67) == 67.0
    assert clean(np.nan) is None

def test_report_dict():
    """
    Tests that report_dict has the correct values:
    
    - checks Peak Cooling is calculated correctly (regardless of T0)
    - checks that Years Freezing is calculated correctly (uses years_where, T < 273.15K)
    - checks that Years Dark is calculated correctly (uses years_where, prod < 0.1) 
    - checks that the minimum amongst all levels at a time is calculated correctly 
    - Checks that first_low correctly calculates the first time a food level population fell below 10%
    - checks that below10 correctly identifies times when a food level population falls below 10% (and None if never)
    """
    t = np.array([0, 1, 2, 3])
    a = np.array([10.0, 20.0, 30.0, 40.0])
    wob = np.array([[10.0, 0.5, 30.0], [12.0, 1.0, 36.0], [7.0, 0.05, 21.0], [6.7, 6.7, 6.7]])
    Ts = np.array([T0, T0 - 5, T0 - 20, T0 - 10]) # [288, 283, 268, 278] when T0 = 288K
    prod = np.array([0.1, 0.001, 0.0067, 0.67])
    results = [t, a, Ts, a, prod, wob]

    assert abs(report_dict(results)["peak_cooling"] - 20) < 1e-6
    assert abs(report_dict(results)["yrs_freezing"] - 1) < 1e-6
    assert abs(report_dict(results)["yrs_dark"] - 2) < 1e-6
    assert abs(report_dict(results)["levels"][0]["min"] - 6.7) < 1e-6
    assert abs(report_dict(results)["levels"][1]["recover"] - 3) < 1e-6                        
    assert report_dict(results)["levels"][0]["below10"] is None
    assert abs(report_dict(results)["levels"][1]["below10"] - 2) < 1e-6


test_report_dict()
test_symlog_x()
test_snapshot_indices()
test_scenario_dict()
test_clean()
print("all tests passed!")