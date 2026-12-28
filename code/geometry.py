"""Mechanical dimensions in mm."""
from hardware import preset
NOTCH_WIDTH = 10.0

def part1(width_mm, height_mm, thickness, hardware=None):
    notch_height = thickness
    notch_width = NOTCH_WIDTH
    hw = hardware or preset(0)
    screw_d = hw['hole']
    tip = hw['length'] + 0.475
    nut_l = hw['nut_depth']
    nut_w = hw['nut_width']
    nut_in = hw['inset']
    if width_mm < 95:
        notch_positions = [10, width_mm - 20]
    else:
        notch_positions = [10, 30, width_mm - 40, width_mm - 20]
    width_in = width_mm / 25.4
    height_in = height_mm / 25.4
    path_d = ""
    circles_svg = ""
    current_x = notch_height
    for x in notch_positions:
        if x > current_x:
            path_d += f"M {current_x} 0 H {x}\n"
        current_x = x + notch_width
    if current_x < width_mm:
        path_d += f"M {current_x} 0 H {width_mm - notch_height}\n"
    y = 0
    step = notch_width + 10
    while y + 10 < height_mm:
        path_d += f"M 0 {y + 10} V {min(y + 20, height_mm)}\n"
        y += step
    y = 0
    while y + 10 < height_mm:
        path_d += f"M {width_mm} {y + 10} V {min(y + 20, height_mm)}\n"
        y += step
    path_d += f"M 0 {height_mm} H {width_mm}\n"
    for x in notch_positions:
        path_d += f"""
        M {x} 0
        V {notch_height}
        H {x + (notch_width - screw_d) / 2}
        V {notch_height + nut_in}
        H {x + (notch_width - nut_w) / 2}
        V {notch_height + nut_in + nut_l}
        H {x + (notch_width - screw_d) / 2}
        V {tip}
        H {x + (notch_width + screw_d) / 2}
        V {notch_height + nut_in + nut_l}
        H {x + (notch_width + nut_w) / 2}
        V {notch_height + nut_in}
        H {x + (notch_width + screw_d) / 2}
        V {notch_height}
        H {x + notch_width}
        V {0}
        """
        if x < width_mm / 2:
            circles_svg += f'''
                 <circle cx="{x + notch_width / 2 + 10}"
                    cy="{notch_height / 2}"
                    r="{screw_d / 2}" />
                 '''
        elif x > width_mm / 2:
            circles_svg += f'''
                 <circle cx="{x + notch_width / 2 - 10}"
                    cy="{notch_height / 2}"
                    r="{screw_d / 2}"/>
                    '''
    y = 0
    step = notch_width + 10
    while y + notch_width <= height_mm - 10:
        # left side
        if y + notch_width <= 20:
            path_d += f"""
            M {notch_height} {y}
            V {y + notch_width}
            H 0
            """
        else:
            path_d += f"""
            M 0 {y}
            H {notch_height}
            V {y + (notch_width - screw_d) / 2}
            H {notch_height + nut_in}
            V {y + (notch_width - nut_w) / 2}
            H {notch_height + nut_in + nut_l}
            V {y + (notch_width - screw_d) / 2}
            H {tip}
            V {y + (notch_width + screw_d) / 2}
            H {notch_height + nut_in + nut_l}
            V {y + (notch_width + nut_w) / 2}
            H {notch_height + nut_in}
            V {y + (notch_width + screw_d) / 2}
            H {notch_height}
            V {y + notch_width}
            H 0
            """

        # right side
        if y + notch_width <= 20:
            path_d += f"""
            M {width_mm - notch_height} {y}
            V {y + notch_width}
            H {width_mm}
            """
        else:
            path_d += f"""
            M {width_mm} {y}
            H {width_mm - notch_height}
            V {y + (notch_width - screw_d) / 2}
            H {width_mm - (notch_height + nut_in)}
            V {y + (notch_width - nut_w) / 2}
            H {width_mm - (notch_height + nut_in + nut_l)}
            V {y + (notch_width - screw_d) / 2}
            H {width_mm - tip}
            V {y + (notch_width + screw_d) / 2}
            H {width_mm - (notch_height + nut_in + nut_l)}
            V {y + (notch_width + nut_w) / 2}
            H {width_mm - (notch_height + nut_in)}
            V {y + (notch_width + screw_d) / 2}
            H {width_mm - notch_height}
            V {y + notch_width}
            H {width_mm}
            """

        # Add side screw holes only for complete nut-slot rows.
        # The first plain tab and the unfinished bottom remainder get no holes.
        if y >= 20:
            hole_y = y + notch_width / 2 + 10
            if hole_y < height_mm - notch_height:
                circles_svg += f"""
                <circle cx="{notch_height / 2}"
                        cy="{hole_y}"
                        r="{screw_d / 2}" />
                <circle cx="{width_mm - notch_height / 2}"
                        cy="{hole_y}"
                        r="{screw_d / 2}" />
                """

        y += step
    lower_start = min(y, height_mm - notch_height)
    path_d += f"""
    M 0 {lower_start}
    V {height_mm}

    M {width_mm} {lower_start}
    V {height_mm}
    """
    svg_content = f'''<?xml version="1.0" standalone="no"?>
<svg xmlns="http://www.w3.org/2000/svg"
     width="{width_in}in"
     height="{height_in}in"
     viewBox="0 0 {width_mm} {height_mm}">

  <path d="{path_d}"
        fill="none"
        stroke="black"
        stroke-width="0.05"
        fill-rule="evenodd"/>

  <g fill="none" stroke="green" stroke-width="0.05">
    {circles_svg}
  </g>



</svg>
'''
    return svg_content


