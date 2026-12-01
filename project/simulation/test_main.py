from main import optical_depth, productivity, food_web_step, recovery_time, run, T0, years_where, first_low
import numpy as np

def test_optical_depth():
    """
    Tests optical depth w known values.
    
    blob_t# is the total tau value that optical_depth returns at t = #
    blob_t# = (tau_soot * e^(-t / t_soot)) + (tau_sulf * e^(-t / t_sulf))
    """

    # tests that the initial optical depth is corret
    # Before any fading (t=0), tau should equal the starting soot thickness (10).
    blob_t0 = optical_depth(0, 10, 1, 0, 1)
    assert blob_t0 == 10
    
    # tests that there's not a missing minus sign in t_yr
    # tests that one lifetime (t=1), the soot drops to e^(−1) ≈ 37%. This isolates soot and catches a sign error that would make the haze grow.
    blob_t1 = optical_depth(1, 10, 1, 0, 1)
    expected = 10 * np.exp(-1) # python's way of writing 10 * e^(-1)
    assert abs(blob_t1 - expected) < 1e-9

    # tests that t_sulf and t_soot aren't accidentally swtiched
    # tests that sulfate fades on its own clock (t_sulf = 5 years). Given different sulfate and soot lifetimes (t_soot != t_sulf), it isolates the sulfate component and catches a mix-up between t_soot and t_sulf.
    blob_t1_switched = optical_depth(1, 0, 1, 10, 5)
    expected_switched = 10 * np.exp(-1 / 5) # aka 10 * e^(-1/5)
    assert abs(blob_t1_switched - expected_switched) < 1e-9

def test_productivity():
    """
    Tests productivity (photosynthesis) w known values
    
    productivity = light * warm
        - light = (trans - 0.01) / 0.49
        - warm = (T - 263) / 25
        
        - Both light and warm are clipped to [0, 1]

    """

    # tests that the light limits (0.01 and 0.5) are correct
    # this isolates light (288 makes warm = 1), so we can check the limits in light
    blah_limits = productivity(0.255, 288)
    assert abs(blah_limits - 0.5) < 1e-9

    # tests that the clip works (for both ends)
    blah_clip = productivity(0.8, 250)
    assert abs(blah_clip - 0.0) < 1e-9

    # tests that productivity is calculated correctly (multiplication) and not averaged/the min taken
    blah_min = productivity(0.255, 275.5)
    assert abs(blah_min - 0.25) < 1e-9

    # test that the dark limit wasn't forgotten
    blah_dark = productivity(0.01, 288)
    assert abs(blah_dark - 0.0) < 1e-9

def test_food_web_step():
    """
    Tests that a step of the food web is correctly being calculated 
    
    - new_row = row + rates * row * (food - row) * dt
        - row = population of each level (0 = producers, 1 = prey, 2 = predators)
        - rates = each food level's response to changes in food availability
        - (food - row) = food available - mouths to feed
        - dt = 1/365.25 (1 day)
    """
    row = np.array([0.9, 0.95, 1.0])
    p = 0.2
    rates = np.array([12.0, 2.0, 0.5])
    dt = 1 / 365.25
    # uses default floor value of 1e-4

    # tests that it matches my hand check (no typos)
    bleh_correct = food_web_step(row, p, rates, dt)
    assert abs(bleh_correct[0] - (0.9 + (12 * 0.9 * (0.2 - 0.9) * (1 / 365.25)))) < 1e-9

    # tests that the floor works (that the maximum ensures the refugia when new_row[i] < 1e-4)
    # when producers are starving, they change very little, and this tests that the floor is functioning (needs a higher tolerance)
    row2 = np.array([1e-4, 0.5, 0.5])
    p2 = 0 # starve them like the french proletariat
    # rates and dt stay the same
    bleh_floor = food_web_step(row2, p2, rates, dt)
    assert abs(bleh_floor[0] - 1e-4) < 1e-16

def test_recovery_time():
    """ 
    tests that the recovery time tracker is functioning properly
    """
    row1 = np.array([1.0, 0.4, 0.001, 0.3, 0.5, 0.8, 0.96])
    time_in_years = [0, 1, 2, 3, 4, 5, 6]

    bob = recovery_time(time_in_years, row1)
    assert bob == 5

    row2 = np.array([1.0, 0.4, 0.001, 0.01, 0.2, 0.3, 0.67])
    joe = recovery_time(time_in_years, row2)
    assert np.isnan(joe)

def test_control():
    """
    tests the control scenario of this simulation
    ensure that Temp (Ts) and web are  flat lines (at 288K and 1.0 respectively) when there's no asteroid impact (aka when tau = 0, or there is no haze from either soot or sulfate)
    """
    t, trans, Ts, Td, prod, web = run(0,1,0,1)

    #Ts and web are lists of temperatures/population percentages, so we can't test the whole list against the original value bc that wouldn't work
    # instead, find the biggest gap's magnitude and check that it's within a 1e-9 tolerance
    biggest_gap_Ts = np.max(np.abs(Ts-T0))
    assert abs(biggest_gap_Ts) < 1e-9

    biggest_gap_web = np.max(np.abs(web - 1.0))
    assert abs(biggest_gap_web) < 1e-9

def test_years_where():
    """
    tests that the mask is masking and that the time step is right and they're being multipleied correctly
    
    - in mask, True means += 1
    - t[1] - t[0] means 1 time step in years (in my model it should be 1/365.25 (aka 1 day)-- can also be whatever (0.5 in test case))
    - above 2 multiplied = total time in years it was True
    """

    t= np.array([0, 0.5, 1.0, 1.5, 2.0])
    mask = np.array([False, True, True, True, False])
    assert abs(years_where(t, mask) - 1.5) < 1e-9
    
def test_first_low():
    """
    checks that first_low is correctly computing if each index in a np.array is less than a threshhold and assigning T if is and F if not, and returning the first T (if any, else nan)
    """
    t = np.array([0, 0.5, 1, 1.5, 2])
    x = np.array([1.0, 0.5, 0.05, 0.02, 0.3])
    threshhold = 0.1
    assert first_low(t, x, threshhold) == 1

    x2 = np.array([1.0, 67, 6.7, 12345, 6789])
    assert np.isnan(first_low(t, x2, threshhold))

test_control()
test_recovery_time()
test_optical_depth()
test_productivity()
test_food_web_step()
test_years_where()
test_first_low()
print("all tests passed!")