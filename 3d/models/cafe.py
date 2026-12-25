"""Corner Cafe seen from behind the counter: customers walk up and face us."""
from tk import *
from props import wood, leaf, model, W1, W2, W3, finish as _f
from home import planks, wall, TRIM, CRM
def build():
    ZB, WX = -2.5, 3.2; H = 3.7
    w0, w1, a, b = 1.05, 2.75, 1.05, 2.55
    wl = [wall(-WX, w0, 0, H, ZB, '#F6E0BD'), wall(w1, WX, 0, H, ZB, '#F6E0BD'), wall(w0, w1, 0, a, ZB, '#F6E0BD'), wall(w0, w1, b, H, ZB, '#F6E0BD')]
    brick = [rbox((.300, .118, .02), .008, 1, mixc('#C9806C', '#DE9A83', ((i * 7 + j * 5) % 11) / 11), (-WX + .16 + i * .312 + (j % 2) * .156, .06 + j * .130, ZB + .008)) for j in range(8) for i in range(21) if -WX + .16 + i * .312 + (j % 2) * .156 < WX]
    fl = planks(-WX, WX, ZB, 1.2, .3, '#C99663', seed=9)
    win = [rbox((.09, b - a + .1, .10), .02, 2, '#6B4A3A', (x, (a + b) / 2, ZB)) for x in (w0, (w0 + w1) / 2, w1)] + [rbox((w1 - w0 + .1, .09, .10), .02, 2, '#6B4A3A', ((w0 + w1) / 2, y, ZB)) for y in (a, b)] + [rbox((w1 - w0 + .3, .05, .22), .015, 2, W1, ((w0 + w1) / 2, a - .07, ZB + .08))]
    out = [grid(2.2, 2, 2, 8, lambda P, N: mixc('#FFF3D9', '#BFE3F2', 0) * (1 - np.clip((P[:, 1] - 1) / 1.6, 0, 1))[:, None] + hx('#A9DBF0') * np.clip((P[:, 1] - 1) / 1.6, 0, 1)[:, None], (1.9, 1.9, ZB - .7), (90, 0, 0))]
    out += [rbox((.5, h, .05), .01, 1, c, (x, 0, ZB - .5), base=True) for x, h, c in ((1.15, 1.9, '#E9B7A2'), (1.65, 1.65, '#B5CFCB'), (2.2, 2.05, '#E9D29C'), (2.7, 1.75, '#CDBBE2'))] + [rbox((.10, .15, .03), .01, 1, '#FFF8DC', (x + d, y, ZB - .47)) for x, y in ((1.15, 1.6), (1.65, 1.4), (2.2, 1.75), (2.7, 1.5)) for d in (-.11, .11)]
    # striped valance
    val = [extr([(-.085, 0), (.085, 0), (.085, -.20), *[(.085 * math.cos(t), -.20 - .06 * math.sin(t)) for t in np.linspace(0, math.pi, 8)], (-.085, -.20)], .03, .006, '#E27C72' if i % 2 else '#FFF6E6', (w0 - .05 + i * .1705 + .03, b + .24, ZB + .16)) for i in range(11)]
    # menu board
    mb = [rbox((1.62, 1.12, .06), .03, 3, W2, (-.62, 2.32, ZB + .04)), rbox((1.48, .98, .066), .012, 2, '#3F4A46', (-.62, 2.32, ZB + .042)), text('CAFE MENU', .15, .006, .001, '#F6C445', (-.62, 2.66, ZB + .078))]
    for i, (n, p) in enumerate((('Coffee', '3'), ('Cake', '4'), ('Tea', '3'))): mb += [text(n, .125, .005, .001, '#FFF6E6', (-1.24, 2.44 - i * .20, ZB + .078), align='LEFT'), text('$' + p, .125, .005, .001, '#F0A79C', (-.10, 2.44 - i * .20, ZB + .078)), rbox((.36, .008, .004), .001, 1, '#8b9a92', (-.46, 2.41 - i * .20, ZB + .077))]
    # shelves with cups
    sh = [rbox((1.25, .05, .26), .014, 2, wood(W1, .08), (-2.35, y, ZB + .14), base=True, div=(7, 1, 3)) for y in (1.45, 1.95, 2.45)]
    cu = []; C = ['#F28B82', '#5FA9A5', '#F6C445', '#8C78E8', '#FFF6E6', '#8FC7E8']
    for j, y in enumerate((1.50, 2.00, 2.50)):
        for i in range(5):
            x = -2.85 + i * .25
            if (i + j) % 4 == 3: cu += [lathe([(0, 0), (.055, 0), (.06, .01), (.06, .15), (.045, .17), (0, .17)], 16, '#E8CFA0', (x, y, ZB + .14)), rcyl(.05, .035, .01, 16, W3, (x, y + .165, ZB + .14))]
            else: cu += [lathe([(0, 0), (.04, 0), (.052, .01), (.056, .09), (.050, .09), (.04, .03), (0, .02)], 18, C[(i * 2 + j) % 6], (x, y, ZB + .14)), tube([(x + .052, y + .07, ZB + .14), (x + .085, y + .065, ZB + .14), (x + .082, y + .03, ZB + .14), (x + .048, y + .024, ZB + .14)], .008, 6, C[(i * 2 + j) % 6], 5)]
    # pendant lamps
    pe = [q for x, z in ((-1.55, -1.1), (0, -1.1), (1.55, -1.1)) for q in (tube([(x, H, z), (x, 2.86, z)], .008, 6, '#4A3B5E', 2), lathe([(.03, .20), (.05, .17), (.16, .05), (.20, 0), (.19, 0), (.15, .05), (.03, .16)], 28, '#5FA9A5', (x, 2.68, z)))]; pg = [ball(.055, '#FFF1C4', (x, 2.72, -1.1), None, 14, 10) for x in (-1.55, 0, 1.55)]
    # round tables and stools at the back
    tb = []
    for x, z in ((-2.0, -1.55), (2.1, -1.5)):
        tb += [lathe([(0, .68), (.33, .68), (.36, .70), (.34, .725), (0, .725)], 30, wood(W1, .10, 0, 40), (x, 0, z)), rcyl(.03, .68, .004, 10, '#4A3B5E', (x, 0, z)), rcyl(.18, .03, .012, 20, '#4A3B5E', (x, 0, z)), lathe([(0, 0), (.03, 0), (.045, .035), (.04, .07), (.02, .11), (.028, .12), (.02, .12), (0, .09)], 14, '#8FC7E8', (x, .725, z))] + [ball((.03, .022, .03), c, (x + dx, .725 + .19, z + dz), None, 9, 6) for dx, dz, c in ((-.03, 0, '#F28B82'), (.03, .02, '#F6C445'), (0, -.03, '#FFF6E6'))] + [tube([(x, .82, z), (x + dx, .725 + .18, z + dz)], .004, 4, '#6FAE79', 2) for dx, dz in ((-.03, 0), (.03, .02), (0, -.03))]
        for s in (-1, 1): tb += [lathe([(0, .42), (.15, .42), (.17, .44), (.16, .475), (0, .485)], 22, '#E27C72', (x + s * .50, 0, z + .1)), *[tube([(x + s * .50 + math.sin(t) * .09, .43, z + .1 + math.cos(t) * .09), (x + s * .50 + math.sin(t) * .15, 0, z + .1 + math.cos(t) * .15)], .014, 7, W2, 2) for t in (.5, 2.07, 3.64, 5.21)]]
    # plant
    pl = [lathe([(0, 0), (.12, 0), (.16, .24), (.175, .24), (.175, .27), (.15, .27), (0, .23)], 24, '#8C78E8', (.62, 0, ZB + .32))] + [leaf(.55 - (i % 3) * .08, .07, ('#7DB277', '#69A064', '#8FC487')[i % 3], (0, 0, 0)).xf((0, 0, 0), (12 + (i % 4) * 11, 0, 0)).xf((.62, .25, ZB + .32), (0, i * 137, 0)) for i in range(11)]
    # counter: top at .92 in front of us
    top = [rbox((6.2, .07, .74), .022, 3, wood('#C98F55', .10), (0, .85, .46), base=True, div=(40, 1, 8)), rbox((6.1, .85, .56), .02, 2, '#8A5A44', (0, 0, .42), base=True, div=(20, 6, 3)), rbox((6.2, .03, .03), .01, 1, '#E8B98A', (0, .90, .10))]
    # espresso machine on the right, cake dome on the left
    ex, ez = 1.72, .40; em = [rbox((.62, .16, .40), .03, 3, '#E27C72', (ex, 1.30, ez), base=True), rbox((.62, .10, .40), .03, 3, '#E27C72', (ex, .92, ez), base=True), rbox((.60, .34, .16), .02, 2, '#D66E64', (ex, .98, ez - .11), base=True), *[rcyl(.045, .05, .008, 16, '#CFCAD8', (ex + s * .14, 1.255, ez + .05)) for s in (-1, 1)], *[tube([(ex + s * .14, 1.265, ez + .08), (ex + s * .14, 1.26, ez + .24)], .014, 8, '#3A2A50', 2) for s in (-1, 1)], *[ball(.02, c, (ex + dx, 1.40, ez + .20), None, 10, 7) for dx, c in ((-.2, '#F6C445'), (-.12, '#FFF6E6'), (.2, '#72C69B'))], *[lathe([(0, 0), (.03, 0), (.04, .05), (.036, .05), (0, .01)], 14, '#FFF6E6', (ex - .2 + i * .13, 1.462, ez)) for i in range(4)], rbox((.50, .012, .20), .004, 1, '#CFCAD8', (ex, 1.022, ez + .08), base=True)]
    dx = -1.78; dm = [rcyl(.07, .10, .02, 18, '#FFF6E6', (dx, .92, .42)), lathe([(0, 0), (.24, 0), (.26, .012), (.25, .02), (0, .02)], 34, '#FFF6E6', (dx, 1.02, .42)), *[q for i in range(3) for q in (lathe([(0, 0), (.05, 0), (.065, .05), (.05, .075), (0, .085)], 14, ('#F3C98B', '#F48FA0', '#C68F62')[i], (dx + math.sin(i * 2.1) * .10, 1.04, .42 + math.cos(i * 2.1) * .10)), ball(.016, '#E4435A', (dx + math.sin(i * 2.1) * .10, 1.132, .42 + math.cos(i * 2.1) * .10), None, 9, 6))]]
    dg = [lathe([(.215, 0), (.22, .02), (.20, .13), (.13, .21), (.03, .235), (0, .236)], 30, '#e9f7ff', (dx, 1.04, .42)), ball(.022, '#e9f7ff', (dx, 1.29, .42), None, 10, 7)]
    m = model('cafe', ('matte', wl + brick + out), ('vinyl', win + val + mb + cu + pe + em + dm), ('wood', fl + sh + tb + top), ('soft', pl), ('glow', pg), dist=.55)
    return _f([m, model('cafe_glass', ('glass', dg), floor=None)])
if __name__ == '__main__': pack(build(), sys.argv[1])