def part2(width_mm, height_mm, thickness, hardware=None):
    if width_mm <= 0:
        raise ValueError("Width must be a positive number.")
    notch_height = thickness
    notch_width = NOTCH_WIDTH
    hw = hardware or preset(0)
    screw_d = hw['hole']
    tip = hw['length'] + 0.475
    nut_l = hw['nut_depth']
    nut_w = hw['nut_width']
    nut_in = hw['inset']
    embed_w = 64
    embed_h = 64
    center_x = width_mm / 2
    center_y = width_mm / 2
    scale = width_mm / 100
    if width_mm < 95:
        notch_positions = [10, width_mm - 20]
    else:
        notch_positions = [10, 30, width_mm - 40, width_mm - 20]
    height_mm = width_mm
    width_in = width_mm / 25.4
    height_in = width_mm / 25.4
    path_d = ""
    circles_svg = ""
    current_x = 0
    for x in notch_positions:
        path_d += f"M {x} 0 H {x + notch_width}\n"
        path_d += f"M {x} {width_mm} H {x + notch_width}\n"
        current_x = x + notch_width
    y = 0
    step = notch_width + 10
    while y < height_mm:
        if y < notch_height:
            path_d += f"M 0 {notch_height} V {notch_width}\n"
            y += step
        elif y < height_mm:
            path_d += f"M 0 {y} V {min(y + 10, height_mm)}\n"
            y += step
    y = 0
    while y < height_mm:
        if y < notch_height:
            path_d += f"M {width_mm} {notch_height} V {notch_width}\n"
            y += step
        elif y < height_mm:
            path_d += f"M {width_mm} {y} V {min(y + 10, height_mm)}\n"
            y += step
    if width_mm < 95:
        start_x = 30
        end_x = width_mm - 30
    else:
        start_x = 40
        end_x = width_mm - 40
    if width_mm < 95:
        path_d += f"""
        M {start_x} {notch_height}
        H {end_x}
        """
        path_d += f"""
        M {start_x} {width_mm - notch_height}
        H {end_x}
        """
    else:
        path_d += f"""
        M {start_x} 0
        V {notch_height}
        H {end_x}
        V 0
        """
        path_d += f"""
        M {start_x} {width_mm}
        V {width_mm - notch_height}
        H {end_x}
        V {width_mm}
        """
    path_d += f"""
        M 0 {notch_height}
        H {notch_width}
        V 0
        """
    path_d += f"""
        M {width_mm - 10} 0
        V {notch_height}
        H {width_mm}
        """
    x_positions = [20, width_mm - 30]
    for x in x_positions:
        if width_mm < 95:
            path_d += f"""
            M {x} {notch_height}
            H {x + (notch_width - screw_d) / 2}
            V {notch_height + nut_in}
            H {x + (notch_width - nut_w) / 2}
            V {notch_height + nut_in + nut_l}
            H {x + (notch_width - screw_d) / 2}
            V {tip}
            H {x + (notch_width + screw_d) / 2}
            V {notch_height + nut_in + nut_l}
            H {x + (notch_width + nut_w) / 2}
            V {notch_height + nut_in}
            H {x + (notch_width + screw_d) / 2}
            V {notch_height}
            H {x + notch_width}
            """
            if x < width_mm / 2:
                circles_svg += f'''
                 <circle cx="{x + notch_width / 2 - 10}"
                    cy="{notch_height / 2}"
                    r="{screw_d / 2}" />
                 '''
            elif x > width_mm / 2:
                circles_svg += f'''
                 <circle cx="{x + notch_width / 2 + 10}"
                    cy="{notch_height / 2}"
                    r="{screw_d / 2}"/>
                    '''

        else:
            path_d += f"""
            M {x} 0
            V {notch_height}
            H {x + (notch_width - screw_d) / 2}
            V {notch_height + nut_in}
            H {x + (notch_width - nut_w) / 2}
            V {notch_height + nut_in + nut_l}
            H {x + (notch_width - screw_d) / 2}
            V {tip}
            H {x + (notch_width + screw_d) / 2}
            V {notch_height + nut_in + nut_l}
            H {x + (notch_width + nut_w) / 2}
            V {notch_height + nut_in}
            H {x + (notch_width + screw_d) / 2}
            V {notch_height}
            H {x + notch_width}
            V 0
            """

            if x < width_mm / 2:
                circles_svg += f'''
                 <circle cx="{x + notch_width / 2 + 10}"
                    cy="{notch_height / 2}"
                    r="{screw_d / 2}" />
                 '''
                circles_svg += f'''
                 <circle cx="{x + notch_width / 2 - 10}"
                    cy="{notch_height / 2}"
                    r="{screw_d / 2}" />
                 '''
            elif x > width_mm / 2:
                circles_svg += f'''
                 <circle cx="{x + notch_width / 2 - 10}"
                    cy="{notch_height / 2}"
                    r="{screw_d / 2}"/>
                    '''
                circles_svg += f'''
                 <circle cx="{x + notch_width / 2 + 10}"
                    cy="{notch_height / 2}"
                    r="{screw_d / 2}"/>
                    '''
    if width_mm % 20 <= 10 and not width_mm % 20 == 0:
        path_d += f"""
            M 0 {width_mm}
            H {notch_width}
            """
        path_d += f"""
            M {width_mm - notch_width} {width_mm}
            H {width_mm}
            """
    elif width_mm % 20 > 10 and not width_mm % 20 == 0:
        path_d += f"""
            M {notch_height} {width_mm}
            H {notch_width}
            """
        path_d += f"""
            M {width_mm- notch_height} {width_mm}
            H {width_mm - notch_width}
            """
    for x in x_positions:
        if width_mm < 95:
            path_d += f"""
            M {x} {width_mm - notch_height}
            H {x + (notch_width - screw_d) / 2}
            V {width_mm - (notch_height + nut_in)}
            H {x + (notch_width - nut_w) / 2}
            V {width_mm - (notch_height + nut_in + nut_l)}
            H {x + (notch_width - screw_d) / 2}
            V {width_mm - tip}
            H {x + (notch_width + screw_d) / 2}
            V {width_mm - (notch_height + nut_in + nut_l)}
            H {x + (notch_width + nut_w) / 2}
            V {width_mm - (notch_height + nut_in)}
            H {x + (notch_width + screw_d) / 2}
            V {width_mm - notch_height}
            H {x + notch_width}
            """

            if x < width_mm / 2:
                circles_svg += f'''
                     <circle cx="{x + notch_width / 2 - 10}"
                        cy="{width_mm - notch_height / 2}"
                        r="{screw_d / 2}" />
                     '''
            elif x > width_mm / 2:
                circles_svg += f'''
                 <circle cx="{x + notch_width / 2 + 10}"
                    cy="{width_mm - notch_height / 2}"
                    r="{screw_d / 2}"/>
                    '''
        else:
            path_d += f"""
            M {x} {width_mm}
            V {width_mm - notch_height}
            H {x + (notch_width - screw_d) / 2}
            V {width_mm - (notch_height + nut_in)}
            H {x + (notch_width - nut_w) / 2}
            V {width_mm - (notch_height + nut_in + nut_l)}
            H {x + (notch_width - screw_d) / 2}
            V {width_mm - tip}
            H {x + (notch_width + screw_d) / 2}
            V {width_mm - (notch_height + nut_in + nut_l)}
            H {x + (notch_width + nut_w) / 2}
            V {width_mm - (notch_height + nut_in)}
            H {x + (notch_width + screw_d) / 2}
            V {width_mm - notch_height}
            H {x + notch_width}
            V {width_mm}
            """

            if x < width_mm / 2:
                circles_svg += f'''
                     <circle cx="{x + notch_width / 2 + 10}"
                        cy="{width_mm - notch_height / 2}"
                        r="{screw_d / 2}" />
                     '''
                circles_svg += f'''
                     <circle cx="{x + notch_width / 2 - 10}"
                        cy="{width_mm - notch_height / 2}"
                        r="{screw_d / 2}" />
                     '''
            elif x > width_mm / 2:
                # 右边缺口的凹槽
                circles_svg += f'''
                  <circle cx="{x + notch_width / 2 - 10}"
                    cy="{width_mm - notch_height / 2}"
                    r="{screw_d / 2}"/>
                    '''
                circles_svg += f'''
                 <circle cx="{x + notch_width / 2 + 10}"
                    cy="{width_mm - notch_height / 2}"
                    r="{screw_d / 2}"/>
                    '''
    if width_mm < 95:
        path_d += f'M 20 0 V {notch_height}'
        path_d += f'M {width_mm - 20} 0 V {notch_height}'
        path_d += f'M 20 {width_mm} V {width_mm - notch_height}'
        path_d += f'M {width_mm - 20} {width_mm} V {width_mm - notch_height}'
    y = 10
    step = notch_width + 10
    while y < height_mm:
        if y < height_mm - 10:
            path_d += f"""
                M 0 {y}
                H {notch_height}
                V {y + (notch_width - screw_d)/2}
                H {notch_height + nut_in}
                V {y + (notch_width - nut_w)/2}
                H {notch_height + nut_in + nut_l}
                V {y + (notch_width - screw_d)/2}
                H {tip}
                V {y + (notch_width + screw_d)/2}
                H {notch_height + nut_in + nut_l}
                V {y + (notch_width + nut_w)/2}
                H {notch_height + nut_in}
                V {y + (notch_width + screw_d)/2}
                H {notch_height}
                V {y + notch_width}
                H 0
            """
            circles_svg += f'''
                <circle cx="{notch_height / 2}"
                        cy="{y + notch_width / 2 + 10}"
                        r="{screw_d / 2}" />
                '''

            path_d += f"""
                    M {width_mm} {y}
                    H {width_mm - notch_height}
                    V {y + (notch_width - screw_d) / 2}
                    H {width_mm - (notch_height + nut_in)}
                    V {y + (notch_width - nut_w) / 2}
                    H {width_mm - (notch_height + nut_in + nut_l)}
                    V {y + (notch_width - screw_d) / 2}
                    H {width_mm - tip}
                    V {y + (notch_width + screw_d) / 2}
                    H {width_mm - (notch_height + nut_in + nut_l)}
                    V {y + (notch_width + nut_w) / 2}
                    H {width_mm - (notch_height + nut_in)}
                    V {y + (notch_width + screw_d) / 2}
                    H {width_mm - notch_height}
                    V {y + notch_width}
                    H {width_mm}
                 """
            circles_svg += f'''
                 <circle cx="{width_mm - notch_height / 2}"
                    cy="{y + notch_width / 2 + 10}"
                    r="{screw_d / 2}" />
                 '''
        elif y == height_mm - 10:
            path_d += f"""
                M 0 {y}
                H {notch_height}
                V {y + notch_width - notch_height}
                H {notch_width}
                V {width_mm}
            """
            path_d += f"""
                M {width_mm} {y}
                H {width_mm - notch_height}
                V {y + notch_width - notch_height}
                H {width_mm - notch_width}
                V {width_mm}
            """
        else:
            path_d += f"""
                M 0 {y}
                H {notch_height}
                V {width_mm}
            """
            path_d += f"""
                M {width_mm} {y}
                H {width_mm - notch_height}
                V {width_mm}
            """
        y += step
    svg_content = f'''<?xml version="1.0" standalone="no"?>
<svg xmlns="http://www.w3.org/2000/svg"
     width="{width_in}in"
     height="{height_in}in"
     viewBox="0 0 {width_mm} {height_mm}">

  <path d="{path_d}"
        fill="none"
        stroke="black"
        stroke-width="0.05"
        fill-rule="evenodd"/>

  <g fill="none" stroke="green" stroke-width="0.05">
    {circles_svg}
  </g>


</svg>
'''
    return svg_content


