from PySide6 import QtCore, QtGui
from pixaloon.data import get_stair_line, get_interaction_text
from pixaloon.canvas.viewport import ViewportMapper
from pixaloon.selection import Selection
from pixaloon.io import get_image, get_tile, get_item
from pixaloon.mathutils import start_end_to_rect_data


def paint_canvas_base(painter, document, viewportmapper, rect):
        painter.setPen(QtCore.Qt.NoPen)
        painter.setBrush(QtGui.QColor(25, 25, 25))
        painter.drawRect(rect)
        painter.setBrush(QtCore.Qt.NoBrush)
        painter.setPen(QtGui.QPen())
        rect = viewportmapper.to_viewport_rect(QtCore.QRect(0, 0, 640, 360))
        painter.drawRect(rect)
        positions = [bg['position'] for bg in document.data['backgrounds']]
        for pos, image in zip(positions, document.backgrounds):
            img_rect = QtCore.QRect(QtCore.QPoint(*pos), image.size())
            img_rect = viewportmapper.to_viewport_rect(img_rect)
            painter.drawImage(img_rect, image)
        positions = [ol['position'] for ol in document.data['overlays']]
        for pos, image in zip(positions, document.overlays):
            img_rect = QtCore.QRect(QtCore.QPoint(*pos), image.size())
            img_rect = viewportmapper.to_viewport_rect(img_rect)
            painter.drawImage(img_rect, image)
        for prop, image in zip(document.data['props'], document.props):
            filters = document.gametypes_display_filters
            if not any(gt in filters for gt in prop['gametypes']):
                continue

            x = prop['position'][0] - prop['center'][0]
            y = prop['position'][1] - prop['center'][1]
            point = QtCore.QPoint(x, y)
            img_rect = QtCore.QRect(point, image.size())
            img_rect = viewportmapper.to_viewport_rect(img_rect)
            painter.drawImage(img_rect, image)
        if document.veil_alpha:
            color = QtGui.QColor(QtCore.Qt.white)
            color.setAlpha(document.veil_alpha)
            painter.setBrush(color)
            painter.setPen(color)
            painter.drawRect(rect)


def paint_background_placeholder(
        painter, placeholder, viewportmapper, selected=False, no_border=False):
    if placeholder['type'] == 'item':
        image = get_item(placeholder['image'])
        rect = QtCore.QRectF(*placeholder['data'], *image.size().toTuple())
        rect = viewportmapper.to_viewport_rect(rect).toRect()
        painter.drawImage(rect, image)
        return
    brush = None
    color = QtGui.QColor(*placeholder['color'])
    if placeholder['tile'] is not None:
        pixmap = QtGui.QPixmap.fromImage(get_tile(placeholder['tile']))
        pixmap = pixmap.scaled(
            viewportmapper.to_viewport_size(pixmap.size()).toSize(),
            QtCore.Qt.KeepAspectRatio,
            QtCore.Qt.FastTransformation)
        brush = QtGui.QBrush()
        brush.setTexture(pixmap)
    if placeholder['type'] == 'polygon':
        paint_polygon(
            painter=painter,
            polygon=placeholder['data'],
            viewportmapper=viewportmapper,
            color=color,
            brush=brush,
            selected=selected,
            no_border=no_border)
    else:
        paint_rect_object(
            painter=painter,
            color=color,
            brush=brush,
            rect=placeholder['data'],
            viewportmapper=viewportmapper,
            selected=selected,
            use_color_alpha=True,
            no_border=no_border)


def render_placeholder_image(document):
    pixmap = QtGui.QPixmap(640, 360)
    pixmap.fill(QtCore.Qt.black)
    painter = QtGui.QPainter(pixmap)
    viewportmapper = ViewportMapper()
    placeholders = document.data['edit_data']['background_placeholders']
    for placeholder in placeholders:
        paint_background_placeholder(
            painter=painter,
            placeholder=placeholder,
            viewportmapper=viewportmapper,
            selected=False,
            no_border=True)
    painter.end()
    return pixmap.toImage()


