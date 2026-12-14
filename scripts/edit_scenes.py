
import os
import json


directory = f"{os.path.dirname(__file__)}/../ragtimerumble/resources/scenes"
files = [f'{directory}/{f}' for f in os.listdir(directory)]
for file in files:
    with open(file, 'r') as f:
        data = json.load(f)

    # for path in data['paths']:
    #     path['gametypes'] = ['advanced', 'basic']

    # for target in data['targets']:
    #     target['gametypes'] = ['advanced', 'basic']

    # popspots = [{'gametypes': ['advanced', 'basic'], 'position': p} for p in data['popspots']]
    # data['popspots'] = popspots
    # if not 'edit_data' in data:
    #     data['edit_data'] = {'background_placeholders': []}
    # for bgph in data['edit_data']['background_placeholders']:
    #     bgph['tile'] = None
    # for overlay in data['overlays']:
    #     overlay['blendmode'] = 'normal'
    # for overlay in data['props']:
    #     overlay['blendmode'] = 'normal'
    # for overlay in data['backgrounds']:
    #     overlay['blendmode'] = 'normal'
    # for overlay in data['npcs']:
    #     overlay['blendmode'] = 'normal'
    # for overlay in data['interactive_props']:
    #     overlay['blendmode'] = 'normal'
    # for overlay in data['vfx']:
    #     overlay['blendmode'] = 'normal'
    # for stair in data['stairs']:
    #     stair['polygon'] = [
    #         [stair['zone'][0], stair['zone'][1]],
    #         [stair['zone'][0], stair['zone'][1] + stair['zone'][3]],
    #         [stair['zone'][0] + stair['zone'][2], stair['zone'][1] + stair['zone'][3]],
    #         [stair['zone'][0] + stair['zone'][2], stair['zone'][1]]]
    #     print(stair)
    # for stair in data['stairs']:
    #     del stair['zone']
    # for shadow_zone in data['shadow_zones']:
    #     shadow_zone['blendmode'] = 'rgba_mult'
    for shadow_zone in data['shadow_zones']:
        shadow_zone['overlay'] = True
    with open(file, 'w') as f:
        json.dump(data, f, indent=2)