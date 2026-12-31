"""One list of costs for the whole book, in rupees: (name, lowest, highest, sources).  Sheets costs, roadmap, first_steps and short all count from here."""
from refs import S
RS = 95; D = lambda *d: tuple(round(v * RS) for v in (d if len(d) == 2 else d * 2)); times = lambda n, a, b=None: (n * a, n * (b or a))
STAGES = dict(
    helmet=('New helmet in PLA', [('PLA, 2 spools of 1 kg', *times(2, 800, 1256), ('pla_p', 'pla_p2')), ('Screws, nuts, washers, 16 packs of 25', *times(16, 44, 100), ('screw_p', 'nut_p')), ('Foam sheet, foam tape, cord, rubber trim', 480, 845, ('eva_p', 'tape_p', 'cord_p', 'trim_p')), ('Epoxy and super glue', 258, 351, ('glue_p', 'glue_p2'))]),
    finder=('People finder on a table', [('Heat camera Topdon TC001', *D(176, 245), ('tc001p',)), ('Radar HLK-LD2450', 999, 999, ('probots',)), ('USB adapter for the radar', 116, 199, ('uart_p', 'uart_p2'))]),
    wear=('On the helmet', [('Depth camera OAK-D Lite', *D(149), ('oakp',)), ('Raspberry Pi 5, 8 GB, with 13 TOPS AI board', 26700, 26700, ('pi_robu', 'hat')), ('Cooler and memory card', 465 + 590, 465 + 1662, ('cool_p', 'card_p', 'card_p2')), ('Adapter HDMI to USB-C for the glasses', 2842, 2842, ('hdmi_p',)), ('Power bank 20,000 mAh, 65 W', 2049, 2099, ('bank_p',)), ('USB hub with its own power', 1163, 2314, ('hub_p', 'hub_p2'))]),
    ai=('Local AI complete', []),
    round=('All round', [('3 more radars with adapters', 3 * (999 + 116), 3 * (999 + 199), ('probots', 'uart_p')), ('Night camera IMX462 for the back', *D(59), ('imx',)), ('Microphone array ReSpeaker', *D(70), ('mics',)), ('2 vibration motors', 2 * 41, 2 * 53, ('buzz_p',))]),
    shell=('Better shell', [('Carbon cloth, Kevlar cloth, epoxy', 3800, 4240, ('cf_p', 'kv_p', 'ep_p'))]))
OLD = [('PLA, 2 spools of 1 kg', *times(2, 800, 1256)), ('Electronics at Robu.in', 3252, 3252), ('Screws, 10 packs of 25', *times(10, 44, 100)), ('Foam', 250, 600), ('Epoxy and super glue', 258, 351)]
ABROAD = ('Heat camera Topdon TC001', 'Depth camera OAK-D Lite', 'Night camera IMX462 for the back', 'Microphone array ReSpeaker'); JETSON = (32500 - 26700 - 465, 55000 - 26700 - 465)
total = lambda L: (sum(r[1] for r in L), sum(r[2] for r in L)); STAGE = {k: total(v[1]) for k, v in STAGES.items()}; ALL = tuple(sum(v[i] for v in STAGE.values()) for i in (0, 1)); GOODS = tuple(sum(r[i] for _, L in STAGES.values() for r in L if r[0] in ABROAD) for i in (1, 2)); DUTY = tuple(v * .3098 for v in GOODS)
near = lambda v, d=-2: f'{round(v, d):,.0f}'
span = lambda p, d=-2: f'{near(p[0], d)}' if round(p[0], d) == round(p[1], d) else f'{near(p[0], d)} to {near(p[1], d)}'
if __name__ == '__main__':
    for k, v in STAGE.items(): print(k, v)
    print('all', ALL, 'old', total(OLD), 'abroad', GOODS, 'duty', DUTY, 'jetson', JETSON)