def paint_canvas_selection(painter, document, viewportmapper):
    selection = document.selection
    match selection.tool:
        case Selection.POPSPOT:
            painter.setPen(QtCore.Qt.white)
            painter.setBrush(QtCore.Qt.white)
            for row in document.selection.data:
                x, y = document.data['popspots'][row]['position']
                point = QtCore.QPoint(x, y)
                point = viewportmapper.to_viewport_coords(point)
                painter.drawEllipse(point, 4, 4)
        case Selection.STAIR:
            paint_polygon(
                painter=painter,
                polygon=document.data['stairs'][selection.data]['polygon'],
                viewportmapper=viewportmapper,
                selected=True)
            # paint_rect_object(
            #     painter=painter,
            #     rect=document.data['stairs'][selection.data]['zone'],
            #     viewportmapper=viewportmapper,
            #     selected=True)
        case Selection.PROP:
            prop = document.data['props'][selection.data]
            image = document.props[selection.data]
            paint_selected_prop(painter, prop, image, viewportmapper)
        case Selection.BGPH:
            edit_data = document.data['edit_data']
            d = edit_data['background_placeholders'][selection.data]
            paint_background_placeholder(painter, d, viewportmapper, True)
        case Selection.WALL:
            paint_polygon(
                painter=painter,
                polygon=document.data['walls'][selection.data],
                viewportmapper=viewportmapper,
                selected=True)
        case Selection.PATH:
            path = document.data['paths'][selection.data[0]]
            paint_selected_path(
                painter=painter,
                path=path,
                point_selected_index=selection.data[1],
                viewportmapper=viewportmapper)
        case Selection.NO_GO_ZONE:
            paint_rect_object(
                painter=painter,
                rect=document.data['no_go_zones'][selection.data],
                viewportmapper=viewportmapper,
                selected=True)
        case Selection.INTERACTION:
            zone = (
                document.data['interactions'][selection.data]['zone'] or
                document.data['interactions'][selection.data]['attraction'])
            if zone is None:
                return
            paint_rect_object(
                painter=painter,
                rect=zone,
                viewportmapper=viewportmapper,
                selected=True)
        case Selection.FENCE:
            paint_rect_object(
                painter=painter,
                rect=document.data['fences'][selection.data],
                viewportmapper=viewportmapper,
                selected=True)
        case Selection.SHADOW:
            paint_polygon(
                painter=painter,
                polygon=document.data['shadow_zones'][selection.data]['polygon'],
                viewportmapper=viewportmapper,
                selected=True)
        case Selection.NPC:
            if selection.data is not None:
                paint_npc(
                    painter=painter,
                    npc=document.data['npcs'][selection.data],
                    viewportmapper=viewportmapper,
                    selected=True)
        case Selection.TARGET:
            paint_canvas_target(
                painter=painter,
                target=document.data['targets'][selection.data[0]],
                viewportmapper=viewportmapper,
                selected=True,
                selected_destination=selection.data[1])
        case Selection.OVERLAY:
            pos = document.data['overlays'][selection.data]['position']
            image = document.overlays[selection.data]
            img_rect = QtCore.QRect(QtCore.QPoint(*pos), image.size())
            img_rect = viewportmapper.to_viewport_rect(img_rect)
            pen = QtGui.QPen(QtGui.Qt.white)
            pen.setWidth(5)
            painter.setPen(pen)
            painter.setBrush(QtCore.Qt.NoBrush)
            painter.drawRect(img_rect)
            y = document.data['overlays'][selection.data]['y']
            paint_switch(painter, y, viewportmapper)


def paint_switch(painter, y, viewportmapper):
        pen = QtGui.QPen(QtGui.Qt.white)
        pen.setWidth(3)
        painter.setPen(pen)
        y = viewportmapper.to_viewport_coords(QtCore.QPoint(0, y)).y()
        x = viewportmapper.to_viewport(-1_000_000)
        x2 = viewportmapper.to_viewport(1_000_000)
        painter.drawLine(QtCore.QLine(x, y, x2, y))