def part3(width_mm, height_mm, thickness, hardware=None):
    if width_mm <= 0 or height_mm <= 0:
        raise ValueError("Width and height must be positive numbers.")
    notch_height = thickness
    notch_width = NOTCH_WIDTH
    hw = hardware or preset(0)
    screw_d = hw['hole']
    tip = hw['length'] + 0.475
    nut_l = hw['nut_depth']
    nut_w = hw['nut_width']
    nut_in = hw['inset']
    real_height = int(height_mm * 2 / 3)
    if width_mm < 95:
        notch_positions = [10, width_mm - 20]
    else:
        notch_positions = [10, 30, width_mm - 40, width_mm - 20]
    width_in = width_mm / 25.4
    height_in = real_height / 25.4
    path_d = ""
    circles_svg = ""
    current_x = notch_height
    for x in notch_positions:
        if x > current_x:
            path_d += f"M {current_x} 0 H {x}\n"
        current_x = x + notch_width
    if current_x < width_mm:
        path_d += f"M {current_x} 0 H {width_mm - notch_height}\n"
    y = 0
    step = notch_width + 10
    while y + 10 < real_height - real_height % 20:
        path_d += f"M 0 {y + 10} V {min(y + 20, real_height)}\n"
        path_d += f"M {width_mm} {y + 10} V {min(y + 20, real_height)}\n"
        y += step
    path_d += f"M {notch_height} {real_height} H {width_mm - notch_height}\n"
    for x in notch_positions:
        path_d += f"""
        M {x} 0
        V {notch_height}
        H {x + (notch_width - screw_d) / 2}
        V {notch_height + nut_in}
        H {x + (notch_width - nut_w) / 2}
        V {notch_height + nut_in + nut_l}
        H {x + (notch_width - screw_d) / 2}
        V {tip}
        H {x + (notch_width + screw_d) / 2}
        V {notch_height + nut_in + nut_l}
        H {x + (notch_width + nut_w) / 2}
        V {notch_height + nut_in}
        H {x + (notch_width + screw_d) / 2}
        V {notch_height}
        H {x + notch_width}
        V {0}
        """
        if x < width_mm / 2:
            circles_svg += f'''
                 <circle cx="{x + notch_width / 2 + 10}"
                    cy="{notch_height / 2}"
                    r="{screw_d / 2}" />
                 '''
        elif x > width_mm / 2:
            circles_svg += f'''
                 <circle cx="{x + notch_width / 2 - 10}"
                    cy="{notch_height / 2}"
                    r="{screw_d / 2}"/>
                    '''
    y = 0
    step = notch_width + 10
    while y + notch_width <= real_height - 10:
        # left side
        if y + notch_width <= 20:
            path_d += f"""
            M {notch_height} {y}
            V {y + notch_width}
            H 0
            """
        else:
            path_d += f"""
            M 0 {y}
            H {notch_height}
            V {y + (notch_width - screw_d) / 2}
            H {notch_height + nut_in}
            V {y + (notch_width - nut_w) / 2}
            H {notch_height + nut_in + nut_l}
            V {y + (notch_width - screw_d) / 2}
            H {tip}
            V {y + (notch_width + screw_d) / 2}
            H {notch_height + nut_in + nut_l}
            V {y + (notch_width + nut_w) / 2}
            H {notch_height + nut_in}
            V {y + (notch_width + screw_d) / 2}
            H {notch_height}
            V {y + notch_width}
            H 0
            """

        # right side
        if y + notch_width <= 20:
            path_d += f"""
            M {width_mm - notch_height} {y}
            V {y + notch_width}
            H {width_mm}
            """
        else:
            path_d += f"""
            M {width_mm} {y}
            H {width_mm - notch_height}
            V {y + (notch_width - screw_d) / 2}
            H {width_mm - (notch_height + nut_in)}
            V {y + (notch_width - nut_w) / 2}
            H {width_mm - (notch_height + nut_in + nut_l)}
            V {y + (notch_width - screw_d) / 2}
            H {width_mm - tip}
            V {y + (notch_width + screw_d) / 2}
            H {width_mm - (notch_height + nut_in + nut_l)}
            V {y + (notch_width + nut_w) / 2}
            H {width_mm - (notch_height + nut_in)}
            V {y + (notch_width + screw_d) / 2}
            H {width_mm - notch_height}
            V {y + notch_width}
            H {width_mm}
            """

        y += step
    path_d += f"""
    M 0 {min(y, real_height)}
    H {notch_height}
    V {real_height}

    M {width_mm} {min(y, real_height)}
    H {width_mm - notch_height}
    V {real_height}
    """
    svg_content = f'''<?xml version="1.0" standalone="no"?>
<svg xmlns="http://www.w3.org/2000/svg"
     width="{width_in}in"
     height="{height_in}in"
     viewBox="0 0 {width_mm} {real_height}">

  <path d="{path_d}"
        fill="none"
        stroke="black"
        stroke-width="0.05"
        fill-rule="evenodd"/>

  <g fill="none" stroke="green" stroke-width="0.05">
    {circles_svg}
  </g>

</svg>
'''
    return svg_content


