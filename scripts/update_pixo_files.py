import os
import msgpack
pixos = [
    r"C:\Users\Lionel\Downloads\PIXOS-V2\jo2-temp.pixo",
    r"C:\Users\Lionel\Downloads\PIXOS-V2\smith2-temp.pixo",
    r"C:\Users\Lionel\Downloads\PIXOS-V2\kate2-temp.pixo",
    r"C:\Users\Lionel\Downloads\PIXOS-V2\janet2-temp.pixo",
]

for pixo in pixos:
    with open(pixo, 'rb') as f:
        data = msgpack.load(f)

    import pprint
    # pprint.pprint(data['data']['animations'])

    animations = (
        'affraid',
        'asleep',
        'bet',
        'balcony',
        'call',
        'coma',
        'death',
        'defeat',
        'drink',
        'hands-up',
        'gunshot',
        'idle',
        'order',
        'poker',
        'smoke',
        'suspicious',
        'startup',
        'vomit',
        'victory',
        'walk',
        'walk-back')
    print(data['data']['animations'].keys())
    continue
    animations = {
        data['data']['animations'].get(a, {'images': [], 'exposures': []})
        for a in animations}
    print(animations)
    # data['data']['animations'] = animations
    # with open(f'{os.path.splitext(pixo)[0]}-fixed.pixo', 'wb') as f:
    #     msgpack.dump(data, f)