def paint_scores(painter, document, viewportmapper):
    position = document.data['score']['ol']['position']
    image = document.scores['overlay']
    rect = QtCore.QRect(QtCore.QPoint(*position), image.size())
    rect = viewportmapper.to_viewport_rect(rect)
    painter.drawImage(rect, image)
    for i in range(1, 5):
        p = f'player{i}'
        position = document.data['score'][p]['life']['position']
        image = document.scores[p]['life']
        rect = QtCore.QRect(QtCore.QPoint(*position), image.size())
        rect = viewportmapper.to_viewport_rect(rect)
        painter.drawImage(rect, image)
        position = document.data['score'][p]['bullet']['position']
        image = document.scores[p]['bullet']
        rect = QtCore.QRect(QtCore.QPoint(*position), image.size())
        rect = viewportmapper.to_viewport_rect(rect)
        painter.drawImage(rect, image)
        position = document.data['score'][p]['coins_position']
        image = document.scores['coin-stack']
        rect = QtCore.QRect(QtCore.QPoint(*position), image.size())
        rect = viewportmapper.to_viewport_rect(rect)
        painter.drawImage(rect, image)


def paint_canvas_popspots(painter, document, viewportmapper):
    painter.setPen(QtCore.Qt.yellow)
    painter.setBrush(QtCore.Qt.yellow)
    for popspot in document.data['popspots']:
        filters = document.gametypes_display_filters
        if not any(gt in filters for gt in popspot['gametypes']):
            continue
        x, y = popspot['position']
        point = QtCore.QPoint(x, y)
        point = viewportmapper.to_viewport_coords(point)
        painter.drawEllipse(point, 2, 2)


def paint_canvas_props(painter, document, viewportmapper):
    for prop in document.data['props']:
        filters = document.gametypes_display_filters
        if not any(gt in filters for gt in prop['gametypes']):
            continue
        color = QtGui.QColor('pink')
        pen = QtGui.QPen()
        pen.setWidth(viewportmapper.to_viewport(1))
        pen.setColor(color)
        painter.setPen(pen)
        position = prop['position'][0], prop['position'][1]
        center = prop['center'][0], prop['center'][1]
        p1 = QtCore.QPointF(*position)
        p2 = QtCore.QPointF(*center)
        p = viewportmapper.to_viewport_coords(p1 - p2)
        painter.drawPoint(p)
        color = QtGui.QColor('pink')
        painter.setPen(color)
        color.setAlpha(50)
        painter.setBrush(color)
        box = [
            prop['box'][0] + prop['position'][0],
            prop['box'][1] + prop['position'][1],
            prop['box'][2],
            prop['box'][3]]
        rect = viewportmapper.to_viewport_rect(QtCore.QRectF(*box))
        painter.drawRect(rect)


def paint_selected_prop(painter, prop, image, viewportmapper):
    x = prop['position'][0] - prop['center'][0]
    y = prop['position'][1] - prop['center'][1]
    point = QtCore.QPoint(x, y)
    img_rect = QtCore.QRect(point, image.size())
    img_rect = viewportmapper.to_viewport_rect(img_rect)
    pen = QtGui.QPen(QtCore.Qt.white)
    pen.setWidth(3)
    painter.setPen(pen)
    painter.setBrush(QtCore.Qt.NoBrush)
    painter.drawRect(img_rect)
    paint_switch(painter, prop['position'][1], viewportmapper)


def paint_canvas_shadow_zones(painter, document, viewportmapper):
    for data in document.data['shadow_zones']:
        filters = document.gametypes_display_filters
        if not any(gt in filters for gt in data['gametypes']):
            continue
        color = QtGui.QColor(*data['color'])
        paint_polygon(painter, data['polygon'], viewportmapper, color)


def paint_canvas_walls(painter, document, viewportmapper):
    for rect in document.data['no_go_zones']:
        paint_rect_object(
            painter, rect, viewportmapper, color=None, selected=False)
    for polygon in document.data['walls']:
        paint_polygon(
            painter, polygon, viewportmapper, color=None, selected=False)


def paint_rect_object(
        painter, rect, viewportmapper,
        color=None, brush=None, selected=False,
        use_color_alpha=False, no_border=False):
    pen = QtGui.QPen(QtCore.Qt.yellow if selected else QtCore.Qt.red)
    pen.setWidth(2 if selected else 1)
    painter.setPen(pen if not no_border else QtCore.Qt.NoPen)
    color = QtGui.QColor(color or QtCore.Qt.red)
    if not use_color_alpha:
        color.setAlpha(125 if selected else 50)
    rect = viewportmapper.to_viewport_rect(QtCore.QRect(*rect))
    if brush:
        transform = QtGui.QTransform()
        transform.translate(rect.left(), rect.top())
        brush.setTransform(transform)
    painter.setBrush(brush or color)
    painter.drawRect(rect)