def part4(width_mm, height_mm, thickness, hardware=None):
    real_height = ((height_mm * 0.25) ** 2 + width_mm ** 2) ** 0.5 + 5
    rect_width = width_mm - thickness - 1.2
    rect_height = real_height
    rect_x = (width_mm - rect_width) / 2
    svg_content = f"""<?xml version="1.0" standalone="no"?>
<svg xmlns="http://www.w3.org/2000/svg"
     width="{width_mm}mm"
     height="{real_height}mm"
     viewBox="0 0 {width_mm} {real_height}">

  <rect x="{rect_x}" y="0"
        width="{rect_width}" height="{rect_height}"
        fill="none" stroke="black" stroke-width="0.05"/>



</svg>
"""
    return svg_content


def part5(width_mm, height_mm, thickness, hardware=None):
    if width_mm <= 0 or height_mm <= 0:
        raise ValueError("Width and height must be positive numbers.")
    notch_height = thickness
    notch_width = NOTCH_WIDTH
    real_height = 0.7 * height_mm
    width_in = width_mm / 25.4
    height_in = real_height / 25.4
    step = notch_width + 10
    path_d = ""
    y = 10
    step = notch_width + 10
    path_d += f"M {notch_height} 0 H {width_mm - notch_height}\n"
    path_d += f"M {notch_height} {real_height} H {width_mm - notch_height}\n"
    while y < real_height - 10:
        path_d += f"M {width_mm} {y} V {y + notch_width}\n"
        path_d += f"M 0 {y} V {y + notch_width}\n"
        y += step
    y = 0
    while y < real_height - step:
        if y < 20:
            path_d += f"""
            M {width_mm - notch_height} 0
            V {y + notch_width}
            H {width_mm}
            """
            path_d += f"""
            M {notch_height} 0
            V {y + notch_width}
            H 0
            """
        elif y < real_height:
            path_d += f"""
            M {width_mm} {y}
            H {width_mm - notch_height}
            V {y + notch_width}
            H {width_mm}
            """
            path_d += f"""
            M 0 {y}
            H {notch_height}
            V {y + notch_width}
            H 0
            """
        y += step
    path_d += f"M {width_mm} {y} H {width_mm - notch_height} V {real_height}\n"
    path_d += f"M 0 {y} H {notch_height} V {real_height}\n"
    svg_content = f'''<?xml version="1.0" standalone="no"?>
<svg xmlns="http://www.w3.org/2000/svg"
     width="{width_in}in"
     height="{height_in}in"
     viewBox="0 0 {width_mm} {real_height}">

  <path d="{path_d}"
        fill="none"
        stroke="black"
        stroke-width="0.05"
        fill-rule="evenodd"/>

</svg>
'''
    return svg_content


