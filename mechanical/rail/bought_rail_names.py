"""Order names of the bought parts in rail/step. Pure Python, so the table can read it inside Fusion too. Owner RAIL DRIVE."""
import params as P

_h = P.RACK_HOLES
_a = _h[0] - (P.RACK_X - P.RACK_L / 2)              # from the end of the rack to its first hole; the order code follows params.py
# what to order. Prices of one pack in US$ where they were read
BUY = {
    'm2.5x6_csk': 'McMaster 91294A034 (25 for 7.00)',
    'm2.5x8_csk': 'McMaster 91294A035',
    'm3x8_csk': 'McMaster 91294A128 (100 for 5.82)',
    'm3x12_csk': 'McMaster 91294A132 (100)',
    'm3x20_csk': 'McMaster 91294A136 (100)',
    'shim_3x6x0.1': 'AliExpress 1005001878233881, 3 x 6 x 0.1 (50). 3 x 7 x 0.1 fits only just: 0.1 is left beside the rack',
    'rack_m1_78': f'JLCMC CALB-C2-JP, module 1.0, L{P.RACK_L:.0f}, ZD, A{_a:.0f}, B{_h[1] - _h[0]:.0f}, C{_h[2] - _h[1]:.0f}: hardened rack with three counterbored M3 holes in the side',
    'spring_k44': 'McMaster 9664K44 (36 in for 9.14), cut to 54 coils, 64 mm',
    'spring_k17': 'McMaster 9664K17 (36 in for 6.76), cut to 94 coils, 83 mm',
}