def paint_polygon(
        painter, polygon, viewportmapper,
        color=None, brush=None, selected=False, no_border=False):
    pen = QtGui.QPen(QtCore.Qt.yellow if selected else QtCore.Qt.red)
    pen.setWidth(2 if selected else 1)
    painter.setPen(pen if not no_border else QtCore.Qt.NoPen)
    if not color:
        color = QtGui.QColor(QtCore.Qt.red)
        color.setAlpha(125 if selected else 50)
    points = [
        viewportmapper.to_viewport_coords(QtCore.QPoint(*p))
        for p in polygon]
    if brush:
        transform = QtGui.QTransform()
        transform.translate(points[0].x(), points[0].y())
        brush.setTransform(transform)
    painter.setBrush(brush or color)
    polygon = QtGui.QPolygonF(points)
    painter.drawPolygon(polygon)


def paint_canvas_stairs(painter, document, viewportmapper):
    for stair in document.data['stairs']:
        color = QtGui.QColor("#DEABDE")
        painter.setPen(color)
        color.setAlpha(50)
        painter.setBrush(color)
        paint_polygon(painter, stair['polygon'], viewportmapper, color=color)
        rect = QtCore.QRect(*polygon_rect(stair['polygon']))
        rect = viewportmapper.to_viewport_rect(rect)
        painter.setPen(QtCore.Qt.white)
        line = get_stair_line(rect, stair['inclination'])
        painter.drawLine(line)


def paint_canvas_target(
        painter,
        target,
        viewportmapper,
        selected=False,
        selected_destination=False):
    color = QtGui.QColor('#FF00FF' if not selected else 'cyan')
    painter.setPen(color)
    color.setAlpha(25 if not selected else 255)
    painter.setBrush(color)
    origin = QtCore.QRect(*target['origin'])
    origin = viewportmapper.to_viewport_rect(origin)
    painter.drawRect(origin)
    lines = []
    for i, dst in enumerate(target['destinations']):
        color = (
            '#FFFF00' if
            not selected else 'white' if
            not selected_destination == i else 'red')
        color = QtGui.QColor(color)
        pen = QtGui.QPen(color)
        pen.setWidth(4 if selected_destination == i and selected else 1)
        painter.setPen(pen)
        color.setAlpha(25 if not selected else 120)
        painter.setBrush(color)
        dst = QtCore.QRect(*dst)
        dst = viewportmapper.to_viewport_rect(dst)
        painter.drawRect(dst)
        lines.append(QtCore.QLineF(origin.center(), dst.center()))
    pen = QtGui.QPen(QtCore.Qt.white if not selected else QtCore.Qt.black)
    pen.setWidth(1 if not selected else 3)
    painter.setPen(pen)
    painter.setBrush(QtCore.Qt.NoBrush)
    for line in lines:
        painter.drawLine(line)


def paint_canvas_fences(painter, document, viewportmapper):
    color = QtGui.QColor(QtCore.Qt.cyan)
    painter.setPen(color)
    color.setAlpha(50)
    painter.setBrush(color)
    for fence in document.data['fences']:
        rect = QtCore.QRect(*fence)
        rect = viewportmapper.to_viewport_rect(rect)
        painter.drawRect(rect)