def part6(width_mm, height_mm, thickness, hardware=None):
    if width_mm <= 0 or height_mm <= 0:
        raise ValueError("Width and height must be positive numbers.")
    notch_height = thickness
    notch_width = NOTCH_WIDTH
    hw = hardware or preset(0)
    screw_d = hw['hole']
    tip = hw['length'] + 0.475
    nut_l = hw['nut_depth']
    nut_w = hw['nut_width']
    nut_in = hw['inset']
    t_notch = ((0.25 * height_mm) ** 2 + (width_mm - 10) ** 2) ** 0.5 * notch_height / (width_mm - 10) * 1.2
    slot_path_d = ""
    width_in = width_mm / 25.4
    height_in = height_mm / 25.4
    path_d = ""
    circles_svg = ""
    path_d += f"M {height_mm * 0.25} 0 L 0 {width_mm - 10} L 0 {width_mm - notch_height} H {height_mm % 10}"
    slot_path_d += f"""
    M 0.5 {width_mm - notch_height}
    L {(height_mm * 0.25) * (width_mm - notch_height) / (width_mm - 10) + 0.5} 0
    L {(height_mm * 0.25) * (width_mm - notch_height) / (width_mm - 10) + 0.5 + t_notch} 0
    L {0.5 + t_notch} {width_mm - notch_height}
    Z
    """
    x = height_mm
    step = notch_width + 10
    while x > 10:
        path_d += f"M {x} {width_mm} H {max(x - 10, 10)}\n"
        x -= step
    path_d += f"M {x + 10} {width_mm} V {width_mm - notch_height} H 0\n"
    # Connect gaps without bridging the last recess.
    right = height_mm - notch_height
    x = height_mm - notch_width
    while x > height_mm * 0.25 + 20:
        path_d += f"M {right} 0 H {x}\n"
        right = x - notch_width
        x -= step
    path_d += f"M {right} 0 H {height_mm * 0.25}\n"
    path_d += f"M {height_mm - notch_height} 0 V {notch_width} H {height_mm}\n"
    y = 0
    step = notch_width + 10
    while y + 10 < width_mm:
        path_d += f"M {height_mm} {y + 10} V {min(y + 20, width_mm)}\n"
        y += step
    path_d += f"M {height_mm} {y - 10} V {width_mm}\n"
    x = height_mm - notch_width
    while x > height_mm * 0.25 + 20:
        path_d += f"M {x} 0 V {notch_height} H {x - notch_width} V 0\n"
        x -= step
    x = height_mm - notch_width - 10
    while x > height_mm * 0.25 + 5:
        circles_svg += f'''
             <circle cx="{x - notch_width / 2}"
                cy="{notch_height / 2}"
                r="{screw_d / 2}"/>
                '''
        x -= step
    y = 0
    while y < width_mm:
        if y + notch_width <= 20:
            path_d += f"""
            M {height_mm - notch_height} {y}
            V {y + notch_width}
            H {height_mm}
            """
        elif y + notch_width <= width_mm - 20:
            path_d += f"""
                M {height_mm} {y}
                H {height_mm - notch_height}
                V {y + (notch_width - screw_d) / 2}
                H {height_mm - (notch_height + nut_in)}
                V {y + (notch_width - nut_w) / 2}
                H {height_mm - (notch_height + nut_in + nut_l)}
                V {y + (notch_width - screw_d) / 2}
                H {height_mm - tip}
                V {y + (notch_width + screw_d) / 2}
                H {height_mm - (notch_height + nut_in + nut_l)}
                V {y + (notch_width + nut_w) / 2}
                H {height_mm - (notch_height + nut_in)}
                V {y + (notch_width + screw_d) / 2}
                H {height_mm - notch_height}
                V {y + notch_width}
                H {height_mm}
                """
        elif y + notch_width <= width_mm:
            path_d += f"""
                M {height_mm} {y}
                H {height_mm - notch_height}
                V {y + notch_width}
                H {height_mm}
                """

        circles_svg += f'''
             <circle cx="{height_mm - notch_height / 2}"
                cy="{y + notch_width / 2 + 10}"
                r="{screw_d / 2}" />
             '''
        y += step
    x = height_mm
    while x > 10:
        # Preserve the original 10 mm phase of the bottom joints.
        # Only clamp the first start point to the actual panel boundary,
        # preventing an out-of-bounds extension without shifting the joints.
        current_x = x + 10

        if current_x - notch_width >= height_mm - 10:
            first_start_x = min(current_x, height_mm)
            path_d += f"""
            M {first_start_x} {width_mm}
            H {current_x - notch_width}
            V {width_mm - notch_height}
            """
        elif current_x - notch_width >= 10:
            path_d += f"""
                M {current_x} {width_mm}
                V {width_mm - notch_height}
                H {current_x - (notch_width - screw_d) / 2}
                V {width_mm - (notch_height + nut_in)}
                H {current_x - (notch_width - nut_w) / 2}
                V {width_mm - (notch_height + nut_in + nut_l)}
                H {current_x - (notch_width - screw_d) / 2}
                V {width_mm - tip}
                H {current_x - (notch_width + screw_d) / 2}
                V {width_mm - (notch_height + nut_in + nut_l)}
                H {current_x - (notch_width + nut_w) / 2}
                V {width_mm - (notch_height + nut_in)}
                H {current_x - (notch_width + screw_d) / 2}
                V {width_mm - notch_height}
                H {current_x - notch_width}
                V {width_mm}
                """
        if x >= 20 and x < height_mm - 10:
            circles_svg += f'''
                 <circle cx="{x - notch_width / 2}"
                    cy="{width_mm - notch_height / 2}"
                    r="{screw_d / 2}" />
                 '''
        x -= step
    x = height_mm
    x1 = width_mm * 1 / 3 - notch_height
    x2 = width_mm * 2 / 3 - notch_height
    while x - notch_height > 0.25 * height_mm + 25:
        path_d += f"M {x - 10 - notch_height} {x1} V {x1 + notch_height} H {x - 20 - notch_height} V {x1} Z\n"
        path_d += f"M {x - 10 - notch_height} {x2} V {x2 + notch_height} H {x - 20 - notch_height} V {x2} Z\n"
        x -= step
    svg_content = f'''<?xml version="1.0" standalone="no"?>
<svg xmlns="http://www.w3.org/2000/svg"
     width="{height_in}in"
     height="{width_in}in"
     viewBox="0 0 {height_mm} {width_mm}">
  <path d="{path_d}"
        fill="none"
        stroke="black"
        stroke-width="0.05"/>
  <path d="{slot_path_d}"
      fill="none"
      stroke="red"
      stroke-width="0.05"/>

  <g fill="none" stroke="green" stroke-width="0.05">
    {circles_svg}
  </g>

</svg>
'''
    return svg_content


# Part 7 is reflected in contours.panel.
part7 = part6