def paint_canvas_interactions(painter, document, viewportmapper):
    color = QtGui.QColor(QtCore.Qt.green)
    color.setAlpha(50)
    painter.setBrush(color)
    align = QtCore.Qt.AlignCenter
    painter.setPen(QtCore.Qt.white)
    for interaction in document.data['interactions']:
        color.setAlpha(50)
        painter.setBrush(color)
        painter.setBrush(color)
        rect = QtCore.QRect(*interaction['zone'])
        rect = viewportmapper.to_viewport_rect(rect)
        painter.drawRect(rect)
        text = get_interaction_text(interaction)
        painter.drawText(rect, align, text)
        color.setAlpha(25)
        painter.setBrush(color)
        painter.setPen(QtCore.Qt.NoPen)
        rect = QtCore.QRect(*interaction['attraction'])
        rect = viewportmapper.to_viewport_rect(rect)
        painter.drawRect(rect)
        painter.setPen(QtCore.Qt.white)
        painter.setBrush(QtCore.Qt.white)
        if None not in interaction['target']:
            point = QtCore.QPoint(*interaction['target'])
            point = viewportmapper.to_viewport_coords(point)
            painter.drawEllipse(point, 2, 2)
        elif interaction['target'][0] is None:
            y = interaction['target'][1]
            p1 = QtCore.QPoint(interaction['zone'][0], y)
            p1 = viewportmapper.to_viewport_coords(p1)
            x = interaction['zone'][0] + interaction['zone'][2]
            p2 = QtCore.QPoint(x, y)
            p2 = viewportmapper.to_viewport_coords(p2)
            painter.drawLine(p1, p2)
        elif interaction['target'][1] is None:
            x = interaction['target'][0]
            p1 = QtCore.QPoint(x, interaction['zone'][1])
            p1 = viewportmapper.to_viewport_coords(p1)
            y = interaction['zone'][1] + interaction['zone'][3]
            p2 = QtCore.QPoint(x, y)
            p2 = viewportmapper.to_viewport_coords(p2)
            painter.drawLine(p1, p2)


def paint_canvas_startups(painter, document, viewportmapper):
    painter.setBrush(QtCore.Qt.green)
    painter.setPen(QtCore.Qt.black)
    font = QtGui.QFont()
    font.setBold(True)
    font.setFamily('terminal')
    font.setPointSize(12)
    painter.setFont(font)
    last_point = None
    for i, point in enumerate(document.data['startups']['unassigned']):
        point = viewportmapper.to_viewport_coords(QtCore.QPointF(*point))
        painter.drawEllipse(point, 4, 4)
        painter.drawText(point + QtCore.QPointF(5, 2), f'{i + 1}')
        if last_point:
            painter.drawLine(point, last_point)
        last_point = point
    user_rect = viewportmapper.to_viewport_rect(QtCore.QRectF(-10, -8, 20, 10))
    for i, group in enumerate(document.data['startups']['groups']):
        # startup groups
        directions = 'left', 'up', 'right', 'down'
        points = [
            QtCore.QPointF(*group['popspots'][d]) for d in directions]
        points = [
            viewportmapper.to_viewport_coords(p) for p in points]
        color = QtCore.Qt.white
        color = QtGui.QColor(color)
        painter.setPen(color)
        color.setAlpha(50)
        painter.setBrush(color)
        polygon = QtGui.QPolygonF(points)
        painter.drawPolygon(polygon)
        center = QtCore.QPointF()
        pen = QtGui.QPen()
        pen.setStyle(QtCore.Qt.DashLine)
        painter.setPen(pen)
        painter.setBrush(QtCore.Qt.NoBrush)
        for p in points:
            user_rect.moveCenter(p)
            painter.drawRect(user_rect)
            center += p
        center /= 4
        painter.setBrush(QtCore.Qt.black)
        painter.setPen(QtCore.Qt.black)
        for direction in directions:
            point = QtCore.QPoint(*group['popspots'][direction])
            painter.drawText(
                viewportmapper.to_viewport_coords(point),
                direction)


        # gamepad placement
        painter.setBrush(QtCore.Qt.green)
        painter.setPen(QtCore.Qt.blue)
        last_point = None
        closest_point = None
        for j, point in enumerate(group['assigned']):
            point = viewportmapper.to_viewport_coords(QtCore.QPointF(*point))
            painter.drawEllipse(point, 4, 4)
            painter.drawText(point + QtCore.QPointF(5, 2), f'{j + 1}')
            if not last_point:
                p = point + QtCore.QPointF(25, 2)
                painter.drawText(p, f'Player {i + 1}')
            else:
                painter.drawLine(point, last_point)
            last_point = point
            if closest_point is None:
                closest_point = point
                continue
            closest_point = (
                point if QtCore.QLineF(closest_point, center).length() >
                QtCore.QLineF(point, center).length() else closest_point)
        painter.drawLine(center, closest_point)


def paint_canvas_paths(painter, document, viewportmapper):
    painter.setBrush(QtCore.Qt.NoBrush)
    for path in document.data['paths']:
        filters = document.gametypes_display_filters
        if not any(gt in filters for gt in path['gametypes']):
            continue
        if path['hard']:
            pen = QtGui.QPen(QtCore.Qt.blue)
            pen.setWidth(2)
            pen.setStyle(QtCore.Qt.SolidLine)
        else:
            pen = QtGui.QPen(QtCore.Qt.cyan)
            pen.setStyle(QtCore.Qt.DashDotDotLine)
        painter.setPen(pen)
        points = [
            viewportmapper.to_viewport_coords(QtCore.QPoint(*p))
            for p in path['points']]
        start = None
        for end in points:
            if start is None:
                start = end
                continue
            painter.drawLine(start, end)
            start = end
        painter.setPen(QtCore.Qt.green)
        painter.drawEllipse(points[0], 2, 2)
        painter.setPen(QtCore.Qt.red)
        painter.drawEllipse(points[-1], 1, 1)


def paint_selected_path(painter, path, point_selected_index, viewportmapper):
        pen = QtGui.QPen(QtCore.Qt.white)
        pen.setWidth(4)
        pen.setStyle(QtCore.Qt.SolidLine)
        painter.setPen(pen)
        points = [
            viewportmapper.to_viewport_coords(QtCore.QPoint(*p))
            for p in path['points']]

        r = QtCore.QRectF(-10, -8, 20, 10)
        ref_rect = viewportmapper.to_viewport_rect(r)
        lines = []
        painter.setPen(QtCore.Qt.NoPen)
        painter.setBrush(QtGui.QColor(150, 150, 30))
        start = None
        for end in points:
            rect = QtCore.QRectF(ref_rect)
            rect.moveCenter(end)
            painter.drawRect(rect)
            if start is None:
                last_rect = rect
                start = end
                continue
            lines.append(QtCore.QLineF(start, end))
            start = end
            if not path['hard']:
                continue
            ppoints = [
                rect.topLeft(), rect.bottomLeft(),
                last_rect.bottomLeft(), last_rect.topLeft()]
            painter.drawPolygon(QtGui.QPolygonF(ppoints))
            ppoints = [
                rect.topLeft(), rect.topRight(),
                last_rect.topRight(), last_rect.topLeft()]
            painter.drawPolygon(QtGui.QPolygonF(ppoints))
            ppoints = [
                rect.topRight(), rect.topLeft(),
                last_rect.topLeft(), last_rect.topRight()]
            painter.drawPolygon(QtGui.QPolygonF(ppoints))
            ppoints = [
                rect.bottomRight(), rect.bottomLeft(),
                last_rect.bottomLeft(), last_rect.bottomRight()]
            painter.drawPolygon(QtGui.QPolygonF(ppoints))
            last_rect = rect

        pen = QtGui.QPen(QtCore.Qt.white)
        pen.setWidth(2)
        painter.setPen(pen)
        for line in lines:
            painter.drawLine(line)

        if point_selected_index is not None:
            painter.setPen(QtCore.Qt.NoPen)
            painter.setBrush(QtCore.Qt.yellow)
            painter.drawEllipse(points[point_selected_index], 5, 5)


def paint_path(painter, points, color, width, viewportmapper):
    pen = QtGui.QPen(QtGui.QColor(color))
    pen.setWidth(width)
    painter.setPen(pen)
    start = None
    for end in points:
        end = viewportmapper.to_viewport_coords(QtCore.QPoint(*end))
        if start is None:
            start = end
            continue
        painter.drawLine(start, end)
        start = end

NPC_OFFSETS = {
        'chicken': [32, 55],
        'ghost': [32, 55],
        'dog': [40, 54]}

def paint_npc(painter, npc, viewportmapper, selected=False):
    image = {
        'dog': 'dogo-bark-03.png',
        'sniper': 'sniper-aim-idle-00.png',
        'pianist': 'pianiste-fast-01-00.png',
        'saloon-door': 'saloondoorA-14.png',
        'ghost': 'ghost-idle-001.png',
        'barman': 'barman-iddle-01.png',
        'banjo': 'bandjo-loop-001.png',
        'loop': 'bandjo-loop-001.png',
        'chicken': 'paulette-idle-A-01.png'}.get(npc['type'])
    image = get_image(image)
    pos = npc.get('startposition') or npc.get('position')
    offset = NPC_OFFSETS.get(npc['type'], (0, 0))
    pos = pos[0] - offset[0], pos[1] - offset[1]
    rect = QtCore.QRectF(QtCore.QPointF(*pos), image.size())
    rect = viewportmapper.to_viewport_rect(rect)
    painter.drawImage(rect.toRect(), image)
    if selected is False:
        return
    pen = QtGui.QPen(QtCore.Qt.white)
    pen.setWidth(2)
    painter.setPen(pen)
    painter.setBrush(QtCore.Qt.NoBrush)
    painter.drawRect(rect)
    method = {
        'chicken': paint_selected_chicken,
        'barman': paint_selected_dog,
        'saloon-door': paint_saloon_door,
        'sniper': paint_selected_sniper,
        'ghost': paint_ghost,
        'loop': paint_loop,
        'dog': paint_selected_dog}.get(npc['type'])
    if method:
        method(painter, npc, viewportmapper)


def paint_ghost(painter, npc, viewportmapper):
    brush = QtGui.QBrush(QtCore.Qt.NoBrush)
    paint_rect_object(painter, npc['zone'], viewportmapper, brush=brush)
    paint_switch(
        painter, NPC_OFFSETS['ghost'][1] - npc['y'], viewportmapper)


def paint_loop(painter, npc, viewportmapper):
    paint_switch(painter, npc['switch'], viewportmapper)


def paint_saloon_door(painter, npc, viewportmapper):
    paint_switch(painter, npc['switch'], viewportmapper)
    paint_rect_object(painter, npc['zone'], viewportmapper)


def paint_selected_dog(painter, npc, viewportmapper):
    pen = QtGui.QPen(QtGui.QColor(255, 255, 150))
    pen.setWidth(3)
    painter.setPen(pen)
    p = QtCore.QPointF(*npc['startposition'])
    p = viewportmapper.to_viewport_coords(p)
    painter.drawPoint(p)
    painter.setPen(QtCore.Qt.NoPen)
    painter.setBrush(QtGui.QColor(255, 255, 0, 120))
    paint_path(
        painter=painter,
        points=npc['path'],
        color='blue',
        width=2,
        viewportmapper=viewportmapper)


def paint_selected_sniper(painter, npc, viewportmapper):
    pen = QtGui.QPen(QtGui.QColor(255, 255, 150))
    pen.setWidth(3)
    painter.setPen(pen)
    p = QtCore.QPointF(*npc['startposition'])
    p = viewportmapper.to_viewport_coords(p)
    painter.drawPoint(p)
    paint_switch(painter, npc['y'], viewportmapper)
    paint_rect_object(painter, npc['zone'], viewportmapper)
    paint_rect_object(
        painter,
        npc['interaction_zone'],
        viewportmapper,
        color=QtGui.QColor('green'))


def paint_selected_chicken(painter, npc, viewportmapper):
    pen = QtGui.QPen(QtGui.QColor(255, 255, 150))
    pen.setWidth(3)
    painter.setPen(pen)
    p = QtCore.QPointF(*npc['startposition'])
    p = viewportmapper.to_viewport_coords(p)
    painter.drawPoint(p)
    painter.setPen(QtCore.Qt.NoPen)
    painter.setBrush(QtGui.QColor(255, 255, 0, 120))

    rect = QtCore.QRectF(*npc['zone'])
    painter.drawRect(viewportmapper.to_viewport_rect(rect))
    pen = QtGui.QPen(QtGui.QColor(255, 255, 0))
    pen.setStyle(QtCore.Qt.DashLine)
    painter.setPen(pen)
    painter.setBrush(QtCore.Qt.NoBrush)
    radius = viewportmapper.to_viewport(npc['run_radius'])
    painter.drawEllipse(p, radius, radius)


def polygon_rect(polygon):
    l = min((e[0] for e in polygon))
    r = max((e[0] for e in polygon))
    t = min((e[1] for e in polygon))
    b = max((e[1] for e in polygon))
    return l, t, r - l, b - t
